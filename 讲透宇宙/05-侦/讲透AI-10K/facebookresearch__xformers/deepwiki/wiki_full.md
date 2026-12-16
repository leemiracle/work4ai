# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build-cuda/action.yml](.github/actions/setup-build-cuda/action.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/source/_templates/layout.html](docs/source/_templates/layout.html)
- [docs/source/conf.py](docs/source/conf.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [version.txt](version.txt)
- [xformers/__init__.py](xformers/__init__.py)
- [xformers/info.py](xformers/info.py)
- [xformers/ops/common.py](xformers/ops/common.py)
- [xformers/triton/__init__.py](xformers/triton/__init__.py)

</details>



## Purpose

This page provides an introduction to the xFormers library: its purpose, architecture, and key features. xFormers is a collection of optimized building blocks for Transformer models, designed to accelerate research and production deployments.

For details on specific components, see:
- Core Architecture: [Core Architecture](#1.1)
- Installation and Quick Start: [Getting Started](#1.2)
- Memory-efficient attention: [Memory-Efficient Attention (FMHA)](#2)
- Other optimized operations: [Optimized Operations](#3)
- Distributed training: [Distributed Training Support](#4)
- Build instructions: [Building and Installation](#6)

**Sources:** [README.md:19-25](), [CHANGELOG.md:1-12]()

---

## What is xFormers

xFormers is a PyTorch library providing highly optimized implementations of common Transformer operations. The library focuses on three main goals:

1. **Customizable building blocks**: Independent components that can be used without boilerplate code across vision, NLP, and more [README.md:21-22]().
2. **Research-first**: Contains bleeding-edge components not yet available in mainstream libraries like PyTorch [README.md:23-23]().
3. **Efficiency**: Optimized CUDA/ROCm kernels that dispatch to other libraries (like FlashAttention or CUTLASS) when relevant [README.md:24-25]().

The current version is **0.0.35** [version.txt:1]() and requires **PyTorch >= 2.10** [requirements.txt:3]().

**Sources:** [README.md:19-25](), [version.txt:1](), [requirements.txt:3](), [CHANGELOG.md:10-12]()

---

## Main API Structure

```mermaid
graph TB
    subgraph "User Code"
        MODEL["Transformer Model"]
    end
    
    subgraph "xformers.ops - Main API"
        FMHA["memory_efficient_attention<br/>Main attention function"]
        FMHA_FW["memory_efficient_attention_forward"]
        FMHA_BW["memory_efficient_attention_backward"]
        MERGE["merge_attentions"]
    end
    
    subgraph "xformers.ops - Other Operations"
        SWIGLU["SwiGLU<br/>swiglu()"]
        RMSNORM["RMSNorm"]
        ROPE["rope_padded()"]
        SP24["sparsify24()<br/>Sparse24Tensor"]
        UNBIND["unbind()"]
    end
    
    subgraph "xformers.ops - Distributed"
        SEQPAR["sequence_parallel_leading_matmul"]
        MODPAR["ColumnParallelLinear<br/>RowParallelLinear"]
        FUSED_OPS["fused_allgather_and_linear<br/>fused_linear_and_reducescatter"]
    end
    
    subgraph "xformers.checkpoint"
        CHECKPOINT["checkpoint()<br/>selective_checkpoint_wrapper()"]
        POLICY["get_optimal_checkpoint_policy()"]
    end
    
    subgraph "xformers.profiler"
        PROFILER["Profiling utilities"]
    end
    
    MODEL --> FMHA
    MODEL --> SWIGLU
    MODEL --> RMSNORM
    MODEL --> CHECKPOINT
    
    FMHA --> FMHA_FW
    FMHA --> FMHA_BW
    
    SEQPAR --> FUSED_OPS
    MODPAR --> FUSED_OPS
```

The library exports optimized operations primarily through `xformers.ops`. High-level features include:

| Category | Key Code Entities | Purpose |
|----------|----------------------|---------|
| **Attention** | `memory_efficient_attention()` | Memory-efficient attention with automatic operator selection |
| **Activations** | `SwiGLU`, `swiglu()` | Fused SwiGLU activation |
| **Normalization** | `RMSNorm` | Fused RMS normalization for LLMs |
| **Embeddings** | `rope_padded()` | Rotary positional embeddings (RoPE) |
| **Sparsity** | `sparsify24()`, `Sparse24Tensor` | 2:4 structured sparsity support |
| **Checkpointing**| `checkpoint()`, `get_optimal_checkpoint_policy()` | Selective activation checkpointing |

**Sources:** [xformers/__init__.py:12-17](), [README.md:82-93](), [CHANGELOG.md:150-155]()

---

## Core Feature: Memory-Efficient Attention

The flagship feature of xFormers is `memory_efficient_attention()`, which implements exact attention without the $O(n^2)$ memory bottleneck. It serves as a dispatcher that selects the best kernel for the current hardware and input shape.

```mermaid
graph LR
    subgraph "Python API Space"
        USER["User calls<br/>memory_efficient_attention"]
        INPUTS["Inputs dataclass"]
    end
    
    subgraph "Code Entity Dispatcher"
        DISPATCH["_dispatch_fw() / _dispatch_bw()"]
        REGISTRY["OPERATORS_REGISTRY"]
    end
    
    subgraph "Backend Operators (Code Entities)"
        FLASH3["flash3.FwOp<br/>H100/Blackwell"]
        FLASH["flash.FwOp<br/>Flash Attention v2"]
        CUTLASS["cutlass.FwOp<br/>NVIDIA Ampere+"]
        CK["ck.FwOp<br/>AMD ROCm"]
        TRITON["triton_splitk.FwOp"]
    end
    
    subgraph "Hardware Target"
        NV_H100["NVIDIA H100/B200"]
        NV_A100["NVIDIA A100"]
        AMD_MI["AMD MI300X"]
    end
    
    USER --> INPUTS
    INPUTS --> DISPATCH
    DISPATCH --> REGISTRY
    
    REGISTRY --> FLASH3
    REGISTRY --> FLASH
    REGISTRY --> CUTLASS
    REGISTRY --> CK
    REGISTRY --> TRITON
    
    FLASH3 --> NV_H100
    FLASH --> NV_A100
    CUTLASS --> NV_A100
    CK --> AMD_MI
```

**Key Characteristics:**
- **Automatic Selection**: The library prioritizes the fastest available backend (e.g., FlashAttention3 for H100s) [CHANGELOG.md:95-96]().
- **Flexible Biases**: Supports `LowerTriangularMask`, `BlockDiagonalMask`, and `PagedBlockDiagonalGappyKeysMask` for efficient KV caching [CHANGELOG.md:142-143]().
- **Hardware Agnostic**: Dispatches to `ck` (Composable Kernel) for AMD ROCm or `cutlass`/`flash` for NVIDIA [CHANGELOG.md:118-125]().

For details, see [Memory-Efficient Attention (FMHA)](#2).

**Sources:** [xformers/info.py:16-22](), [xformers/ops/common.py:43-53](), [CHANGELOG.md:42-45](), [CHANGELOG.md:95-97]()

---

## Platform and Build Support

xFormers provides pre-built binary wheels for a wide range of configurations to simplify deployment.

- **PyTorch Integration**: Requires PyTorch >= 2.10 and is migrated to the PyTorch stable API/ABI for forward compatibility [CHANGELOG.md:24-25]().
- **Python Support**: Wheels are Python-version agnostic (3.9 to 3.13) and support free-threading Python [CHANGELOG.md:14-14, 68-68]().
- **Hardware/CUDA**: 
    - **NVIDIA**: CUDA 11.8, 12.6, 12.8, and 13.0 [README.md:31-36](). Support for Blackwell GPUs was added in v0.0.33 [CHANGELOG.md:43-43]().
    - **AMD**: ROCm 7.1 support (experimental) [README.md:37-38]().
- **Build System**: Uses `setup.py` with `ninja` for fast compilation and supports `TORCH_CUDA_ARCH_LIST` for targeting specific GPU architectures [README.md:51-55, 99-99]().

For details, see [Building and Installation](#6).

**Sources:** [README.md:28-39](), [CHANGELOG.md:7-11](), [CHANGELOG.md:24-25](), [.github/actions/setup-build-cuda/action.yml:29-43]()

---

## Performance and Profiling

To ensure efficiency, xFormers includes built-in profiling tools:
- **`xformers.info`**: Command-line utility (`python -m xformers.info`) to check available kernels and hardware capabilities [xformers/info.py:25-75](), [README.md:77-78]().
- **Profiler**: Utilities to find slow ops and calculate MFU (Model Flops Utilization) or HFU (Hardware Flops Utilization) [CHANGELOG.md:121-122]().

For details, see [Performance and Benchmarking](#7).

**Sources:** [xformers/info.py:25-75](), [CHANGELOG.md:57-58](), [CHANGELOG.md:120-123]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/source/_templates/layout.html](docs/source/_templates/layout.html)
- [docs/source/conf.py](docs/source/conf.py)
- [version.txt](version.txt)
- [xformers/__init__.py](xformers/__init__.py)
- [xformers/info.py](xformers/info.py)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/common.py](xformers/ops/common.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/triton/__init__.py](xformers/triton/__init__.py)

</details>



## Purpose and Scope

This document describes the overall system architecture of xFormers, including the package organization, operator abstraction framework, dispatch mechanism, and PyTorch integration. It provides a high-level view of how the major components fit together and interact.

For detailed information about specific components, see:
- Memory-Efficient Attention system: [Memory-Efficient Attention (FMHA)](#2)
- Distributed training features: [Distributed Training Support](#4)
- Optimized operations: [Optimized Operations](#3)
- Activation checkpointing: [Memory Optimization](#5)
- Build system: [Building and Installation](#6)

## Package Organization

xFormers is organized as a PyTorch extension library with three main pillars: memory-efficient attention (`xformers.ops.fmha`), distributed training support (`xformers.ops.seqpar`, `xformers.ops.modpar_layers`), and other optimized operations (`xformers.ops`). The package also includes activation checkpointing utilities (`xformers.checkpoint`) for memory optimization during training.

### Top-Level Package Structure

```mermaid
graph TB
    subgraph "xformers Package"
        INIT["xformers/__init__.py<br/>Main entry point"]
        CHECKPOINT["xformers/checkpoint.py<br/>Activation checkpointing"]
        CPPLIB["xformers/_cpp_lib.py<br/>C++ library loading"]
    end
    
    subgraph "xformers.ops (Operations)"
        OPS_INIT["xformers/ops/__init__.py<br/>Exports public API"]
        COMMON["xformers/ops/common.py<br/>BaseOperator, registry"]
        FMHA_PKG["xformers/ops/fmha/<br/>Memory-efficient attention"]
        SWIGLU["xformers/ops/swiglu_op.py<br/>SwiGLU activation"]
        RMSNORM["xformers/ops/rmsnorm.py<br/>RMSNorm layer"]
        ROPE["xformers/ops/rope_padded.py<br/>RoPE embeddings"]
        SP24["xformers/ops/sp24.py<br/>2:4 sparsity"]
        SEQPAR["xformers/ops/seqpar.py<br/>Sequence parallelism"]
        MODPAR["xformers/ops/modpar_layers.py<br/>Model parallelism"]
        SEQPAR_FUSED["xformers/ops/sequence_parallel_fused_ops.py<br/>Fused comm+compute"]
    end
    
    subgraph "xformers.ops.fmha (Attention Subsystem)"
        FMHA_INIT["__init__.py<br/>memory_efficient_attention()"]
        FMHA_COMMON["common.py<br/>Inputs, Context, Gradients"]
        FMHA_DISPATCH["dispatch.py<br/>_dispatch_fw(), _dispatch_bw()"]
        FMHA_ATTN_BIAS["attn_bias.py<br/>AttentionBias types"]
        FMHA_FLASH["flash.py<br/>FwOp, BwOp"]
        FMHA_FLASH3["flash3.py<br/>FwOp, BwOp"]
        FMHA_CUTLASS["cutlass.py<br/>FwOp, BwOp"]
        FMHA_CK["ck.py<br/>FwOp, BwOp"]
        FMHA_TRITON["triton_splitk.py<br/>FwOp"]
    end
    
    INIT --> CHECKPOINT
    INIT --> CPPLIB
    OPS_INIT --> FMHA_PKG
    OPS_INIT --> SWIGLU
    OPS_INIT --> RMSNORM
    OPS_INIT --> ROPE
    OPS_INIT --> SP24
    OPS_INIT --> SEQPAR
    OPS_INIT --> MODPAR
    OPS_INIT --> SEQPAR_FUSED
    
    FMHA_PKG --> FMHA_INIT
    FMHA_PKG --> FMHA_COMMON
    FMHA_PKG --> FMHA_DISPATCH
    FMHA_PKG --> FMHA_ATTN_BIAS
    FMHA_PKG --> FMHA_FLASH
    FMHA_PKG --> FMHA_FLASH3
    FMHA_PKG --> FMHA_CUTLASS
    FMHA_PKG --> FMHA_CK
    FMHA_PKG --> FMHA_TRITON
    
    COMMON -.->|"Operator registry"| FMHA_FLASH
    COMMON -.->|"Operator registry"| FMHA_CUTLASS
```

**Sources:** [xformers/__init__.py:1-74](), [xformers/ops/__init__.py:1-123](), [xformers/ops/fmha/common.py:1-20]()

### Key Entry Points

The main user-facing APIs are exported through `xformers.ops`:

| Function | Purpose | Module |
|----------|---------|--------|
| `memory_efficient_attention()` | Memory-efficient attention forward + backward | `xformers.ops.fmha` |
| `memory_efficient_attention_forward()` | Forward-only attention | `xformers.ops.fmha` |
| `checkpoint()` | Selective activation checkpointing | `xformers.checkpoint` |
| `SwiGLU` | Fused SwiGLU activation layer | `xformers.ops.swiglu_op` |
| `RMSNorm` | RMS normalization layer | `xformers.ops.rmsnorm` |
| `fused_allgather_and_linear()` | Communication + compute fusion | `xformers.ops.sequence_parallel_fused_ops` |

**Sources:** [xformers/ops/__init__.py:71-123](), [xformers/__init__.py:12-17]()

## Operator Architecture

xFormers uses a polymorphic operator framework where multiple implementations (backends) of the same operation can coexist. Each operator implementation declares its capabilities (supported dtypes, devices, input shapes) and the dispatch system selects the best available implementation at runtime.

### Base Classes and Abstractions

```mermaid
graph TB
    subgraph "Base Operator Framework"
        BASE_OP["BaseOperator<br/>(xformers/ops/common.py)"]
        ATTN_OP_BASE["AttentionOpBase<br/>(xformers/ops/fmha/common.py)"]
        ATTN_FW_OP["AttentionFwOpBase"]
        ATTN_BW_OP["AttentionBwOpBase"]
    end
    
    subgraph "Concrete Forward Operators"
        FLASH_FW["flash.FwOp<br/>NAME='flashF'"]
        FLASH3_FW["flash3.FwOp<br/>NAME='flash3F'"]
        CUTLASS_FW["cutlass.FwOp<br/>NAME='cutlassF-pt'"]
        CK_FW["ck.FwOp<br/>NAME='ckF'"]
        TRITON_FW["triton_splitk.FwOp<br/>NAME='triton_splitKF'"]
    end
    
    subgraph "Concrete Backward Operators"
        FLASH_BW["flash.BwOp<br/>NAME='flashB'"]
        FLASH3_BW["flash3.BwOp<br/>NAME='flash3B'"]
        CUTLASS_BW["cutlass.BwOp<br/>NAME='cutlassB-pt'"]
        CK_BW["ck.BwOp<br/>NAME='ckB'"]
    end
    
    subgraph "Data Structures"
        INPUTS["Inputs<br/>query, key, value, attn_bias, p, scale"]
        CONTEXT["Context<br/>lse, out, rng_state, op_bw"]
        GRADIENTS["Gradients<br/>dq, dk, dv, db"]
    end
    
    BASE_OP --> ATTN_OP_BASE
    ATTN_OP_BASE --> ATTN_FW_OP
    ATTN_OP_BASE --> ATTN_BW_OP
    
    ATTN_FW_OP --> FLASH_FW
    ATTN_FW_OP --> FLASH3_FW
    ATTN_FW_OP --> CUTLASS_FW
    ATTN_FW_OP --> CK_FW
    ATTN_FW_OP --> TRITON_FW
    
    ATTN_BW_OP --> FLASH_BW
    ATTN_BW_OP --> FLASH3_BW
    ATTN_BW_OP --> CUTLASS_BW
    ATTN_BW_OP --> CK_BW
    
    INPUTS -.->|"Input to"| ATTN_FW_OP
    ATTN_FW_OP -.->|"Returns"| CONTEXT
    CONTEXT -.->|"Input to"| ATTN_BW_OP
    ATTN_BW_OP -.->|"Returns"| GRADIENTS
```

**Sources:** [xformers/ops/common.py:27-65](), [xformers/ops/fmha/common.py:9-20]()

### Operator Capabilities and Support Checking

Each operator class defines capabilities through class attributes and methods defined in the base classes. These include supported devices, dtypes, and maximum embedding dimensions.

The `is_available()` method on `BaseOperator` checks if the underlying implementation (e.g., a CUDA kernel or Triton function) is actually present and functional.

**Sources:** [xformers/ops/common.py:27-41](), [xformers/ops/fmha/common.py:9-20]()

### Operator Registry

Operators register themselves using the `@register_operator` decorator, which adds them to `OPERATORS_REGISTRY` for discovery and populates a mapping from functions to operator classes.

```python
# From xformers/ops/common.py
OPERATORS_REGISTRY: List[Type[BaseOperator]] = []
FUNC_TO_XFORMERS_OPERATOR: Dict[Any, Type[BaseOperator]] = {}

def register_operator(cls: ClsT) -> ClsT:
    global OPERATORS_REGISTRY, FUNC_TO_XFORMERS_OPERATOR
    OPERATORS_REGISTRY.append(cls)  # type: ignore
    FUNC_TO_XFORMERS_OPERATOR[cls.OPERATOR] = cls  # type: ignore
    return cls
```

**Sources:** [xformers/ops/common.py:43-54]()

## Dispatch System

The dispatch system automatically selects the optimal operator implementation based on hardware capabilities, input characteristics, and operator priorities. This happens transparently to users calling `memory_efficient_attention()`.

### Dispatch Flow

The dispatch logic generally follows this flow:
1. **Normalization**: Inputs are converted to a standard format (e.g., BMHK).
2. **Priority List**: A list of candidate operators is built based on the current hardware (CUDA vs ROCm) and specific input features (like MQA/GQA).
3. **Capability Check**: The system iterates through the priority list, calling `is_available()` and checking support for the specific input tensors.
4. **Execution**: The first operator that supports the inputs is selected and executed.

**Sources:** [xformers/ops/fmha/common.py:6-20](), [xformers/ops/__init__.py:9-25]()

### Hardware and Feature Detection

xFormers includes utility functions to detect environment capabilities, such as whether Triton is available or the compute capability of the GPU. This information is used to filter operators that require specific hardware features (e.g., A100+ for certain Triton kernels).

**Sources:** [xformers/__init__.py:44-65](), [xformers/info.py:16-73]()

## PyTorch Integration

xFormers integrates deeply with PyTorch's autograd system and custom operator registration to provide seamless usage while maintaining high performance.

### Autograd Integration

The flagship `memory_efficient_attention` operation is implemented as a `torch.autograd.Function`. This allows it to:
- Save necessary tensors (like `LSE` and the output) during the forward pass.
- Automatically dispatch to the correct backward operator during the backward pass.
- Support `torch.compile` by providing structured kernels.

**Sources:** [xformers/ops/__init__.py:10-25](), [xformers/ops/fmha/common.py:9-20]()

### Custom Operator Registration

xFormers defines custom operators in the `xformers` namespace. These are used to bridge Python-level logic with optimized C++/CUDA kernels.

```python
# From xformers/ops/common.py
def get_operator(library: str, name: str):
    # ... logic to fetch torch.ops.<library>.<name>
    return getattr(getattr(torch.ops, library), name)

def get_xformers_operator(name: str):
    return get_operator("xformers", name)
```

**Sources:** [xformers/ops/common.py:11-25](), [xformers/__init__.py:69-70]()

### C++ and CUDA Kernel Integration

The library relies on a compiled C++ component (`_cpp_lib`). If this library fails to load, xFormers provides fallbacks or descriptive error messages.

**Sources:** [xformers/__init__.py:27](), [xformers/info.py:42-57]()

## Data Structures and Flow

xFormers uses specific data structures to manage the complexity of attention computation.

### Core Data Structures (Attention)

| Structure | Purpose | Source |
|-----------|---------|--------|
| `Inputs` | Encapsulates Q, K, V, bias, and scaling factors | `xformers.ops.fmha.common` |
| `Context` | Stores LSE and output for the backward pass | `xformers.ops.fmha.common` |
| `Gradients` | Encapsulates dQ, dK, dV, and dB | `xformers.ops.fmha.common` |
| `AttentionBias` | Base class for various masking/bias types | `xformers.ops.fmha` |

**Sources:** [xformers/ops/fmha/common.py:6-20](), [xformers/ops/__init__.py:11-15]()

### End-to-End Data Flow

```mermaid
graph LR
    subgraph "User Space"
        Q["query"]
        K["key"]
        V["value"]
        BIAS["attn_bias"]
    end
    
    subgraph "xFormers Processing"
        INP["Inputs"]
        DISPATCH["Dispatch System"]
        OP_FW["Forward Operator"]
    end
    
    subgraph "Forward Operator"
        COMPUTE["Compute attention"]
        LSE_CALC["Calculate LSE"]
    end
    
    subgraph "Backward (Autograd)"
        GRAD_OUT["grad_output"]
        OP_BW["Backward Operator"]
    end
    
    OUT["output"]
    GRADS["Gradients (dQ, dK, dV)"]
    
    Q --> INP
    K --> INP
    V --> INP
    BIAS --> INP
    
    INP --> DISPATCH
    DISPATCH --> OP_FW
    
    OP_FW --> COMPUTE
    COMPUTE --> LSE_CALC
    LSE_CALC --> OUT
    
    GRAD_OUT --> OP_BW
    OP_BW --> GRADS
```

**Sources:** [xformers/ops/fmha/common.py:9-20](), [xformers/ops/__init__.py:16-25]()

## Memory and Distributed Optimizations

Beyond attention, xFormers provides several architectural components for scaling models:

1. **Selective Activation Checkpointing**: Managed via `xformers.checkpoint`, this system uses a policy-based approach to decide which operators to recompute.
2. **Symmetric Memory**: Fused operations for sequence parallelism (like `fused_allgather_and_linear`) leverage PyTorch's SymmetricMemory for efficient communication/compute overlap.
3. **Structured Sparsity**: The `Sparse24Tensor` and `sparsify24` operations implement N:M (2:4) sparsity patterns for accelerated inference and training on supported hardware.

**Sources:** [xformers/checkpoint.py:12-17](), [xformers/ops/__init__.py:37-43](), [CHANGELOG.md:81-83]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build-cuda/action.yml](.github/actions/setup-build-cuda/action.yml)
- [README.md](README.md)
- [docs/source/_templates/layout.html](docs/source/_templates/layout.html)
- [docs/source/conf.py](docs/source/conf.py)
- [examples/llama_inference/generate.py](examples/llama_inference/generate.py)
- [examples/llama_inference/model.py](examples/llama_inference/model.py)
- [examples/llama_inference/mp_utils.py](examples/llama_inference/mp_utils.py)
- [examples/llama_inference/requirements.txt](examples/llama_inference/requirements.txt)
- [examples/llama_inference/sample_utils.py](examples/llama_inference/sample_utils.py)
- [examples/llama_inference/stats.py](examples/llama_inference/stats.py)
- [examples/llama_inference/tokenizer.py](examples/llama_inference/tokenizer.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [xformers/__init__.py](xformers/__init__.py)
- [xformers/info.py](xformers/info.py)
- [xformers/ops/common.py](xformers/ops/common.py)
- [xformers/triton/__init__.py](xformers/triton/__init__.py)

</details>



This page provides installation instructions and basic usage examples to help you get started with xFormers quickly. It covers the recommended installation methods, verification steps, and introductory examples for the most commonly used features.

For comprehensive details on the memory-efficient attention system, see [Memory-Efficient Attention (FMHA)](#2). For advanced features and optimization techniques, see [Optimized Operations](#3) and [Distributed Training Support](#4).

## Installation

xFormers supports multiple installation methods depending on your use case. The recommended method is installing pre-built wheels via pip.

### Requirements

| Requirement | Version |
|------------|---------|
| PyTorch | ≥ 2.10 (as of current version) |
| Python | ≥ 3.10 (target version) |
| CUDA (if using NVIDIA GPUs) | 12.6, 12.8, 13.0 |
| ROCm (if using AMD GPUs) | 7.1 |

Sources: [requirements.txt:3](), [pyproject.toml:3](), [README.md:28-38]()

### Recommended: Install from PyPI/PyTorch Index

Pre-built binary wheels are available for common configurations. These are the fastest way to get started.

**For CUDA Users:**
```bash
# CUDA 12.6
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu126

# CUDA 12.8
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu128

# CUDA 13.0
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu130
```

**For ROCm Users:**
```bash
# ROCm 7.1 (Linux only, EXPERIMENTAL)
pip3 install -U xformers --index-url https://download.pytorch.org/whl/rocm7.1
```

Sources: [README.md:30-39]()

### Development Binaries

To install the latest development version with cutting-edge features:

```bash
pip install --pre -U xformers
```

Sources: [README.md:41-46]()

### Building from Source

Building from source is necessary when using a specific PyTorch version or targeting specific GPU architectures.

**Basic build command:**
```bash
# Optional: Install ninja for faster builds
pip install ninja

# Set TORCH_CUDA_ARCH_LIST if building for different GPU types
# Build and install
pip install -v --no-build-isolation -U git+https://github.com/facebookresearch/xformers.git@main#egg=xformers
```

Sources: [README.md:48-57]()

## Verifying Installation

After installation, verify the setup and check available kernels:

```bash
python -m xformers.info
```

The `xformers.info` module [xformers/info.py:25-75]() provides a comprehensive summary of:
- xFormers and PyTorch versions [xformers/info.py:27-28]()
- GPU compute capability and device name [xformers/info.py:31-34]()
- Availability of optimized operators (Flash Attention, etc.) [xformers/info.py:18-20]()
- Build metadata including CUDA/HIP versions used during compilation [xformers/info.py:42-52]()

Sources: [README.md:72-78](), [xformers/info.py:1-76]()

## Basic Usage

### Memory-Efficient Attention

The flagship feature of xFormers is `memory_efficient_attention`, providing exact attention with reduced memory footprint.

**Simple Example:**
```python
import torch
from xformers.ops import memory_efficient_attention

# Shape: [B, S, H, D]
q = torch.randn(1, 256, 8, 64, device='cuda', dtype=torch.float16)
k = torch.randn(1, 256, 8, 64, device='cuda', dtype=torch.float16)
v = torch.randn(1, 256, 8, 64, device='cuda', dtype=torch.float16)

out = memory_efficient_attention(q, k, v)
```

**Attention Operator Dispatch Flow:**

```mermaid
graph TD
    "UserCall"["xformers.ops.memory_efficient_attention"] --> "Registry"["OPERATORS_REGISTRY Check"]
    "Registry" --> "Availability"["op.is_available()"]
    
    subgraph "Dispatch Logic"
    "Availability" -- "True" --> "NativeOp"["torch.ops.xformers.memory_efficient_attention"]
    "Availability" -- "False" --> "Fallback"["PyTorch Native / Error"]
    end
    
    "NativeOp" --> "CppLib"["_cpp_lib.py"]
    "CppLib" --> "CudaKernel"["CUDA/ROCm Kernels"]
```

The library uses a registration mechanism [xformers/ops/common.py:43-53]() where operators are checked for availability via `is_available()` [xformers/ops/common.py:33-40]() before execution.

Sources: [xformers/ops/common.py:27-53](), [xformers/info.py:18-22](), [README.md:62-67]()

### Variable-Length Sequences

For handling batches with varying sequence lengths without padding, use `BlockDiagonalCausalWithOffsetPaddedKeysMask`.

```python
from xformers.ops.fmha.attn_bias import BlockDiagonalCausalWithOffsetPaddedKeysMask as AttnBias

# Example from Llama inference
bias = AttnBias.from_seqlens(
    q_seqlen=prompt_lens,
    kv_seqlen=prompt_lens,
    kv_padding=max_seq_length,
)
```

Sources: [examples/llama_inference/generate.py:23-25](), [examples/llama_inference/generate.py:114-118]()

## Other Key Operations

### SwiGLU Activation
Fused SwiGLU is often used in models like Llama. xFormers provides optimized paths for this activation.

```python
# In Llama FeedForward
x13 = self.w13(x)
x1, x3 = x13.chunk(2, -1)
output = self.w2(F.silu(x1) * x3)
```

Sources: [examples/llama_inference/model.py:201-206](), [README.md:92]()

### RMSNorm
Optimized normalization for long sequences.

```python
from xformers.ops import RMSNorm
# Used in Transformer blocks
self.attention_norm = RMSNorm(args.dim, eps=args.norm_eps)
```

Sources: [examples/llama_inference/model.py:14](), [examples/llama_inference/model.py:240]()

### RoPE (Rotary Positional Embeddings)
Optimized RoPE implementation supporting padded inputs.

```python
from xformers.ops import rope_padded

xq = rope_padded(
    xq=xq, xk=xk, xv=xv,
    cache_k=cache_k, cache_v=cache_v,
    attn_bias=attn_bias,
    theta=self.rope_theta,
)
```

Sources: [examples/llama_inference/model.py:130-138]()

## Platform Support

**NVIDIA GPUs:**
- Supports CUDA 12.6, 12.8, 13.0.
- Build system uses GCC 13 for CUDA 12.6+ [.github/actions/setup-build-cuda/action.yml:96-102]().
- Requires `TORCH_CUDA_ARCH_LIST` for specific architecture targeting [README.md:99]().

**AMD GPUs:**
- Experimental support for ROCm 7.1 [.github/actions/setup-build-cuda/action.yml:42]().
- Uses Composable Kernel (CK) backend.

**Triton Support:**
- Triton optimizations are enabled for GPUs with compute capability ≥ 8.0 (Ampere+) [xformers/__init__.py:54-55]().
- Can be forced via `XFORMERS_ENABLE_TRITON=1` [xformers/__init__.py:46-47]().

Sources: [.github/actions/setup-build-cuda/action.yml:29-43](), [xformers/__init__.py:44-65](), [README.md:30-39]()

## Troubleshooting

- **CUDA/NVCC Mismatch**: Ensure `nvcc` matches the runtime used by PyTorch [README.md:97-98]().
- **OOM during Build**: Use `MAX_JOBS=2` to limit parallel compilation [README.md:100]().
- **Windows Path Lengths**: Enable long paths via `git config --global core.longpaths true` [README.md:101]().
- **Triton Availability**: Check `xformers.info` to see if Triton is detected; it requires a matching version for the current GPU [xformers/__init__.py:60-65]().

Sources: [README.md:94-102](), [xformers/__init__.py:44-65]()

---

# Page: Memory-Efficient Attention (FMHA)

# Memory-Efficient Attention (FMHA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_fmha_merge_attentions.py](tests/test_fmha_merge_attentions.py)
- [tests/test_mem_eff_attention.py](tests/test_mem_eff_attention.py)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/fmha/__init__.py](xformers/ops/fmha/__init__.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/ops/fmha/dispatch.py](xformers/ops/fmha/dispatch.py)
- [xformers/ops/fmha/merge_training.py](xformers/ops/fmha/merge_training.py)

</details>



This document provides a comprehensive overview of the memory-efficient attention system, the flagship feature of xFormers. This system implements optimized attention mechanisms with $O(1)$ memory complexity relative to sequence length by avoiding the materialization of the full $N \times N$ attention matrix. It provides a unified interface to multiple high-performance backends including Flash Attention, CUTLASS, Composable Kernel, and Triton implementations with automatic operator selection.

For details on specific backends, see [Attention Operators](#2.1). For information on how xFormers selects the best kernel, see [Dispatch System](#2.2).

## System Architecture

The memory-efficient attention system follows a layered architecture that bridges high-level PyTorch APIs to low-level hardware-specific kernels.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Public API Layer [xformers/ops/fmha/__init__.py]"
        MEA["memory_efficient_attention"]
        MEA_FW["memory_efficient_attention_forward"] 
        MEA_BW["memory_efficient_attention_backward"]
        MEA_PARTIAL["memory_efficient_attention_partial"]
    end
    
    subgraph "Core Orchestration [mslk/attention/fmha]"
        FMHA["_fMHA (torch.autograd.Function)"]
        DISPATCH_FW["_dispatch_fw"]
        DISPATCH_BW["_dispatch_bw"]
        INPUTS["Inputs dataclass"]
        CONTEXT["Context dataclass"]
    end
    
    subgraph "Operator Implementations"
        FLASH["flash.FwOp / flash.BwOp"]
        CUTLASS["cutlass.FwOp / cutlass.BwOp"] 
        CK["ck.FwOp / ck.BwOp"]
        TRITON["triton_splitk.FwOp"]
        FLASH3["flash3.FwOp"]
    end
    
    subgraph "Attention Bias System [xformers/ops/fmha/attn_bias.py]"
        ATTN_BIAS["AttentionBias base class"]
        LTM["LowerTriangularMask"]
        BDM["BlockDiagonalMask"]
        PAGED["PagedBlockDiagonalMask"]
    end
    
    MEA --> FMHA
    MEA_FW --> DISPATCH_FW
    MEA_BW --> DISPATCH_BW
    MEA_PARTIAL --> DISPATCH_FW
    
    FMHA --> DISPATCH_FW
    FMHA --> DISPATCH_BW
    DISPATCH_FW --> FLASH
    DISPATCH_FW --> CUTLASS
    DISPATCH_FW --> CK
    DISPATCH_FW --> TRITON
    DISPATCH_FW --> FLASH3
    
    DISPATCH_BW --> FLASH
    DISPATCH_BW --> CUTLASS
    DISPATCH_BW --> CK
    
    INPUTS --> DISPATCH_FW
    CONTEXT --> DISPATCH_BW
    
    INPUTS --> ATTN_BIAS
```

Sources: [xformers/ops/fmha/__init__.py:12-50](), [xformers/ops/fmha/common.py:6-20](), [xformers/ops/fmha/dispatch.py:6-10]()

### Data Flow and Entity Mapping

This diagram maps natural language concepts to the specific code entities that handle them during an attention computation.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        QKV["Input Tensors"]
        STRATEGY["Selection Logic"]
        KERNEL["Execution Kernel"]
        GRAD["Gradient Logic"]
    end

    subgraph "Code Entity Space"
        INPUTS_DATA["fmha.Inputs"]
        DISPATCH_LOGIC["fmha.dispatch._dispatch_fw"]
        OP_BASE["fmha.common.AttentionFwOpBase"]
        BW_OP["fmha.common.AttentionBwOpBase"]
        MERGE["fmha.merge_training.merge_attentions"]
    end

    QKV --- INPUTS_DATA
    STRATEGY --- DISPATCH_LOGIC
    KERNEL --- OP_BASE
    GRAD --- BW_OP
    
    INPUTS_DATA --> DISPATCH_LOGIC
    DISPATCH_LOGIC --> OP_BASE
    OP_BASE --> BW_OP
    OP_BASE -.-> MERGE
```

Sources: [xformers/ops/fmha/common.py:9-17](), [xformers/ops/fmha/dispatch.py:6-10](), [xformers/ops/fmha/merge_training.py:6-10]()

## Main API Entry Points

The system provides several entry points in `xformers.ops` for different use cases.

### Primary Interface
The `memory_efficient_attention` function is the main entry point that handles both forward and backward passes via `torch.autograd`. For details, see [Forward and Backward Passes](#2.4).

### Partial and Merged Attention
For long-context or distributed scenarios, xFormers supports computing attention in chunks and merging them using Log-Sum-Exp (LSE) values.
- `memory_efficient_attention_partial`: Computes attention on a subset of keys/values and returns the output along with LSE. [xformers/ops/fmha/__init__.py:42-42]()
- `merge_attentions`: Combines results from partial computations. [xformers/ops/fmha/__init__.py:49-49]()

## Attention Operators
The system supports multiple high-performance backends. Each backend is represented by a class inheriting from `AttentionFwOpBase` or `AttentionBwOpBase`.

| Backend | Implementation File | Key Characteristics |
|---------|---------------------|---------------------|
| **Flash Attention** | `xformers/ops/fmha/flash.py` | State-of-the-art for SM80+ (A100/H100). |
| **CUTLASS** | `xformers/ops/fmha/cutlass.py` | Broad compatibility, supports large head dims and different value dims. |
| **Triton Split-K** | `xformers/ops/fmha/triton_splitk.py` | Optimized for decoding and FP8 quantization. |
| **CK (Composable Kernel)** | `xformers/ops/fmha/ck.py` | Specialized backend for AMD ROCm hardware. |

For details, see [Attention Operators](#2.1).

## Dispatch System
The dispatch system automatically selects the optimal operator based on hardware (e.g., CUDA compute capability), dtypes, and the specific attention bias used.
- `_dispatch_fw_priority_list`: Defines the order in which operators are attempted. [xformers/ops/fmha/dispatch.py:7-7]()
- `op.supports(inp)`: Each operator implementation defines its own support constraints (e.g., maximum head dimension or supported bias types). [tests/test_mem_eff_attention.py:138-138]()

For details, see [Dispatch System](#2.2).

## Attention Bias Types
xFormers supports a wide variety of attention biases beyond simple additive masks:
- **Causal**: `LowerTriangularMask`. [xformers/ops/fmha/__init__.py:37-37]()
- **Varlen/Block-Diagonal**: Efficiently handles batches of sequences with different lengths without padding. [xformers/ops/fmha/__init__.py:34-34]()
- **Paged Attention**: Used for efficient KV cache management in LLM serving. [tests/test_fmha_merge_attentions.py:179-186]()

For details, see [Attention Bias Types](#2.3).

## Forward and Backward Passes
The attention computation is orchestrated through the `Inputs` and `Context` dataclasses.
- `Inputs`: Encapsulates $Q, K, V$, dropout probability $p$, and the attention bias. [xformers/ops/fmha/common.py:17-17]()
- `Context`: Stores the $LSE$ and $Output$ tensors required for the backward gradient computation. [xformers/ops/fmha/common.py:15-15]()

For details, see [Forward and Backward Passes](#2.4).

Sources: [xformers/ops/fmha/__init__.py:12-70](), [xformers/ops/fmha/common.py:6-20](), [tests/test_mem_eff_attention.py:27-35](), [tests/test_fmha_merge_attentions.py:12-18]()

---

# Page: Attention Operators

# Attention Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/attn_bias_utils.py](xformers/attn_bias_utils.py)
- [xformers/ops/fmha/_triton/splitk_kernels.py](xformers/ops/fmha/_triton/splitk_kernels.py)
- [xformers/ops/fmha/attn_bias.py](xformers/ops/fmha/attn_bias.py)
- [xformers/ops/fmha/ck.py](xformers/ops/fmha/ck.py)
- [xformers/ops/fmha/cutlass.py](xformers/ops/fmha/cutlass.py)
- [xformers/ops/fmha/cutlass_blackwell.py](xformers/ops/fmha/cutlass_blackwell.py)
- [xformers/ops/fmha/triton_splitk.py](xformers/ops/fmha/triton_splitk.py)

</details>



This page provides an overview of the different backend implementations available in xFormers' memory-efficient attention system. Each implementation is optimized for specific hardware, data types, and use cases.

For information about how operators are automatically selected, see [Dispatch System](#2.2). For details on the attention bias types that these operators support, see [Attention Bias Types](#2.3). For information on the forward and backward computation flow, see [Forward and Backward Passes](#2.4).

## Operator Architecture

The memory-efficient attention system is built on a common operator interface that allows multiple backend implementations to coexist. Each implementation provides forward and backward operators that inherit from base classes defining a standard API.

### Base Operator Classes

All attention operators inherit from base classes that define the interface and capability declarations:

```mermaid
graph TB
    subgraph "Base Classes"
        AttentionOpBase["AttentionOpBase"]
        AttentionFwOpBase["AttentionFwOpBase"]
        AttentionBwOpBase["AttentionBwOpBase"]
    end
    
    subgraph "Forward Operators"
        FlashFwOp["flash.FwOp"]
        Flash3FwOp["flash3.FwOp"]
        CutlassFwOp["cutlass.FwOp"]
        TritonFwOp["triton_splitk.FwOp"]
        CKFwOp["ck.FwOp"]
    end
    
    subgraph "Backward Operators"
        FlashBwOp["flash.BwOp"]
        Flash3BwOp["flash3.BwOp"]
        CutlassBwOp["cutlass.BwOp"]
        CKBwOp["ck.BwOp"]
    end
    
    AttentionOpBase --> AttentionFwOpBase
    AttentionOpBase --> AttentionBwOpBase
    
    AttentionFwOpBase --> FlashFwOp
    AttentionFwOpBase --> Flash3FwOp
    AttentionFwOpBase --> CutlassFwOp
    AttentionFwOpBase --> TritonFwOp
    AttentionFwOpBase --> CKFwOp
    
    AttentionBwOpBase --> FlashBwOp
    AttentionBwOpBase --> Flash3BwOp
    AttentionBwOpBase --> CutlassBwOp
    AttentionBwOpBase --> CKBwOp
```

**Sources:** [xformers/ops/fmha/cutlass.py:6-6](), [xformers/ops/fmha/ck.py:6-6](), [xformers/ops/fmha/triton_splitk.py:18-27]()

#### AttentionOpBase

The `AttentionOpBase` class defines the capability interface that all operators must implement:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `OPERATOR` | Callable or bool | The underlying implementation (custom op or kernel) |
| `SUPPORTED_DEVICES` | Set[str] | Devices supported (e.g., `{"cuda"}`, `{"cpu"}`) |
| `SUPPORTED_DTYPES` | Set[torch.dtype] | Data types supported (e.g., `torch.half`, `torch.bfloat16`) |
| `SUPPORTED_MAX_K` | int | Maximum embedding dimension K supported |
| `SUPPORTED_ATTN_BIAS_TYPES` | Iterable[Any] | Attention bias types supported by this operator |
| `CUDA_MINIMUM_COMPUTE_CAPABILITY` | Tuple[int, int] | Minimum CUDA compute capability (e.g., `(8, 0)` for A100) |
| `CUDA_MAXIMUM_COMPUTE_CAPABILITY` | Tuple[int, int] or None | Maximum CUDA compute capability (optional) |
| `SUPPORTS_DROPOUT` | bool | Whether dropout is supported |
| `SUPPORTS_CUSTOM_SCALE` | bool | Whether custom attention scaling is supported |
| `SUPPORTS_DIFFERENT_VALUE_EMBED` | bool | Whether K and V can have different embedding dimensions |
| `SUPPORTS_BMGHK` | bool | Whether Grouped Query Attention format is supported |
| `NAME` | str | Operator identifier used in error messages |

#### AttentionFwOpBase

The `AttentionFwOpBase` class extends `AttentionOpBase` for forward pass operators. It defines:

- **`apply()`**: Main entry point that takes an `Inputs` dataclass and returns output tensor and optional `Context` for backward pass
- **`not_supported_reasons()`**: Returns a list of reasons why the operator cannot handle given inputs
- **`supports()`**: Boolean check for input compatibility

#### AttentionBwOpBase

The `AttentionBwOpBase` class extends `AttentionOpBase` for backward pass operators. It adds:

- **`apply()`**: Takes `Context`, `Inputs`, and gradient output to compute gradients
- **`VARLEN_LSE_PACKED`**: Boolean indicating LSE (log-sum-exp) storage format for variable-length sequences
- **`IS_DETERMINISTIC`**: Whether the backward pass produces deterministic results

## Available Operators

xFormers provides several primary backend implementations, each optimized for different hardware and use cases.

### Flash Attention Integration

Flash Attention (v2 and v3) are high-performance kernels for NVIDIA GPUs. xFormers integrates these via external library detection or PyTorch fallbacks.

- **Flash Attention v2**: Highly optimized for SM80+ (Ampere/Hopper).
- **Flash Attention v3**: Latest generation optimized specifically for Hopper (SM90) and Blackwell (SM100) architectures.

For details, see [Flash Attention Integration](#2.1.1).

### CUTLASS Backend

The CUTLASS backend provides broad compatibility across NVIDIA GPU generations (SM60+) and supports large embedding dimensions.

```mermaid
graph TB
    subgraph "cutlass.FwOp / cutlass.BwOp"
        NAME["NAME: cutlassF"]
        DEVICES["SUPPORTED_DEVICES: cuda"]
        DTYPES["SUPPORTED_DTYPES: float, half, bfloat16"]
        MAX_K["SUPPORTED_MAX_K: 65536"]
        VALUE_EMBED["SUPPORTS_DIFFERENT_VALUE_EMBED: True"]
    end
    
    subgraph "Implementation Entities"
        CUTLASS_FW["xformers/ops/fmha/cutlass.py:FwOp"]
        CUTLASS_BW["xformers/ops/fmha/cutlass.py:BwOp"]
        BLACKWELL_FW["xformers/ops/fmha/cutlass_blackwell.py:FwOp"]
    end
    
    NAME --> CUTLASS_FW
    NAME --> CUTLASS_BW
    NAME --> BLACKWELL_FW
```

**Key Characteristics:**
- **Broad GPU Support:** Works on P100 (SM60) through Blackwell (SM100).
- **Large K Support:** Supports embedding dimensions up to 65536.
- **Value Embedding:** Supports different K and V dimensions.
- **Blackwell Support:** Specialized implementation in `cutlass_blackwell.py`.

For details, see [CUTLASS Backend](#2.1.2).

**Sources:** [xformers/ops/fmha/cutlass.py:6-6](), [xformers/ops/fmha/cutlass_blackwell.py:6-10]()

### Triton Split-K Backend

A Triton-based implementation specifically optimized for the "decode" phase of LLM inference and Multi-Query/Grouped-Query Attention.

```mermaid
graph TB
    subgraph "triton_splitk.FwOp"
        NAME["NAME: triton_splitKF"]
        DEVICES["SUPPORTED_DEVICES: cuda"]
        DTYPES["SUPPORTED_DTYPES: half, bfloat16, fp8"]
        QUANTIZATION["Fused fp8 KV support"]
    end
    
    subgraph "Code Entities"
        KERNELS["xformers/ops/fmha/_triton/splitk_kernels.py"]
        MERGE_OP["xformers::fmha_merge_attentions_varargs"]
        AUTOTUNE["AUTOTUNER_KEY"]
    end
    
    NAME --> KERNELS
    KERNELS --> MERGE_OP
    KERNELS --> AUTOTUNE
```

**Key Characteristics:**
- **Split-K Strategy:** Divides the K dimension across multiple blocks to maximize GPU utilization when the sequence length is short but the batch size is small.
- **FP8 Support:** Includes support for FP8 inputs via `InputsFp8`.
- **Merging:** Uses `merge_attentions` and custom ops like `fmha_merge_attentions_varargs` to combine partial results.
- **Paged Attention:** Supports various paged and gappy bias types.

For details, see [Triton Split-K Backend](#2.1.3).

**Sources:** [xformers/ops/fmha/triton_splitk.py:18-47](), [xformers/ops/fmha/_triton/splitk_kernels.py:9-13]()

### Composable Kernel (CK) Backend

AMD ROCm implementation using Composable Kernels for Instinct GPUs.

**Key Characteristics:**
- **Platform:** Optimized for AMD GPUs (e.g., MI200, MI300 series).
- **Architecture:** Leverages the CK library's tiled FMHA implementations.
- **Features:** Supports both forward and backward passes.

For details, see [Composable Kernel (CK) Backend](#2.1.4).

**Sources:** [xformers/ops/fmha/ck.py:6-6]()

## Attention Bias Support

Operators differ in their support for various `AttentionBias` types. Common biases include:
- `LowerTriangularMask` (Causal)
- `BlockDiagonalMask` (Variable length sequences)
- `PagedBlockDiagonalMask` (LLM KV caching)

The `attn_bias` module defines these structures to avoid loading dense masks into memory.

**Sources:** [xformers/ops/fmha/attn_bias.py:21-49](), [xformers/attn_bias_utils.py:7-12]()

## Operator Characteristics Comparison

| Feature | Flash v2/v3 | CUTLASS | Triton Split-K | CK (AMD) |
|---------|----------|---------|----------------|-----|
| **Primary Device** | NVIDIA CUDA | NVIDIA CUDA | NVIDIA CUDA | AMD ROCm |
| **Max K** | 256 | 65536 | 512 | 512 |
| **Backward Pass** | ✓ | ✓ | ✗ | ✓ |
| **FP8 Support** | ✓ (v3) | ✗ | ✓ | ✗ |
| **Split-K** | ✗ | ✗ | ✓ | ✗ |
| **Different K/V Dim**| ✗ | ✓ | ✗ | ✗ |

**Sources:** [xformers/ops/fmha/cutlass.py:6-6](), [xformers/ops/fmha/triton_splitk.py:28-34](), [xformers/ops/fmha/cutlass_blackwell.py:9-9]()

---

# Page: Flash Attention Integration

# Flash Attention Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)
- [tests/test_fmha_merge_attentions.py](tests/test_fmha_merge_attentions.py)
- [xformers/_cpp_lib.py](xformers/_cpp_lib.py)
- [xformers/flash_attn_3/__init__.py](xformers/flash_attn_3/__init__.py)
- [xformers/ops/fmha/dispatch.py](xformers/ops/fmha/dispatch.py)
- [xformers/ops/fmha/flash.py](xformers/ops/fmha/flash.py)
- [xformers/ops/fmha/flash3.py](xformers/ops/fmha/flash3.py)
- [xformers/ops/fmha/merge_training.py](xformers/ops/fmha/merge_training.py)
- [xformers/ops/fmha/torch_attention_compat.py](xformers/ops/fmha/torch_attention_compat.py)

</details>



## Purpose and Scope

This document describes how xFormers integrates Flash Attention implementations (versions 2 and 3) as backend operators for memory-efficient attention computation. Flash Attention is a fast and memory-efficient algorithm that computes exact attention without materializing the full attention matrix.

The integration supports three modes:
1. **Flash Attention v2** - External `flash_attn` package (versions 2.7.1-2.8.4) or PyTorch fallback.
2. **Flash Attention v3** - Built directly into xFormers for Hopper (H100) GPUs.
3. **PyTorch Flash Attention** - Fallback using PyTorch's built-in implementation when external libraries are missing.

**Sources:** [xformers/ops/fmha/flash.py:1-25](), [xformers/ops/fmha/flash3.py:1-36]()

---

## Flash Attention Version Support

### Version Detection Flow

The system detects and validates Flash Attention availability at import time through a multi-stage process involving both external package checks and built-in metadata.

```mermaid
graph TB
    START["Module Import"]
    
    CHECK_V3["Check for flash_attn_3 module"]
    CHECK_V2["Check for flash_attn module"]
    CHECK_PT["Check PyTorch Flash SDP backend"]
    
    V3_XFORMERS["Built-in Flash v3<br/>(xformers.flash_attn_3._C)"]
    V3_EXTERNAL["External Flash v3<br/>(flash_attn_3._C)"]
    V2_EXTERNAL["External Flash v2<br/>(flash_attn)"]
    PT_FLASH["PyTorch Flash Attention<br/>(torch.ops.aten._flash_attention_forward)"]
    NONE["No Flash Attention"]
    
    SCHEMA_CHECK_V3{"Schema compatible?"}
    VERSION_CHECK_V2{"Version 2.7.1-2.8.4?"}
    PT_AVAILABLE{"torch.backends.cuda<br/>.is_flash_attention_available()"}
    
    START --> CHECK_V3
    CHECK_V3 -->|"Found xformers.flash_attn_3._C"| V3_XFORMERS
    CHECK_V3 -->|"Found flash_attn_3._C"| SCHEMA_CHECK_V3
    
    SCHEMA_CHECK_V3 -->|"Compatible"| V3_EXTERNAL
    SCHEMA_CHECK_V3 -->|"Incompatible"| CHECK_V2
    
    CHECK_V3 -->|"Not found"| CHECK_V2
    CHECK_V2 -->|"Found"| VERSION_CHECK_V2
    VERSION_CHECK_V2 -->|"Valid version"| V2_EXTERNAL
    VERSION_CHECK_V2 -->|"Invalid version"| CHECK_PT
    
    CHECK_V2 -->|"Not found"| CHECK_PT
    CHECK_PT --> PT_AVAILABLE
    PT_AVAILABLE -->|"Available"| PT_FLASH
    PT_AVAILABLE -->|"Not available"| NONE
```

**Sources:** [xformers/ops/fmha/flash.py:6-25](), [xformers/ops/fmha/flash3.py:5-36](), [xformers/_cpp_lib.py:41-47]()

### Flash Attention v2 Integration

Flash v2 integration typically uses an external `flash_attn` package. The system imports the CUDA extension and wraps it with custom PyTorch operators. If the library is missing or incompatible, it falls back to PyTorch's native Flash implementation.

| Component | Description | Code Location |
|-----------|-------------|---------------|
| `_flash` | Internal alias for `mslk.attention.fmha.flash` | [xformers/ops/fmha/flash.py:6-8]() |
| `xformers_flash::flash_fwd` | Custom forward operator registration | [xformers/ops/fmha/flash.py:11-17]() |
| `xformers_flash::flash_bwd` | Custom backward operator registration | [xformers/ops/fmha/flash.py:18-24]() |
| `is_pt_flash_old` | Compatibility check for older PyTorch versions | [xformers/ops/fmha/torch_attention_compat.py:8-9]() |

**Sources:** [xformers/ops/fmha/flash.py:6-25](), [xformers/ops/fmha/torch_attention_compat.py:6-10]()

### Flash Attention v3 Integration

Flash v3 is integrated into xFormers as a specialized C++ extension for Hopper GPUs. The build system manages the compilation of these kernels via `setup.py`.

```mermaid
graph LR
    SUBMODULE["third_party/flash-attention"]
    SOURCES["hopper/*.cu files"]
    
    BUILD["get_extensions()"]
    COMPILE["BuildExtension (CUDAExtension)"]
    EXTENSION["xformers.flash_attn_3._C"]
    
    OPS["torch.ops.xformers_flash3.flash_fwd"]
    WRAPPER["xformers/ops/fmha/flash3.py"]
    
    SUBMODULE --> SOURCES
    SOURCES --> BUILD
    BUILD --> COMPILE
    COMPILE --> EXTENSION
    EXTENSION --> OPS
    OPS --> WRAPPER
```

**Build Requirements:**
- CUDA version ≥ 11.4 (though 12.x is preferred for Hopper features)
- GPU architecture: SM 9.0 (H100) for full feature support
- NVCC flags include `--use_fast_math` and `-std=c++17`

**Sources:** [setup.py:118-202](), [xformers/ops/fmha/flash3.py:5-13]()

---

## Build System Integration

### Extension Compilation

The `setup.py` file handles the complex task of compiling Flash Attention and other CUDA extensions. It detects the local CUDA/HIP environment and configures `nvcc` flags accordingly.

| Feature | Logic | Source |
|---------|-------|--------|
| CUDA Version Detection | `get_cuda_version(CUDA_HOME)` | [setup.py:83-93]() |
| Build Type | `XFORMERS_BUILD_TYPE` (Debug/Release) | [setup.py:39-54]() |
| Flash v3 Sources | Included via `source_cuda` glob | [setup.py:122-134]() |
| Parallel Compilation | `--threads 4` for NVCC | [setup.py:206-211]() |

**Sources:** [setup.py:39-54](), [setup.py:83-93](), [setup.py:118-211]()

### Architecture Detection

The build system parses target architectures to ensure kernels are compiled for the correct hardware. This is primarily controlled via the `TORCH_CUDA_ARCH_LIST` environment variable or local device detection.

**Sources:** [setup.py:173-182]()

---

## Operator Implementation

### Custom Operator Registration

Both Flash v2 and v3 use PyTorch's `torch.library.custom_op` API to register CUDA operators. This registration allows the operators to be recognized by the PyTorch dispatcher and `torch.compile`.

```mermaid
graph TB
    subgraph "Flash v2 Operators"
        V2_FWD["xformers_flash::flash_fwd"]
        V2_BWD["xformers_flash::flash_bwd"]
    end
    
    subgraph "Flash v3 Operators"
        V3_FWD["xformers_flash3::flash_fwd"]
        V3_BWD["xformers_flash3::flash_bwd"]
        V3_FLOPS["register_flop_formula"]
    end
    
    V2_FWD_INIT["_flash._flash_fwd._init_fn"]
    V3_FWD_INIT["_flash3.mha_fwd._init_fn"]
    
    V2_FWD --> V2_FWD_INIT
    V3_FWD --> V3_FWD_INIT
```

**Sources:** [xformers/ops/fmha/flash.py:10-24](), [xformers/ops/fmha/flash3.py:16-36]()

### Forward and Backward Pass Flow

The operators handle the complex data flow between PyTorch tensors and the underlying C++ kernels.

**Flash v3 Forward:**
- Supports `FwOp_KVSplit` for optimized decoding.
- Uses `mha_fwd_fake` for meta-device support during `torch.compile` tracing.
- Registers FLOP formulas via `mha_fwd_flops` for performance analysis.

**Flash v2/v3 Backward:**
- Requires Log-Sum-Exp (LSE) from the forward pass.
- Implements `register_fake` for gradient shape inference.

**Sources:** [xformers/ops/fmha/flash.py:17-24](), [xformers/ops/fmha/flash3.py:17-36]()

---

## Dispatch and Fallback

### Priority and Availability

The dispatch system determines which Flash version to use based on hardware and software availability. Flash v3 is preferred on Hopper (SM90), while Flash v2 is the standard for Ampere (SM80).

| Condition | Selected Operator | Source |
|-----------|-------------------|--------|
| `fa3_available()` is True | `xformers.ops.fmha.flash3.FwOp` | [xformers/ops/fmha/dispatch.py:9]() |
| FA3 missing, FA2 present | `xformers.ops.fmha.flash.FwOp` | [xformers/ops/fmha/dispatch.py:7]() |
| All missing | PyTorch native fallback | [xformers/ops/fmha/torch_attention_compat.py:8-9]() |

**Sources:** [xformers/ops/fmha/dispatch.py:6-10](), [xformers/ops/fmha/torch_attention_compat.py:6-9]()

### Training and Autograd Integration

For training, xFormers provides specialized autograd wrappers that can merge attention results from different chunks, which is particularly useful for long-sequence training or memory-constrained environments.

- `memory_efficient_attention_partial_autograd`: Handles gradients for partial attention computations.
- `merge_attentions_autograd`: Combines gradients from multiple attention chunks.

**Sources:** [xformers/ops/fmha/merge_training.py:6-10](), [tests/test_fmha_merge_attentions.py:14-18]()

---

# Page: CUTLASS Backend

# CUTLASS Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/benchmarks/benchmark_sp24.py](xformers/benchmarks/benchmark_sp24.py)
- [xformers/csrc/attention/attention.cpp](xformers/csrc/attention/attention.cpp)
- [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp](xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp)
- [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp](xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp)
- [xformers/csrc/sparse24/compute_sparse_tile.h](xformers/csrc/sparse24/compute_sparse_tile.h)
- [xformers/csrc/sparse24/sparse24_pack.h](xformers/csrc/sparse24/sparse24_pack.h)
- [xformers/ops/fmha/cutlass.py](xformers/ops/fmha/cutlass.py)

</details>



## Purpose and Scope

This document describes the CUTLASS backend implementation for xFormers' memory-efficient attention system. The CUTLASS backend is a CUDA-based attention operator that leverages NVIDIA's CUTLASS library through PyTorch's native integration. It provides high-performance attention computation for a wide range of GPU architectures (Pascal P100 through Ada Lovelace) and supports extensive configuration options including different data types, attention biases, and tensor formats.

For information about other attention backends, see [Flash Attention Integration](#2.1.1), [Triton Split-K Backend](#2.1.3), and [Composable Kernel (CK) Backend](#2.1.4). For details on how backends are selected, see [Dispatch System](#2.2).

## Overview

The CUTLASS backend consists of two primary operator classes defined in `xformers/ops/fmha/cutlass.py`:
- **`FwOp`**: Forward pass operator implementing `AttentionFwOpBase`. [xformers/ops/fmha/cutlass.py:6-6]()
- **`BwOp`**: Backward pass operator implementing `AttentionBwOpBase`. [xformers/ops/fmha/cutlass.py:6-6]()

Both operators call PyTorch's native CUTLASS-based attention kernels registered under the `aten` namespace as `_efficient_attention_forward` and `_efficient_attention_backward`.

**Key Characteristics:**
- Supports CUDA compute capabilities 5.0 through 9.0 (P100 through H100).
- Maximum head dimension: 65,536 (significantly higher than other backends).
- Supports float32, float16, and bfloat16 data types.
- Works on GPUs without TensorCores (e.g., P100).
- LSE format: **padded** (not packed) for variable-length sequences.

Sources: [xformers/ops/fmha/cutlass.py:1-7](), [xformers/csrc/attention/attention.cpp:1-24]()

## Operator Classes

### FwOp: Forward Pass Operator

```mermaid
graph TB
    subgraph "FwOp Class Entity"
        FwOp["FwOp<br/>(AttentionFwOpBase)"]
        OPERATOR["OPERATOR:<br/>aten::_efficient_attention_forward"]
        apply["apply(inp, needs_gradient)"]
        apply_bmhk["apply_bmhk(inp, needs_gradient)"]
        not_supported["not_supported_reasons(d)"]
    end
    
    subgraph "Configuration Constants"
        devices["SUPPORTED_DEVICES:<br/>{'cuda'}"]
        dtypes["SUPPORTED_DTYPES:<br/>{float, half, bfloat16}"]
        max_k["SUPPORTED_MAX_K: 65536"]
        bias_types["SUPPORTED_ATTN_BIAS_TYPES:<br/>11 types"]
        features["SUPPORTS_DROPOUT: True<br/>SUPPORTS_CUSTOM_SCALE: True<br/>SUPPORTS_DIFFERENT_VALUE_EMBED: True<br/>SUPPORTS_BMGHK: True"]
    end
    
    subgraph "Tensor Layouts"
        inp_3d["BMK format<br/>(batch, seq, K)"]
        inp_4d["BMHK format<br/>(batch, seq, heads, K)"]
        inp_5d["BMGHK format<br/>(batch, seq, groups, heads, K)"]
    end
    
    FwOp --> OPERATOR
    FwOp --> apply
    apply --> apply_bmhk
    apply --> inp_3d
    apply --> inp_4d
    apply --> inp_5d
    
    inp_5d --> |"Multi-stream execution"|apply_bmhk
    
    FwOp --> devices
    FwOp --> dtypes
    FwOp --> max_k
    FwOp --> bias_types
    FwOp --> features
```

**Primary Methods:**

The forward operator handles various input dimensions and dispatches to the underlying CUDA implementation. While the Python entry points are in `xformers/ops/fmha/cutlass.py`, the logic mirrors the grouped/batched dispatch seen in C++ backends like Composable Kernel.

| Method | Purpose |
|--------|---------|
| `apply()` | Main entry point, handles format conversion. |
| `apply_bmhk()` | Core implementation for BMHK (Batch, M-sequence, Heads, K-dim) format. |
| `not_supported_reasons()` | Validates input compatibility (alignment, dtype, etc.). |

**Special Handling for BMGHK Format:**

For 5D tensors (grouped query attention), the operator:
1. If `H=1` (heads per group), squeezes the dimension for efficiency.
2. Otherwise, creates separate CUDA streams for each group and runs them in parallel.
3. Concatenates results across the group dimension.

Sources: [xformers/ops/fmha/cutlass.py:6-6](), [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:50-71]()

### BwOp: Backward Pass Operator

```mermaid
graph TB
    subgraph "BwOp Class Entity"
        BwOp["BwOp<br/>(AttentionBwOpBase)"]
        OPERATOR_BW["OPERATOR:<br/>aten::_efficient_attention_backward"]
        apply_bw["apply(ctx, inp, grad)"]
        not_supported_bw["not_supported_reasons(d)"]
    end
    
    subgraph "Operator Capabilities"
        bias_grad["SUPPORTS_ATTN_BIAS_GRAD:<br/>True"]
        dropout_bw["SUPPORTS_DROPOUT:<br/>True"]
        scale_bw["SUPPORTS_CUSTOM_SCALE:<br/>True"]
        embed_bw["SUPPORTS_DIFFERENT_VALUE_EMBED:<br/>True"]
    end
    
    subgraph "Data Inputs"
        ctx["Context:<br/>out, lse, rng_state"]
        inp_bw["Inputs:<br/>query, key, value, attn_bias"]
        grad_out["grad: gradient from upstream"]
    end
    
    subgraph "Gradient Outputs"
        grads["Gradients:<br/>dq, dk, dv, db"]
    end
    
    BwOp --> OPERATOR_BW
    BwOp --> apply_bw
    BwOp --> bias_grad
    BwOp --> dropout_bw
    BwOp --> scale_bw
    BwOp --> embed_bw
    
    ctx --> apply_bw
    inp_bw --> apply_bw
    grad_out --> apply_bw
    apply_bw --> grads
```

**Key Differences from Forward:**
- Maximum K limited to 65,536 (same as forward).
- Fewer supported bias types (7 vs 11) due to gradient computation constraints.
- Requires properly formatted LSE (LogSumExp) from the forward pass.
- Can compute bias gradients when `attn_bias` requires gradient.

Sources: [xformers/ops/fmha/cutlass.py:6-6](), [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:36-61]()

## Supported Features

### Data Types and Devices

The CUTLASS backend supports a wide variety of hardware by utilizing generic CUDA kernels.

- **float32**: Supported on SM 6.0+ (Pascal).
- **float16**: Supported on SM 6.0+ (Pascal).
- **bfloat16**: Supported on SM 8.0+ (Ampere).

**Alignment Requirements:**
The CUTLASS backend has specific memory alignment requirements based on GPU architecture:
- SM 8.0+: 4-element alignment for matrix dimensions.
- SM 7.0+ with TensorCores: 128-bit alignment.
- Query and value tensors must have stride-1 in the last dimension.

Sources: [xformers/csrc/sparse24/sparse24_pack.h:17-22](), [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:113-117]()

### Attention Bias Types

The CUTLASS backend supports 11 forward bias types including `None`, `LowerTriangularMask`, `BlockDiagonalMask`, and `BlockDiagonalCausalLocalAttentionMask`. The backward pass supports a subset (7 types) that allow for efficient gradient calculation.

### Custom Mask Type Encoding

The C++ backend uses integer codes to identify causal mask patterns.
- `NoCustomMask = 0`
- `CausalFromTopLeft = 1`
- `CausalFromBottomRight = 2`

Sources: [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:66-66]()

## Architecture and Data Flow

### Forward Pass Execution Flow

1. **Input Validation**: Determines tensor format (BMK, BMHK, BMGHK).
2. **Format Conversion**: BMGHK tensors are either squeezed or split by group.
3. **Sequence Info Extraction**: For block-diagonal masks, extracts `seqstart_q`, `seqstart_k`, and max lengths. [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:56-63]()
4. **Kernel Invocation**: Calls PyTorch's CUTLASS operator.
5. **Context Creation**: Packages outputs (out, logsumexp, rng_state) for the backward pass. [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:130-140]()

### Backward Pass Execution Flow

1. **RNG Recovery**: Extracts `rng_seed` and `rng_offset` from context if dropout was used. [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:57-58]()
2. **Gradient Allocation**: Allocates tensors for `dq`, `dk`, `dv`. It may create a single contiguous chunk for `dk` and `dv` if they were aliased in the forward pass. [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:142-155]()
3. **Bias Gradient**: If the bias requires gradient, `db` is computed. [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:179-189]()
4. **Kernel Execution**: Invokes the `aten::_efficient_attention_backward` operator.

Sources: [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:36-191]()

## Variable Sequence Length Handling

### LSE Format: Padded vs Packed

CUTLASS uses **padded LSE format** for variable-length sequences. This means the LogSumExp tensor is shaped `[num_seq, heads, max_seqlen]`, where `max_seqlen` is the maximum length across all sequences in the batch.

### Sequence Info Extraction

The C++ layer receives `seqstart_q` and `seqstart_k` as `at::Tensor` objects. These contain the cumulative sequence lengths (offsets) used to index into the concatenated query and key/value tensors.

Sources: [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:58-61](), [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:94-105]()

## 2:4 Structured Sparsity Support

The CUTLASS backend infrastructure also supports 2:4 structured sparsity operations. This includes greedy algorithms for selecting the largest values in 4x4 tiles to satisfy the 2:4 constraint (at most 2 values per row and column).

```mermaid
graph LR
    subgraph "Sparsification Logic"
        LargestValuesGreedy["LargestValuesGreedy"]
        LineByLine["LineByLine"]
        IdentityOp["IdentityOp"]
        AbsOp["AbsOp"]
    end
    
    subgraph "Data Flow"
        Tile4x4["Tile4x4Accessor"]
        Indices["Indices4x4 (bitmask)"]
        Packed["Tile4x4Packed"]
    end
    
    Tile4x4 --> LargestValuesGreedy
    LargestValuesGreedy --> |"Greedy Selection"|Indices
    Indices --> pack_4x4
    pack_4x4 --> Packed
```

**Key Sparsity Functions:**
- `LargestValuesGreedy`: Selects the largest 8 values in a 4x4 tile that fit row/column constraints. [xformers/csrc/sparse24/compute_sparse_tile.h:68-119]()
- `warp_shuffle_meta`: Orchestrates warp-level communication to pack sparsity metadata into the format required by NVIDIA Tensor Cores. [xformers/csrc/sparse24/sparse24_pack.h:45-101]()

Sources: [xformers/csrc/sparse24/compute_sparse_tile.h:1-188](), [xformers/csrc/sparse24/sparse24_pack.h:1-210](), [xformers/benchmarks/benchmark_sp24.py:101-108]()

## Performance Characteristics

### When CUTLASS is Selected

The dispatch system prioritizes CUTLASS in the following scenarios:
1. **Large Head Dimensions**: When `K > 256`, as Flash Attention is typically restricted to smaller K.
2. **Older Hardware**: On Pascal or Volta GPUs where Flash Attention v2/v3 may not be available.
3. **High Precision**: When `float32` is required for numerical stability.
4. **Complex Bias**: For specific attention bias combinations not yet optimized in Triton or Flash backends.

Sources: [xformers/benchmarks/benchmark_sp24.py:115-167](), [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:120-126]()

---

# Page: Triton Split-K Backend

# Triton Split-K Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/ops/fmha/_triton/__init__.py](xformers/ops/fmha/_triton/__init__.py)
- [xformers/ops/fmha/_triton/splitk_kernels.py](xformers/ops/fmha/_triton/splitk_kernels.py)
- [xformers/ops/fmha/triton_splitk.py](xformers/ops/fmha/triton_splitk.py)

</details>



The Triton Split-K backend (`triton_splitk.FwOp`) is a memory-efficient attention operator that uses split-K parallelization to process very long sequences. It is particularly effective for decoding workloads with long KV sequences and supports fused FP8/INT4 quantization for reduced memory bandwidth. For information about how this operator fits into the dispatch system, see page 2.2. For other attention backends, see page 2.1.

## Operator Overview

The `triton_splitk.FwOp` class implements memory-efficient attention using Triton kernels with split-K parallelization. It is registered as an attention operator and selected automatically by the dispatch system for appropriate workloads.

### Operator Registration and Dispatch

Operator registration and dispatch flow:

```mermaid
graph TB
    subgraph "Dispatch System"
        DispatchFw["_dispatch_fw"]
        PriorityList["_dispatch_fw_priority_list"]
        TritonOp["triton_splitk.FwOp"]
    end
    
    subgraph "Operator Class"
        FwOp["triton_splitk.FwOp"]
        Supports["supports(Inputs)"]
        Apply["apply(Inputs)"]
    end
    
    subgraph "Operator Metadata"
        Name["NAME = 'triton_splitKF'"]
        Devices["SUPPORTED_DEVICES = {'cuda'}"]
        Dtypes["SUPPORTED_DTYPES = {fp16, bf16}"]
        MaxK["SUPPORTED_MAX_K = 512"]
    end
    
    DispatchFw --> PriorityList
    PriorityList --> TritonOp
    TritonOp --> FwOp
    
    FwOp --> Supports
    Supports --> Apply
    
    FwOp --> Name
    FwOp --> Devices
    FwOp --> Dtypes
    FwOp --> MaxK
```

The operator is automatically selected by `_dispatch_fw` when specific criteria are met, such as MQA/GQA workloads with low query counts and high parallelism requirements. The registration of custom ops and autograd integration for merging attentions is handled in the main entry point.

**Sources:** [xformers/ops/fmha/triton_splitk.py:36-66]()

### Supported Features

Feature support matrix:

| Feature | Supported | Notes |
|---------|-----------|-------|
| FP16/BF16 | ✓ | Primary dtypes |
| FP8 quantization | ✓ | Row-wise K/V quantization via `InputsFp8` |
| INT4 quantization | ✓ | Group-wise (1,2,4,8 groups) |
| Paged attention | ✓ | Virtual memory support via `_is_supported_paged_bias` |
| Causal masking | ✓ | Via `_is_supported_causal_bias` |
| Local attention | ✓ | Via `_is_supported_local_bias` |
| Block diagonal | ✓ | Variable sequence lengths |
| Dropout | ✗ | Not supported |
| LSE Amalgamation | ✓ | Via `merge_attentions` |

**Sources:** [xformers/ops/fmha/triton_splitk.py:8-34](), [xformers/ops/fmha/triton_splitk.py:28-28]()

## Split-K Optimization Strategy

The split-K approach divides the key/value sequence dimension into independent chunks that are processed in parallel, then combines the results using numerically stable log-sum-exp (LSE) reduction.

### Split-K Computation Flow

High-level split-K computation:

```mermaid
graph TB
    subgraph "Input"
        Q["Query (B,Mq,H,K)"]
        K["Key (B,Mkv,H,K)"]
        V["Value (B,Mkv,H,Kv)"]
    end
    
    subgraph "Split Stage"
        Split["Split Mkv into k chunks"]
        Chunk0["Chunk 0: [0, Mkv/k)"]
        Chunk1["Chunk 1: [Mkv/k, 2*Mkv/k)"]
        ChunkK["Chunk k-1: [(k-1)*Mkv/k, Mkv)"]
    end
    
    subgraph "Parallel Computation"
        Attn0["Attention on Chunk 0"]
        Attn1["Attention on Chunk 1"]
        AttnK["Attention on Chunk k-1"]
        LSE0["LSE0"]
        LSE1["LSE1"]
        LSEK["LSEk-1"]
    end
    
    subgraph "Reduction"
        Reduce["merge_attentions / _splitK_reduce"]
        Out["Final Output"]
        LSEOut["Final LSE"]
    end
    
    Q --> Split
    K --> Split
    V --> Split
    
    Split --> Chunk0
    Split --> Chunk1
    Split --> ChunkK
    
    Chunk0 --> Attn0
    Chunk1 --> Attn1
    ChunkK --> AttnK
    
    Attn0 --> LSE0
    Attn1 --> LSE1
    AttnK --> LSEK
    
    Attn0 --> Reduce
    Attn1 --> Reduce
    AttnK --> Reduce
    LSE0 --> Reduce
    LSE1 --> Reduce
    LSEK --> Reduce
    
    Reduce --> Out
    Reduce --> LSEOut
```

**Sources:** [xformers/ops/fmha/triton_splitk.py:29-33]()

### LSE Amalgamation

The reduction stage combines partial attention outputs using the log-sum-exp trick for numerical stability. This is implemented via several custom operators:
- `merge_attentions`: Merges attention outputs and LSE values.
- `merge_attentions_varargs`: Handles variable number of attention outputs.
- `_merge_attentions_backward`: Provides autograd support for the reduction step.

The backend registers these as custom PyTorch operations to support both eager execution and TorchScript/AOTInductor workflows.

**Sources:** [xformers/ops/fmha/triton_splitk.py:42-65]()

## FP8 Quantization Support

The operator supports fused row-wise FP8 dequantization for K/V tensors, reducing memory bandwidth and enabling longer context lengths.

### FP8 Input Format

FP8 quantization uses the `InputsFp8` dataclass. The backend handles the logic for checking SM80+ compatibility and appropriate strides for quantized inputs.

```mermaid
graph LR
    subgraph "Standard Inputs"
        Query["query: Tensor (fp16/bf16)"]
        Key["key: Tensor (int32, fp8 data)"]
        Value["value: Tensor (int32, fp8 data)"]
    end
    
    subgraph "FP8 Logic"
        InputsFp8["InputsFp8 Class"]
        CUDA_SM80["_is_cuda_at_least_sm80"]
        Strides["_strides function"]
    end
    
    Query --> InputsFp8
    Key --> InputsFp8
    Value --> InputsFp8
    InputsFp8 --> CUDA_SM80
    InputsFp8 --> Strides
```

**Sources:** [xformers/ops/fmha/triton_splitk.py:9-10](), [xformers/ops/fmha/triton_splitk.py:17-17](), [xformers/ops/fmha/triton_splitk.py:28-28]()

## Kernel Implementation and Autotuning

The backend relies on specialized Triton kernels defined in `_triton.splitk_kernels`. These kernels are optimized for different head dimensions (S1 to S128) and use an autotuning mechanism to select the best execution parameters for the hardware.

### Kernel Selection Map

The `FwOp_Map` provides a lookup for different head dimension specializations:

| Head Dim Range | Operator Class |
|----------------|----------------|
| S1 | `FwOp_S1` |
| S2 | `FwOp_S2` |
| S4 | `FwOp_S4` |
| S8 | `FwOp_S8` |
| S16 | `FwOp_S16` |
| S32 | `FwOp_S32` |
| S64 | `FwOp_S64` |
| S128 | `FwOp_S128` |

**Sources:** [xformers/ops/fmha/triton_splitk.py:18-27]()

### Autotuning Mechanism

The backend uses a persistent cache for autotuning results, allowing it to bypass the expensive tuning phase in subsequent runs.

```python
# Accessing the autotuner cache
from ._triton.splitk_kernels import (
    AUTOTUNER_KEY,
    get_autotuner_cache,
    set_autotuner_cache,
)
```

The `AUTOTUNER_KEY` is used to index into the configuration cache based on the specific hardware and input shapes.

**Sources:** [xformers/ops/fmha/_triton/splitk_kernels.py:10-13](), [xformers/ops/fmha/triton_splitk.py:38-40]()

---

# Page: Composable Kernel (CK) Backend

# Composable Kernel (CK) Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/attn_bias_utils.py](xformers/attn_bias_utils.py)
- [xformers/csrc/attention/hip_fmha/ck_fmha_util.h](xformers/csrc/attention/hip_fmha/ck_fmha_util.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_forward.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_forward.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer_dispatch.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer_dispatch.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_setting.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_setting.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer_dispatch.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer_dispatch.h)
- [xformers/ops/fmha/attn_bias.py](xformers/ops/fmha/attn_bias.py)
- [xformers/ops/fmha/ck.py](xformers/ops/fmha/ck.py)
- [xformers/ops/fmha/ck_splitk.py](xformers/ops/fmha/ck_splitk.py)

</details>



The Composable Kernel (CK) backend provides AMD ROCm GPU support for memory-efficient attention operations in xFormers. This backend implements flash attention-style algorithms optimized for AMD GPUs using the Composable Kernel library.

For NVIDIA GPU backends, see [CUTLASS Backend](#2.1.2) and [Flash Attention Integration](#2.1.1). For the Triton-based implementation, see [Triton Split-K Backend](#2.1.3).

## Backend Architecture

The CK backend is automatically selected when running on AMD ROCm platforms. It provides both forward and backward pass implementations through the `FwOp` and `BwOp` classes, registered as xFormers operators.

**CK Backend Position in Memory-Efficient Attention System**

```mermaid
graph TB
    subgraph "Python API Layer"
        MEA["memory_efficient_attention()"]
        MEA_FW["memory_efficient_attention_forward()"]
        MEA_BW["memory_efficient_attention_backward()"]
    end
    
    subgraph "Dispatch Layer"
        DISPATCH_FW["_dispatch_fw()"]
        DISPATCH_BW["_dispatch_bw()"]
        PRIORITY["Priority List<br/>CUDA: flash3 > flash > cutlass<br/>ROCm: ck"]
    end
    
    subgraph "CK Backend Operators"
        CK_FWOP["ck.FwOp<br/>forward pass"]
        CK_BWOP["ck.BwOp<br/>backward pass"]
        CK_APPLY["FwOp.apply()<br/>BwOp.apply()"]
    end
    
    subgraph "C++ Bindings"
        CPP_FW["efficient_attention_forward_ck"]
        CPP_BW["efficient_attention_backward_ck"]
        CPP_DROPOUT["_ck_rand_uniform"]
    end
    
    subgraph "Composable Kernel Library"
        CK_KERNELS["CK GPU Kernels<br/>AMD-optimized GEMM<br/>Fused attention ops"]
    end
    
    MEA --> DISPATCH_FW
    MEA --> DISPATCH_BW
    MEA_FW --> DISPATCH_FW
    MEA_BW --> DISPATCH_BW
    
    DISPATCH_FW --> PRIORITY
    DISPATCH_BW --> PRIORITY
    PRIORITY --> CK_FWOP
    PRIORITY --> CK_BWOP
    
    CK_FWOP --> CK_APPLY
    CK_BWOP --> CK_APPLY
    
    CK_APPLY --> CPP_FW
    CK_APPLY --> CPP_BW
    CK_APPLY --> CPP_DROPOUT
    
    CPP_FW --> CK_KERNELS
    CPP_BW --> CK_KERNELS
    CPP_DROPOUT --> CK_KERNELS
```

Sources: [xformers/ops/fmha/ck.py:6-7](), [xformers/ops/fmha/dispatch.py:86-189](), [xformers/csrc/attention/attention.cpp:23-37]()

## Forward Operator (`FwOp`)

The `FwOp` class implements the forward pass of memory-efficient attention for AMD ROCm GPUs.

### Implementation and Tiling Strategy

The backend uses a tiled approach to maximize occupancy on AMD GPUs. It dynamically selects tile sizes (MTile) based on the number of Compute Units (CUs) and sequence lengths.

```mermaid
graph TB
    subgraph "Kernel Selection"
        DETERMINE_MTILE["get_fmha_fwd_mtile()<br/>Check CUs vs Batch*Heads*Blocks"]
        SPLIT_KV_CHECK["use_splitkv_smallq()<br/>Check if M is small"]
    end
    
    subgraph "Dispatch Logic"
        BATCHED_DISPATCH["run_batched_forward_mask_bias_dropout_dispatch"]
        GROUPED_DISPATCH["run_grouped_infer_mask_bias_dropout_dispatch"]
    end
    
    subgraph "Tile Configurations"
        TILE_32["FmhaFwdBlockTile<32>"]
        TILE_64["FmhaFwdBlockTile<64>"]
        TILE_128["FmhaFwdBlockTile<128>"]
    end

    DETERMINE_MTILE --> BATCHED_DISPATCH
    BATCHED_DISPATCH --> TILE_128
    BATCHED_DISPATCH --> TILE_64
```

Sources: [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_setting.h:177-194](), [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_forward.h:23-81](), [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer.h:23-84]()

### Supported Attention Bias Types

The CK backend supports a comprehensive set of attention bias types for various masking patterns:

| Bias Type | Description |
|-----------|-------------|
| `type(None)` | No bias/mask |
| `torch.Tensor` | Arbitrary additive bias |
| `LowerTriangularMask` | Causal mask from top-left |
| `LowerTriangularFromBottomRightMask` | Causal mask aligned bottom-right |
| `BlockDiagonalMask` | Variable sequence lengths |
| `BlockDiagonalCausalMask` | Batched causal sequences |
| `PagedBlockDiagonalPaddedKeysMask` | Paged KV cache for LLM serving |
| `BlockDiagonalCausalLocalAttentionMask` | Causal + sliding window |

Sources: [xformers/ops/fmha/attn_bias.py:21-49](), [xformers/ops/fmha/ck.py:6-7]()

### Tensor Format Handling

The CK backend handles transformations between standard `BMHK` (Batch, Multi-head, Head) and `BMGHK` (Grouped Query Attention) formats.

**Bias Dimension Normalization**
Kernels expect 4D bias tensors. The `get_bias_4d_view` utility expands 2D and 3D biases into the required `(batch_sz, n_heads, n_queries, n_keys)` shape without copying data.

Sources: [xformers/csrc/attention/hip_fmha/ck_fmha_util.h:61-93]()

## Split-K Optimization

For cases with small query lengths but large key/value lengths, the CK backend implements a Split-K strategy to increase parallelism.

**Split-K Dispatch Flow**
1. `use_splitkv_smallq` determines if Split-K is beneficial based on sequence length `M` and head dimension `K`. [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_splitkv_smallq_selector.h]()
2. If selected, it dispatches to `batched_infer_splitkv_smallq_mask_bias_dropout_dispatch`. [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer.h:32-38]()
3. The Split-K implementation is provided in several variants (`FwOp_S1` to `FwOp_S128`). [xformers/ops/fmha/ck_splitk.py:6-16]()

## Kernel Dispatch and Traits

The backend uses `ck_tile::TileFmhaTraits` to configure kernels at compile-time for specific hardware capabilities and operator requirements.

| Trait | Description |
|-------|-------------|
| `kPadSeqLenK` | Handles sequence lengths that are not multiples of tile size |
| `kPadHeadDimQ` | Handles head dimensions that are not multiples of load length |
| `kBiasEnum` | Specifies `ELEMENTWISE_BIAS` or `NO_BIAS` |
| `kHasDropout` | Enables dropout logic in the pipeline |

Sources: [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer_dispatch.h:92-103](), [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer_dispatch.h:86-97]()

## C++ Implementation Details

The core logic resides in templated C++ headers that bridge the PyTorch `at::Tensor` interface with the `ck_tile` library.

### Key Files and Components

- **`ck_fmha_util.h`**: Contains validation macros like `CHECK_NOSPARSE_CONTIGUOUS_CUDA` and hardware detection `get_number_of_cu`. [xformers/csrc/attention/hip_fmha/ck_fmha_util.h:23-48,95-105]()
- **`ck_tiled_fmha_params.h`**: Defines `BatchedForwardParams` and `GroupedForwardParams` structs used to pass data between Python and C++. [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_params.h]()
- **`ck_tiled_fmha_fwd_setting.h`**: Defines the `FmhaFwdBlockTile` mappings for different head dimensions (32, 64, 96, 128, 256, 512). [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_setting.h:14-76]()

### Data Flow (Forward Grouped Mode)

```mermaid
graph LR
    subgraph "Python"
        PY_IN["GroupedForwardParams"]
    end
    
    subgraph "C++ Dispatch"
        GRP_INF["run_grouped_infer_mask_bias_dropout_dispatch"]
        GRP_DISP["grouped_infer_mask_bias_dropout_dispatch::Run"]
    end
    
    subgraph "CK Tile Kernel"
        MK_ARGS["FmhaKernel::MakeKargs"]
        LAUNCH["ck_tile::launch_kernel"]
    end
    
    PY_IN --> GRP_INF
    GRP_INF --> GRP_DISP
    GRP_DISP --> MK_ARGS
    MK_ARGS --> LAUNCH
```

Sources: [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer.h:23-84](), [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer_dispatch.h:61-170]()

## Platform-Specific Considerations

1. **ROCm Only**: This backend is strictly for AMD hardware. It relies on `hipStream_t` and ROCm-specific headers. [xformers/csrc/attention/hip_fmha/ck_fmha_util.h:39-48]()
2. **Contiguity**: Inputs must be contiguous in their last dimension. The `CHECK_NOSPARSE_LASTCONTIGUOUS_CUDA` macro enforces this. [xformers/csrc/attention/hip_fmha/ck_fmha_util.h:33-37]()
3. **Dropout Restrictions**: Currently, the Split-KV implementation does not support dropout. If dropout is requested, the system falls back to the standard (non-split) pipeline. [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_forward.h:29-30]()

---

# Page: Dispatch System

# Dispatch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_fmha_merge_attentions.py](tests/test_fmha_merge_attentions.py)
- [tests/test_mem_eff_attention.py](tests/test_mem_eff_attention.py)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/fmha/__init__.py](xformers/ops/fmha/__init__.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/ops/fmha/dispatch.py](xformers/ops/fmha/dispatch.py)
- [xformers/ops/fmha/merge_training.py](xformers/ops/fmha/merge_training.py)

</details>



The dispatch system is responsible for automatically selecting the optimal attention operator implementation based on input characteristics and hardware capabilities. This system enables xformers to provide a unified API while transparently choosing between multiple backend implementations like Flash-Attention (v2 and v3), CUTLASS, Composable Kernel, and Triton Split-K kernels.

## Core Architecture

The dispatch system operates through a priority-based selection mechanism. The system evaluates available operators in priority order until finding one that supports the given inputs.

### Dispatch Flow

```mermaid
graph TD
    INPUT["mslk.attention.fmha.Inputs"] --> DISPATCH_FW["_dispatch_fw(inp, needs_gradient)"]
    INPUT --> DISPATCH_BW["_dispatch_bw(inp, varlen_lse_packed)"]
    
    DISPATCH_FW --> PRIORITY_LIST["_dispatch_fw_priority_list(inp, needs_gradient)"]
    DISPATCH_BW --> BW_PRIORITY["Create BW Priority List<br/>Sequence[AttentionBwOpBase]"]
    
    PRIORITY_LIST --> RUN_PRIORITY_FW["_run_priority_list('memory_efficient_attention_forward', ...)"]
    BW_PRIORITY --> RUN_PRIORITY_BW["_run_priority_list('memory_efficient_attention_backward', ...)"]
    
    RUN_PRIORITY_FW --> CHECK_SUPPORT_FW["op.not_supported_reasons(inp)"]
    RUN_PRIORITY_BW --> CHECK_SUPPORT_BW["op.not_supported_reasons(inp)"]
    
    CHECK_SUPPORT_FW --> SUPPORTED_FW{"len(reasons) == 0"}
    CHECK_SUPPORT_BW --> SUPPORTED_BW{"len(reasons) == 0"}
    
    SUPPORTED_FW -->|True| RETURN_OP_FW["Return Type[AttentionFwOpBase]"]
    SUPPORTED_FW -->|False| NEXT_OP_FW["Try Next in priority_list"]
    
    SUPPORTED_BW -->|True| RETURN_OP_BW["Return Type[AttentionBwOpBase]"]
    SUPPORTED_BW -->|False| NEXT_OP_BW["Try Next in priority_list"]
    
    NEXT_OP_FW --> CHECK_SUPPORT_FW
    NEXT_OP_BW --> CHECK_SUPPORT_BW
    
    NEXT_OP_FW -->|Empty list| ERROR["raise NotImplementedError"]
    NEXT_OP_BW -->|Empty list| ERROR
```

Sources: [xformers/ops/fmha/dispatch.py:7-11](), [xformers/ops/fmha/__init__.py:52-58](), [tests/test_mem_eff_attention.py:34-34]()

### Key Functions and Classes

The logic for dispatching is re-exported from the internal `mslk` package into the `xformers.ops.fmha` namespace.

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `_dispatch_fw` | `(inp: Inputs, needs_gradient: bool) -> Type[AttentionFwOpBase]` | Main forward operator dispatch | [xformers/ops/fmha/dispatch.py:52-58]() |
| `_dispatch_bw` | `(inp: Inputs, varlen_lse_packed: Optional[bool]) -> Type[AttentionBwOpBase]` | Main backward operator dispatch | [xformers/ops/fmha/dispatch.py:52-58]() |
| `_dispatch_fw_priority_list` | `(inp: Inputs, needs_gradient: bool) -> Sequence[Type[AttentionFwOpBase]]` | Creates prioritized operator list based on hardware and input characteristics | [xformers/ops/fmha/dispatch.py:7-11]() |
| `_ensure_op_supports_or_raise` | `(exc_type, name: str, op, inp: Inputs) -> None` | Validates operator compatibility or raises exception | [xformers/ops/fmha/dispatch.py:52-58]() |

Sources: [xformers/ops/fmha/dispatch.py:1-11](), [xformers/ops/fmha/__init__.py:52-58]()

## Forward Operator Priority Logic

The dispatch system dynamically creates priority lists based on hardware detection and input characteristics.

### Hardware-Based Prioritization

```mermaid
graph TD
    START["_dispatch_fw_priority_list(inp, needs_gradient)"] --> CHECK_CUDA{"torch.version.cuda"}
    
    CHECK_CUDA -->|True| FA3_CHECK["_get_use_fa3()"]
    CHECK_CUDA -->|False| ROCM_CHECK{"torch.version.hip"}
    
    FA3_CHECK -->|True| WITH_FA3["priority_list: [flash3.FwOp, flash.FwOp, cutlass.FwOp]"]
    FA3_CHECK -->|False| WITHOUT_FA3["priority_list: [flash.FwOp, cutlass.FwOp]"]
    
    ROCM_CHECK -->|True| ROCM_OPS["priority_list: [ck.FwOp, ck_splitk.FwOp]"]
    
    WITH_FA3 --> CHECK_NEEDS_GRAD{"needs_gradient"}
    WITHOUT_FA3 --> CHECK_NEEDS_GRAD
    ROCM_OPS --> CHECK_NEEDS_GRAD
    
    CHECK_NEEDS_GRAD -->|False| MQA_OPTIMIZATIONS["Apply MQA/GQA Optimizations (Triton Split-K)"]
    CHECK_NEEDS_GRAD -->|True| RETURN["return priority_list"]
    
    MQA_OPTIMIZATIONS --> RETURN
```

Sources: [xformers/ops/fmha/dispatch.py:7-11](), [xformers/ops/fmha/__init__.py:60-70]()

### MQA/GQA Optimization Logic

For inference (where `needs_gradient=False`), the dispatch system prioritizes the Triton Split-K backend for Multi-Query Attention (MQA) and Grouped Query Attention (GQA) when query sequence length is short but key sequence length is long. This is common in autoregressive decoding.

The `triton_splitk.FwOp` is often moved to the front of the priority list if the batch/head parallelism is low (typically < 64), as Split-K provides better GPU utilization by parallelizing across the KV sequence length.

Sources: [xformers/ops/fmha/dispatch.py:7-11](), [xformers/ops/fmha/triton_splitk.py:1-10]()

## Backward Operator Priority Logic

The backward dispatch ensures that the selected operator is compatible with the Log-Sum-Exp (LSE) format produced during the forward pass.

### Variable Sequence Length LSE Format Handling

When using variable sequence length biases (Varlen), the LSE tensor can be stored in different layouts. The system checks the `VARLEN_LSE_PACKED` attribute of the operator to ensure compatibility.

```mermaid
graph TD
    START["_dispatch_bw(inp, varlen_lse_packed)"] --> BW_PRIORITY["Get BW Priority List"]
    
    BW_PRIORITY --> VARLEN_CHECK{"is_varlen_bias(inp.attn_bias)"}
    
    VARLEN_CHECK -->|True| FILTER_PACKED["Filter ops where<br/>op.VARLEN_LSE_PACKED == varlen_lse_packed"]
    VARLEN_CHECK -->|False| KEEP_ALL["Keep all priority ops"]
    
    FILTER_PACKED --> RUN_PRIORITY["_run_priority_list(...)"]
    KEEP_ALL --> RUN_PRIORITY
    
    RUN_PRIORITY --> RETURN["Return BwOp"]
```

Sources: [tests/test_mem_eff_attention.py:129-135](), [xformers/ops/fmha/__init__.py:14-14]()

## Operator Selection Criteria

Each operator class (e.g., `flash.FwOp`, `cutlass.FwOp`) implements a `supports(inp: Inputs)` method. This method internally calls `not_supported_reasons(inp)` to check for:

1.  **Hardware Compatibility**: CUDA compute capability (e.g., SM80 for Flash Attention v2, SM90 for FA3).
2.  **Data Types**: Support for `float16`, `bfloat16`, or `float8`.
3.  **Shapes**: Alignment requirements (usually 8 or 16 bytes) and maximum `K` dimension.
4.  **Bias Types**: Whether the operator supports the specific `AttentionBias` provided (causal, paged, etc.).
5.  **Features**: Support for dropout, custom scaling, or partial results.

### Hardware and Feature Requirements Summary

| Operator | Module | Primary Target | Key Capability |
|----------|--------|----------------|----------------|
| `flash.FwOp` | `xformers.ops.fmha.flash` | NVIDIA Ampere+ | Standard high-performance FMHA |
| `flash3.FwOp` | `xformers.ops.fmha.flash3` | NVIDIA Hopper+ | FA3 optimizations (WGMMA) |
| `cutlass.FwOp` | `xformers.ops.fmha.cutlass` | NVIDIA SM50-SM90 | Large HeadDim support (up to 64k) |
| `triton_splitk.FwOp` | `xformers.ops.fmha.triton_splitk` | NVIDIA SM80+ | Decoding/Split-K optimizations |
| `ck.FwOp` | `xformers.ops.fmha.ck` | AMD ROCm | ROCm native optimized kernels |

Sources: [xformers/ops/fmha/flash.py:1-10](), [xformers/ops/fmha/cutlass.py:1-10](), [xformers/ops/fmha/triton_splitk.py:1-10](), [xformers/ops/fmha/ck.py:1-10](), [tests/test_mem_eff_attention.py:100-115]()

## Integration with Main API

The dispatch system is the engine behind the high-level `memory_efficient_attention` function.

### API Entry Point

When a user calls `memory_efficient_attention`, the following happens:
1.  Inputs are encapsulated into an `fmha.Inputs` object [xformers/ops/fmha/common.py:17-17]().
2.  If an `op` is manually provided, the system validates it using `_ensure_op_supports_or_raise` [xformers/ops/fmha/__init__.py:55-55]().
3.  If `op` is `None` (default), `_dispatch_fw` is called to select the best operator [xformers/ops/fmha/__init__.py:54-54]().
4.  The selected operator's `.apply()` method is executed.

### Flash-Attention 3 Control

The dispatch of Flash-Attention 3 is gated by a global toggle and hardware availability check.

| Function | Purpose |
|----------|---------|
| `_set_use_fa3(bool)` | Enable or disable the use of FA3 in the dispatch priority list |
| `_get_use_fa3()` | Returns current user preference for FA3 |
| `fa3_available()` | Returns `True` if FA3 is installed and hardware (SM90+) supports it |

Sources: [xformers/ops/fmha/dispatch.py:6-11](), [xformers/ops/fmha/__init__.py:56-58]()

---

# Page: Attention Bias Types

# Attention Bias Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_mem_eff_attention.py](tests/test_mem_eff_attention.py)
- [xformers/attn_bias_utils.py](xformers/attn_bias_utils.py)
- [xformers/ops/fmha/__init__.py](xformers/ops/fmha/__init__.py)
- [xformers/ops/fmha/attn_bias.py](xformers/ops/fmha/attn_bias.py)
- [xformers/ops/fmha/ck.py](xformers/ops/fmha/ck.py)

</details>



This document covers the attention bias system in xformers, which provides efficient implementations of various masking strategies for attention mechanisms. Attention biases are used to control which queries can attend to which keys in the attention matrix, enabling patterns like causal attention, local attention, and block-diagonal attention.

## Overview

The attention bias system in xformers provides structured alternatives to dense tensor masks. Instead of materializing full attention matrices with explicit mask values, these bias types encode masking patterns that can be hardcoded into kernels for better performance and memory efficiency.

### Natural Language to Code Entity Mapping

The following diagram bridges high-level attention concepts to the specific classes and factory functions implemented in the codebase.

```mermaid
graph TD
    User["User Code"] --> Factory["create_attn_bias()"]
    User --> Direct["Direct Instantiation"]
    
    Factory --> BiasTypes["Attention Bias Types"]
    Direct --> BiasTypes
    
    BiasTypes --> AttentionBias["AttentionBias (Base)"]
    BiasTypes --> LowerTriangular["LowerTriangularMask"]
    BiasTypes --> BlockDiag["BlockDiagonalMask"]
    BiasTypes --> Paged["PagedBlockDiagonal*"]
    BiasTypes --> TensorBias["LowerTriangularMaskWithTensorBias"]
    
    BiasTypes --> MEA["memory_efficient_attention()"]
    MEA --> Operators["AttentionFwOpBase / AttentionBwOpBase"]
    
    Operators --> FlashAttn["xformers.ops.fmha.flash.FwOp"]
    Operators --> Cutlass["xformers.ops.fmha.cutlass.FwOp"] 
    Operators --> Triton["xformers.ops.fmha.triton_splitk.FwOp"]
    Operators --> CK["xformers.ops.fmha.ck.FwOp"]
```

Sources: [xformers/ops/fmha/attn_bias.py:21-49](), [xformers/attn_bias_utils.py:7-12](), [xformers/ops/fmha/__init__.py:12-50]()

## Base Classes and Architecture

The attention bias system is built around an inheritance hierarchy with `AttentionBias` as the base class. These classes are primarily re-exported from `mslk`.

### AttentionBias Hierarchy

```mermaid
classDiagram
    class AttentionBias {
        +materialize(shape, dtype, device) torch.Tensor
    }
    
    class LowerTriangularMask {
        +add_bias(bias) LowerTriangularMaskWithTensorBias
    }
    
    class BlockDiagonalMask {
        +q_seqinfo _SeqLenInfo
        +k_seqinfo _SeqLenInfo
        +make_causal() BlockDiagonalCausalMask
    }
    
    class _SeqLenInfo {
        +seqstart torch.Tensor
        +max_seqlen int
        +min_seqlen int
    }
    
    AttentionBias <|-- LowerTriangularMask
    AttentionBias <|-- BlockDiagonalMask
    AttentionBias <|-- LocalAttentionFromBottomRightMask
    BlockDiagonalMask *-- _SeqLenInfo : "q_seqinfo, k_seqinfo"
```

The `materialize()` method is used to create the full dense attention mask tensor, typically for reference checks or debugging. In optimized paths, operators like `xformers.ops.fmha.cutlass.FwOp` use the structured metadata directly.

Sources: [xformers/ops/fmha/attn_bias.py:21-49](), [xformers/ops/fmha/__init__.py:29-50]()

## Triangular and Causal Masks

### Basic Triangular Masks

| Bias Type | Purpose | Key Properties |
|-----------|---------|----------------|
| `LowerTriangularMask` | Standard causal attention | Query $Q_i$ cannot attend to keys $K_j$ where $j > i$ |
| `LowerTriangularFromBottomRightMask` | Bottom-right aligned causal | Handles different Q/K sequence lengths by aligning the end of sequences |
| `LowerTriangularFromBottomRightLocalAttentionMask` | Causal + Local attention | Combines causal masking with a sliding window |

### Local Attention Masks

Local attention restricts the attention scope to a window around the diagonal. The `LocalAttentionFromBottomRightMask` enables sliding window attention where each query attends to a subset of keys.

```python
# Example: Local attention with windowing
from xformers.ops.fmha.attn_bias import LocalAttentionFromBottomRightMask
bias = LocalAttentionFromBottomRightMask(window_left=128, window_right=0)
```

Sources: [xformers/ops/fmha/attn_bias.py:38-41](), [xformers/ops/fmha/__init__.py:37-41]()

## Block Diagonal Masks

Block diagonal masks are essential for handling variable-length sequences packed into a single tensor (VarLen attention). This avoids padding overhead by treating the batch as a series of independent blocks.

### Sequence Length Management

The `_SeqLenInfo` (and its variants like `_PaddedSeqLenInfo`) stores the cumulative offsets of sequences within a packed buffer.

```mermaid
graph TD
    subgraph "Block Diagonal Components"
        BDM["BlockDiagonalMask"]
        BDC["BlockDiagonalCausalMask"]
        BDPK["BlockDiagonalPaddedKeysMask"] 
        BDGK["BlockDiagonalGappyKeysMask"]
    end
    
    subgraph "Sequence Info"
        SeqInfo["_SeqLenInfo"]
        PaddedSeqInfo["_PaddedSeqLenInfo"]
        GappySeqInfo["_GappySeqInfo"]
    end
    
    BDM *-- SeqInfo
    BDPK *-- PaddedSeqInfo
    BDGK *-- GappySeqInfo
```

Sources: [xformers/ops/fmha/attn_bias.py:22-37](), [xformers/ops/fmha/__init__.py:34-36]()

## Paged Attention Masks

Paged attention is a specialized bias type designed for LLM inference, where KV caches are stored in non-contiguous memory blocks (pages).

### Paged Mask Types
- `PagedBlockDiagonalPaddedKeysMask`: Standard paged KV cache.
- `PagedBlockDiagonalCausalWithOffsetPaddedKeysMask`: Paged cache with causal masking and position offsets for incremental decoding.

These biases contain `block_tables` which map logical sequence indices to physical memory pages.

Sources: [xformers/ops/fmha/attn_bias.py:43-47]()

## Operator Support Matrix

The dispatch system selects an operator based on whether it can handle the provided `attn_bias`. Each operator defines its capabilities in `SUPPORTED_ATTN_BIAS_TYPES`.

```mermaid
graph LR
    subgraph "Bias Classes"
        NoneType["None"]
        LTM["LowerTriangularMask"]
        BDM["BlockDiagonalMask"] 
        Paged["PagedBlockDiagonal*"]
        Tensor["torch.Tensor"]
    end
    
    subgraph "Backend Operators"
        Flash["flash.FwOp"]
        Cutlass["cutlass.FwOp"]
        TritonSK["triton_splitk.FwOp"]  
        CK["ck.FwOp"]
    end
    
    NoneType --> Flash
    NoneType --> Cutlass
    
    LTM --> Flash
    LTM --> Cutlass
    
    BDM --> Flash
    BDM --> Cutlass
    BDM --> CK
    
    Paged --> Flash
    Paged --> TritonSK
    
    Tensor --> Cutlass
    Tensor --> CK
```

Sources: [xformers/ops/fmha/flash.py:6-7](), [xformers/ops/fmha/cutlass.py:6-7](), [xformers/ops/fmha/triton_splitk.py:69](), [xformers/ops/fmha/ck.py:6]()

## Bias Utilities

### Factory Functions
The `create_attn_bias` function in `xformers.attn_bias_utils` simplifies the creation of complex bias objects for testing and production.

### KV Cache Packing
`pack_kv_cache` is used to transform standard tensors into the format expected by paged or block-diagonal biases during inference.

Sources: [xformers/attn_bias_utils.py:7-12](), [tests/test_mem_eff_attention.py:26-26]()

---

# Page: Forward and Backward Passes

# Forward and Backward Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_fmha_flop_formula.py](tests/test_fmha_flop_formula.py)
- [tests/test_fmha_merge_attentions.py](tests/test_fmha_merge_attentions.py)
- [tests/test_mem_eff_attention.py](tests/test_mem_eff_attention.py)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/fmha/__init__.py](xformers/ops/fmha/__init__.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/ops/fmha/dispatch.py](xformers/ops/fmha/dispatch.py)
- [xformers/ops/fmha/merge_training.py](xformers/ops/fmha/merge_training.py)

</details>



## Overview

This page explains the forward and backward pass computation flow for memory-efficient attention in xFormers. It covers how attention outputs are computed during the forward pass, what intermediate values are stored for gradient computation, and how gradients are computed during the backward pass through PyTorch's autograd mechanism.

For information about operator selection and dispatch, see [Dispatch System](#2.2). For details about specific attention operators, see [Attention Operators](#2.1).

## Forward Pass Architecture

The forward pass computes the attention output `O = softmax(QK^T / sqrt(d)) V`. The system provides entry points that integrate with PyTorch's `torch.library` system for better compatibility with `torch.compile` and meta-tensors.

```mermaid
graph TB
    subgraph "User API (xformers.ops)"
        MEA["memory_efficient_attention()"]
        MEA_FW["memory_efficient_attention_forward()"]
        MEA_FW_GRAD["memory_efficient_attention_forward_requires_grad()"]
    end
    
    subgraph "Internal Implementation (mslk.attention.fmha)"
        FMHA["_fMHA.forward()"]
        MEA_INTERNAL["_memory_efficient_attention()"]
        MEA_FW_INTERNAL["_memory_efficient_attention_forward()"]
        MEA_FW_GRAD_INTERNAL["_memory_efficient_attention_forward_requires_grad()"]
    end
    
    subgraph "PyTorch Dispatch (torch.library)"
        TL_FW["xformer::memory_efficient_attention_forward"]
        TL_FW_BIAS["xformer::memory_efficient_attention_forward_with_bias"]
    end
    
    subgraph "Dispatch & Validation"
        INPUTS["Inputs dataclass"]
        DISPATCH["_dispatch_fw()"]
    end
    
    subgraph "Operator Execution"
        FW_OP["AttentionFwOpBase"]
        OP_APPLY["op.apply(inp, needs_gradient)"]
        OUTPUT["Output Tensor"]
        CONTEXT["Context(out, lse, rng_state)"]
    end
    
    MEA --> MEA_INTERNAL
    MEA_FW --> MEA_FW_INTERNAL
    MEA_FW_GRAD --> MEA_FW_GRAD_INTERNAL
    
    MEA_INTERNAL --> FMHA
    MEA_FW_INTERNAL --> TL_FW
    MEA_FW_INTERNAL --> TL_FW_BIAS
    
    TL_FW --> MEA_FW_INTERNAL
    TL_FW_BIAS --> MEA_FW_INTERNAL
    
    INPUTS --> DISPATCH
    DISPATCH --> FW_OP
    FW_OP --> OP_APPLY
    
    OP_APPLY --> OUTPUT
    OP_APPLY --> CONTEXT
```

**Sources:**
- [xformers/ops/fmha/__init__.py:12-50]()
- [xformers/ops/fmha/__init__.py:72-103]()
- [xformers/ops/fmha/common.py:6-20]()

### Entry Points

#### memory_efficient_attention()

The main user-facing API that automatically handles gradient computation via PyTorch autograd. It uses the `_fMHA` autograd function internally if any input requires gradients.

**Sources:**
- [xformers/ops/fmha/__init__.py:38-38]()
- [xformers/ops/__init__.py:16-16]()

#### memory_efficient_attention_forward()

Forward-only computation without storing context for gradients. This is registered as a custom operator in PyTorch via `torch.library.define` to support various backends including `Meta` and `CUDA`.

**Sources:**
- [xformers/ops/fmha/__init__.py:40-40]()
- [xformers/ops/fmha/__init__.py:72-86]()

#### memory_efficient_attention_forward_requires_grad()

Computes forward pass and returns both output and LSE (log-sum-exp) for later gradient computation. The LSE tensor is required for the backward pass to reconstruct the softmax normalization without recomputing the full attention matrix.

**Sources:**
- [xformers/ops/fmha/__init__.py:41-41]()

### Input Validation and Normalization

Inputs are encapsulated in the `Inputs` dataclass, which handles normalization between different tensor formats (e.g., BMK, BMHK, BMGHK).

**Sources:**
- [xformers/ops/fmha/common.py:17-17]()
- [xformers/ops/fmha/common.py:13-13]()

## The _fMHA Autograd Function

The `_fMHA` class integrates memory-efficient attention with PyTorch's autograd system. It handles the storage of tensors needed for the backward pass and the serialization of operators for compatibility with serialization tools.

**Sources:**
- [xformers/ops/fmha/__init__.py:15-15]()
- [xformers/ops/fmha/__init__.py:25-26]()

### Forward Pass and Context Saving

During the forward pass, `_fMHA` saves the following to the autograd context:
1.  **Tensors**: Query, Key, Value, Output, and LSE.
2.  **Metadata**: Dropout probability (`p`), scaling factor (`scale`), and the selected operators (`op_fw`, `op_bw`).
3.  **RNG State**: If dropout is enabled, the random seed and offset are saved to ensure consistency during the backward pass.

**Sources:**
- [xformers/ops/fmha/__init__.py:15-15]()
- [xformers/ops/fmha/common.py:15-15]()

## Context Storage

The `Context` dataclass stores intermediate values from the forward pass that are needed for gradient computation.

| Field | Type | Purpose |
|-------|------|---------|
| `lse` | `torch.Tensor` | Log-sum-exp values used in gradient computation |
| `out` | `torch.Tensor` | Forward pass output (attention result) |
| `op_bw` | `Optional[Type[AttentionBwOpBase]]` | Backward operator selected during forward |
| `rng_state` | `Optional[Any]` | Random state for dropout reconstruction |

**Sources:**
- [xformers/ops/fmha/common.py:15-15]()

### Log-Sum-Exp (LSE) Format

The LSE tensor's shape depends on whether the sequence lengths are uniform or variable. xFormers supports both packed and padded LSE formats for variable-length sequences (varlen).

- **Packed LSE**: Used when sequences are concatenated (e.g., Flash Attention).
- **Padded LSE**: Used when sequences are stored in a padded tensor.

The function `_detect_lse_packed_or_raise` is used during the backward pass to ensure the provided LSE matches the expected format for the selected operator.

**Sources:**
- [xformers/ops/fmha/__init__.py:14-14]()
- [xformers/ops/fmha/common.py:30-31]()

## Backward Pass Implementation

The backward pass computes gradients with respect to query, key, value, and optionally attention bias.

```mermaid
graph TB
    subgraph "Autograd Trigger"
        GRAD_OUT["grad_output"]
    end
    
    subgraph "Gradient Reconstruction"
        BW_FUNC["_fMHA.backward()"]
        BW_INTERNAL["_memory_efficient_attention_backward()"]
    end
    
    subgraph "Dispatch"
        DISPATCH_BW["_dispatch_bw()"]
        BW_OP["AttentionBwOpBase"]
    end
    
    subgraph "Operator Execution"
        BW_APPLY["BW_OP.apply(ctx, inp, grad)"]
        GRADS["Gradients(dq, dk, dv, db)"]
    end
    
    GRAD_OUT --> BW_FUNC
    BW_FUNC --> BW_INTERNAL
    BW_INTERNAL --> DISPATCH_BW
    DISPATCH_BW --> BW_OP
    BW_OP --> BW_APPLY
    BW_APPLY --> GRADS
```

**Sources:**
- [xformers/ops/fmha/__init__.py:17-17]()
- [xformers/ops/fmha/__init__.py:39-39]()
- [xformers/ops/fmha/common.py:16-16]()

### Partial Attention and Merging

For long-context or distributed scenarios, xFormers supports partial attention computation and merging. This allows computing attention on chunks of keys/values and combining them later using the LSE values.

- `memory_efficient_attention_partial`: Computes attention on a subset of KV.
- `merge_attentions`: Combines results from multiple partial computations.

The `merge_attentions` function uses the LSE to correctly weight the contributions from different chunks. During training, `merge_attentions_autograd` handles the gradient flow through this merging process.

**Sources:**
- [xformers/ops/fmha/__init__.py:42-42]()
- [xformers/ops/fmha/__init__.py:49-49]()
- [xformers/ops/fmha/merge_training.py:7-9]()
- [tests/test_fmha_merge_attentions.py:14-18]()

## Operator Interface

### Forward Operator (`AttentionFwOpBase`)

All forward operators must implement `apply()`. They also define metadata about their capabilities, such as `VARLEN_LSE_PACKED`, which informs the dispatch system about the LSE format they produce.

**Sources:**
- [xformers/ops/fmha/common.py:10-10]()
- [tests/test_mem_eff_attention.py:30-30]()

### Backward Operator (`AttentionBwOpBase`)

Backward operators implement the gradient computation logic. They must be compatible with the LSE format produced by the corresponding forward operator.

**Sources:**
- [xformers/ops/fmha/common.py:9-9]()
- [tests/test_mem_eff_attention.py:93-94]()

## Performance and FLOPs

xFormers provides utilities to calculate the theoretical FLOPs (Floating Point Operations) for both forward and backward passes. This is useful for benchmarking and hardware utilization analysis. The backward pass typically involves more FLOPs as it often involves recomputing parts of the forward pass (e.g., in Flash Attention).

**Sources:**
- [tests/test_fmha_flop_formula.py:12-13]()
- [tests/test_fmha_flop_formula.py:144-145]()

## Testing and Validation

Correctness is verified by comparing the optimized kernels against a reference implementation (`ref_attention_bmhk_for_test`). The tests cover various shapes, dtypes, and bias types, ensuring that the gradients computed in the backward pass match the numerical gradients.

**Sources:**
- [tests/test_mem_eff_attention.py:44-45]()
- [tests/test_fmha_flop_formula.py:81-85]()

---

# Page: Optimized Operations

# Optimized Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_rmsnorm.py](tests/test_rmsnorm.py)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/_triton/k_index_select_cat.py](xformers/ops/_triton/k_index_select_cat.py)
- [xformers/ops/_triton/k_scaled_index_add.py](xformers/ops/_triton/k_scaled_index_add.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/ops/rmsnorm.py](xformers/ops/rmsnorm.py)
- [xformers/ops/swiglu_op.py](xformers/ops/swiglu_op.py)

</details>



This page provides an overview of the high-performance operations available in `xformers.ops`, excluding memory-efficient attention. These operations implement fused kernels and memory-optimized implementations for common transformer building blocks including activation functions, normalization layers, positional embeddings, sparsity support, and indexing primitives.

**Scope**: This page covers operations in the `xformers.ops` module beyond attention. For memory-efficient attention, see [Memory-Efficient Attention (FMHA)](#2). For distributed training features, see [Distributed Training Support](#4). For activation checkpointing, see [Memory Optimization](#5).

## Operation Categories

The `xformers.ops` module provides several categories of optimized operations that address performance and memory bottlenecks in transformer models:

```mermaid
graph TB
    subgraph "xformers.ops Module"
        INIT["__init__.py<br/>Public API"]
    end
    
    subgraph "Activation Functions"
        SWIGLU["SwiGLU<br/>Module class"]
        SWIGLU_FUNC["swiglu<br/>Functional interface"]
        SWIGLU_DISPATCH["SwiGLUOpDispatch<br/>Operator selection"]
        SWIGLU_EAGER["SwiGLUEagerOp<br/>PyTorch eager fallback"]
    end
    
    subgraph "Normalization & Embeddings"
        RMSNORM["RMSNorm<br/>Module class"]
        ROPE["rope_padded<br/>Functional interface"]
    end
    
    subgraph "Sparsity Support"
        SPARSE24_TENSOR["Sparse24Tensor<br/>Tensor subclass"]
        SPARSIFY24["sparsify24<br/>Convert to 2:4 sparse"]
    end
    
    subgraph "Memory Utilities"
        UNBIND["unbind<br/>Zero-copy view creation"]
        STACK_OR_NONE["stack_or_none<br/>Detect stacked tensors"]
    end
    
    subgraph "Indexing Operations"
        INDEX_SELECT_CAT["index_select_cat<br/>Fused indexing"]
        SCALED_INDEX_ADD["scaled_index_add<br/>Scaled scatter-add"]
    end
    
    INIT --> SWIGLU
    INIT --> SWIGLU_FUNC
    INIT --> RMSNORM
    INIT --> ROPE
    INIT --> SPARSE24_TENSOR
    INIT --> SPARSIFY24
    INIT --> UNBIND
    INIT --> INDEX_SELECT_CAT
    
    SWIGLU_FUNC --> SWIGLU_DISPATCH
    SWIGLU_DISPATCH --> SWIGLU_EAGER
    SWIGLU --> SWIGLU_FUNC
    
    UNBIND --> STACK_OR_NONE
```

**Diagram: Operation Categories in xformers.ops**

Sources: [xformers/ops/__init__.py:10-46]()

### Available Operations Summary

| Category | Operations | Purpose |
|----------|-----------|---------|
| **Activation Functions** | `SwiGLU`, `swiglu`, `SwiGLUOpDispatch` | Fused SwiGLU (Swish-Gated Linear Unit) with packed weights optimization |
| **Normalization** | `RMSNorm`, `rms_norm`, `rms_norm_add` | Root Mean Square normalization with fused addition support |
| **Positional Embeddings** | `rope_padded` | Rotary Positional Embeddings with padding token support |
| **Sparsity** | `Sparse24Tensor`, `sparsify24`, `sparsify24_like` | 2:4 structured sparsity with cuSparseLt backend support |
| **Memory Utilities** | `unbind`, `stack_or_none`, `get_stack_strides` | Zero-copy tensor views and efficient stacking detection |
| **Indexing** | `index_select_cat`, `scaled_index_add` | Triton-optimized fused indexing and scatter operations |

Sources: [xformers/ops/__init__.py:71-123](), [xformers/ops/rmsnorm.py:13-70]()

## SwiGLU Activation Function

SwiGLU (Swish-Gated Linear Unit) is a gated activation function used in modern LLMs. The `xformers.ops` implementation provides a functional interface and a module wrapper with automatic operator dispatch.

### Mathematical Definition

The SwiGLU operation computes:
1. `x1 = Linear(x, w1, b1)`
2. `x2 = Linear(x, w2, b2)`
3. `hidden = SiLU(x1) * x2`
4. `output = Linear(hidden, w3, b3)`

Sources: [xformers/ops/swiglu_op.py:111-123](), [xformers/ops/swiglu_op.py:204-211]()

### Operator Dispatch and Packed Weights

The `SwiGLUOpDispatch` class selects implementations based on device, dtype, and whether weights are "packed" (sharing contiguous storage).

| Operator | Packed Weights | Constraints | Implementation |
|----------|---------------|-------------|----------------|
| `SwiGLUEagerOp` | No | None | Pure PyTorch functional [xformers/ops/swiglu_op.py:111-123]() |
| `_SwiGLUDecomposedOp` | No | `bias_enabled=True` | Custom autograd function [xformers/ops/swiglu_op.py:16-69]() |

For details, see [SwiGLU Activation](#3.1).

Sources: [xformers/ops/swiglu_op.py:126-168](), [xformers/ops/swiglu_op.py:174-182]()

## Normalization Layers

### RMSNorm

Root Mean Square Layer Normalization (RMSNorm) simplifies standard LayerNorm by removing the mean-centering step. `xformers` provides a Triton-optimized implementation.

**Key features:**
- **Fused Addition**: `rms_norm_add` (and `increment_and_forward_`) fuses the residual connection addition with normalization to save memory bandwidth.
- **Experimental Support**: Highly optimized for large sequence lengths.

For details, see [Normalization Layers](#3.2).

Sources: [xformers/ops/rmsnorm.py:42-69](), [xformers/ops/rmsnorm.py:102-113]()

## RoPE Embeddings

The `rope_padded` function implements Rotary Positional Embeddings with support for padding tokens. It rotates embedding pairs in complex space to encode relative positions.

For details, see [RoPE Embeddings](#3.3).

Sources: [xformers/ops/__init__.py:33](), [xformers/ops/__init__.py:96]()

## 2:4 Structured Sparsity

The 2:4 structured sparsity system enables training and inference with tensors where exactly 2 non-zero values exist per 4 consecutive elements.

| Component | Role |
|-----------|------|
| `Sparse24Tensor` | Tensor subclass storing compressed values and metadata. |
| `sparsify24` | Converts dense tensors to 2:4 sparse format. |
| `sparsify24_ste` | Straight-Through Estimator for training sparse networks. |

For details, see [2:4 Structured Sparsity](#3.4).

Sources: [xformers/ops/sp24.py:43](), [xformers/ops/__init__.py:118-120]()

## Memory and Indexing Utilities

### Memory-Optimized Operations

`xformers` provides zero-copy alternatives to standard PyTorch operations:
- **`unbind`**: Returns views sharing storage with the original tensor when possible [xformers/ops/unbind.py:46]().
- **`stack_or_none`**: Detects if a list of tensors already forms a contiguous stack [xformers/ops/unbind.py:46]().

### Triton-Optimized Indexing

These operations use custom Triton kernels to fuse indexing and arithmetic:
- **`index_select_cat`**: Fused index selection with concatenation [xformers/ops/_triton/k_index_select_cat.py:38-79]().
- **`scaled_index_add`**: Scatter-add with an optional per-column scaling factor [xformers/ops/_triton/k_scaled_index_add.py:77-172]().

For details, see [Memory Utilities](#3.5).

Sources: [xformers/ops/__init__.py:28](), [xformers/ops/__init__.py:46]()

## Integration with PyTorch

```mermaid
graph LR
    subgraph "PyTorch Interface"
        AUTOGRAD["torch.autograd.Function"]
        DISPATCH["__torch_function__"]
    end
    
    subgraph "xformers.ops"
        SWIGLU_BW["_SwiGLUDecomposedFunc"]
        MASKED_MATMUL["masked_matmul"]
        SCALED_ADD["scaled_index_add"]
    end
    
    MASKED_MATMUL --> DISPATCH
    SWIGLU_BW --> AUTOGRAD
    SCALED_ADD --> AUTOGRAD
```

**Diagram: PyTorch Integration Points**

Sources: [xformers/ops/__init__.py:49-53](), [xformers/ops/swiglu_op.py:16-17]()

---

# Page: SwiGLU Activation

# SwiGLU Activation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/ops/swiglu_op.py](xformers/ops/swiglu_op.py)

</details>



This document covers xformers' highly optimized SwiGLU (Swish-Gated Linear Unit) implementation, a critical activation function used in modern transformer architectures like LLaMA and PaLM. The implementation provides multiple operator backends with automatic dispatch, weight packing optimizations, and hardware-specific CUDA kernels for A100+ GPUs.

## Architecture Overview

The SwiGLU implementation follows a layered architecture with automatic operator dispatch, multiple backend implementations, and extensive hardware optimizations.

**SwiGLU System Architecture**
```mermaid
graph TB
    subgraph "Python Interface [xformers/ops/swiglu_op.py]"
        MODULE["SwiGLU Module"]
        FUNC["swiglu() Function"]
    end
    
    subgraph "Operator Dispatch System [xformers/ops/swiglu_op.py]"
        DISPATCH["SwiGLUOpDispatch"]
        BASE_OP["SwiGLUOp Base Class"]
    end
    
    subgraph "Operator Implementations"
        EAGER["SwiGLUEagerOp"]
        DECOMP["_SwiGLUDecomposedOp"]
    end
    
    subgraph "Autograd Functions [xformers/ops/swiglu_op.py]"
        DECOMP_FUNC["_SwiGLUDecomposedFunc"]
        EAGER_FUNC["_eager_functional_swiglu"]
    end
    
    MODULE --> FUNC
    FUNC --> DISPATCH
    
    DISPATCH --> EAGER
    DISPATCH --> DECOMP
    
    EAGER --> EAGER_FUNC
    DECOMP --> DECOMP_FUNC
```

Sources: [xformers/ops/swiglu_op.py:16-47](), [xformers/ops/swiglu_op.py:72-91](), [xformers/ops/swiglu_op.py:127-168](), [xformers/ops/swiglu_op.py:185-225]()

## Operator Dispatch System

The SwiGLU implementation uses an intelligent dispatch system that selects the optimal operator based on hardware capabilities, data types, and weight packing configuration.

**Operator Selection Logic**
```mermaid
graph TD
    INPUT["Input Tensors"] --> DISPATCH_CREATE["SwiGLUOpDispatch.from_arguments()"]
    
    DISPATCH_CREATE --> CHECK_PACKED["Check if w1/w2 are packed"]
    CHECK_PACKED --> CHECK_DEVICE["Check device type"]
    CHECK_DEVICE --> CHECK_DTYPE["Check dtype & autocast"]
    
    CHECK_DTYPE --> OP_PROPERTY["SwiGLUOpDispatch.op"]
    
    OP_PROPERTY --> RETURN_EAGER["Return SwiGLUEagerOp"]
```

The dispatch logic is encapsulated in the `SwiGLUOpDispatch` class. It identifies if weights are packed by checking if `w1` and `w2` can be stacked or come from the same storage using `stack_or_none`.

| Operator | Hardware | Precision | Weight Packing | Implementation |
|----------|----------|-----------|----------------|-------------|
| `SwiGLUEagerOp` | Any | Any | Optional | Standard `F.linear` and `F.silu` |
| `_SwiGLUDecomposedOp` | Any | Any | No | Manual decomposition for profiling |

Sources: [xformers/ops/swiglu_op.py:127-168](), [xformers/ops/swiglu_op.py:174-182](), [xformers/ops/swiglu_op.py:111-124]()

## Weight Packing Optimization

The implementation supports weight packing for the first two linear layers (`w1` and `w2`) to enable more efficient computation. When weights are packed, both matrices are stored contiguously in memory, typically as a single tensor that is then "unbound".

**Weight Storage Layouts**
```mermaid
graph LR
    subgraph "Regular Storage"
        W1_REG["w1: [H, I]"]
        W2_REG["w2: [H, I]"] 
        W3_REG["w3: [O, H]"]
    end
    
    subgraph "Packed Storage Concept"
        W12_PACKED["w12: [2, H, I]"]
        W3_PACKED["w3: [O, H]"]
    end
    
    W1_REG --> W12_PACKED
    W2_REG --> W12_PACKED
```

The `swiglu` function recommends having `w1`/`w2` come from the same storage for faster implementation paths. This is detected in `SwiGLUOpDispatch.from_arguments` by attempting to stack the tensors.

Sources: [xformers/ops/swiglu_op.py:157-167](), [xformers/ops/swiglu_op.py:213-219]()

## Decomposed Implementation Details

The `_SwiGLUDecomposedFunc` provides a reference implementation where every step of the SwiGLU operation is explicitly timed and decomposed. This serves as a baseline for understanding the performance characteristics of the operation.

**Decomposed Data Flow**
```mermaid
graph LR
    subgraph "Forward Pass [_SwiGLUDecomposedFunc.forward]"
        X["x"] --> L1["x @ w1.T + b1 (x1)"]
        X --> L2["x @ w2.T + b2 (x2)"]
        L1 --> SILU["F.silu(x1) (x3)"]
        SILU --> MUL["x3 * x2 (x4)"]
        MUL --> L3["x4 @ w3.T + b3 (x5)"]
    end
    
    subgraph "Backward Pass [_SwiGLUDecomposedFunc.backward]"
        DX5["dx5"] --> DL3["dx4 = dx5 @ w3"]
        DL3 --> DMUL["dx3 = dx4 * x2 / dx2 = dx4 * x3"]
        DMUL --> DSILU["dx1 = _silu_backward(dx3, x1)"]
        DSILU --> DX_FINAL["dx = dx2 @ w2 + dx1 @ w1"]
    end
```

The backward pass includes a custom `_silu_backward` implementation that computes the gradient of the SiLU activation using the sigmoid function: `sigm * (1 + x * (1 - sigm))`.

Sources: [xformers/ops/swiglu_op.py:32-47](), [xformers/ops/swiglu_op.py:51-69]()

## Python Interface

The SwiGLU implementation provides a high-level functional interface for integration into transformer models.

### Functional Interface

The `swiglu()` function provides a direct functional interface. It reshapes the input to 2D before processing to ensure compatibility with linear layer operations.

```python
def swiglu(
    x: torch.Tensor,
    w1: torch.Tensor,
    b1: Optional[torch.Tensor],
    w2: torch.Tensor,
    b2: Optional[torch.Tensor],
    w3: torch.Tensor,
    b3: Optional[torch.Tensor],
    *,
    op: Optional[SwiGLUOp] = None,
) -> torch.Tensor:
    # Reshapes input to [N, I]
    # Dispatches to best SwiGLUOp
    # Returns result reshaped to batch_shape
```

Equivalent PyTorch code:
```python
x1 = F.linear(x, w1, b1)
x2 = F.linear(x, w2, b2)
hidden = F.silu(x1) * x2
return F.linear(hidden, w3, b3)
```

Sources: [xformers/ops/swiglu_op.py:185-236](), [xformers/ops/swiglu_op.py:111-124]()

## Performance Characteristics

The implementation is optimized for modern GPU architectures. While the Python-level `SwiGLUEagerOp` provides a robust fallback, the library is designed to leverage fused kernels on A100+ hardware when available.

### Optimization Strategies

| Optimization | Benefit | Implementation |
|--------------|---------|----------------|
| **Eager Fusion** | PyTorch JIT can fuse some operations | `_eager_functional_swiglu` |
| **Weight Packing** | Enables vectorized loads and improved throughput | `packed_weights` flag in dispatch |
| **Manual Decomposition** | Used for precise profiling of GEMM vs Activation time | `_SwiGLUDecomposedFunc` |

The `swiglu` function is specifically optimized for `torch.half` or `torch.bfloat16` on A100+ GPUs. It supports PyTorch autocast and will fallback to a functional implementation on other hardware or data types.

Sources: [xformers/ops/swiglu_op.py:16-27](), [xformers/ops/swiglu_op.py:220-225](), [xformers/ops/swiglu_op.py:132-136]()

---

# Page: Normalization Layers

# Normalization Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_rmsnorm.py](tests/test_rmsnorm.py)
- [tests/test_rope_padded.py](tests/test_rope_padded.py)
- [xformers/ops/_triton/k_index_select_cat.py](xformers/ops/_triton/k_index_select_cat.py)
- [xformers/ops/_triton/k_scaled_index_add.py](xformers/ops/_triton/k_scaled_index_add.py)
- [xformers/ops/_triton/rmsnorm_kernels.py](xformers/ops/_triton/rmsnorm_kernels.py)
- [xformers/ops/_triton/rope_padded_kernels.py](xformers/ops/_triton/rope_padded_kernels.py)
- [xformers/ops/rmsnorm.py](xformers/ops/rmsnorm.py)
- [xformers/ops/rope_padded.py](xformers/ops/rope_padded.py)
- [xformers/triton/importing.py](xformers/triton/importing.py)

</details>



This page documents the optimized implementations of Root Mean Square Normalization (RMSNorm) and Rotary Position Embedding (RoPE) in xFormers. These components leverage Triton for GPU acceleration and are specifically designed to support massive sequence lengths (512k+) and high-performance inference workloads.

## Overview

RMSNorm and RoPE are critical building blocks for modern Transformer architectures like LLaMA. The xFormers implementations provide high-performance alternatives to standard PyTorch operations by fusing kernels and optimizing memory access patterns.

| Component | Main Features | Triton Kernel |
|-----------|---------------|---------------|
| **RMSNorm** | Supports 512k+ sequences, fused addition, optional weights. | `_rms_norm_kernel`, `_rms_norm_add_kernel` |
| **RoPE** | Padded sequence support, KV-cache emplacement, dynamic scaling (YaRN). | `_rope_padded_kernel` |

Sources:
- [xformers/ops/rmsnorm.py:13-113]()
- [xformers/ops/rope_padded.py:16-95]()
- [xformers/ops/_triton/rmsnorm_kernels.py:14-159]()

## Root Mean Square Normalization (RMSNorm)

RMSNorm simplifies LayerNorm by removing the mean-centering step, normalizing only by the root mean square of the inputs. This reduction in computational complexity makes it faster while maintaining model stability.

### Implementation Architecture

The RMSNorm implementation follows a path from high-level PyTorch modules to low-level Triton kernels.

**RMSNorm Code Entity Mapping**

```mermaid
flowchart TD
    subgraph "Public API (xformers.ops.rmsnorm)"
        RMSNormClass["RMSNorm (nn.Module)"]
        rms_norm_func["rms_norm()"]
        rms_norm_add_func["rms_norm_add()"]
    end

    subgraph "Triton Dispatch (xformers.ops._triton.rmsnorm_kernels)"
        fwd_logic["_rms_norm_forward()"]
        add_fwd_logic["_rms_norm_add_forward()"]
        kernel_rms["_rms_norm_kernel"]
        kernel_add["_rms_norm_add_kernel"]
    end

    subgraph "Mathematical Utilities"
        rsqrt_find["libdevice_find('rsqrt')"]
    end

    RMSNormClass -- "calls" --> rms_norm_func
    RMSNormClass -- "calls" --> rms_norm_add_func
    rms_norm_func -- "dispatches" --> fwd_logic
    rms_norm_add_func -- "dispatches" --> add_fwd_logic
    fwd_logic -- "launches" --> kernel_rms
    add_fwd_logic -- "launches" --> kernel_add
    kernel_rms -- "uses" --> rsqrt_find
```

Sources:
- [xformers/ops/rmsnorm.py:72-113]()
- [xformers/ops/_triton/rmsnorm_kernels.py:94-159]()
- [xformers/triton/importing.py:9-31]()

### Key Functions and Classes

- **`RMSNorm` [xformers/ops/rmsnorm.py:72-113]()**: A `torch.nn.Module` wrapper. It includes an optional `nn.Parameter` for weights.
- **`rms_norm_add` [xformers/ops/rmsnorm.py:42-69]()**: Fuses the addition of a residual connection with the normalization step. This is equivalent to `x += y; z = rms_norm(x)`, but performed in a single kernel to reduce memory round-trips.
- **`_rms_norm_kernel` [xformers/ops/_triton/rmsnorm_kernels.py:15-48]()**: The core Triton JIT function. It uses a two-pass approach:
    1. Accumulate the sum of squares (`a * a`) across the row.
    2. Compute the reciprocal square root (`rstd`) and apply it to the original values.

### Performance Optimizations
- **Fused Size Heuristics**: The implementation calculates `BLOCK_SIZE` based on a 64KB per-feature limit to ensure optimal GPU occupancy [xformers/ops/_triton/rmsnorm_kernels.py:104-107]().
- **Cache Eviction Policies**: Uses `evict_last` during the first pass (summing squares) and `evict_first` during the second pass (writing output) to optimize L2 cache usage [xformers/ops/_triton/rmsnorm_kernels.py:33-41]().

Sources:
- [xformers/ops/_triton/rmsnorm_kernels.py:103-121]()
- [xformers/ops/rmsnorm.py:13-39]()

## Rotary Position Embedding (RoPE)

The xFormers RoPE implementation is highly specialized for inference with heterogeneous batches, supporting variable sequence lengths and KV-cache integration.

### RoPE Implementation Flow

The following diagram bridges the high-level request for rotary embeddings to the specific Triton kernel logic handling complex rotations.

**RoPE Data Flow and Entity Space**

```mermaid
flowchart TD
    subgraph "Input Space"
        xq["xq (Queries)"]
        xk["xk (Keys)"]
        cache_k["cache_k (KV Cache)"]
        attn_bias["BlockDiagonalCausalWithOffsetPaddedKeysMask"]
    end

    subgraph "Logic Entity (xformers.ops.rope_padded)"
        rope_padded_main["rope_padded()"]
        stride_calc["Stride & Shape Validation"]
    end

    subgraph "Kernel Entity (xformers.ops._triton.rope_padded_kernels)"
        kernel_main["_rope_padded_kernel"]
        freq_logic["Frequency & Scaling Logic"]
        rotation["Complex Rotation Math"]
    end

    xq & xk & cache_k & attn_bias --> rope_padded_main
    rope_padded_main --> stride_calc
    stride_calc -- "dispatches grid" --> kernel_main
    kernel_main --> freq_logic
    freq_logic --> rotation
    rotation -- "writes to" --> cache_k
```

Sources:
- [xformers/ops/rope_padded.py:16-108]()
- [xformers/ops/_triton/rope_padded_kernels.py:14-222]()

### Technical Capabilities

- **Heterogeneous Batches**: Uses `BlockDiagonalCausalWithOffsetPaddedKeysMask` to manage batches where sequences are concatenated along the sequence dimension [xformers/ops/rope_padded.py:38-42]().
- **KV-Cache Emplacement**: Unlike standard RoPE, `rope_padded` automatically places the roped keys (`xk`) and values (`xv`) into their respective cache tensors (`cache_k`, `cache_v`) at the correct offsets [xformers/ops/rope_padded.py:47-49]().
- **Dynamic Scaling (YaRN)**: Implements "YaRN: Efficient Context Window Extension" via `use_dynamic_scaling`. This includes high/low frequency factors to smoothly interpolate embeddings for long-context sequences [xformers/ops/_triton/rope_padded_kernels.py:190-208]().
- **Formatting Styles**: Supports both LLaMA-style (adjacent real/imaginary pairs) and HuggingFace-style (split halves) via the `adjacents` flag [xformers/ops/rope_padded.py:77-84]().

### Kernel Details

The `_rope_padded_kernel` [xformers/ops/_triton/rope_padded_kernels.py:14-75]() calculates frequencies using the following logic:
1. **Base Frequencies**: `freqs = pow(theta, powers / (-dim))` [xformers/ops/_triton/rope_padded_kernels.py:188]().
2. **Rotation**: Applies complex multiplication:
    - `re_out = re_x * cosines - im_x * sines`
    - `im_out = im_x * cosines + re_x * sines` [xformers/ops/_triton/rope_padded_kernels.py:212-213]().

### Usage in Inference

The RoPE implementation is designed to be called immediately before `memory_efficient_attention`. It prepares the `out_q`, `cache_k`, and `cache_v` tensors so they are ready for the attention operator [xformers/ops/rope_padded.py:51-53]().

Sources:
- [xformers/ops/rope_padded.py:16-95]()
- [xformers/ops/_triton/rope_padded_kernels.py:99-222]()

## Limitations

- **Gradients**: Both RMSNorm and RoPE implementations are currently optimized for inference and do not support autograd [xformers/ops/rmsnorm.py:34-37](), [xformers/ops/rope_padded.py:96-104]().
- **Contiguity**: Inputs to these operations must be contiguous to avoid kernel errors [xformers/ops/_triton/rmsnorm_kernels.py:95-99]().

---

# Page: RoPE Embeddings

# RoPE Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_rope_padded.py](tests/test_rope_padded.py)
- [xformers/ops/_triton/rmsnorm_kernels.py](xformers/ops/_triton/rmsnorm_kernels.py)
- [xformers/ops/_triton/rope_padded_kernels.py](xformers/ops/_triton/rope_padded_kernels.py)
- [xformers/ops/rope_padded.py](xformers/ops/rope_padded.py)
- [xformers/triton/importing.py](xformers/triton/importing.py)

</details>



## Purpose and Scope

This page documents the Rotary Positional Embeddings (RoPE) implementation in xFormers. RoPE is a method for encoding positional information in transformer models by applying rotational transformations to query and key embeddings. The xFormers implementation provides an optimized, padding-aware version of RoPE that supports heterogeneous batches, KV-cache emplacement, and advanced scaling techniques like YaRN.

For information about other optimized operations in xFormers, see [Optimized Operations](#3). For attention-specific features, see [Memory-Efficient Attention (FMHA)](#2).

---

## Overview

Rotary Positional Embeddings (RoPE) encode position information by rotating embedding vectors in complex space. The xFormers implementation, primarily found in `rope_padded.py`, is designed to handle complex inference scenarios where multiple sequences of different lengths are packed into a single batch.

Key capabilities include:
- **Heterogeneous Batches**: Handles concatenated sequences with different lengths using `BlockDiagonalCausalWithOffsetPaddedKeysMask` [xformers/ops/rope_padded.py:38-42]().
- **KV-Cache Emplacement**: RoPE application and writing to the KV-cache are fused into a single operation [xformers/ops/rope_padded.py:47-49]().
- **Frequency Scaling**: Supports linear scaling and dynamic scaling (YaRN) for context window extension [xformers/ops/rope_padded.py:85-93]().
- **Memory Layouts**: Supports both "adjacent" (LLaMA-style) and "split" (HuggingFace-style) dimension ordering [xformers/ops/rope_padded.py:77-84]().

---

## API Reference

### Main Function: `rope_padded`

The `rope_padded` function is the high-level entry point. It modifies `cache_k` and `cache_v` in-place and returns the roped queries.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Query/Key/Value Tensors"]
        Bias["Attention Bias (Metadata)"]
        Scaling["Scaling Factors (YaRN/Linear)"]
    end

    subgraph "Code Entity Space"
        ROPE_FN["rope_padded()<br/>xformers/ops/rope_padded.py"]
        KERNEL["_rope_padded_kernel<br/>xformers/ops/_triton/rope_padded_kernels.py"]
        BIAS_OBJ["BlockDiagonalCausalWithOffsetPaddedKeysMask<br/>xformers/ops/fmha/attn_bias.py"]
    end

    Input --> ROPE_FN
    Bias --> BIAS_OBJ
    BIAS_OBJ --> ROPE_FN
    Scaling --> ROPE_FN
    ROPE_FN --> KERNEL
```

**Sources**: [xformers/ops/rope_padded.py:16-36](), [xformers/ops/_triton/rope_padded_kernels.py:14-75]()

### Argument Details

| Parameter | Type | Description |
|-----------|------|-------------|
| `xq`, `xk`, `xv` | `torch.Tensor` | Input tensors of shape `(1, slen, n_heads, dim)` or `(1, slen, g, n_heads, dim)` [xformers/ops/rope_padded.py:44-45](). |
| `cache_k`, `cache_v` | `torch.Tensor` | KV-cache tensors. **Modified in-place** [xformers/ops/rope_padded.py:62-63](). |
| `attn_bias` | `BlockDiagonal...` | Defines sequence starts and padding for the heterogeneous batch [xformers/ops/rope_padded.py:64-67](). |
| `adjacents` | `bool` | If `True`, pairs are `[r0, i0, r1, i1...]`. If `False`, `[r0, r1..., i0, i1...]` [xformers/ops/rope_padded.py:77-84](). |
| `use_dynamic_scaling`| `bool` | Enables YaRN-style dynamic frequency scaling [xformers/ops/rope_padded.py:88-89](). |

---

## Implementation Details

### Data Flow and Kernel Logic

The core logic resides in a Triton JIT kernel that parallelizes over queries, batch elements, and heads.

```mermaid
graph TB
    subgraph "Kernel Execution Flow"
        ID["Get program_id (query, batch, head)"]
        LOAD_S["Load seqstartq/k & seqlenk"]
        CALC_P["Calculate seq_pos & cache_pos"]
        LOAD_X["Load re_x, im_x from xq/xk/xv"]
        FREQ["Compute RoPE Frequencies<br/>(Apply YaRN if enabled)"]
        ROT["Apply Rotation Matrix"]
        STORE["Store to out_q / cache_k / cache_v"]
    end

    ID --> LOAD_S
    LOAD_S --> CALC_P
    CALC_P --> LOAD_X
    LOAD_X --> FREQ
    FREQ --> ROT
    ROT --> STORE
```

**Sources**: [xformers/ops/_triton/rope_padded_kernels.py:99-104](), [xformers/ops/_triton/rope_padded_kernels.py:137-143](), [xformers/ops/_triton/rope_padded_kernels.py:209-213]()

### Frequency Scaling (YaRN)
The kernel implements dynamic scaling for extending context lengths. It calculates a `smooth` factor based on wavelengths to interpolate between scaled and unscaled frequencies [xformers/ops/_triton/rope_padded_kernels.py:190-208]().

### Internal Precision
The kernel supports an `internal_dtype` parameter (e.g., "f32" or "f64") to perform the trigonometric calculations at higher precision than the input tensors, which is critical for maintaining accuracy at long sequence lengths [xformers/ops/_triton/rope_padded_kernels.py:105-109]().

---

## Integration with Memory-Efficient Attention

The `rope_padded` function is designed to prepare tensors specifically for `memory_efficient_attention`.

1. **Query Processing**: `xq` is rotated and returned as `out_q`.
2. **Key/Value Processing**: `xk` is rotated and written into the appropriate slice of `cache_k`. `xv` is written unmodified into `cache_v` [xformers/ops/rope_padded.py:47-49]().
3. **Dispatch**: The resulting `out_q`, `cache_k`, and `cache_v` can be passed directly to the FMHA operators [xformers/ops/rope_padded.py:51-53]().

---

## Testing and Verification

### Consistency Testing
The implementation is verified against a "slow" reference implementation (`_slow_rope`) that uses standard PyTorch complex number operations [tests/test_rope_padded.py:53-65]().

### Coverage
Tests cover various configurations:
- **Dtypes**: `bf16`, `f32` [tests/test_rope_padded.py:147]().
- **Internal Precisions**: `f32`, `f64` [tests/test_rope_padded.py:159]().
- **Layouts**: Adjacent vs. non-adjacent [tests/test_rope_padded.py:156]().
- **Scaling**: Linear vs. Dynamic (YaRN) [tests/test_rope_padded.py:164]().

**Sources**: [tests/test_rope_padded.py:154-175]()

---

## Summary

The RoPE implementation in xFormers provides a high-performance, fused solution for positional encoding and KV-caching. By leveraging Triton, it handles the complexities of variable-length sequences and advanced scaling methods while maintaining the efficiency required for large-scale model inference.

**Key Files:**
- `xformers/ops/rope_padded.py`: Python API and validation.
- `xformers/ops/_triton/rope_padded_kernels.py`: Optimized Triton kernel.
- `tests/test_rope_padded.py`: Comprehensive functional tests.

---

# Page: 2:4 Structured Sparsity

# 2:4 Structured Sparsity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_sparsity24.py](tests/test_sparsity24.py)
- [xformers/benchmarks/benchmark_sp24.py](xformers/benchmarks/benchmark_sp24.py)
- [xformers/csrc/sparse24/compute_sparse_tile.h](xformers/csrc/sparse24/compute_sparse_tile.h)
- [xformers/csrc/sparse24/gemm.cu](xformers/csrc/sparse24/gemm.cu)
- [xformers/csrc/sparse24/meta_utils.cu](xformers/csrc/sparse24/meta_utils.cu)
- [xformers/csrc/sparse24/sparse24.cpp](xformers/csrc/sparse24/sparse24.cpp)
- [xformers/csrc/sparse24/sparse24_apply.cu](xformers/csrc/sparse24/sparse24_apply.cu)
- [xformers/csrc/sparse24/sparse24_apply_dense_output.cu](xformers/csrc/sparse24/sparse24_apply_dense_output.cu)
- [xformers/csrc/sparse24/sparse24_gemm_sm90.cu](xformers/csrc/sparse24/sparse24_gemm_sm90.cu)
- [xformers/csrc/sparse24/sparse24_largest_mask_2d.cu](xformers/csrc/sparse24/sparse24_largest_mask_2d.cu)
- [xformers/csrc/sparse24/sparse24_metadata.h](xformers/csrc/sparse24/sparse24_metadata.h)
- [xformers/csrc/sparse24/sparse24_pack.cu](xformers/csrc/sparse24/sparse24_pack.cu)
- [xformers/csrc/sparse24/sparse24_pack.h](xformers/csrc/sparse24/sparse24_pack.h)
- [xformers/csrc/sparse24/sparse24_pack_test.cu](xformers/csrc/sparse24/sparse24_pack_test.cu)
- [xformers/csrc/sparse24/sparseNM_dense.cu](xformers/csrc/sparse24/sparseNM_dense.cu)
- [xformers/ops/sp24.py](xformers/ops/sp24.py)

</details>



This document covers the structured 2:4 sparsity implementation in xformers, which provides hardware-accelerated sparse matrix operations where exactly 2 out of every 4 consecutive elements are retained. This system enables efficient neural network inference and training with reduced memory and computational requirements while maintaining hardware compatibility.

## System Architecture

The 2:4 sparsity system consists of multiple layers: a high-level Python API, tensor wrapper classes, sparsification algorithms, and hardware-specific CUDA kernels.

```mermaid
graph TB
    subgraph "Python API Layer"
        API1["sparsify24"]
        API2["sparsify24_like"]  
        API3["sparsify24_ste"]
    end
    
    subgraph "Tensor Wrapper Layer"
        BASE["Sparse24Tensor"]
        CUTLASS["Sparse24TensorCutlass"]
        CUSPARSELT["Sparse24TensorCuSparseLt"]
    end
    
    subgraph "Algorithm Layer"
        ALG1["largest_abs_values_greedy"]
        ALG2["causal1122"]
        ALG3["largest_values_greedy"]
    end
    
    subgraph "Backend Layer"
        BACK1["BACKEND_CUTLASS"]
        BACK2["BACKEND_CUSPARSELT"]
        BACK3["BACKEND_DENSE"]
    end
    
    subgraph "CUDA Kernels"
        KERN1["sparse24_sparsify_both_ways_kernel"]
        KERN2["sparse24_apply_kernel"]
        KERN3["_sparse24_gemm"]
        KERN4["sparse24_apply_dense_output_k"]
    end
    
    API1 --> BASE
    API2 --> BASE
    API3 --> BASE
    
    BASE --> CUTLASS
    BASE --> CUSPARSELT
    
    CUTLASS --> BACK1
    CUSPARSELT --> BACK2
    
    ALG1 --> KERN1
    ALG2 --> KERN1
    ALG3 --> KERN1
    
    BACK1 --> KERN1
    BACK2 --> KERN1
    BACK1 --> KERN2
    BACK2 --> KERN2
    
    KERN3 --> BACK1
    KERN4 --> BACK3
```
Sources: [xformers/ops/sp24.py:1-824](), [xformers/csrc/sparse24/sparse24_pack.cu:15-23](), [xformers/csrc/sparse24/sparse24_apply.cu:17-21](), [xformers/csrc/sparse24/sparse24_apply_dense_output.cu:52-54]()

## Core Tensor Types

The system implements a hierarchy of tensor wrapper classes that provide different backend implementations for 2:4 sparse operations.

```mermaid
graph TB
    TORCH["torch.Tensor"]
    
    subgraph "Sparse24Tensor Hierarchy"
        BASE["Sparse24Tensor"]
        CUTLASS["Sparse24TensorCutlass"]
        CUSPARSELT["Sparse24TensorCuSparseLt"]
    end
    
    subgraph "Storage Components"
        PACKED["packed"]
        META["meta"]  
        PACKED_T["packed_t"]
        META_T["meta_t"]
        THREADS["threads_masks"]
    end
    
    TORCH --> BASE
    BASE --> CUTLASS
    BASE --> CUSPARSELT
    
    BASE --> PACKED
    BASE --> META
    BASE --> PACKED_T
    BASE --> META_T
    BASE --> THREADS
```

Each `Sparse24Tensor` contains five core components:
- `packed`: Compressed data with only non-zero elements. [xformers/ops/sp24.py:302-302]()
- `meta`: Metadata indicating which elements were kept. [xformers/ops/sp24.py:303-303]()
- `packed_t`: Transpose-packed data for efficient transposed operations. [xformers/ops/sp24.py:304-304]()
- `meta_t`: Transpose metadata. [xformers/ops/sp24.py:305-305]()
- `threads_masks`: CUDA thread-level sparsity masks for kernel execution. [xformers/ops/sp24.py:306-306]()

Sources: [xformers/ops/sp24.py:289-361](), [xformers/ops/sp24.py:363-401](), [xformers/ops/sp24.py:497-556]()

## Sparsification API

### Primary Functions

The main entry points for creating sparse tensors:

| Function | Purpose | Gradient Behavior |
|----------|---------|-------------------|
| `sparsify24()` | Create sparse tensor | Configurable: sparse, dense, or STE |
| `sparsify24_like()` | Apply existing pattern | Matches pattern tensor |  
| `sparsify24_ste()` | Straight-through estimator | Identity gradient pass-through |

### Backend Options

| Backend | Description | Hardware Support |
|---------|-------------|------------------|
| `BACKEND_CUTLASS` | CUTLASS-based implementation | SM80+ (A100, H100) |
| `BACKEND_CUSPARSELT` | cuSPARSELt library | SM80+ with cuSPARSELt |
| `BACKEND_DENSE` | Dense output format | All CUDA devices |

Sources: [xformers/ops/sp24.py:773-781](), [xformers/ops/sp24.py:801-823](), [xformers/ops/sp24.py:566-568](), [xformers/ops/sp24.py:17-43]()

## Sparsification Algorithms

The system supports multiple algorithms for selecting which 2 elements to keep from each group of 4:

- `largest_abs_values_greedy`: Keeps 2 elements with largest absolute values per 4-element group. [tests/test_sparsity24.py:102-118]()
- `causal1122`: Specialized pattern for causal attention masks. [tests/test_sparsity24.py:81-96]()
- `largest_values_greedy`: Keeps 2 elements with largest values (signed). [tests/test_sparsity24.py:64-76]()
- `sparseNM_dense`: Generic N:M sparsification kernel (supports 2:4 and 2:8). [xformers/csrc/sparse24/sparseNM_dense.cu:16-44]()

Sources: [tests/test_sparsity24.py:125-140](), [xformers/csrc/sparse24/sparse24_pack.cu:77-92](), [xformers/csrc/sparse24/sparseNM_dense.cu:101-103]()

## Matrix Operations

Sparse24 tensors support efficient matrix multiplication through hardware-accelerated kernels:

```mermaid
graph TB
    subgraph "Matrix_Multiplication"
        A["Sparse24Tensor_A"]
        B["Dense_Tensor_B"]
        
        subgraph "Operation_Dispatch"
            MM["sparse24_mm"]
            ADDMM["sparse24_addmm"]
            LINEAR["sparse24_linear"]
        end
        
        subgraph "Backend_Implementation"
            CUTLASS_GEMM["Sp24Gemm"]
            CUSPARSELT_GEMM["Sp24GemmCusplt"]
            SM90_GEMM["SparseRowwiseKernel"]
        end
        
        OUTPUT["Dense_Result"]
    end
    
    A --> MM
    B --> MM
    
    MM --> ADDMM
    MM --> LINEAR
    
    ADDMM --> CUTLASS_GEMM
    ADDMM --> CUSPARSELT_GEMM
    ADDMM --> SM90_GEMM
    
    CUTLASS_GEMM --> OUTPUT
    CUSPARSELT_GEMM --> OUTPUT
    SM90_GEMM --> OUTPUT
```

The dispatch system automatically selects the appropriate backend. SM90 (Hopper) uses a specialized `SparseRowwiseKernel` via CUTLASS 3.x collective builders. [xformers/csrc/sparse24/sparse24_gemm_sm90.cu:129-135]()

Sources: [xformers/ops/sp24.py:140-153](), [xformers/ops/sp24.py:364-389](), [xformers/csrc/sparse24/gemm.cu:46-83](), [xformers/csrc/sparse24/sparse24_gemm_sm90.cu:138-202]()

## Gradient Handling

The system supports three gradient modes:

### Gradient Modes

| Mode | Constant | Behavior |
|------|----------|----------|
| Sparse | `GRADIENT_SP24` | Gradients maintain 2:4 sparsity |
| Dense | `GRADIENT_DENSE` | Gradients are dense with zeros |
| STE | `GRADIENT_STE` | Identity gradient (straight-through) |

The `Straight-Through Estimator (STE)` is implemented via `Sparse24Ste` autograd function, allowing gradients to bypass the sparsification during the backward pass. [xformers/ops/sp24.py:646-677]()

Sources: [xformers/ops/sp24.py:562-564](), [xformers/ops/sp24.py:600-644]()

## Memory Layout and Metadata

The representation uses two metadata formats depending on backend:

### CUTLASS Metadata Format
- Stores metadata in column-major fashion for 32×32 tiles. [xformers/csrc/sparse24/sparse24_metadata.h:148-151]()
- Uses `MetadataCutlassSm80` structure. [xformers/csrc/sparse24/sparse24_metadata.h:147-147]()
- Implements reordering logic in `_sparse24_reorder_meta`. [xformers/csrc/sparse24/meta_utils.cu:120-142]()

### cuSPARSELt Metadata Format  
- Compatible with PyTorch's `to_sparse_semi_structured` format.
- Uses `MetadataCuSparseLtSm80` structure. [xformers/csrc/sparse24/sparse24_metadata.h:46-46]()
- Metadata size is calculated as 1 bit per dense value. [xformers/csrc/sparse24/sparse24_metadata.h:58-64]()

Sources: [xformers/csrc/sparse24/sparse24_metadata.h:46-227](), [xformers/csrc/sparse24/meta_utils.cu:30-88]()

## Hardware Requirements

### Compute Capability Requirements

| Feature | Minimum Compute Capability | Hardware Examples |
|---------|----------------------------|------------------|
| Basic 2:4 Sparsity | SM80 (8.0) | A100, A6000 |  
| cuSPARSELt Backend | SM80 (8.0) | A100, A6000 |
| SM90 GEMM | SM90 (9.0) | H100 |

### Alignment Requirements
- `sparse24_largest_mask_2d` requires inputs divisible by 32. [xformers/csrc/sparse24/meta_utils.cu:34-35]()
- cuSPARSELt requires rows/cols to be multiples of 128 for metadata generation. [xformers/csrc/sparse24/sparse24_metadata.h:59-61]()

Sources: [tests/test_sparsity24.py:22-39](), [xformers/csrc/sparse24/sparse24_gemm_sm90.cu:31-34](), [xformers/csrc/sparse24/meta_utils.cu:33-35]()

## Integration Examples

### Basic Usage
```python
# Create sparse tensor
x_sparse = sparsify24(x, backend="cutlass")
result = x_sparse @ dense_weight

# Apply existing pattern to another tensor
y_sparse = sparsify24_like(y, pattern=x_sparse)
```

### Training Integration
```python  
# Sparse gradients (2:4 pattern preserved in backward)
weight_sparse = sparsify24(weight, gradient="24sparse")

# Straight-through estimator (dense gradient)
weight_sparse = sparsify24_ste(weight, bw_mul0=1.0, bw_mul1=1.0)
```

Sources: [tests/test_sparsity24.py:780-791](), [tests/test_sparsity24.py:1042-1048](), [xformers/ops/sp24.py:801-823]()

---

# Page: Memory Utilities

# Memory Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_indexing.py](tests/test_indexing.py)
- [tests/test_tree_attention.py](tests/test_tree_attention.py)
- [tests/test_unbind.py](tests/test_unbind.py)
- [xformers/benchmarks/benchmark_indexing.py](xformers/benchmarks/benchmark_indexing.py)
- [xformers/ops/indexing.py](xformers/ops/indexing.py)
- [xformers/ops/tree_attention.py](xformers/ops/tree_attention.py)
- [xformers/ops/unbind.py](xformers/ops/unbind.py)

</details>



## Purpose and Scope

This document covers memory-optimized tensor manipulation and indexing utilities provided by xFormers in the `xformers.ops` module. These utilities focus on reducing memory traffic and allocation overhead through efficient `unbind` and `stack` operations, specialized indexing kernels, and tree-structured attention optimizations.

## Overview

xFormers provides memory-efficient alternatives to standard PyTorch operations. These utilities are particularly valuable in scenarios where tensors are repeatedly split, recombined, or indexed, such as in multi-head attention, speculative decoding (tree attention), or sparse indexing.

| Category | Key Operations | Implementation | Benefit |
|:---|:---|:---|:---|
| **Storage Views** | `unbind`, `stack_or_none` | `xformers.ops.unbind` | Avoids copies/concatenation if tensors share storage |
| **Triton Indexing** | `scaled_index_add`, `index_select_cat` | `xformers.ops.indexing` | Fused scaling + addition and multi-source concatenation |
| **Tree Attention** | `tree_attention` | `xformers.ops.tree_attention` | Optimized for tree-structured decoding (e.g., Medusa/Eagle) |

**Sources:** [xformers/ops/unbind.py:1-130](), [xformers/ops/indexing.py:1-235](), [xformers/ops/tree_attention.py:1-15]()

## Memory-Efficient Stacking and Unbinding

The core optimization in `xformers.ops.unbind` relies on detecting when a sequence of tensors already shares contiguous storage.

### Storage Detection Mechanism

The `get_stack_strides()` function performs validation checks to determine if tensors can be viewed as a single stacked tensor without copying.

```mermaid
graph TB
    subgraph "get_stack_strides() Validation"
        S1["Check Shape Consistency"] --> S2["Check Stride Consistency"]
        S2 --> S3["Calculate Dim Stride:<br/>offset[1] - offset[0]"]
        S3 --> S4["Validate Offset Progression:<br/>offset[i] == base + i * stride"]
        S4 --> S5["Verify Storage Pointer Identity"]
    end
    
    subgraph "Code Entities"
        BASE_PTR["_get_storage_base()"]
        STRIDED["as_strided()"]
    end

    S5 -.->|"calls"| BASE_PTR
    S5 -->|"Success"| RETURN["Return Strides"]
    RETURN -.->|"used by"| STRIDED
```

**Validation Checks:**
- **Shape/Stride consistency:** All tensors must have identical shapes and strides [xformers/ops/unbind.py:40-43]().
- **Storage offset pattern:** Offsets must follow an arithmetic progression based on the distance between the first two tensors [xformers/ops/unbind.py:46-50]().
- **Storage pointer identity:** All tensors must share the same underlying storage pointer [xformers/ops/unbind.py:54-55]().

**Sources:** [xformers/ops/unbind.py:13-57]()

### Operations

- **`unbind(x, dim)`**: Acts like `torch.unbind` in the forward pass [xformers/ops/unbind.py:88-90](). In the backward pass, it uses `_stack_fw` to avoid a `torch.cat` if the gradients are already multiple views of the same storage [xformers/ops/unbind.py:94-95](), [xformers/ops/unbind.py:115-121]().
- **`stack_or_none(tensors, dim)`**: Attempts to stack tensors using `as_strided` to create a zero-copy view [xformers/ops/unbind.py:63-67](). Returns `None` if the tensors are not already stacked in memory [xformers/ops/unbind.py:68]().

**Sources:** [xformers/ops/unbind.py:59-130]()

## Optimized Indexing Operations

xFormers provides specialized Triton kernels for indexing operations that are common in efficient Transformer implementations.

### Scaled Index Add

The `scaled_index_add` operation performs an in-place scaling and index addition. This is equivalent to `torch.index_add(input, dim=0, source=scaling * src, index=indices, alpha=alpha)` but fused into a single kernel.

**Implementation Details:**
- **Forward Pass:** Modifies `input` in-place using `scaled_index_add_fwd` [xformers/ops/indexing.py:54-65]().
- **Backward Pass:** Computes gradients for `source` and `scaling` using `scaled_index_add_bwd` [xformers/ops/indexing.py:69-101]().
- **Constraints:** Indices in `index` must be unique [xformers/ops/indexing.py:114]().

**Sources:** [xformers/ops/indexing.py:43-129](), [tests/test_indexing.py:17-75]()

### Index Select Cat

The `index_select_cat` operation takes a sequence of sources and a sequence of indices, and returns a single concatenated tensor of selected rows.

**Equivalent PyTorch:**
```python
return torch.cat([s[i.long()].flatten() for s, i in zip(sources, indices)], dim=0)
```
[xformers/ops/indexing.py:231-235]()

**Architecture:**
- It iterates through source-index pairs, calculating total output size first [xformers/ops/indexing.py:143-148]().
- It invokes the `index_select_cat_fwd` Triton kernel for each pair to fill the pre-allocated output [xformers/ops/indexing.py:154-171]().
- The backward pass uses `index_select_cat_bwd` to scatter gradients back to the original source locations [xformers/ops/indexing.py:180-212]().

**Sources:** [xformers/ops/indexing.py:132-235](), [tests/test_indexing.py:76-117]()

## Tree Attention

The `tree_attention` utility is designed for speculative decoding scenarios where multiple candidate tokens are evaluated in a tree structure (e.g., Medusa or Eagle).

### Core Components

- **`TreeAttnMetadata`**: A metadata container that holds the tree structure information, typically constructed from "choices" (token paths) [xformers/ops/tree_attention.py:12]().
- **`tree_attention(...)`**: The main entry point that dispatches to optimized attention kernels capable of handling tree-based masking and prefix sharing [xformers/ops/tree_attention.py:11]().
- **`construct_tree_choices`**: Utility to build the tree topology required by the kernels [xformers/ops/tree_attention.py:8]().

### Integration with Backends
The system can use specialized Triton Split-K implementations for prefix handling to optimize the decoding speed [xformers/ops/tree_attention.py:13]().

**Sources:** [xformers/ops/tree_attention.py:1-15](), [tests/test_tree_attention.py:19-25]()

## Code Entity Map

The following diagram maps the logical memory operations to their specific code implementations and backends.

```mermaid
graph LR
    subgraph "Logical Operation"
        UNB["Unbind"]
        STA["Stack"]
        IAD["Index Add"]
        ISC["Index Select Cat"]
        TAT["Tree Attention"]
    end

    subgraph "xFormers API (xformers.ops)"
        U_API["unbind()"]
        S_API["stack_or_none()"]
        I_API["scaled_index_add()"]
        C_API["index_select_cat()"]
        T_API["tree_attention()"]
    end

    subgraph "Implementation / Backend"
        U_FUNC["_Unbind (Autograd)"]
        S_FUNC["_StackOrNone (Autograd)"]
        I_TRITON["scaled_index_add_fwd/bwd<br/>(Triton)"]
        C_TRITON["index_select_cat_fwd/bwd<br/>(Triton)"]
        T_MSLK["mslk.attention.fmha.tree_attention"]
    end

    UNB --> U_API --> U_FUNC
    STA --> S_API --> S_FUNC
    IAD --> I_API --> I_TRITON
    ISC --> C_API --> C_TRITON
    TAT --> T_API --> T_MSLK
```

**Sources:** [xformers/ops/unbind.py:81-130](), [xformers/ops/indexing.py:22-41](), [xformers/ops/tree_attention.py:6-14]()

---

# Page: Distributed Training Support

# Distributed Training Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_seqpar.py](tests/test_seqpar.py)
- [tests/test_sequence_parallel_fused_ops.py](tests/test_sequence_parallel_fused_ops.py)
- [xformers/benchmarks/benchmark_sequence_parallel_fused.py](xformers/benchmarks/benchmark_sequence_parallel_fused.py)
- [xformers/ops/differentiable_collectives.py](xformers/ops/differentiable_collectives.py)
- [xformers/ops/modpar_layers.py](xformers/ops/modpar_layers.py)
- [xformers/ops/seqpar.py](xformers/ops/seqpar.py)
- [xformers/ops/sequence_parallel_fused_ops.py](xformers/ops/sequence_parallel_fused_ops.py)
- [xformers/ops/tiled_matmul.py](xformers/ops/tiled_matmul.py)

</details>



This document describes xFormers' support for large-scale distributed training through optimized sequence parallelism and model parallelism operations. These features enable efficient training of large transformer models by overlapping communication with computation, using direct GPU-to-GPU memory transfers via IPC, and fusing operations to minimize synchronization overhead.

For details on memory optimization techniques including activation checkpointing, see [Memory Optimization](#5).

## Overview

xFormers provides distributed training support primarily through **sequence parallelism** and **model parallelism** implementations that fuse communication primitives (all-gather, reduce-scatter) with linear operations. The key innovation is overlapping computation with communication using IPC (Inter-Process Communication) memory sharing, which allows direct GPU-to-GPU data transfers over NVLink without CPU involvement.

**Key Components:**

| Component | Purpose | Primary Files |
|-----------|---------|---------------|
| `_FusedSequenceParallel` | Manages communication ring and staging buffers | [xformers/ops/sequence_parallel_fused_ops.py:26-334]() |
| `fused_allgather_and_linear` | Fuses all-gather with matrix multiplication | [xformers/ops/sequence_parallel_fused_ops.py:408-514]() |
| `fused_linear_and_reducescatter` | Fuses matrix multiplication with reduce-scatter | [xformers/ops/sequence_parallel_fused_ops.py:649-741]() |
| `ColumnParallelLinear` | Linear layer partitioned along output dimension | [xformers/ops/modpar_layers.py:45-105]() |
| `RowParallelLinear` | Linear layer partitioned along input dimension | [xformers/ops/modpar_layers.py:108-160]() |
| `tiled_matmul` | Tiled matrix multiplication for efficiency | [xformers/ops/tiled_matmul.py:266-318]() |

**Sources:** [xformers/ops/sequence_parallel_fused_ops.py:1-848](), [xformers/ops/seqpar.py:1-366](), [xformers/ops/modpar_layers.py:1-161]()

## Sequence Parallelism

Sequence parallelism distributes the sequence dimension across multiple GPUs. xFormers optimizes this by fusing the necessary communication with the subsequent or preceding linear layers.

- **Fused Operations**: Implements `fused_allgather_and_linear` and `fused_linear_and_reducescatter` to overlap NVLink communication with GEMM kernels [xformers/ops/sequence_parallel_fused_ops.py:100-334]().
- **IPC Memory Sharing**: Uses `SymmetricMemory` (via `get_symm_mem_workspace`) to map remote GPU buffers into the local virtual address space [xformers/ops/sequence_parallel_fused_ops.py:120-136]().
- **Synchronization**: Employs custom GPU kernels for busy-waiting on sequence numbers in shared memory, avoiding the host-side overhead of IPC events [xformers/ops/sequence_parallel_fused_ops.py:47-64]().

For details, see [Sequence Parallelism](#4.1).

**Sources:** [xformers/ops/sequence_parallel_fused_ops.py:26-66](), [xformers/ops/seqpar.py:209-366]()

## Model Parallelism

Model parallelism (specifically Tensor Parallelism) partitions individual layers across GPUs. xFormers provides specialized linear layers that integrate with sequence parallelism.

- **ColumnParallelLinear**: Partitions weights along the output dimension. When `sequence_parallel=True`, it uses `fused_allgather_and_linear` to ingest scattered sequence shards [xformers/ops/modpar_layers.py:45-105]().
- **RowParallelLinear**: Partitions weights along the input dimension. When `sequence_parallel=True`, it uses `fused_linear_and_reducescatter` to produce scattered sequence shards for the next layer [xformers/ops/modpar_layers.py:108-160]().
- **Fused Communication**: These layers automatically handle the necessary `all-gather` or `reduce-scatter` operations, either through standard collectives or the optimized fused path [xformers/ops/modpar_layers.py:95-101]().

For details, see [Model Parallelism](#4.2).

**Sources:** [xformers/ops/modpar_layers.py:45-160](), [xformers/ops/seqpar.py:12-23]()

## Tiled Matrix Multiplication

To support efficient fused operations, xFormers uses a tiled matrix multiplication approach. This is particularly effective for attention mechanisms where multiple projections (Q, K, V) can be processed together.

```mermaid
graph TB
    subgraph "tiled_matmul Architecture"
        direction TB
        Input["Tile Grids<br/>List[List[Tensor]]"]
        Check{"Backend<br/>Selection"}
        Triton["Triton Kernel<br/>(Fused Tiles)"]
        Fallback["Torch MM Loop<br/>(Sequential)"]
        Output["Result Grid"]
    end

    Input --> Check
    Check -- "SM80+, <=3 tiles" --> Triton
    Check -- "Fallback" --> Fallback
    Triton --> Output
    Fallback --> Output

    subgraph "Code Entities"
        Triton --- T1["_launch_triton_matmul"]
        Fallback --- F1["torch.mm + addmm_"]
        Input --- I1["check_inputs"]
    end
```

- **Wave Quantization Avoidance**: By processing multiple tiles in a single kernel launch, it improves GPU utilization [xformers/ops/tiled_matmul.py:145-150]().
- **Triton Integration**: Uses a custom Triton kernel when the number of tiles is small (≤3) and hardware supports it (SM 8.0+) [xformers/ops/tiled_matmul.py:150-158]().

**Sources:** [xformers/ops/tiled_matmul.py:16-29](), [xformers/ops/tiled_matmul.py:137-166]()

## System Integration

The following diagram illustrates how the high-level distributed layers interact with the low-level communication and computation primitives.

```mermaid
graph TD
    subgraph "Natural Language: Model Layers"
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
    end

    subgraph "Code Entity: Sequence Parallel Ops"
        SPLM["sequence_parallel_leading_matmul"]
        SPTM["sequence_parallel_trailing_matmul"]
        FAGL["fused_allgather_and_linear"]
        FLRS["fused_linear_and_reducescatter"]
    end

    subgraph "Code Entity: Infrastructure"
        SYM["SymmetricMemory"]
        TM["tiled_matmul"]
        FPS["_FusedSequenceParallel"]
    end

    CPL -- "uses" --> SPLM
    RPL -- "uses" --> SPTM
    SPLM -- "calls" --> FAGL
    SPTM -- "calls" --> FLRS
    FAGL -- "manages" --> FPS
    FLRS -- "manages" --> FPS
    FAGL -- "computes" --> TM
    FLRS -- "computes" --> TM
    FPS -- "allocates" --> SYM
```

**Sources:** [xformers/ops/modpar_layers.py:96-156](), [xformers/ops/seqpar.py:41-237](), [xformers/ops/sequence_parallel_fused_ops.py:120-204]()

---

# Page: Sequence Parallelism

# Sequence Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_seqpar.py](tests/test_seqpar.py)
- [tests/test_sequence_parallel_fused_ops.py](tests/test_sequence_parallel_fused_ops.py)
- [xformers/benchmarks/benchmark_sequence_parallel_fused.py](xformers/benchmarks/benchmark_sequence_parallel_fused.py)
- [xformers/benchmarks/benchmark_tiled_matmul.py](xformers/benchmarks/benchmark_tiled_matmul.py)
- [xformers/ops/_triton/matmul_perf_model.py](xformers/ops/_triton/matmul_perf_model.py)
- [xformers/ops/_triton/tiled_matmul_kernels.py](xformers/ops/_triton/tiled_matmul_kernels.py)
- [xformers/ops/seqpar.py](xformers/ops/seqpar.py)
- [xformers/ops/sequence_parallel_fused_ops.py](xformers/ops/sequence_parallel_fused_ops.py)
- [xformers/ops/tiled_matmul.py](xformers/ops/tiled_matmul.py)

</details>



## Overview

This document covers the sequence parallelism implementation in xFormers, which provides fused operations that overlap communication with computation for distributed training workloads. The system enables efficient scaling of large language models by partitioning sequences across GPUs while minimizing communication overhead.

**Scope**: This page focuses on the fused communication-computation operations (`fused_allgather_and_linear` and `fused_linear_and_reducescatter`) that use IPC (Inter-Process Communication) memory sharing for direct GPU-to-GPU data transfer. For general model parallelism layers like `ColumnParallelLinear` and `RowParallelLinear`, see section 4.2.

## Core Concepts

### Sequence Parallelism Strategy

Sequence parallelism partitions the input sequence (batch × sequence_length dimension) across multiple GPUs. Each GPU processes a subset of tokens, requiring collective communication operations to exchange data:

- **All-gather**: Collecting scattered inputs from all ranks before computation.
- **Reduce-scatter**: Scattering and summing outputs after computation.

The key optimization is **fusing** these communication operations with matrix multiplications (linear layers) to achieve overlap: while GPU N computes with data from rank K, it simultaneously receives data from rank K+1 over NVLink.

### IPC Memory Sharing

Instead of using NCCL for communication, the fast path uses **IPC handles** to directly access remote GPU memory over NVLink. Each process "mounts" staging buffers from other GPUs into its own address space, enabling direct memory access without CPU involvement. xFormers utilizes PyTorch's `SymmetricMemory` to manage these shared allocations.

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:26-66](), [xformers/ops/sequence_parallel_fused_ops.py:120-136]()

## Architecture

### Communication Ring and Staging Buffers

```mermaid
graph TB
    subgraph "GPU 0 Process Space"
        LOCAL0["Local Scattered Input<br/>shape: (M/world_size, K)"]
        STAGING0["Staging Buffer (IPC Shared)<br/>shape: (world_size, M/world_size, K)"]
        WEIGHT0["Weight Matrix<br/>shape: (K, N)"]
        OUTPUT0["Output Buffer<br/>shape: (world_size, M/world_size, N)"]
    end
    
    subgraph "GPU 1 Process Space"
        LOCAL1["Local Scattered Input<br/>shape: (M/world_size, K)"]
        STAGING1["Staging Buffer (IPC Shared)<br/>shape: (world_size, M/world_size, K)"]
        WEIGHT1["Weight Matrix<br/>shape: (K, N)"]
        OUTPUT1["Output Buffer<br/>shape: (world_size, M/world_size, N)"]
    end
    
    subgraph "GPU N Process Space"
        LOCALN["Local Scattered Input"]
        STAGINGN["Staging Buffer (IPC Shared)"]
        WEIGHTN["Weight Matrix"]
        OUTPUTN["Output Buffer"]
    end
    
    STAGING0 -.->|"IPC Handle Exchange<br/>via SymmetricMemory"| STAGING1
    STAGING1 -.->|"IPC Handle"| STAGINGN
    STAGINGN -.->|"IPC Handle"| STAGING0
    
    LOCAL0 -->|"Copy to staging[my_rank]"| STAGING0
    LOCAL1 -->|"Copy to staging[my_rank]"| STAGING1
    LOCALN -->|"Copy to staging[my_rank]"| STAGINGN
```

**Diagram: IPC Memory Sharing Ring**

The system establishes a ring topology where each GPU can directly read from and write to buffers on other GPUs. The `get_symm_mem_workspace` function from PyTorch's `_symmetric_memory` API allocates these shared buffers.

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:119-136](), [xformers/ops/sequence_parallel_fused_ops.py:231-248]()

### Synchronization Mechanism

```mermaid
graph LR
    subgraph "Synchronization Channels"
        OP_FINISHED["OP_FINISHED_CHANNEL<br/>Channel 0"]
        COMMS_READY["COMMS_READY_CHANNEL<br/>Channel 1"]
    end
    
    subgraph "GPU N Operations"
        WRITE["Write data to<br/>staging buffer"]
        SIGNAL_READY["Signal: put_signal()<br/>channel=1, rank=N"]
        WAIT_PREV["Wait: wait_signal()<br/>channel=0, from prev"]
    end
    
    subgraph "GPU N+1 Operations"
        WAIT_READY["Wait: wait_signal()<br/>channel=1, from N"]
        READ["Read data from<br/>staging buffer"]
        SIGNAL_DONE["Signal: put_signal()<br/>channel=0, to N"]
    end
    
    WRITE --> SIGNAL_READY
    SIGNAL_READY --> COMMS_READY
    COMMS_READY --> WAIT_READY
    WAIT_READY --> READ
    READ --> SIGNAL_DONE
    SIGNAL_DONE --> OP_FINISHED
    OP_FINISHED --> WAIT_PREV
```

**Diagram: Signal-Based Synchronization**

The system uses two channels of sequence numbers stored in shared memory:
- **Channel 0** (`OP_FINISHED_CHANNEL`): Signals that a consumer has finished reading data [xformers/ops/sequence_parallel_fused_ops.py:14]().
- **Channel 1** (`COMMS_READY_CHANNEL`): Signals that a producer has finished writing data [xformers/ops/sequence_parallel_fused_ops.py:15]().

Synchronization kernels busy-wait on these counters using `wait_signal`, avoiding the overhead of CPU-side signaling required by IPC events.

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:14-15](), [xformers/ops/sequence_parallel_fused_ops.py:142-147](), [xformers/ops/sequence_parallel_fused_ops.py:175-182]()

### Stream Management

```mermaid
graph TB
    MAIN["Current Stream<br/>torch.cuda.current_stream()"]
    SECOND["Second Stream<br/>self.second_stream"]
    MEMCPY["Memcpy Stream<br/>priority=-1<br/>self.memcpy_stream"]
    COMPUTE_WAIT["Compute Wait Stream<br/>priority=-1<br/>self.compute_wait_stream"]
    MEMCPY_WAIT["Memcpy Wait Stream<br/>priority=-1<br/>self.memcpy_wait_stream"]
    
    MAIN -->|"Alternates via<br/>stream_factory()"| SECOND
    MEMCPY -->|"High priority<br/>for P2P copy"| MEMCPY_WAIT
    COMPUTE_WAIT -->|"Background<br/>synchronization"| MAIN
```

**Diagram: Multi-Stream Execution**

The `_FusedSequenceParallel` class manages five CUDA streams to maximize overlap:
- **Main/Second streams**: Alternate for matmul execution via `make_stream_factory` [xformers/ops/sequence_parallel_fused_ops.py:89-98]().
- **Memcpy stream** (priority -1): Prioritizes P2P memory copies to avoid delays [xformers/ops/sequence_parallel_fused_ops.py:82]().
- **Compute/Memcpy wait streams** (priority -1): Run synchronization kernels in the background [xformers/ops/sequence_parallel_fused_ops.py:84-85]().

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:78-85](), [xformers/ops/sequence_parallel_fused_ops.py:89-98]()

## Fused Operations

### All-Gather-and-Linear

The `fused_allgather_and_linear` operation performs a fused all-gather followed by a linear layer. It decomposes the matmul into `world_size` sub-operations. While computing with rank K's data, the `memcpy_stream` copies rank K+1's data into the staging buffer.

**Operation Equivalent**:
```python
gathered_input = torch.empty((world_size * scattered_input.shape[0], K))
dist.all_gather_into_tensor(gathered_input, scattered_input, group=group)
output = torch.matmul(gathered_input, weight.t())
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `scattered_input` | `Tensor` | Local input shard, shape `(M/world_size, K)` |
| `weight` | `Tensor` or `List[Tensor]` | Weight matrix, shape `(N, K)` or list of weights |
| `group` | `ProcessGroup` | PyTorch distributed process group |
| `scale_scattered_input` | `Tensor` (optional) | FP8 quantization scale for input |
| `scale_weight` | `Tensor` or `List[Tensor]` (optional) | FP8 quantization scale(s) for weight |
| `out_dtype` | `dtype` (optional) | Output dtype (required for FP8) |
| `timeout_s` | `int` | Timeout for synchronization (default: 3600) |

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:408-514](), [xformers/ops/sequence_parallel_fused_ops.py:100-208]()

### Linear-and-Reduce-Scatter

The `fused_linear_and_reducescatter` operation performs a linear layer followed by a reduce-scatter. It decomposes the matmul to compute each rank's output chunk separately. While computing the chunk for rank K, the `memcpy_stream` copies the chunk for rank K-1 to that rank's local memory.

**Operation Equivalent**:
```python
gathered_output = torch.matmul(gathered_input, weight.t())
scattered_output = torch.empty((M // world_size, N))
dist.reduce_scatter_tensor(scattered_output, gathered_output, group=group)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `gathered_input` | `Tensor` | Full input, shape `(M, K)` |
| `weight` | `Tensor` or `List[Tensor]` | Weight matrix, shape `(N, K)` or list of weights |
| `group` | `ProcessGroup` | PyTorch distributed process group |
| `scale_gathered_input` | `Tensor` (optional) | FP8 quantization scale for input |
| `scale_weight` | `Tensor` or `List[Tensor]` (optional) | FP8 quantization scale(s) for weight |
| `out_dtype` | `dtype` (optional) | Output dtype (required for FP8) |
| `timeout_s` | `int` | Timeout for synchronization (default: 3600) |

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:649-741](), [xformers/ops/sequence_parallel_fused_ops.py:209-334]()

### FP8 Quantization Support

Both fused operations support FP8 quantized matrix multiplications via PyTorch's `_scaled_mm` API. The implementation detects FP8 dtypes by checking if they are 8-bit floating point tensors [xformers/ops/sequence_parallel_fused_ops.py:20-23]().

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:20-23](), [xformers/ops/sequence_parallel_fused_ops.py:448-453](), [xformers/ops/sequence_parallel_fused_ops.py:542-552]()

## High-Level API

### sequence_parallel_leading_matmul

**Purpose**: Performs an all-gather followed by multiple linear layers, typically used at the start of attention or FFN blocks where the input is scattered across ranks [xformers/ops/seqpar.py:209-219]().

| Mode | Behavior |
|------|----------|
| `fuse=True` | Uses `fused_allgather_and_linear` for communication-computation overlap [xformers/ops/seqpar.py:41-43](). |
| `fuse=False` | Falls back to `gather_along_first_dim` + `tiled_matmul` [xformers/ops/seqpar.py:45-51](). |

**Implementation Details**:
- **Forward**: [xformers/ops/seqpar.py:32-52]()
- **Backward**: [xformers/ops/seqpar.py:74-166](). Uses `fused_anything_and_reducescatter` and `fused_allgather_and_anything` to optimize gradient calculation.

### sequence_parallel_trailing_matmul

**Purpose**: Performs a linear layer followed by reduce-scatter, used at the end of attention or FFN blocks [xformers/ops/seqpar.py:355-365]().

| Mode | Behavior |
|------|----------|
| `fuse=True` | Uses `fused_linear_and_reducescatter` for communication-computation overlap [xformers/ops/seqpar.py:231-235](). |
| `fuse=False` | Falls back to `torch.matmul` + `reduce_scatter_along_first_dim` [xformers/ops/seqpar.py:237-243](). |

**Implementation Details**:
- **Forward**: [xformers/ops/seqpar.py:227-244]()
- **Backward**: [xformers/ops/seqpar.py:265-312]()

## Implementation Details

### Class: _FusedSequenceParallel

The `_FusedSequenceParallel` class [xformers/ops/sequence_parallel_fused_ops.py:26]() maintains persistent state for a communication ring. It stores the `SymmetricMemory` workspace and the streams used for overlapping.

**Key Methods**:
- `allgather_and_linear`: Core implementation for fused gather-linear [xformers/ops/sequence_parallel_fused_ops.py:100]().
- `linear_and_reducescatter`: Core implementation for fused linear-scatter [xformers/ops/sequence_parallel_fused_ops.py:209]().

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:26-334]()

### Lazy Initialization and Caching

The system uses a global `CACHE` keyed by `id(group)` to avoid recreating IPC handles [xformers/ops/sequence_parallel_fused_ops.py:336](). Initialization checks:
1. **Environment variable**: `DISABLE_FUSED_SEQUENCE_PARALLEL=1` forces fallback [xformers/ops/sequence_parallel_fused_ops.py:342]().
2. **NVLink availability**: `_can_ranks_communicate_all_to_all_over_nvlink()` checks if all ranks can communicate (currently restricted to `world_size <= 8`) [xformers/ops/sequence_parallel_fused_ops.py:587-616]().

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:336-371]()

### Custom Operator Registration

Both fused operations are registered as PyTorch custom operators to enable `torch.compile` support and proper autograd integration:
- `sequence_parallel_leading_matmul_fwd`: [xformers/ops/seqpar.py:27-52]()
- `sequence_parallel_leading_matmul_bwd`: [xformers/ops/seqpar.py:69-166]()

**Sources**: [xformers/ops/seqpar.py:27-206](), [xformers/ops/sequence_parallel_fused_ops.py:517-561]()

### Tiled Matmul Integration

The unfused path and internal matmuls use `tiled_matmul` [xformers/ops/tiled_matmul.py:137]() to avoid wave quantization. It treats matrices as grids of tiles and can dispatch to a custom Triton kernel [xformers/ops/_triton/tiled_matmul_kernels.py:158]() for optimized execution on Ampere+ GPUs.

**Sources**: [xformers/ops/seqpar.py:48-51](), [xformers/ops/tiled_matmul.py:137-166](), [xformers/ops/_triton/tiled_matmul_kernels.py:158-220]()

## Performance Considerations

### When to Use Fused Operations

**Advantages**:
- Significant speedup over NCCL + separate matmul on NVLink-connected GPUs.
- Eliminates CPU synchronization overhead.
- Reduces memory traffic by overlapping communication and computation.

**Limitations**:
- Requires NVLink connectivity between all GPUs.
- Currently limited to `world_size <= 8` [xformers/ops/sequence_parallel_fused_ops.py:587]().
- Only available on SM 8.0+ (Ampere or newer) [xformers/ops/tiled_matmul.py:27]().

**Sources**: [xformers/ops/sequence_parallel_fused_ops.py:342-352](), [xformers/ops/sequence_parallel_fused_ops.py:587-616](), [xformers/ops/tiled_matmul.py:16-30]()

### Typical Use Case: LLaMA Model

**MHA Block** (Multi-Head Attention):
- All-gather before QKV projection: `fused_allgather_and_linear` with 3 weight matrices [xformers/benchmarks/benchmark_sequence_parallel_fused.py:72]().
- Reduce-scatter after attention output: `fused_linear_and_reducescatter`.

**FFN Block** (Feed-Forward Network):
- All-gather before gate/up projections: `fused_allgather_and_linear` with 2 weight matrices [xformers/benchmarks/benchmark_sequence_parallel_fused.py:83]().
- Reduce-scatter after down projection: `fused_linear_and_reducescatter`.

**Sources**: [xformers/benchmarks/benchmark_sequence_parallel_fused.py:66-105]()

## Testing and Validation

The test suite validates correctness by:
1. **Exact arithmetic**: Using 0/1 inputs with small reduction dimensions to avoid floating-point rounding [tests/test_sequence_parallel_fused_ops.py:45-53]().
2. **Comparison with reference**: Verifying outputs match unfused PyTorch implementation [tests/test_sequence_parallel_fused_ops.py:114]().
3. **Gradient checking**: Validating backward pass correctness via `torch.library.opcheck` [tests/test_seqpar.py:164-168]().

**Sources**: [tests/test_sequence_parallel_fused_ops.py:29-115](), [tests/test_seqpar.py:54-227]()

---

# Page: Model Parallelism

# Model Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_seqpar.py](tests/test_seqpar.py)
- [tests/test_sequence_parallel_fused_ops.py](tests/test_sequence_parallel_fused_ops.py)
- [xformers/benchmarks/benchmark_sequence_parallel_fused.py](xformers/benchmarks/benchmark_sequence_parallel_fused.py)
- [xformers/ops/differentiable_collectives.py](xformers/ops/differentiable_collectives.py)
- [xformers/ops/modpar_layers.py](xformers/ops/modpar_layers.py)
- [xformers/ops/seqpar.py](xformers/ops/seqpar.py)
- [xformers/ops/sequence_parallel_fused_ops.py](xformers/ops/sequence_parallel_fused_ops.py)
- [xformers/ops/tiled_matmul.py](xformers/ops/tiled_matmul.py)

</details>



This page describes xFormers' model parallelism layers that enable splitting neural network weights across multiple GPUs for training large-scale models. Model parallelism divides weight matrices by columns or rows across devices, reducing per-device memory requirements while maintaining computational efficiency through fused communication operations and `SymmetricMemory` integration.

For information about sequence parallelism (distributing activations across the sequence dimension), see [Sequence Parallelism](#4.1).

## Overview

Model parallelism in xFormers partitions linear layer weights across multiple GPUs in a process group. The implementation provides two complementary layer types, `ColumnParallelLinear` and `RowParallelLinear`, which work together to form complete model-parallel blocks. These layers are defined in [xformers/ops/modpar_layers.py]().

Key features include:
- **ColumnParallelLinear**: Splits weight matrices by columns. It supports multiple output weights (e.g., for Q, K, V projections) [xformers/ops/modpar_layers.py:45-105]().
- **RowParallelLinear**: Splits weight matrices by rows, typically following a column-parallel layer [xformers/ops/modpar_layers.py:108-161]().
- **Fused Communication**: Integration with `fused_allgather_and_linear` and `fused_linear_and_reducescatter` to overlap communication with computation [xformers/ops/modpar_layers.py:15-16]().
- **SymmetricMemory**: Leveraging direct GPU-to-GPU memory access via NVLink to minimize synchronization overhead [xformers/ops/sequence_parallel_fused_ops.py:38-66]().

Sources: [xformers/ops/modpar_layers.py:45-161](), [xformers/ops/sequence_parallel_fused_ops.py:26-66]()

## Core Layer Types

### ColumnParallelLinear

`ColumnParallelLinear` partitions a weight matrix $W$ of shape `(out_features, in_features)` by columns. In xFormers, this layer is optimized to handle a list of output features, creating a `ParameterList` of weight shards [xformers/ops/modpar_layers.py:84-89]().

```mermaid
graph TB
    subgraph "Input Processing"
        X["Input X [xformers/ops/modpar_layers.py:94]"]
        X --> SP_CHECK{"is sequence_parallel?"}
    end
    
    subgraph "Execution Paths"
        SP_CHECK -- "True" --> FUSED["sequence_parallel_leading_matmul<br/>(Fused AG + MatMul)"]
        SP_CHECK -- "False" --> NONFUSED["copy_to_model_parallel_region<br/>+ torch.matmul"]
    end
    
    subgraph "Parallel Weight Shards"
        W0["Weight Shard 0<br/>(out_feat_0/N, in_feat)"]
        W1["Weight Shard 1<br/>(out_feat_1/N, in_feat)"]
    end

    FUSED --> W0 & W1
    NONFUSED --> W0 & W1
    
    W0 --> Y0["Output List [0]"]
    W1 --> Y1["Output List [1]"]
```

**ColumnParallelLinear Logic**
- **Initialization**: Weights are initialized such that the full unpartitioned weight is used to "break symmetry" across ranks [xformers/ops/modpar_layers.py:18-43]().
- **Forward Pass**: If `sequence_parallel` is enabled, it calls `sequence_parallel_leading_matmul` which can fuse the all-gather of the input with the matrix multiplication [xformers/ops/modpar_layers.py:96-101]().

Sources: [xformers/ops/modpar_layers.py:45-105](), [xformers/ops/seqpar.py:32-52]()

### RowParallelLinear

`RowParallelLinear` partitions a weight matrix $W$ of shape `(out_features, in_features)` by rows. It expects the input to be already partitioned (e.g., from a `ColumnParallelLinear` layer) [xformers/ops/modpar_layers.py:129-132]().

```mermaid
graph TB
    subgraph "Input"
        X["Parallel Input X"]
    end
    
    subgraph "Computation"
        W["Weight Shard W_i<br/>(out_feat, in_feat/N)"]
        X --> MATMUL["MatMul / Fused Op"]
        W --> MATMUL
    end
    
    subgraph "Aggregation"
        MATMUL --> SP_CHECK{"is sequence_parallel?"}
        SP_CHECK -- "True" --> FUSED_RS["sequence_parallel_trailing_matmul<br/>(Fused MatMul + RS)"]
        SP_CHECK -- "False" --> REDUCE["reduce_from_model_parallel_region<br/>(All-Reduce)"]
    end
```

**RowParallelLinear Logic**
- **Input Requirement**: Requires `input_is_parallel=True` [xformers/ops/modpar_layers.py:129]().
- **Forward Pass**: Uses `sequence_parallel_trailing_matmul` for fused computation and reduce-scatter, or a standard `torch.matmul` followed by `reduce_from_model_parallel_region` (all-reduce) [xformers/ops/modpar_layers.py:150-160]().

Sources: [xformers/ops/modpar_layers.py:108-161](), [xformers/ops/differentiable_collectives.py:107-128]()

## SymmetricMemory Integration

The performance of model parallelism in xFormers is heavily reliant on `SymmetricMemory` (via `torch.distributed._symmetric_memory`). This allows GPUs to access each other's memory directly over NVLink, treating remote buffers as local virtual addresses [xformers/ops/sequence_parallel_fused_ops.py:38-45]().

### Communication Mechanism
The `_FusedSequenceParallel` class manages the lifecycle of these connections:
1. **Workspace Allocation**: Retrieves a symmetric memory workspace for the process group [xformers/ops/sequence_parallel_fused_ops.py:120-123]().
2. **Signaling**: Uses memory-based counters/sequence numbers to signal completion of operations across ranks, avoiding the overhead of IPC events [xformers/ops/sequence_parallel_fused_ops.py:47-54]().
3. **Stream Management**: Utilizes multiple streams (`memcpy_stream`, `compute_wait_stream`, `memcpy_wait_stream`) to ensure that data transfer and computation are overlapped effectively [xformers/ops/sequence_parallel_fused_ops.py:78-86]().

Sources: [xformers/ops/sequence_parallel_fused_ops.py:26-151]()

## Fused Operations Implementation

The layers utilize specialized fused operations to hide communication latency.

### Fused All-Gather and Linear
The `fused_allgather_and_linear` function implements a ring-based all-gather where each chunk of data received from a peer is immediately used in a matrix multiplication [xformers/ops/sequence_parallel_fused_ops.py:100-110]().

| Feature | Description |
| :--- | :--- |
| **Ring Logic** | Iterates through `world_size` ranks, fetching data from `(my_rank - iter) % world_size` [xformers/ops/sequence_parallel_fused_ops.py:142-143](). |
| **Overlap** | The `memcpy_stream` fetches the next chunk while the current stream performs `my_matmul` on the previous chunk [xformers/ops/sequence_parallel_fused_ops.py:164-180](). |
| **Tiled MatMul** | Uses `tiled_matmul` or Triton kernels to handle multiple weight matrices (like Q, K, V) efficiently [xformers/ops/tiled_matmul.py:137-165](). |

### Fused Linear and Reduce-Scatter
The `fused_linear_and_reducescatter` operation performs the inverse, computing partial results and scattering them to target ranks [xformers/ops/sequence_parallel_fused_ops.py:649-659]().

Sources: [xformers/ops/sequence_parallel_fused_ops.py:100-180](), [xformers/ops/tiled_matmul.py:137-165]()

## Code Entity Map

This diagram maps the high-level layer concepts to the specific implementation functions and backend classes.

```mermaid
graph LR
    subgraph "Layer API [xformers/ops/modpar_layers.py]"
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
    end

    subgraph "Dispatcher [xformers/ops/seqpar.py]"
        SPLM["sequence_parallel_leading_matmul"]
        SPTM["sequence_parallel_trailing_matmul"]
    end

    subgraph "Fused Kernels [xformers/ops/sequence_parallel_fused_ops.py]"
        FAGL["fused_allgather_and_linear"]
        FLRS["fused_linear_and_reducescatter"]
        FSP["_FusedSequenceParallel"]
    end

    subgraph "Infrastructure"
        SYMM["SymmetricMemory<br/>(torch.distributed)"]
        TRITON["Triton Tiled MatMul<br/>[xformers/ops/tiled_matmul.py]"]
    end

    CPL --> SPLM
    RPL --> SPTM
    
    SPLM --> FAGL
    SPTM --> FLRS
    
    FAGL & FLRS --> FSP
    FSP --> SYMM
    FAGL & FLRS --> TRITON
```

Sources: [xformers/ops/modpar_layers.py:15-16](), [xformers/ops/seqpar.py:18-24](), [xformers/ops/sequence_parallel_fused_ops.py:26-30]()

## Configuration and Hardware

### Environment Variables
- `DISABLE_FUSED_SEQUENCE_PARALLEL`: When set to `1`, forces fallback to standard non-fused NCCL collectives [xformers/ops/sequence_parallel_fused_ops.py:362]().
- `TORCH_SYMM_MEM_ALLOW_OVERLAPPING_DEVICES`: Must be `1` for certain multi-GPU configurations [tests/test_seqpar.py:62]().
- `XFORMERS_TILED_MATMUL_ENABLE_TRITON`: Enables/disables Triton-based tiled matrix multiplications [xformers/ops/tiled_matmul.py:17]().

### Hardware Requirements
- **SM80+**: Required for the signaling kernels used in symmetric memory synchronization [tests/test_sequence_parallel_fused_ops.py:21-23]().
- **NVLink**: Necessary for the performance benefits of `SymmetricMemory` and IPC-based communication [xformers/ops/sequence_parallel_fused_ops.py:38-40]().

Sources: [xformers/ops/sequence_parallel_fused_ops.py:362](), [xformers/ops/tiled_matmul.py:16-29](), [tests/test_sequence_parallel_fused_ops.py:18-26]()

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_checkpoint.py](tests/test_checkpoint.py)
- [xformers/checkpoint.py](xformers/checkpoint.py)
- [xformers/utils.py](xformers/utils.py)

</details>



## Purpose and Scope

This page provides an overview of xFormers' selective activation checkpointing system, which reduces memory consumption during training by intelligently deciding which intermediate activations to store versus recompute during the backward pass. The system provides both manual policy control and automatic optimization based on memory budgets.

For detailed information about the checkpointing implementation and policy functions, see [Checkpointing System](#5.1). For information about automatic policy optimization using MILP, see [Policy Optimization](#5.2).

For memory-efficient attention operations, see [Memory-Efficient Attention (FMHA)](#2).

## Overview

Activation checkpointing is a technique that trades computation for memory by recomputing intermediate activations during the backward pass instead of storing them. The xFormers checkpointing system extends PyTorch's native `torch.utils.checkpoint` with selective policies that allow fine-grained control over which operations to store versus recompute.

The system consists of three main capabilities:

1.  **Selective Checkpointing**: Apply custom policies to decide which operations to cache during forward pass.
2.  **Automatic Policy Optimization**: Use MILP (Mixed Integer Linear Programming) to find optimal policies given a memory budget.
3.  **Module Wrapping**: Wrap entire modules with checkpointing via `SelectiveCheckpointWrapper`.

**Sources:** [xformers/checkpoint.py:1-547]()

## High-Level Architecture

### Checkpointing System Flow
The checkpointing system is built on PyTorch's `TorchDispatchMode` mechanism, which intercepts operator calls during both forward and backward passes.

```mermaid
graph TB
    subgraph "Public API"
        checkpoint_fn["checkpoint() [xformers/checkpoint.py:175]"]
        wrapper["selective_checkpoint_wrapper() [xformers/checkpoint.py:528]"]
        get_policy["get_optimal_checkpoint_policy() [xformers/checkpoint.py:309]"]
        list_ops["list_operators() [xformers/checkpoint.py:109]"]
    end
    
    subgraph "Policy System"
        policy_fn["Policy Function<br/>(ctx, func, *args, **kwargs) -> bool"]
        default_policy["_get_default_policy() [xformers/checkpoint.py:82]"]
        optimal_policy["_OptimalPolicy [xformers/checkpoint.py:461]"]
    end
    
    subgraph "TorchDispatchMode Integration"
        context_fn["selective_checkpoint_context_fn() [xformers/checkpoint.py:144]"]
        caching_mode["_CachingTorchDispatchMode [xformers/checkpoint.py:39]"]
        cached_mode["CachedTorchDispatchMode [xformers/checkpoint.py:120]"]
        verbose_mode["VerboseTorchDispatchMode [xformers/checkpoint.py:98]"]
    end
    
    subgraph "Profiling and Optimization"
        profile_mode["ProfileOperatorsTorchDispatchMode [xformers/checkpoint.py:209]"]
        analyze["_analyze_operators() [xformers/checkpoint.py:287]"]
        optimize["_optimize_runtime_with_given_memory() [xformers/checkpoint.py:386]"]
        milp["scipy.optimize.milp [xformers/checkpoint.py:25]"]
    end
    
    checkpoint_fn --> context_fn
    wrapper --> checkpoint_fn
    
    context_fn --> caching_mode
    context_fn --> cached_mode
    
    get_policy --> profile_mode
    get_policy --> analyze
    analyze --> optimize
    optimize --> milp
    optimize --> optimal_policy
```

**Sources:** [xformers/checkpoint.py:25-28](), [xformers/checkpoint.py:39-40](), [xformers/checkpoint.py:82-95](), [xformers/checkpoint.py:98-107](), [xformers/checkpoint.py:120-134](), [xformers/checkpoint.py:144-172](), [xformers/checkpoint.py:209-284](), [xformers/checkpoint.py:309-383](), [xformers/checkpoint.py:386-458](), [xformers/checkpoint.py:461-472]()

## Core Components

### Checkpoint Function
The primary entry point is the `checkpoint()` function [xformers/checkpoint.py:175-206](), which wraps PyTorch's checkpoint with custom policy support. It accepts a `policy_fn` which can be a list of operators or a callable.

### Policy Functions
Policy functions determine which operations to cache. The default policy [xformers/checkpoint.py:82-95]() prioritizes caching expensive operations like attention and matrix multiplications:

| Operator Category | Example Operator Strings |
| :--- | :--- |
| **Attention** | `xformers.efficient_attention_forward_cutlass.default`, `xformers_flash.flash_fwd.default` |
| **Matrix Ops** | `aten.addmm.default`, `aten.mm.default` |

**Sources:** [xformers/checkpoint.py:83-88](), [xformers/checkpoint.py:175-206]()

### SelectiveCheckpointWrapper
The `SelectiveCheckpointWrapper` class [xformers/checkpoint.py:475-525]() provides a convenient way to wrap entire modules. It uses `_get_policy_fn` [xformers/checkpoint.py:491-513]() to resolve policies, including automatic optimization when a `memory_budget` is provided.

```mermaid
graph LR
    subgraph "SelectiveCheckpointWrapper [xformers/checkpoint.py:475]"
        forward["forward() [xformers/checkpoint.py:515]"]
        get_pol["_get_policy_fn() [xformers/checkpoint.py:491]"]
    end
    
    subgraph "Policy Logic"
        auto_opt["get_optimal_checkpoint_policy() [xformers/checkpoint.py:309]"]
        dist_sync["torch.distributed.broadcast_object_list() [xformers/checkpoint.py:507]"]
    end
    
    forward --> get_pol
    get_pol --> auto_opt
    auto_opt --> dist_sync
```

**Sources:** [xformers/checkpoint.py:475-525](), [xformers/checkpoint.py:491-513]()

## TorchDispatchMode Integration

The system uses PyTorch's `TorchDispatchMode` to intercept operator calls at runtime:

*   **Forward Pass (Caching Mode)**: `_CachingTorchDispatchMode` [xformers/checkpoint.py:39]() intercepts calls. If the policy returns `True`, the result is stored in `temp_storage`.
*   **Backward Pass (Cached Mode)**: `CachedTorchDispatchMode` [xformers/checkpoint.py:120-134]() runs during recomputation. It pops results from storage via `pop_from_storage` [xformers/checkpoint.py:129-134]() instead of re-executing if they were cached.

**Special Handling**: The system maintains `OPS_TO_ALWAYS_SKIP` [xformers/checkpoint.py:67](), which includes `aten.lift_fresh.default`, `aten.clone.default`, and profiler operations [xformers/checkpoint.py:62-66]().

**Sources:** [xformers/checkpoint.py:39-40](), [xformers/checkpoint.py:62-67](), [xformers/checkpoint.py:120-134]()

## Profiling and Policy Optimization

The automatic policy optimization uses a profiling and optimization pipeline:

1.  **Profiling**: `ProfileOperatorsTorchDispatchMode` [xformers/checkpoint.py:209-284]() collects `ProfileMetadata` [xformers/checkpoint.py:71-80]() (time, memory, output IDs).
2.  **Analysis**: `_analyze_operators` [xformers/checkpoint.py:287-306]() identifies dependencies, view-like ops, and in-place updates.
3.  **Optimization**: `_optimize_runtime_with_given_memory` [xformers/checkpoint.py:386-458]() formulates the MILP problem to maximize recomputation savings within a memory budget.

**Sources:** [xformers/checkpoint.py:71-80](), [xformers/checkpoint.py:209-284](), [xformers/checkpoint.py:287-306](), [xformers/checkpoint.py:386-458]()

## Usage Patterns

### Manual vs Automatic Checkpointing

| Feature | Manual Policy | Automatic Policy |
| :--- | :--- | :--- |
| **API** | `checkpoint(..., policy_fn=my_fn)` | `get_optimal_checkpoint_policy(..., memory_budget=0.5)` |
| **Control** | Granular per-operator logic | Global memory target optimization |
| **Discovery** | Use `list_operators()` [xformers/checkpoint.py:109]() | Internal profiling via `ProfileOperatorsTorchDispatchMode` |

**Sources:** [xformers/checkpoint.py:109-117](), [xformers/checkpoint.py:175-206](), [xformers/checkpoint.py:309-383](), [tests/test_checkpoint.py:188-208]()

## Memory vs Compute Tradeoffs

The memory budget parameter (a float representing bytes or a fraction of total usage) directly controls the MILP optimizer. It balances the `time_taken` and `memory_used` metrics captured in `ProfileMetadata` [xformers/checkpoint.py:71-80]().

*   **View Operations**: Identified via `is_view_fn` [xformers/checkpoint.py:18]() and always recomputed.
*   **In-place Operations**: Identified via `is_inplace` [xformers/checkpoint.py:16]() and handled as constraints in the optimizer.

**Sources:** [xformers/checkpoint.py:15-19](), [xformers/checkpoint.py:71-80](), [xformers/checkpoint.py:386-458]()

---

# Page: Checkpointing System

# Checkpointing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_checkpoint.py](tests/test_checkpoint.py)
- [xformers/checkpoint.py](xformers/checkpoint.py)
- [xformers/utils.py](xformers/utils.py)

</details>



The checkpointing system in xFormers provides **selective activation checkpointing** for memory-efficient training of deep neural networks. Unlike PyTorch's standard activation checkpointing that recomputes all intermediate activations during the backward pass, this system allows fine-grained control over which operations to store and which to recompute through customizable policy functions.

This page covers the core checkpointing API, policy functions, and the `TorchDispatchMode` integration mechanism. For automatic policy optimization based on memory budgets, see [Policy Optimization]().

## Overview

The checkpointing system consists of three main components:

1.  **checkpoint() function**: Applies selective checkpointing to a function or module [xformers/checkpoint.py:175-206]().
2.  **SelectiveCheckpointWrapper**: Module wrapper for automatic checkpointing based on policies or memory budgets [xformers/checkpoint.py:475-525]().
3.  **Policy functions**: Logic used to determine which operations to store vs. recompute [xformers/checkpoint.py:82-95]().

### System Architecture and Data Flow

The following diagram maps the high-level components to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "User API (xformers/checkpoint.py)"
        checkpoint["checkpoint()"]
        wrapper["selective_checkpoint_wrapper()"]
        list_ops["list_operators()"]
    end
    
    subgraph "Policy Layer"
        policy_fn["Policy Function"]
        default_policy["_get_default_policy()"]
        optimal_policy["_OptimalPolicy"]
        custom_policy["Custom Policy"]
    end
    
    subgraph "TorchDispatchMode Layer"
        context_fn["selective_checkpoint_context_fn()"]
        caching_mode["_CachingTorchDispatchMode"]
        cached_mode["CachedTorchDispatchMode"]
    end
    
    subgraph "PyTorch Integration"
        torch_checkpoint["torch.utils.checkpoint.checkpoint"]
        autograd["torch.autograd"]
    end
    
    checkpoint --> policy_fn
    wrapper --> policy_fn
    
    policy_fn --> default_policy
    policy_fn --> optimal_policy
    policy_fn --> custom_policy
    
    checkpoint --> context_fn
    context_fn --> caching_mode
    context_fn --> cached_mode
    
    checkpoint --> torch_checkpoint
    torch_checkpoint --> autograd
    
    caching_mode --> autograd
    cached_mode --> autograd
```

**Sources:** [xformers/checkpoint.py:1-547](), [tests/test_checkpoint.py:15-21]()

## Core Functions

### checkpoint()

The `checkpoint()` function is the main entry point. It wraps PyTorch's checkpoint implementation with a custom context function that manages the dispatch modes.

**Function Signature:**
```python
def checkpoint(
    function, 
    *args, 
    preserve_rng_state=True, 
    policy_fn=None, 
    **kwargs
) -> Any
```
[xformers/checkpoint.py:175-177]()

**Key Implementation Details:**
- **Non-reentrant by default**: Uses `use_reentrant=False` when calling the underlying PyTorch checkpoint utility [xformers/checkpoint.py:202]().
- **Context Injection**: Wraps the `policy_fn` in `selective_checkpoint_context_fn` and passes it to the `context_fn` argument of PyTorch's checkpoint [xformers/checkpoint.py:204]().
- **Compatibility**: Verified to work with `autocast` and various gradient modes [tests/test_checkpoint.py:44-75]().

**Sources:** [xformers/checkpoint.py:175-206](), [tests/test_checkpoint.py:40-75]()

### selective_checkpoint_wrapper()

This utility wraps an `nn.Module` and applies checkpointing during its forward pass. It is particularly useful for wrapping individual transformer layers.

**Behavior:**
- **Mutual Exclusion**: Requires either a `memory_budget` (float 0.0-1.0) or a `policy_fn`. Specifying both or neither results in an error [xformers/checkpoint.py:478-479]().
- **Lazy Policy Generation**: If a memory budget is used, the optimal policy is computed on the first forward pass using `get_optimal_checkpoint_policy()` [xformers/checkpoint.py:492-513]().
- **Distributed Sync**: In a distributed setting, the policy generated on rank 0 is broadcast to all other ranks to ensure consistency [xformers/checkpoint.py:505-512]().

**Sources:** [xformers/checkpoint.py:475-525](), [xformers/checkpoint.py:527-546]()

### list_operators()

This utility records every ATen operator called within a function block. It is essential for defining manual policies or profiling.

**Implementation:**
- Uses `VerboseTorchDispatchMode` to intercept and append every `func` to a list [xformers/checkpoint.py:98-106]().
- Returns the ordered list of operator handles [xformers/checkpoint.py:117]().

**Sources:** [xformers/checkpoint.py:109-117](), [tests/test_checkpoint.py:188-209]()

## Policy Functions

Policy functions decide whether to store an operator's output. They follow the signature: `(ctx, func, *args, **kwargs) -> bool` [xformers/checkpoint.py:92-94]().

### Default Policy
If no policy is provided, xFormers uses a default allow-list of "expensive" operations that should typically be cached:
| Operator | Type |
| :--- | :--- |
| `xformers.efficient_attention_forward_cutlass.default` | Attention |
| `xformers_flash.flash_fwd.default` | Attention |
| `aten.addmm.default` | Linear Layer |
| `aten.mm.default` | Matrix Mul |

**Sources:** [xformers/checkpoint.py:82-95]()

### Operator Filtering
Certain operators are filtered out of the policy logic entirely via `OPS_TO_ALWAYS_SKIP`. This includes internal PyTorch ops like `aten.lift_fresh.default`, profiler hooks, and `aten.clone.default` (required for `torch.compile` compatibility) [xformers/checkpoint.py:62-67]().

## TorchDispatchMode Integration

The system relies on PyTorch's `TorchDispatchMode` to intercept operator execution during both the forward (caching) and backward (retrieval) passes.

```mermaid
graph LR
    subgraph "Execution Flow"
        direction TB
        FW["Forward Pass (Caching)"]
        BW["Backward Pass (Recompute/Retrieve)"]
    end

    subgraph "Dispatch Logic (xformers/checkpoint.py)"
        direction TB
        CachingMode["_CachingTorchDispatchMode"]
        CachedMode["CachedTorchDispatchMode"]
        Storage["temp_storage (Dict[Any, List])"]
    end

    FW --> CachingMode
    CachingMode -- "If Policy=True" --> Storage
    BW --> CachedMode
    CachedMode -- "Pop if exists" --> Storage
    CachedMode -- "Else" --> Recompute["Execute Operator"]
```

### Dispatch Mode Components

1.  **`selective_checkpoint_context_fn`**: Initializes the `temp_storage` (a `defaultdict(list)`) and returns the appropriate caching and retrieval modes [xformers/checkpoint.py:144-172]().
2.  **`_CachingTorchDispatchMode`**: Inherited from PyTorch. During the forward pass, it checks the `policy_fn`. If it returns `True`, the operator output is stored in `temp_storage` [xformers/checkpoint.py:167]().
3.  **`CachedTorchDispatchMode`**: Extends the base PyTorch class to handle version-specific implementation differences (e.g., `allow_cache_entry_mutation`) [xformers/checkpoint.py:120-127]().
4.  **`pop_from_storage`**: A guard in `CachedTorchDispatchMode` that attempts to retrieve a cached tensor. If the storage for a specific operator is empty (due to autograd spurious views), it falls back to recomputing the operator [xformers/checkpoint.py:129-135]().

**Sources:** [xformers/checkpoint.py:120-172](), [tests/test_checkpoint.py:120-141]()

## Integration and Compatibility

- **Autocast**: The system is fully compatible with `torch.autocast`. The checkpointing wrapper ensures that the autocast state is preserved during the recomputation phase of the backward pass [tests/test_checkpoint.py:66-70]().
- **Gradient Requirements**: It correctly handles cases where inputs do not require gradients, ensuring that the checkpointing logic does not break the autograd graph [tests/test_checkpoint.py:42]().
- **Random Number Generation (RNG)**: By default, the system preserves RNG states (`preserve_rng_state=True`) to ensure that stochastic operations like Dropout produce the same results during recomputation [xformers/checkpoint.py:176]().

**Sources:** [xformers/checkpoint.py:175-206](), [tests/test_checkpoint.py:41-45](), [tests/test_checkpoint.py:171-175]()

---

# Page: Policy Optimization

# Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_checkpoint.py](tests/test_checkpoint.py)
- [xformers/checkpoint.py](xformers/checkpoint.py)
- [xformers/profiler/__init__.py](xformers/profiler/__init__.py)
- [xformers/profiler/api.py](xformers/profiler/api.py)
- [xformers/profiler/device_limits.py](xformers/profiler/device_limits.py)
- [xformers/profiler/find_slowest.py](xformers/profiler/find_slowest.py)
- [xformers/profiler/profile_analyzer.py](xformers/profiler/profile_analyzer.py)
- [xformers/profiler/profiler.py](xformers/profiler/profiler.py)
- [xformers/utils.py](xformers/utils.py)

</details>



## Purpose and Scope

This page describes the automatic policy generation system for selective activation checkpointing in xFormers. Given a function (typically a model's forward pass), input arguments, and a memory budget, the policy optimization system automatically determines which operations should be stored in memory versus recomputed during backpropagation to minimize total training time while respecting the memory constraint.

For information about the overall checkpointing system and manual policy specification, see the Checkpointing System documentation.

---

## System Overview

The policy optimization system operates in three stages:

1. **Profiling**: Execute the function once while collecting runtime and memory statistics for each operation.
2. **Optimization**: Solve a Mixed Integer Linear Programming (MILP) problem to find the optimal subset of operations to store.
3. **Policy Generation**: Return a callable policy function that can be passed to `checkpoint()`.

```mermaid
graph TB
    subgraph "Input"
        FUNC["function<br/>(model forward pass)"]
        ARGS["*args<br/>(inputs)"]
        BUDGET["memory_budget<br/>(float 0-1)"]
    end
    
    subgraph "Stage 1: Profiling"
        PROFILE["ProfileOperatorsTorchDispatchMode"]
        ANALYZE["_analyze_operators()"]
        METADATA["List[ProfileMetadata]"]
    end
    
    subgraph "Stage 2: Optimization"
        FILTER["Filter OPS_TO_ALWAYS_SKIP"]
        EXTRACT["Extract runtimes, memory,<br/>inplace_ops, view_like_ops"]
        MILP["_optimize_runtime_with_given_memory()<br/>scipy.optimize.milp"]
        SOLUTION["torch.Tensor<br/>(binary vector)"]
    end
    
    subgraph "Stage 3: Policy"
        WRAP["_OptimalPolicy<br/>(callable wrapper)"]
        RETURN["policy_fn"]
    end
    
    FUNC --> ANALYZE
    ARGS --> ANALYZE
    ANALYZE --> PROFILE
    PROFILE --> METADATA
    
    METADATA --> FILTER
    FILTER --> EXTRACT
    BUDGET --> EXTRACT
    EXTRACT --> MILP
    MILP --> SOLUTION
    
    SOLUTION --> WRAP
    WRAP --> RETURN
```

**Sources:** [xformers/checkpoint.py:309-383]()

---

## Profiling Mechanism

### ProfileOperatorsTorchDispatchMode

The profiling system uses `ProfileOperatorsTorchDispatchMode`, a `TorchDispatchMode` that intercepts every PyTorch operation during execution to collect performance metadata.

```mermaid
graph TB
    subgraph "ProfileOperatorsTorchDispatchMode"
        INIT["__init__(num_runs=10)"]
        DISPATCH["__torch_dispatch__()"]
        METADATA_GEN["_get_inplace_metadata()"]
        DATA["data: List[ProfileMetadata]"]
    end
    
    subgraph "Per Operation"
        EXEC1["Execute func(*args, **kwargs)"]
        TIME["Measure runtime<br/>(num_runs iterations)"]
        MEM["Measure memory<br/>(peak allocation)"]
        INPLACE["Detect inplace ops"]
        VIEW["Detect view ops"]
        RANDOM["Detect random ops"]
        APPEND["Append ProfileMetadata"]
    end
    
    DISPATCH --> EXEC1
    EXEC1 --> METADATA_GEN
    METADATA_GEN --> INPLACE
    METADATA_GEN --> VIEW
    METADATA_GEN --> RANDOM
    
    EXEC1 --> TIME
    EXEC1 --> MEM
    
    TIME --> APPEND
    MEM --> APPEND
    INPLACE --> APPEND
    VIEW --> APPEND
    RANDOM --> APPEND
    APPEND --> DATA
```

**Sources:** [xformers/checkpoint.py:209-285]()

### ProfileMetadata Structure

Each operation's metadata is captured in a `ProfileMetadata` dataclass:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Operation name (e.g., `torch.ops.aten.mm.default`) |
| `time_taken` | `float` | Average runtime in seconds over `num_runs` |
| `memory_used` | `float` | Peak memory allocation in MB |
| `curr_idx` | `int` | Index of this operation in the execution sequence |
| `output_ids` | `Any` | Storage pointer IDs of output tensors |
| `inplace_info` | `Tuple[int, int]` | `(op_id, parent_op_id)` for inplace operations |
| `is_view_like` | `bool` | Whether operation is a view or inplace view |
| `is_rand_op` | `bool` | Whether operation has non-deterministic behavior |

**Sources:** [xformers/checkpoint.py:70-79]()

### Profiling Execution

The `_analyze_operators()` function orchestrates the profiling process:

```python
# Simplified flow from xformers/checkpoint.py:287-306
profile_ops = ProfileOperatorsTorchDispatchMode()
with profile_ops:
    function(*args)  # Execute once with profiling enabled

data = profile_ops.data  # List[ProfileMetadata]
```

**Sources:** [xformers/checkpoint.py:287-306]()

---

## MILP Optimization

### Problem Formulation

The optimization problem is formulated as a Mixed Integer Linear Programming problem:

**Objective:** Maximize total runtime saved (minimize recomputation time)

```
maximize: sum(runtime[i] * x[i]) for all operations i
```

**Constraints:**

1. **Memory Budget:** `sum(memory[i] * x[i]) <= max_memory`
2. **View Operations:** Must always be recomputed (`x[i] = 0`)
3. **Inplace Operations:** Must match parent operation's decision (`x[child] = x[parent]`)
4. **Random Operations:** Must always be recomputed or stored (depending on `force_store_random`)

Where `x[i]` is a binary variable: 1 = store in memory, 0 = recompute.

```mermaid
graph TB
    subgraph "Input Tensors"
        RUNTIME["runtimes: torch.Tensor<br/>(operator execution times)"]
        MEMORY["memory: torch.Tensor<br/>(operator memory usage)"]
        MAX_MEM["max_memory: float<br/>(memory_budget * total_memory)"]
    end
    
    subgraph "Constraint Sets"
        VIEW["View-like ops<br/>x[i] = 0"]
        INPLACE["Inplace ops<br/>x[child] = x[parent]"]
        RANDOM["Random ops<br/>x[i] = 0 or 1"]
    end
    
    subgraph "MILP Solver"
        OBJECTIVE["Objective: c = -runtimes<br/>(maximize runtime saved)"]
        MEM_CONSTRAINT["LinearConstraint<br/>A=memory, ub=max_memory"]
        ALL_CONSTRAINTS["constraints: List[LinearConstraint]"]
        BOUNDS["Bounds(0, 1)<br/>integrality=ones"]
        SCIPY["scipy.optimize.milp()"]
    end
    
    subgraph "Output"
        SOLUTION["res.x: np.ndarray<br/>(binary vector)"]
        TENSOR["torch.Tensor<br/>(converted solution)"]
    end
    
    RUNTIME --> OBJECTIVE
    MEMORY --> MEM_CONSTRAINT
    MAX_MEM --> MEM_CONSTRAINT
    
    VIEW --> ALL_CONSTRAINTS
    INPLACE --> ALL_CONSTRAINTS
    RANDOM --> ALL_CONSTRAINTS
    MEM_CONSTRAINT --> ALL_CONSTRAINTS
    
    OBJECTIVE --> SCIPY
    ALL_CONSTRAINTS --> SCIPY
    BOUNDS --> SCIPY
    
    SCIPY --> SOLUTION
    SOLUTION --> TENSOR
```

**Sources:** [xformers/checkpoint.py:386-458]()

### Constraint Implementation

#### View-Like Operations

View operations (e.g., `aten.t.default`, `aten.view`) create tensor views without copying data, so they have negligible memory cost and should always be recomputed:

```python
# From xformers/checkpoint.py:417-420
for i in view_like_ops:
    A = torch.zeros_like(c)
    A[i] = 1
    constraints.append(LinearConstraint(A=A, lb=0, ub=0))  # x[i] = 0
```

#### Inplace Operations

Inplace operations (e.g., `aten.add_`, `aten.relu_`) modify tensors in place. They must be stored/recomputed together with their parent operation:

```python
# From xformers/checkpoint.py:423-435
for op, op_parent in inplace_ops:
    A = torch.zeros_like(c)
    if op != op_parent:
        A[op_parent] = 1
        A[op] = -1
        constraints.append(LinearConstraint(A=A, lb=0, ub=0))  # x[parent] = x[child]
    else:
        # First inplace op - always store it
        A[op] = 1
        constraints.append(LinearConstraint(A=A, lb=1, ub=1))  # x[op] = 1
```

#### Random Operations

Operations with non-deterministic behavior (e.g., `aten.dropout`) are typically recomputed to avoid storing random state. However, they may need to be stored when specific criteria are met (controlled by `force_store_random`):

```python
# From xformers/checkpoint.py:438-444
for i in random_ops:
    A = torch.zeros_like(c)
    A[i] = 1
    val = int(force_store_random)
    constraints.append(LinearConstraint(A=A, lb=val, ub=val))
```

**Sources:** [xformers/checkpoint.py:417-444]()

### Last Operation Optimization

The last non-view, non-inplace operation is always stored as the output of the checkpoint block, so its memory cost is set to zero to avoid double-counting:

```python
# From xformers/checkpoint.py:360-367
last_op = len(ops) - 1
skip_ops_ = set(view_like_ops) | set([x[0] for x in inplace_ops])
for op in reversed(skip_ops):
    if op == last_op:
        last_op -= 1

memory[last_op] = 0
```

**Sources:** [xformers/checkpoint.py:358-367]()

---

## Policy Representation

### _OptimalPolicy Class

The optimization result is wrapped in an `_OptimalPolicy` callable object that implements the policy function interface:

```mermaid
graph LR
    subgraph "_OptimalPolicy"
        INIT["__init__(optim_output)"]
        COUNTER["counter: int = 0"]
        OUTPUT["optim_output: List[float]"]
        CALL["__call__(ctx, func, *args, **kwargs)"]
    end
    
    subgraph "Policy Evaluation"
        CHECK_SKIP["if func in OPS_TO_ALWAYS_SKIP"]
        RETURN_FALSE["return False<br/>(recompute)"]
        INCREMENT["count = counter<br/>counter += 1"]
        LOOKUP["optim_output[count]"]
        RETURN_RESULT["return result == 1<br/>(1=store, 0=recompute)"]
    end
    
    CALL --> CHECK_SKIP
    CHECK_SKIP -->|yes| RETURN_FALSE
    CHECK_SKIP -->|no| INCREMENT
    INCREMENT --> LOOKUP
    LOOKUP --> RETURN_RESULT
    
    COUNTER -.-> INCREMENT
    OUTPUT -.-> LOOKUP
```

**Sources:** [xformers/checkpoint.py:461-472]()

### Policy Function Interface

Policy functions match the signature expected by PyTorch's selective checkpointing:

```python
def policy_fn(ctx, func, *args, **kwargs) -> bool:
    """
    Args:
        ctx: Context (unused in _OptimalPolicy)
        func: The operation being evaluated (e.g., torch.ops.aten.mm.default)
        *args, **kwargs: Operation arguments
    
    Returns:
        True: Store operation output in memory
        False: Recompute operation during backward pass
    """
```

**Sources:** [xformers/checkpoint.py:461-472]()

---

## API and Usage

### get_optimal_checkpoint_policy()

The main API function for generating optimal policies:

```python
def get_optimal_checkpoint_policy(
    function,           # Function to optimize (usually model forward pass)
    *args,             # Arguments to pass to function
    memory_budget: float  # Float between 0 and 1
) -> Callable
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `function` | `Callable` | The function to optimize, typically a model's forward pass |
| `*args` | `Any` | Arguments to pass to `function` during profiling |
| `memory_budget` | `float` | Fraction of total memory to use (0.0 = recompute all, 1.0 = store all) |

**Sources:** [xformers/checkpoint.py:309-383]()

### Usage Example

```python
# From tests/test_checkpoint.py:308-311
policy_fn = get_optimal_checkpoint_policy(
    modules[0], 
    inputs, 
    memory_budget=0.3
)

# Use with checkpoint()
out = checkpoint(module, x, policy_fn=policy_fn)
```

**Sources:** [tests/test_checkpoint.py:308-311](), [xformers/checkpoint.py:175-206]()

---

## Integration with Checkpointing System

### SelectiveCheckpointWrapper Integration

The `SelectiveCheckpointWrapper` can automatically generate and cache optimal policies during the first forward pass.

```mermaid
graph TB
    subgraph "SelectiveCheckpointWrapper"
        INIT["__init__(mod, memory_budget, policy_fn)"]
        FORWARD["forward(*args, **kwargs)"]
        GET_POLICY["get_policy_fn(*args, **kwargs)"]
        INTERNAL["_get_policy_fn(*args, **kwargs)"]
    end
    
    subgraph "First Forward Pass"
        CHECK["if policy_fn is None"]
        FORK["torch.random.fork_rng()"]
        GENERATE["get_optimal_checkpoint_policy()<br/>with memory_budget"]
        BROADCAST["Broadcast to all GPUs<br/>(if distributed)"]
        CACHE["Cache policy_fn"]
    end
    
    subgraph "Subsequent Passes"
        USE_CACHED["Use cached policy_fn"]
    end
    
    subgraph "Execution"
        CHECKPOINT["checkpoint()<br/>with policy_fn"]
        MODULE["_checkpoint_wrapped_module"]
    end
    
    FORWARD --> GET_POLICY
    GET_POLICY --> CHECK
    
    CHECK -->|first call| INTERNAL
    INTERNAL --> FORK
    FORK --> GENERATE
    GENERATE --> BROADCAST
    BROADCAST --> CACHE
    CACHE --> CHECKPOINT
    
    CHECK -->|subsequent| USE_CACHED
    USE_CACHED --> CHECKPOINT
    
    CHECKPOINT --> MODULE
```

**Sources:** [xformers/checkpoint.py:475-524]()

### Policy Consistency in Distributed Training

When using `SelectiveCheckpointWrapper` in distributed training, the policy is broadcasted from rank 0 to ensure all GPUs use the same policy:

```python
# From xformers/checkpoint.py:504-512
if (torch.distributed.is_available() and 
    torch.distributed.is_initialized() and 
    torch.distributed.get_world_size() > 1):
    objects = [policy_fn]
    torch.distributed.broadcast_object_list(objects, src=0)
    policy_fn = objects[0]
```

**Sources:** [xformers/checkpoint.py:504-512]()

### Ignored Operations

Certain operations are always recomputed regardless of the policy:

```python
# From xformers/checkpoint.py:62-67
_additional_ignored_ops = {
    torch.ops.aten.lift_fresh.default,
    torch.ops.profiler._record_function_exit._RecordFunction,
    torch.ops.aten.clone.default,
}
OPS_TO_ALWAYS_SKIP = _ignored_ops | _additional_ignored_ops
```

**Sources:** [xformers/checkpoint.py:62-67](), [xformers/checkpoint.py:341](), [xformers/checkpoint.py:468-469]()

---

## Performance Considerations

### Profiling Overhead

The profiling phase has significant overhead because it executes the function with tracing and runs each operation multiple times (default 10) for accurate timing. This overhead is amortized across training since the policy is computed once and reused.

**Sources:** [xformers/checkpoint.py:210-212](), [xformers/checkpoint.py:259-264]()

### Optimization Time

The MILP solver time depends on the number of operations and constraint complexity. Typical solve times are under 1 second for models with hundreds of operations.

**Sources:** [xformers/checkpoint.py:447-456]()

---

## Dependencies and Requirements

### SciPy Requirement

The MILP optimization requires `scipy` 1.9.0+:

```python
# From xformers/checkpoint.py:23-29
_scipy_is_available = False
try:
    from scipy.optimize import Bounds, LinearConstraint, milp
    _scipy_is_available = True
except ImportError:
    _scipy_is_available = False
```

**Sources:** [xformers/checkpoint.py:23-29](), [xformers/checkpoint.py:328-332]()

### PyTorch Version Requirements

The checkpointing system requires PyTorch >= 2.2 for `_CachedTorchDispatchMode` and `_CachingTorchDispatchMode`.

**Sources:** [xformers/checkpoint.py:32-49]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build-cuda/action.yml](.github/actions/setup-build-cuda/action.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/win-build.yml](.github/workflows/win-build.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [xformers/_cpp_lib.py](xformers/_cpp_lib.py)
- [xformers/ops/fmha/flash.py](xformers/ops/fmha/flash.py)
- [xformers/ops/fmha/flash3.py](xformers/ops/fmha/flash3.py)
- [xformers/ops/fmha/torch_attention_compat.py](xformers/ops/fmha/torch_attention_compat.py)

</details>



This page documents the methods for installing xFormers and the technical details of the build system. xFormers supports installation via pre-built binary wheels and compilation from source. The build system handles CUDA/ROCm toolkit detection, third-party dependency integration (Flash-Attention, CUTLASS), and cross-platform compilation.

Related pages:
- [Platform Support](#6.1): Detailed platform compatibility matrix including CUDA 12.6-13.0 and ROCm 7.0-7.1.
- [Build System](#6.2): Internal build system architecture, `setup.py` extension building, and `ccache` integration.
- [Package Distribution](#6.3): Distribution channels, PyTorch S3 buckets, and wheel versioning.

## Installation Methods

xFormers provides two primary installation methods: pre-built binary wheels and source compilation. Pre-built wheels are the recommended approach for most users. Source builds are required when using custom PyTorch versions or when pre-built wheels are unavailable for your platform.

### Pre-built Binary Wheels

Binary wheels are distributed through PyTorch's S3 buckets and PyPI. These wheels are built for specific CUDA/ROCm versions to ensure maximum performance.

**PyTorch S3 Distribution:**
```bash
# [linux & win] cuda 12.6 version
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu126

# [linux & win] cuda 12.8 version
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu128

# [linux & win] cuda 13.0 version
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu130

# [linux only] (EXPERIMENTAL) rocm 7.1 version
pip3 install -U xformers --index-url https://download.pytorch.org/whl/rocm7.1
```

**PyPI Distribution:**
```bash
# Latest stable release
pip install xformers

# Development builds (pre-release)
pip install --pre -U xformers
```

Sources: [README.md:28-46](), [.github/workflows/wheels.yml:36-37](), [.github/workflows/wheels.yml:101-105]()

### Building from Source

Source installation is required for custom PyTorch versions (including nightly-releases) or unsupported hardware configurations.

**Prerequisites:**
```bash
# PyTorch must be installed first (>= 2.10)
pip install torch>=2.10

# Ninja accelerates compilation (optional but recommended)
pip install ninja
```

**Installation Command:**
```bash
# Set TORCH_CUDA_ARCH_LIST if building for different GPU types
export TORCH_CUDA_ARCH_LIST="7.0;7.5;8.0;8.6;9.0"
pip install -v --no-build-isolation -U git+https://github.com/facebookresearch/xformers.git@main#egg=xformers
```

The `--no-build-isolation` flag is required to ensure the build uses the existing PyTorch installation rather than creating a new environment.

Sources: [README.md:48-57](), [requirements.txt:3-3](), [pyproject.toml:3-3]()

### Verification

After installation, verify the build and check available kernels with:
```bash
python -m xformers.info
```
This command provides information on the installation, including which kernels (Flash Attention, CUTLASS, etc.) were successfully built and are available for the current hardware.

Sources: [README.md:72-78](), [.github/workflows/win-build.yml:90-93]()

## Build System Overview

The xFormers build system is implemented in `setup.py` and orchestrates the compilation of C++/CUDA/HIP extensions. It handles platform-specific flags, detects toolkits (CUDA/ROCm), and manages third-party submodules like CUTLASS.

**Build System Architecture:**

```mermaid
graph TB
    subgraph "Entry Points"
        PIP["pip install"]
        SETUP["setup.py"]
    end

    subgraph "Detection Logic"
        CUDA_DET["get_cuda_version()<br/>[setup.py:83-94]"]
        HIP_DET["get_hip_version()<br/>[setup.py:96-111]"]
    end

    subgraph "Extension Management"
        GET_EXT["get_extensions()<br/>[setup.py:118-510]"]
        FA3_EXT["get_flash_attention3_extensions()<br/>[setup.py:168-255]"]
    end

    subgraph "Compiled Entities"
        C_EXT["xformers._C<br/>(Main C++ Extension)"]
        FA3_LIB["xformers.ops.fmha.flash3<br/>(Flash Attention 3)"]
    end

    PIP --> SETUP
    SETUP --> GET_EXT
    GET_EXT --> CUDA_DET
    GET_EXT --> HIP_DET
    GET_EXT --> FA3_EXT
    GET_EXT --> C_EXT
    FA3_EXT --> FA3_LIB
```

Sources: [setup.py:83-111](), [setup.py:118-510](), [setup.py:168-255]()

### Key Build Components

| Component | Purpose | Source |
|-----------|---------|--------|
| `get_extensions` | Main logic for collecting sources and defining `CppExtension`/`CUDAExtension` | [setup.py:118-510]() |
| `get_cuda_version` | Detects the bare metal CUDA version using `nvcc -V` | [setup.py:83-94]() |
| `get_hip_version` | Detects ROCm/HIP version using `hipcc --version` | [setup.py:96-111]() |
| `BuildExtension` | PyTorch utility used to compile the defined extensions | [setup.py:24-29]() |
| `FLASH_ATTN` | Submodule integration for Flash Attention v2/v3 | [setup.py:168-255]() |

Sources: [setup.py:83-510]()

## Compilation Process

The compilation process is highly dependent on the target platform (Linux/Windows) and the available accelerator (CUDA/ROCm).

**Compilation Flow:**

```mermaid
graph TD
    START["Start Build"] --> ENV_CHECK["Check Environment Variables<br/>(FORCE_CUDA, TORCH_CUDA_ARCH_LIST)"]
    ENV_CHECK --> TOOLKIT_DET["Detect Toolkit<br/>(CUDA_HOME or ROCM_HOME)"]
    
    TOOLKIT_DET -- "CUDA" --> NVCC_FLAGS["Set NVCC Flags<br/>(--use_fast_math, -std=c++17)"]
    TOOLKIT_DET -- "ROCm" --> HIP_FLAGS["Set HIP Flags<br/>(-DCK_TILE_FMHA_FWD_FAST_EXP2)"]
    
    NVCC_FLAGS --> SRC_COLL["Collect Sources<br/>(csrc/**/*.cpp, csrc/**/*.cu)"]
    HIP_FLAGS --> SRC_COLL
    
    SRC_COLL --> COMP_MAIN["Compile xformers._C"]
    SRC_COLL --> COMP_FA3["Compile Flash Attention 3<br/>(if Sm80+)"]
    
    COMP_MAIN --> END["Build Complete"]
    COMP_FA3 --> END
```

Sources: [setup.py:173-205](), [setup.py:459-479](), [setup.py:118-135]()

### Platform-Specific Considerations

*   **Windows**: Requires `DISTUTILS_USE_SDK=1` to prevent MSVC version conflicts. Long path support must be enabled in Git and the OS. [README.md:101-101](), [.github/workflows/win-build.yml:16-16]()
*   **Linux**: Uses `gcc-toolset-11` for older toolkits and `gcc-toolset-13` for CUDA 12.6+ to ensure compatibility. [.github/actions/setup-build-cuda/action.yml:88-102]()
*   **ROCm**: Requires `ROCM_PATH` to be set. Sources are often renamed from `.cpp` to `.cu` during the build process to satisfy HIP requirements. [setup.py:113-116](), [setup.py:441-446]()

### Build Environment Configuration

The build can be customized using several environment variables:

| Variable | Description |
|----------|-------------|
| `TORCH_CUDA_ARCH_LIST` | Specifies which GPU architectures to compile for (e.g., "8.0;9.0"). |
| `XFORMERS_BUILD_TYPE` | Controls optimization/debug level (`Release`, `RelWithDebInfo`, `Debug`). |
| `MAX_JOBS` | Limits the number of parallel compilation jobs to prevent OOM. |
| `NVCC_FLAGS` | Passes extra arguments directly to the `nvcc` compiler. |

Sources: [setup.py:40-54](), [README.md:99-100](), [.github/workflows/win-build.yml:13-17]()

For detailed technical specifications of the build process, see [Build System](#6.2).

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build-cuda/action.yml](.github/actions/setup-build-cuda/action.yml)
- [.github/workflows/rocm_build.yml](.github/workflows/rocm_build.yml)
- [.github/workflows/rocm_ci.yml](.github/workflows/rocm_ci.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/wheels_build.yml](.github/workflows/wheels_build.yml)
- [.github/workflows/win-build.yml](.github/workflows/win-build.yml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page documents the platforms, hardware architectures, and software dependencies supported by xFormers. For information about the build system and compilation process, see [Build System](#6.2). For distribution channels and installation methods, see [Package Distribution](#6.3).

---

## Supported Platforms

xFormers builds and distributes binary wheels for **Linux** and **Windows** operating systems. macOS is not officially supported due to lack of CUDA/ROCm support.

### Operating System Details

| Platform | Container/Environment | Notes |
|----------|----------------------|-------|
| Linux | `manylinux_2_28_x86_64` | Primary development and distribution platform |
| Windows | Windows Server with MSVC | Requires CUDA ≥ 12.4 [.github/workflows/wheels.yml:44-46]() |
| macOS | Not supported | No GPU acceleration available |

**Sources:** [.github/workflows/wheels.yml:40-67](), [.github/workflows/wheels_build.yml:50]()

---

## Python Version Support

xFormers uses **Python-version agnostic wheels**, meaning a single wheel can be used across multiple Python versions (typically 3.9 through 3.12+). All standard wheels are built using **Python 3.10**.

### Python Version Matrix

```mermaid
graph LR
    WHEEL["xformers wheel<br/>(built with py3.10)"]
    PY39["Python 3.9"]
    PY310["Python 3.10"]
    PY311["Python 3.11"]
    PY312["Python 3.12"]
    
    WHEEL --> PY39
    WHEEL --> PY310
    WHEEL --> PY311
    WHEEL --> PY312
```

**Sources:** [.github/workflows/wheels.yml:32-33](), [pyproject.toml:7]()

---

## PyTorch Version Requirements

xFormers requires **PyTorch ≥ 2.10** as specified in the project requirements. The project has migrated to modern PyTorch APIs to ensure forward compatibility.

### PyTorch Compatibility

| xFormers Version | PyTorch Version | Notes |
|-----------------|----------------|-------|
| Latest | ≥ 2.10 | Required for core features [requirements.txt:3]() |

The default CUDA version for PyTorch is **12.8** since PyTorch 2.9.0 [.github/actions/setup-build-cuda/action.yml:27]().

**Sources:** [requirements.txt:3](), [.github/actions/setup-build-cuda/action.yml:27](), [pyproject.toml:3]()

---

## CUDA Support

xFormers supports multiple CUDA toolkit versions with pre-built wheels distributed via PyTorch S3 and PyPI.

### CUDA Version Platform Support Matrix

```mermaid
graph TB
    subgraph "CUDA Versions"
        CU130["CUDA 13.0.1<br/>cu130"]
        CU128["CUDA 12.8.1<br/>cu128"]
        CU126["CUDA 12.6 → 12.8.1<br/>cu126"]
    end
    
    subgraph "Distribution Channels"
        PYPI["PyPI<br/>(cu128 only)"]
        S3_130["s3://pytorch/whl/cu130/"]
        S3_128["s3://pytorch/whl/cu128/"]
        S3_126["s3://pytorch/whl/cu126/"]
    end
    
    subgraph "Platform Support"
        LINUX["Linux<br/>(all versions)"]
        WINDOWS["Windows<br/>(≥ cu124)"]
    end
    
    CU130 --> S3_130
    CU128 --> PYPI
    CU128 --> S3_128
    CU126 --> S3_126
    
    CU130 --> LINUX
    CU130 --> WINDOWS
    CU128 --> LINUX
    CU128 --> WINDOWS
    CU126 --> LINUX
```

### CUDA Version Details

| CUDA Version | Full Version | Install Script | Linux GCC | Windows Support |
|-------------|--------------|----------------|-----------|-----------------|
| cu130 | 13.0.1 | `cuda_13.0.1_580.82.07_linux.run` | GCC 13 | ✅ |
| cu128 | 12.8.1 | `cuda_12.8.1_570.124.06_linux.run` | GCC 13 | ✅ |
| cu126 | 12.8.1* | `cuda_12.8.1_570.124.06_linux.run` | GCC 13 | ✅ |

\* Note: CUDA 12.6 wheels are built with nvcc 12.8 on Linux to avoid segmentation faults in Flash-Attention 3 builds [.github/actions/setup-build-cuda/action.yml:33-34]().

**Sources:** [.github/workflows/wheels.yml:36](), [.github/actions/setup-build-cuda/action.yml:29-35](), [.github/workflows/wheels.yml:44-46]()

---

## ROCm Support

xFormers provides **experimental** support for AMD GPUs via ROCm on Linux only.

### ROCm Version Support

```mermaid
graph TB
    subgraph "ROCm Versions"
        R71["ROCm 7.1.0<br/>rocm7.1"]
        R70["ROCm 7.0.3<br/>rocm7.0"]
    end
    
    subgraph "Distribution"
        S3_R71["s3://pytorch/whl/rocm7.1/"]
    end
    
    subgraph "AMD GPUs"
        MI300["MI300<br/>gfx942"]
        MI200["MI200<br/>gfx90a"]
    end
    
    R71 --> S3_R71
    
    R71 --> MI300
    R71 --> MI200
    R70 --> MI300
    R70 --> MI200
```

### ROCm Configuration

| ROCm Version | Full Version | HIP Architectures | Linux GCC | Distribution |
|-------------|--------------|-------------------|-----------|--------------|
| rocm7.1 | 7.1.0 | gfx90a, gfx942 | GCC 11 | S3 |
| rocm7.0 | 7.0.3 | gfx90a, gfx942 | GCC 11 | S3 |

ROCm builds use `MAX_JOBS=16` for compilation on specific runners to manage build time and memory [.github/actions/setup-build-cuda/action.yml:146]().

**Sources:** [.github/workflows/wheels.yml:37](), [.github/workflows/wheels_build.yml:34](), [.github/workflows/rocm_build.yml:27](), [.github/actions/setup-build-cuda/action.yml:36-42]()

---

## GPU Architecture Support

xFormers compiles kernels for specific GPU compute capabilities. The supported architectures depend on the CUDA/ROCm version.

### NVIDIA GPU Architectures

```mermaid
graph TB
    subgraph "Base Support"
        SM75["SM 7.5<br/>Turing<br/>T4, GTX 16xx"]
        SM80["SM 8.0<br/>Ampere<br/>A100, A10"]
    end
    
    subgraph "CUDA ≥ 12.0"
        SM90A["SM 9.0a<br/>Hopper<br/>H100"]
    end
    
    subgraph "CUDA ≥ 13.0"
        SM100A["SM 10.0a<br/>Blackwell<br/>B100"]
        SM103A["SM 10.3a"]
        SM110A["SM 11.0a"]
        SM120A["SM 12.0a"]
        SM121A["SM 12.1a"]
    end
    
    BASE_LIST["TORCH_CUDA_ARCH_LIST<br/>7.5 8.0+PTX"]
    CU12_LIST["+ 8.0 9.0a"]
    CU13_LIST["+ 8.0 9.0a 10.0a<br/>10.3a 11.0a<br/>12.0a 12.1a"]
    
    BASE_LIST --> SM75
    BASE_LIST --> SM80
    CU12_LIST --> SM90A
    CU13_LIST --> SM100A
    CU13_LIST --> SM103A
    CU13_LIST --> SM110A
    CU13_LIST --> SM120A
    CU13_LIST --> SM121A
```

### Architecture Support Matrix

| Compute Capability | Architecture | Example GPUs | CUDA Requirement | Status |
|-------------------|--------------|--------------|------------------|--------|
| SM 7.5 | Turing | T4, GTX 1660 Ti | ≥ 11.8 | ✅ Supported |
| SM 8.0 | Ampere | A100, A10, RTX 3090 | ≥ 11.8 | ✅ Supported |
| SM 9.0a | Hopper | H100 | ≥ 12.0 | ✅ Supported |
| SM 10.0a | Blackwell | B100 | ≥ 13.0 | ✅ Supported |

**Note:** The `+PTX` suffix ensures forward compatibility with newer architectures [.github/workflows/wheels_build.yml:33]().

### AMD GPU Architectures

| HIP Architecture | GPU Series | Example GPUs | ROCm Requirement |
|------------------|------------|--------------|------------------|
| gfx90a | MI200 | MI210, MI250 | ≥ 6.0 |
| gfx942 | MI300 | MI300A, MI300X | ≥ 6.0 |

**Sources:** [.github/workflows/wheels_build.yml:33-34](), [.github/workflows/wheels_build.yml:56-62](), [README.md:99]()

---

## Compiler Requirements

### Linux Compiler Versions

```mermaid
graph TB
    subgraph "CUDA ≤ 12.4"
        CU124["CUDA ≤ 12.4<br/>cu118, cu124"]
        GCC11_CUDA["GCC 11<br/>gcc-toolset-11"]
    end
    
    subgraph "CUDA ≥ 12.6"
        CU126["CUDA ≥ 12.6<br/>cu126, cu128, cu130"]
        GCC13_CUDA["GCC 13<br/>gcc-toolset-13"]
    end
    
    subgraph "ROCm"
        ROCM_ALL["All ROCm Versions"]
        GCC11_ROCM["GCC 11<br/>gcc-toolset-11"]
    end
    
    CU124 --> GCC11_CUDA
    CU126 --> GCC13_CUDA
    ROCM_ALL --> GCC11_ROCM
```

### Compiler Version Matrix

| Toolkit | Version Range | Compiler | Toolset Package |
|---------|--------------|----------|----------------|
| CUDA | 11.8 - 12.4 | GCC 11 | `gcc-toolset-11` |
| CUDA | 12.6 - 13.0 | GCC 13 | `gcc-toolset-13` |
| ROCm | 6.0 - 7.1 | GCC 11 | `gcc-toolset-11` |
| Windows | All | MSVC | Visual Studio |

The NVCC flag `-allow-unsupported-compiler` is set for compatibility in certain environments [.github/actions/setup-build-cuda/action.yml:149]().

**Sources:** [.github/actions/setup-build-cuda/action.yml:88-102](), [.github/workflows/win-build.yml:77-79]()

---

## Build Configuration Environment Variables

### Key Build Variables

| Variable | Description | Example Value | Set In |
|----------|-------------|---------------|--------|
| `TORCH_CUDA_ARCH_LIST` | Target GPU architectures | `"7.5 8.0+PTX"` | [.github/workflows/wheels_build.yml:33]() |
| `HIP_ARCHITECTURES` | Target AMD GPU architectures | `"gfx90a gfx942"` | [.github/workflows/wheels_build.yml:34]() |
| `MAX_JOBS` | Parallel compilation jobs | `2` (Linux), `6` (Windows) | [.github/workflows/win-build.yml:15]() |
| `FORCE_CUDA` | Force CUDA build | `1` | [.github/workflows/win-build.yml:14]() |
| `XFORMERS_BUILD_TYPE` | CMake build type | `Release` | [.github/workflows/wheels_build.yml:37]() |
| `NVCC_FLAGS` | Additional nvcc flags | `-allow-unsupported-compiler` | [.github/actions/setup-build-cuda/action.yml:149]() |
| `CUDA_HOME` | CUDA installation path | `/usr/local/cuda` | [.github/actions/setup-build-cuda/action.yml:119]() |
| `ROCM_PATH` | ROCm installation path | `/opt/rocm` | [.github/actions/setup-build-cuda/action.yml:144]() |

### Platform Detection Flow

```mermaid
graph TB
    START["Build Process Starts"]
    DETECT_OS["Detect OS<br/>(Linux/Windows)"]
    DETECT_TOOLKIT["Detect Toolkit Type<br/>(CUDA/ROCm)"]
    DETECT_VERSION["Detect Toolkit Version<br/>(cu126/cu128/rocm7.1)"]
    
    SET_COMPILER["Set Compiler<br/>(GCC 11/13 or MSVC)"]
    SET_ARCH["Set TORCH_CUDA_ARCH_LIST<br/>or HIP_ARCHITECTURES"]
    SET_ENV["Set Environment Variables<br/>(CUDA_HOME, MAX_JOBS, etc)"]
    
    CONFIGURE["Configure Build<br/>(setup.py)"]
    
    START --> DETECT_OS
    DETECT_OS --> DETECT_TOOLKIT
    DETECT_TOOLKIT --> DETECT_VERSION
    DETECT_VERSION --> SET_COMPILER
    SET_COMPILER --> SET_ARCH
    SET_ARCH --> SET_ENV
    SET_ENV --> CONFIGURE
```

**Sources:** [.github/workflows/wheels_build.yml:31-39](), [.github/actions/setup-build-cuda/action.yml:19-50]()

---

## Installation Testing

After installation, verify platform support with:

```bash
python -m xformers.info
```

This command provides detailed information on the installation, including which kernels are built and available for the current hardware.

**Sources:** [README.md:74-78](), [.github/workflows/win-build.yml:90-93]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build-cuda/action.yml](.github/actions/setup-build-cuda/action.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [xformers/_cpp_lib.py](xformers/_cpp_lib.py)
- [xformers/csrc/nvcc_info.cu](xformers/csrc/nvcc_info.cu)
- [xformers/csrc/pt_stable_utils.h](xformers/csrc/pt_stable_utils.h)
- [xformers/ops/fmha/flash.py](xformers/ops/fmha/flash.py)
- [xformers/ops/fmha/flash3.py](xformers/ops/fmha/flash3.py)
- [xformers/ops/fmha/torch_attention_compat.py](xformers/ops/fmha/torch_attention_compat.py)

</details>



## Purpose and Scope

This document covers the xFormers build system, which compiles C++/CUDA/HIP extensions from source using PyTorch's extension building infrastructure. It describes the build process orchestrated by `setup.py`, compiler flags and configuration, integration with third-party libraries (CUTLASS, Flash Attention), and build caching mechanisms via `ccache`.

The build system is designed to support a wide range of GPU architectures (from Pascal to Blackwell/Hopper) and platforms (Linux, Windows) while maintaining compatibility with multiple PyTorch versions via the Stable ABI.

---

## Build Architecture Overview

The xFormers build system is implemented in `setup.py` and uses PyTorch's `BuildExtension` system to compile native extensions. The build process detects the available GPU toolkit (CUDA or ROCm), configures compiler flags, integrates third-party libraries, and produces binary extensions.

**Build Architecture Diagram**

```mermaid
graph TB
    setup["setup.py"]
    get_extensions["get_extensions()"]
    
    subgraph Detection["Platform Detection"]
        cuda_detect["get_cuda_version()"]
        hip_detect["get_hip_version()"]
        torch_check["torch.cuda.is_available()"]
    end
    
    subgraph Extensions["Extension Configuration"]
        main_ext["xformers._C<br/>CUDAExtension/CppExtension"]
    end
    
    subgraph Sources["Source Files"]
        cpp_src["xformers/csrc/**/*.cpp"]
        cuda_src["xformers/csrc/**/*.cu"]
        hip_src["xformers/csrc/attention/hip_*/**/*.cpp"]
    end
    
    subgraph ThirdParty["Third-Party Libraries"]
        cutlass["third_party/cutlass/include"]
        mslk["mslk (external)"]
    end
    
    subgraph Compilation["Compilation"]
        nvcc["nvcc + ccache"]
        hipcc["hipcc"]
        build_ext["BuildExtensionWithExtraFiles"]
    end
    
    subgraph Output["Build Output"]
        c_so["xformers/_C.so"]
        metadata["cpp_lib.json<br/>version.py"]
    end
    
    setup --> get_extensions
    get_extensions --> cuda_detect
    get_extensions --> hip_detect
    get_extensions --> torch_check
    
    cuda_detect --> main_ext
    hip_detect --> main_ext
    
    main_ext --> cpp_src
    main_ext --> cuda_src
    main_ext --> hip_src
    
    main_ext --> cutlass
    
    main_ext --> build_ext
    
    build_ext --> nvcc
    build_ext --> hipcc
    
    nvcc --> c_so
    hipcc --> c_so
    
    build_ext --> metadata
```

**Sources:** [setup.py:118-136](), [setup.py:173-211](), [setup.py:529-614]()

---

## Extension Building Process

The `get_extensions()` function orchestrates the extension building process by detecting the platform, collecting source files, and configuring include paths.

### Main Extension (xformers._C)

The primary extension `xformers._C` contains all core operators. The build system dynamically selects between `CUDAExtension` and `CppExtension` based on hardware availability or environment variables like `FORCE_CUDA` [setup.py:173-183]().

**Extension Building Flow**

```mermaid
graph TB
    get_ext["get_extensions()"]
    
    subgraph SourceCollection["Source Collection"]
        glob_cpp["glob.glob('xformers/csrc/**/*.cpp')"]
        glob_cuda["glob.glob('xformers/csrc/**/*.cu')"]
        filter_hip["Filter HIP generated files"]
        filter_selective["XFORMERS_SELECTIVE_BUILD filter"]
    end
    
    subgraph ExtensionType["Extension Type Selection"]
        check_cuda{"CUDA_HOME<br/>or FORCE_CUDA<br/>or ARCH_LIST?"}
        cpp_ext["CppExtension"]
        cuda_ext["CUDAExtension"]
    end
    
    subgraph Includes["Include Directories"]
        xformers_csrc["xformers/csrc"]
        cutlass_inc["third_party/cutlass/include"]
        cutlass_util["third_party/cutlass/tools/util/include"]
    end
    
    get_ext --> glob_cpp
    get_ext --> glob_cuda
    glob_cpp --> filter_hip
    glob_cuda --> filter_hip
    filter_hip --> filter_selective
    
    filter_selective --> check_cuda
    
    check_cuda -->|Yes| cuda_ext
    check_cuda -->|No| cpp_ext
    
    cuda_ext --> xformers_csrc
    cuda_ext --> cutlass_inc
    cuda_ext --> cutlass_util
```

**Sources:** [setup.py:118-153](), [setup.py:182-193]()

### Selective Build

The `XFORMERS_SELECTIVE_BUILD` environment variable enables building only specific components to reduce compilation time [setup.py:137-139]().

```python
if "XFORMERS_SELECTIVE_BUILD" in os.environ:
    pattern = os.environ["XFORMERS_SELECTIVE_BUILD"]
    source_cuda = [f for f in source_cuda if pattern in str(f)]
```

---

## Compilation Options and Flags

### Build Types

The `XFORMERS_BUILD_TYPE` environment variable controls debug information generation [setup.py:40-54]().

| Build Type | Value | NVCC Flags |
|------------|-------|------------|
| RelWithDebInfo | `"RelWithDebInfo"` (default) | `--generate-line-info` (except CUDA 12.1) |
| Release | `"Release"` | None |
| Debug | `"Debug"` | `--device-debug` |

### CUDA Compilation Flags

Core NVCC flags include optimization and language standard settings [setup.py:194-202]():

```python
nvcc_flags = [
    "-DHAS_PYTORCH",
    "--use_fast_math",
    "-U__CUDA_NO_HALF_OPERATORS__",
    "-U__CUDA_NO_HALF_CONVERSIONS__",
    "--extended-lambda",
    "-D_ENABLE_EXTENDED_ALIGNED_STORAGE",
    "-std=c++17",
]
```

If CUDA version is 11.2 or higher, the build uses 4 threads for parallel compilation to speed up `nvcc` [setup.py:206-211]().

### Environment Variables

| Variable | Purpose |
|----------|---------|
| `TORCH_CUDA_ARCH_LIST` | Specifies target GPU architectures (e.g., `"8.0;8.6+PTX"`) [setup.py:180]() |
| `NVCC_FLAGS` | Appends custom flags to the `nvcc` command line [setup.py:205]() |
| `MAX_JOBS` | Limits parallelism to prevent OOM during build [README.md:100]() |
| `XFORMERS_ENABLE_DEBUG_ASSERTIONS` | Controls `-DNDEBUG` flag [setup.py:203-204]() |

---

## Build Caching and CI Integration

The build system is designed to work with `ccache` in CI environments to significantly reduce rebuild times.

**ccache Integration in CI**

```mermaid
graph LR
    subgraph CI_Setup["CI Environment"]
        toolkit["setup-build-cuda action"]
        gcc["Install GCC 11/13"]
    end
    
    subgraph Cache_Mechanism["Caching"]
        ccache["ccache wrapper"]
        nvcc_flags["NVCC_FLAGS=-allow-unsupported-compiler"]
    end
    
    subgraph Execution["Build Execution"]
        pip["pip install -v --no-build-isolation"]
    end
    
    toolkit --> gcc
    gcc --> ccache
    ccache --> nvcc_flags
    nvcc_flags --> pip
```

**Sources:** [.github/actions/setup-build-cuda/action.yml:88-151](), [README.md:51-55]()

### Host Compiler Compatibility

The CI environment automatically selects appropriate GCC versions based on the CUDA version:
- **GCC 11** for CUDA 11.8 / 12.4 [.github/actions/setup-build-cuda/action.yml:88-94]()
- **GCC 13** for CUDA 12.6+ [.github/actions/setup-build-cuda/action.yml:96-102]()

---

## Versioning and Metadata

The build system generates versioning information dynamically.

1. **Local Versioning**: If building from a git repo, a suffix containing the git hash and date is appended [setup.py:63-71]().
2. **Metadata Generation**: A `version.py` file is generated containing the `__version__` and optional `git_tag` [setup.py:74-81]().
3. **Runtime Validation**: At runtime, `xformers._cpp_lib` validates that the loaded C++ extension matches the Python version and PyTorch version it was built against [xformers/_cpp_lib.py:63-80]().

### Runtime Info Utility
Users can verify their build and available kernels using:
```bash
python -m xformers.info
```
**Sources:** [README.md:77](), [xformers/_cpp_lib.py:126-133]()

---

## ROCm/HIP Build Support

For AMD hardware, the build system uses `hipcc`.

- **Detection**: Triggered if `ROCM_HOME` is set or via HIP version detection [setup.py:96-110]().
- **Source Transformation**: Uses `rename_cpp_cu` to copy `.cpp` files to `.cu` for the HIP compiler [setup.py:113-116]().
- **Platform Flags**: Uses architecture-specific flags (e.g., `gfx90a`) passed via `HIP_ARCHITECTURES` [setup.py:427]().

**Sources:** [setup.py:96-116](), [setup.py:124-135]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gh-pages.yml](.github/workflows/gh-pages.yml)
- [.github/workflows/rocm_build.yml](.github/workflows/rocm_build.yml)
- [.github/workflows/rocm_ci.yml](.github/workflows/rocm_ci.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/wheels_build.yml](.github/workflows/wheels_build.yml)
- [.github/workflows/wheels_upload_pip.yml](.github/workflows/wheels_upload_pip.yml)
- [.github/workflows/wheels_upload_s3.yml](.github/workflows/wheels_upload_s3.yml)
- [.github/workflows/win-build.yml](.github/workflows/win-build.yml)

</details>



## Purpose and Scope

This document describes how xFormers packages are built and distributed to end users through various channels. It covers the CI/CD pipeline for creating wheels, version management, distribution to PyPI and PyTorch S3 buckets, and installation procedures. For information about the build system itself (compilation, extension building), see [Build System (6.2)]. For platform-specific requirements, see [Platform Support (6.1)].

---

## Distribution Channels

xFormers packages are distributed through multiple channels to support different hardware configurations:

| Channel | URL | Purpose | Versions Available |
|---------|-----|---------|-------------------|
| **PyPI** | `pypi.org/project/xformers` | Default installation channel | Single canonical version (cu128 default) |
| **PyTorch S3** | `download.pytorch.org/whl/{toolkit}/` | Hardware-specific builds | cu126, cu128, cu130, rocm7.1 |

**Sources:** [.github/workflows/wheels.yml:91](), [.github/workflows/wheels.yml:102-105]()

### PyPI Distribution

PyPI hosts a single xFormers wheel per release, filtered to include only the default CUDA version. As of current CI configurations, this default is CUDA 12.8:

```yaml
# Filter applied during upload in .github/workflows/wheels.yml
filter: "*torch2.10.0+cu128*"
```

This means users running `pip install xformers` without specifying an index URL will receive the cu128 build by default.

**Sources:** [.github/workflows/wheels.yml:91]()

### PyTorch S3 Distribution

The S3 buckets contain wheels for all supported CUDA and ROCm versions, organized by toolkit suffix. These are uploaded only for tagged releases:

```
s3://pytorch/whl/
  ├── cu126/xformers-{version}+cu126-*.whl
  ├── cu128/xformers-{version}+cu128-*.whl
  ├── cu130/xformers-{version}+cu130-*.whl
  └── rocm7.1/xformers-{version}+rocm7.1-*.whl
```

**Sources:** [.github/workflows/wheels.yml:96-112](), [.github/workflows/wheels_upload_s3.yml:85-93]()

---

## Build Matrix

The build matrix defines all platform combinations for which wheels are produced.

### Matrix Configuration

The matrix is dynamically generated by the `target_determinator` job in `wheels.yml`.

| Parameter | Values |
|-----------|--------|
| **Python** | `3.10` (all wheels are built with 3.10 but are version agnostic) |
| **CUDA** | `126`, `128`, `130` |
| **ROCm** | `7.1` |
| **PyTorch** | `2.10.0` |
| **OS** | `8-core-ubuntu`, `windows-8-core`, `16-core-ubuntu` (ROCm) |

**Sources:** [.github/workflows/wheels.yml:31-67]()

### Architecture Support

GPU architectures are specified via environment variables during the build process:

| Toolkit | Variable | Architectures |
|---------|----------|---------------|
| **CUDA** | `TORCH_CUDA_ARCH_LIST` | `7.5 8.0+PTX 8.0 9.0a` (Base) + `10.0a 11.0a 12.0a 12.1a` (cu130+) |
| **ROCm** | `HIP_ARCHITECTURES` | `gfx90a gfx942` |

**Sources:** [.github/workflows/wheels_build.yml:33-34](), [.github/workflows/wheels_build.yml:60-62]()

---

## Version Management

xFormers uses a dynamic versioning system that determines the wheel version based on whether the build is a tagged release or a development commit.

### Version Determination Flow

The following diagram illustrates how `compute_wheel_version.py` interacts with the Git state and build environment.

```mermaid
graph TD
    subgraph "Version Computation Script"
        START["compute_wheel_version.py"]
        TAG_CHECK{"git describe --tags --exact-match"}
        REV_COUNT["git rev-list --count HEAD"]
    end

    subgraph "Build Triggers"
        GIT_TAG["Git Tag (v0.0.33)"]
        PUSH_MAIN["Push to main"]
    end

    subgraph "Output Version Strings"
        RELEASE_VER["0.0.33"]
        DEV_VER["0.0.34.dev1234"]
    end

    GIT_TAG --> TAG_CHECK
    PUSH_MAIN --> REV_COUNT
    
    TAG_CHECK -->|"Success"| RELEASE_VER
    REV_COUNT -->|"Count commits"| DEV_VER
    
    RELEASE_VER --> BUILD_ENV["BUILD_VERSION env var"]
    DEV_VER --> BUILD_ENV
```

**Sources:** [.github/compute_wheel_version.py:1-58](), [.github/workflows/wheels_build.yml:100-110]()

### Toolkit Version Suffix

A toolkit suffix is appended to the version to distinguish between different hardware builds. For example, if the toolkit is ROCm 7.1, the version becomes `0.0.33+rocm7.1`.

**Sources:** [.github/workflows/wheels_build.yml:109-110]()

---

## Wheel Build Pipeline

The pipeline is split into a determination phase, a build phase, and an upload phase.

### Build and Upload Workflow

```mermaid
graph TB
    subgraph "CI Entry Point"
        WHEELS_YML[".github/workflows/wheels.yml"]
    end

    subgraph "Build Jobs (wheels_build.yml)"
        LINUX_BUILD["Ubuntu Build Job"]
        WIN_BUILD["Windows Build Job"]
    end

    subgraph "Code Entities"
        SETUP_PY["setup.py"]
        COMPUTE_VER[".github/compute_wheel_version.py"]
        SDIST["setup.py sdist"]
    end

    subgraph "Distribution"
        UPLOAD_PIP[".github/workflows/wheels_upload_pip.yml"]
        UPLOAD_S3[".github/workflows/wheels_upload_s3.yml"]
    end

    WHEELS_YML --> LINUX_BUILD
    WHEELS_YML --> WIN_BUILD
    
    LINUX_BUILD --> COMPUTE_VER
    LINUX_BUILD --> SETUP_PY
    WIN_BUILD --> SETUP_PY

    SETUP_PY -->|"bdist_wheel"| WHL_FILE[".whl artifact"]
    WHL_FILE --> UPLOAD_PIP
    WHL_FILE --> UPLOAD_S3
    
    LINUX_BUILD --> SDIST
    SDIST -->|"sdist"| UPLOAD_PIP
```

**Sources:** [.github/workflows/wheels.yml:71-113](), [.github/workflows/wheels_build.yml:123-134](), [.github/workflows/wheels_upload_pip.yml:85-93]()

### Build Process Steps

1.  **Setup**: The `setup-build-cuda` action installs the necessary toolkits and Python versions. [.github/workflows/wheels_build.yml:79-84]()
2.  **Version Definition**: The version is calculated and written to `version.txt`. [.github/workflows/wheels_build.yml:100-110]()
3.  **Dependency Resolution**: PyTorch is installed from the hardware-specific index URL (e.g., `https://download.pytorch.org/whl/cu130`). [.github/workflows/wheels_build.yml:118-121]()
4.  **Compilation**: `setup.py bdist_wheel` is invoked to compile C++/CUDA extensions and package them. [.github/workflows/wheels_build.yml:123-126]()
5.  **Artifact Storage**: Built wheels are uploaded as GitHub Action artifacts before being moved to distribution channels. [.github/workflows/wheels_build.yml:131-134]()

---

## Platform-Specific Distribution Details

### Windows Builds
Windows builds are triggered on `pull_request` for changes in `csrc` or `setup.py`. They use the `windows-8-core` runner and require `DISTUTILS_USE_SDK: 1` to prevent MSVC version conflicts.
**Sources:** [.github/workflows/win-build.yml:1-33]()

### ROCm Builds
ROCm builds use a specialized `16-core-ubuntu` runner to handle the high memory requirements of the Composable Kernel (CK) compilation. They target specific architectures like `gfx90a` and `gfx942`.
**Sources:** [.github/workflows/wheels.yml:59-65](), [.github/workflows/wheels_build.yml:34-35]()

### Source Distributions (sdist)
A source distribution is created during the PyPI upload process. It requires PyTorch and `packaging` to be installed in the build environment to properly evaluate `setup.py`.
**Sources:** [.github/workflows/wheels_upload_pip.yml:85-93]()

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/benchmarks/benchmark_attn_decoding.py](xformers/benchmarks/benchmark_attn_decoding.py)
- [xformers/benchmarks/benchmark_mem_eff_attention.py](xformers/benchmarks/benchmark_mem_eff_attention.py)
- [xformers/benchmarks/utils.py](xformers/benchmarks/utils.py)
- [xformers/profiler/__init__.py](xformers/profiler/__init__.py)
- [xformers/profiler/api.py](xformers/profiler/api.py)
- [xformers/profiler/device_limits.py](xformers/profiler/device_limits.py)
- [xformers/profiler/find_slowest.py](xformers/profiler/find_slowest.py)
- [xformers/profiler/profile_analyzer.py](xformers/profiler/profile_analyzer.py)
- [xformers/profiler/profiler.py](xformers/profiler/profiler.py)

</details>



xFormers provides a comprehensive performance measurement infrastructure consisting of systematic benchmarking frameworks and advanced profiling utilities. These tools enable developers to evaluate operator performance across different hardware, detect regressions, and analyze runtime behavior for optimization.

The benchmarking framework ([Benchmarking Framework](#7.1)) provides utilities for comparing operator implementations and validating optimizations. The profiling tools ([Profiling Tools](#7.2)) leverage PyTorch's native profiling and Nsight integration to analyze kernel execution, memory usage, and hardware utilization.

## Performance Measurement Architecture

The xFormers performance suite bridges high-level test case definitions with low-level hardware metrics.

### System Overview Diagram

```mermaid
graph TB
    subgraph "Benchmarking Framework"
        BENCH_MAIN["benchmark_main_helper()"]
        BENCH_UTILS["xformers.benchmarks.utils"]
        BENCH_CASES["LLM_CASES / VISION_CASES"]
    end
    
    subgraph "Profiling Infrastructure"
        X_PROF["xformers.profiler.profile"]
        PYT_PROF["PyTorchProfiler"]
        NSYS_PROF["NsightProfiler"]
        MEM_PROF["MemSnapshotsProfiler"]
    end
    
    subgraph "Hardware Metrics"
        DEV_LIM["get_device_limits()"]
        ANALYZER["AnalyzedTrace"]
        HFU_MFU["HFU / MFU Calculation"]
    end
    
    subgraph "Outputs"
        CSV_DATA["CSV Serialization"]
        PLOTS["pretty_plot() / pretty_barplot()"]
        TRACES["Chrome Traces / NVTX"]
    end
    
    BENCH_MAIN --> BENCH_UTILS
    BENCH_UTILS --> BENCH_CASES
    BENCH_CASES --> CSV_DATA
    BENCH_UTILS --> PLOTS
    
    X_PROF --> PYT_PROF
    X_PROF --> NSYS_PROF
    X_PROF --> MEM_PROF
    
    PYT_PROF --> ANALYZER
    ANALYZER --> DEV_LIM
    ANALYZER --> HFU_MFU
    HFU_MFU --> TRACES
```

Sources: [xformers/benchmarks/utils.py:123-151](), [xformers/profiler/profiler.py:52-73](), [xformers/profiler/api.py:30-84](), [xformers/profiler/device_limits.py:104-113]()

## Benchmarking Framework Overview

The benchmarking framework provides systematic evaluation tools for comparing operator implementations (e.g., CUTLASS vs. Flash Attention) across diverse shapes and data types.

### Key Components

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Execution Helper** | `benchmark_main_helper` | Orchestrates multi-case benchmarks with CLI support. [xformers/benchmarks/utils.py:438-461]() |
| **Shape Definitions** | `VISION_SHAPES`, `LLM_SHAPES` | Standardized workloads for Transformers. [xformers/benchmarks/benchmark_mem_eff_attention.py:25-69]() |
| **Result Visualization** | `pretty_plot`, `pretty_barplot` | Generates PNG charts for performance comparison. [xformers/benchmarks/utils.py:79-119]() |
| **Persistence** | `_benchmark_results_to_csv` | Stores historical data for regression detection. [xformers/benchmarks/utils.py:284-304]() |

### Command-Line Interface
The framework uses a standardized argument parser to control execution, comparison, and output formatting.
*   `--fn`: Run a specific benchmark function.
*   `--compare`: Compare current results against a baseline (e.g., `pytorch`).
*   `--fail_if_regression`: Enforce performance thresholds in CI.

For detailed information on creating test cases and detecting regressions, see [Benchmarking Framework](#7.1).

Sources: [xformers/benchmarks/utils.py:403-436](), [xformers/benchmarks/benchmark_mem_eff_attention.py:72-77]()

## Profiling Tools Overview

The profiling system provides deep visibility into kernel execution, memory allocation history, and hardware efficiency metrics (HFU/MFU).

### Profiling Tool Mapping

```mermaid
graph LR
    subgraph "User API"
        STEP["xformers.profiler.step()"]
        START["xformers.profiler.profile()"]
    end

    subgraph "Profilers"
        P_PYT["PyTorchProfiler"]
        P_MEM["MemSnapshotsProfiler"]
        P_NSYS["NsightProfiler"]
    end

    subgraph "Analysis Logic"
        K_RES["kineto_results"]
        A_TRACE["AnalyzedTrace"]
        H_LIMITS["DeviceLimit"]
    end

    START --> P_PYT
    START --> P_MEM
    START --> P_NSYS
    STEP --> P_PYT
    
    P_PYT --> K_RES
    K_RES --> A_TRACE
    A_TRACE --> H_LIMITS
```

Sources: [xformers/profiler/api.py:19-27](), [xformers/profiler/profiler.py:65-73](), [xformers/profiler/profile_analyzer.py:119-124]()

### Key Profiling Capabilities

*   **HFU/MFU Analysis**: `AnalyzedTrace` calculates Hardware Flops Utilization (HFU) and Model Flops Utilization (MFU) by comparing trace events against known hardware limits defined in `DEVICE_LIMITS`. [xformers/profiler/profile_analyzer.py:135-153]()
*   **Memory Snapshots**: `MemSnapshotsProfiler` captures allocation history using `torch.cuda.memory._record_memory_history` to identify leaks or fragmentation. [xformers/profiler/profiler.py:160-186]()
*   **Distributed Analysis**: `find_slowest.py` provides utilities to identify stragglers and standard deviation in NCCL vs. computation kernels across ranks. [xformers/profiler/find_slowest.py:44-58]()

### Profiling Usage Example

```python
import xformers.profiler

with xformers.profiler.profile(output_dir="profiles"):
    for i in range(steps):
        train_step()
        xformers.profiler.step()
```

For detailed guidance on interpreting traces and calculating flops utilization, see [Profiling Tools](#7.2).

Sources: [xformers/profiler/api.py:30-63](), [xformers/profiler/device_limits.py:25-101](), [xformers/profiler/profiler.py:113-135]()

---

# Page: Benchmarking Framework

# Benchmarking Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/gpu_benchmark_diff.py](.github/gpu_benchmark_diff.py)
- [.github/run_benchmark_wrapper.py](.github/run_benchmark_wrapper.py)
- [xformers/benchmarks/benchmark_attn_decoding.py](xformers/benchmarks/benchmark_attn_decoding.py)
- [xformers/benchmarks/benchmark_mem_eff_attention.py](xformers/benchmarks/benchmark_mem_eff_attention.py)
- [xformers/benchmarks/utils.py](xformers/benchmarks/utils.py)

</details>



The xFormers benchmarking framework provides a comprehensive system for measuring, comparing, and tracking performance of operations over time. It is built on top of PyTorch's `benchmark.Timer` and adds capabilities for result serialization, visualization, regression detection, and automated comparison with baseline implementations.

For runtime profiling and operator-level analysis, see [Profiling Tools](#7.2). For build system performance caching, see [Build System](#6.2).

---

## Architecture Overview

The benchmarking system consists of three main phases: test execution, result storage, and analysis/comparison.

Title: Benchmarking Framework Data Flow
```mermaid
graph TB
    subgraph "Test Definition"
        CASES["CASES<br/>(List[Dict])"]
        BENCH_FN["benchmark_fn<br/>Generator[benchmark.Timer]"]
        ARGPARSER["create_argparser()<br/>CLI Arguments"]
    end
    
    subgraph "Execution Layer"
        MAIN_HELPER["benchmark_main_helper()"]
        RUN_COMPARE["benchmark_run_and_compare()"]
        TIMER["torch.utils.benchmark.Timer"]
        MEM_TRACK["CUDA Memory Tracking"]
    end
    
    subgraph "Storage"
        CACHE_DIR["~/.cache/xformers/benchmarks/<fn_name>/"]
        CSV_WRITE["_benchmark_results_to_csv()"]
        CSV_READ["_benchmark_results_from_csv()"]
        CSV_FILES["<label>.<env>.csv"]
    end
    
    subgraph "Analysis & Output"
        FINALIZE["_finalize_results()"]
        COMPARE_OBJ["benchmark.Compare"]
        BAR_PLOT["_render_bar_plot()"]
        REGRESSION["_fail_if_regressions()"]
    end
    
    CASES --> MAIN_HELPER
    BENCH_FN --> MAIN_HELPER
    ARGPARSER --> MAIN_HELPER
    
    MAIN_HELPER --> RUN_COMPARE
    RUN_COMPARE --> TIMER
    RUN_COMPARE --> MEM_TRACK
    
    TIMER --> CSV_WRITE
    MEM_TRACK --> CSV_WRITE
    CSV_WRITE --> CSV_FILES
    CSV_FILES --> CACHE_DIR
    
    CSV_FILES --> CSV_READ
    CSV_READ --> RUN_COMPARE
    
    RUN_COMPARE --> FINALIZE
    FINALIZE --> COMPARE_OBJ
    FINALIZE --> BAR_PLOT
    FINALIZE --> REGRESSION
    
    BAR_PLOT --> CACHE_DIR
```

**Sources:** [xformers/benchmarks/utils.py:438-705](), [xformers/benchmarks/benchmark_mem_eff_attention.py:17-140]()

---

## Core Data Structures

The framework uses several key data structures to represent benchmark information:

Title: Benchmarking Entities and Serialization
```mermaid
graph LR
    subgraph "Input: Test Case"
        TC["Dict[str, Any]<br/>shape_q: tuple<br/>dtype: torch.dtype<br/>dropout_p: float<br/>..."]
    end
    
    subgraph "Execution: benchmark.Timer"
        TIMER["benchmark.Timer<br/>stmt: str<br/>globals: dict<br/>label: str<br/>sub_label: str<br/>description: str<br/>num_threads: int"]
    end
    
    subgraph "Measurement Result"
        TASKSPEC["TaskSpec<br/>label<br/>sub_label<br/>description<br/>env<br/>num_threads"]
        MEASUREMENT["Measurement<br/>raw_times: List[float]<br/>mean: float<br/>mem_use: float"]
        METADATA["Metadata<br/>META_ALGORITHM: algorithm"]
    end
    
    subgraph "Storage: CSV Row"
        CSV["CSV Row<br/>label<br/>sub_label<br/>description<br/>algorithm<br/>runtime_us<br/>mem_use_mb<br/>num_threads"]
    end
    
    TC --> TIMER
    TIMER --> TASKSPEC
    TIMER --> MEASUREMENT
    MEASUREMENT --> TASKSPEC
    METADATA --> MEASUREMENT
    
    MEASUREMENT --> CSV
    TASKSPEC --> CSV
    METADATA --> CSV
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `TestCase` | `namedtuple("TestCase", ["function", "name"])` | Simple wrapper for benchmark functions [xformers/benchmarks/utils.py:31-31]() |
| `TaskSpec` | `benchmark.utils.common.TaskSpec` | Identifies a specific benchmark configuration |
| `Measurement` | `benchmark.utils.common.Measurement` | Contains timing results and statistics |
| `META_ALGORITHM` | `str` constant `"algorithm"` | Metadata key for algorithm name in results [xformers/benchmarks/utils.py:231-231]() |

**Sources:** [xformers/benchmarks/utils.py:31-32](), [xformers/benchmarks/utils.py:231-304]()

---

## Creating Benchmarks

### Test Case Definition

Test cases are dictionaries containing all parameter combinations to benchmark. Use `product_dict()` to generate cartesian products:

```python
# Example from benchmark_mem_eff_attention.py
CASES = list(
    product_dict(
        shape_q=[(384, 197, 1, 88), (1024, 197, 1, 64)],
        num_threads=[1],
        dropout_p=[0.0],
        attn_bias_cfg=[(type(None), False)],
        dtype=[torch.half],
    )
)
```

**Sources:** [xformers/benchmarks/benchmark_mem_eff_attention.py:80-98](), [xformers/benchmarks/utils.py:756-760]()

### Benchmark Function Structure

Benchmark functions are generators that yield `benchmark.Timer` objects. Each timer represents one operation to benchmark:

Title: Benchmark Logic Flow
```mermaid
graph TB
    FN["Benchmark Function<br/>**case parameters"]
    
    subgraph "Function Logic"
        SETUP["Setup test inputs<br/>(tensors, configurations)"]
        LOOP["Loop over implementations<br/>(operators, baselines)"]
        VALIDATE["Validate support<br/>(op.supports(inputs))"]
        CREATE_TIMER["Create benchmark.Timer<br/>with stmt and globals"]
        YIELD["yield timer"]
    end
    
    BASELINE["Baseline Timer<br/>description='eager/vanilla/pytorch'"]
    OPTIMIZED["Optimized Timers<br/>description=op.NAME"]
    
    FN --> SETUP
    SETUP --> LOOP
    LOOP --> VALIDATE
    VALIDATE --> CREATE_TIMER
    CREATE_TIMER --> YIELD
    YIELD --> OPTIMIZED
    YIELD --> BASELINE
```

**Required Timer Fields:**

| Field | Purpose | Example |
|-------|---------|---------|
| `stmt` | Code to benchmark | `"fn(q, k, v, attn_bias, p)"` |
| `globals` | Variables for stmt | `{"q": q, "k": k, "fn": attention_fn}` |
| `label` | High-level category | `"attention (attn_bias=LowerTriangularMask)"` |
| `sub_label` | Configuration details | `"f16 8-2048-16-1-128, p=0.0"` |
| `description` | Implementation name | `"flash"` or `"eager"` (baseline) |
| `num_threads` | Thread count | `1` for CUDA, `40` for CPU |

**Sources:** [xformers/benchmarks/benchmark_mem_eff_attention.py:168-263](), [xformers/benchmarks/utils.py:232-233]()

### Using benchmark_main_helper

The `benchmark_main_helper()` function orchestrates the entire benchmarking process, including argument parsing and comparison:

```python
def main():
    arg_parser = create_argparser()
    benchmark_main_helper(
        benchmark_fn=mem_eff_attention_fw,
        cases=CASES,
        arg_parser=arg_parser,
        min_run_time=0.5,  # Minimum time to run each benchmark
        atol_s=30e-6,      # Absolute tolerance for regression
        rtol=0.05,         # Relative tolerance for regression
    )
```

**Sources:** [xformers/benchmarks/utils.py:438-461](), [xformers/benchmarks/benchmark_mem_eff_attention.py:343-369]()

---

## Result Storage and Comparison

### File Organization

Benchmark results are stored in a structured directory hierarchy:

```
~/.cache/xformers/benchmarks/
└── <function_name>/              # e.g., "mem_eff_attention_fw"
    ├── <label>.<env>.csv         # e.g., "optimized.NVIDIA_H100_PCIe.csv"
    ├── mem.png                   # Memory usage comparison plot
    └── runtime.png               # Runtime speedup comparison plot
```

The environment name (`env`) is derived from `torch.cuda.get_device_name()` with special characters replaced by underscores [xformers/benchmarks/utils.py:494-505]().

**Sources:** [xformers/benchmarks/utils.py:480-505]()

### CSV Format

Results are serialized to CSV using `_benchmark_results_to_csv` with the following schema:

| Column | Type | Description |
|--------|------|-------------|
| `sub_label` | str | Configuration details (dimensions, dtype, etc.) |
| `label` | str | High-level benchmark category |
| `num_threads` | int | Number of threads used |
| `algorithm` | str | Algorithm name (empty for baselines) |
| `description` | str | Implementation name or empty |
| `runtime_us` | int | Mean runtime in microseconds |
| `mem_use_mb` | float | Peak GPU memory usage in MB |

Baseline implementations (`"eager"`, `"vanilla"`, `"pytorch"`) store the description but clear the algorithm field to enable proper comparison across runs [xformers/benchmarks/utils.py:232-233]().

**Sources:** [xformers/benchmarks/utils.py:280-303]()

### Loading and Comparing Results

Previous results are loaded using glob patterns and deserialized via `_benchmark_results_from_csv`:

```python
# Load all results matching pattern
for filename in glob.glob(
    os.path.join(store_results_folder, f"{cmp_name}.*" + ".csv")
):
    loaded = _benchmark_results_from_csv(filename)
    results_compare_to += loaded
```

The `--compare` flag accepts comma-separated labels to compare against.

**Sources:** [xformers/benchmarks/utils.py:507-523](), [xformers/benchmarks/utils.py:237-278]()

---

## Command-Line Interface

The framework provides a standardized CLI created by `create_argparser()`:

| Argument | Type | Purpose |
|----------|------|---------|
| `--fn` | str | Only run benchmarks for this function name |
| `--label` | str | Label to save results under (default: "optimized") |
| `--compare` | str | Comma-separated labels of previous results to compare |
| `--fail_if_regression` | flag | Exit with error if performance regresses (for CI) |
| `--omit-baselines` | flag | Skip slow baseline implementations |
| `--quiet` | flag | Suppress progress bars and intermediate output |

**Sources:** [xformers/benchmarks/utils.py:403-435]()

---

## Memory Tracking

The framework automatically tracks GPU memory usage for each benchmark:

Title: Memory Tracking Flow
```mermaid
graph LR
    subgraph "Memory Tracking Flow"
        SYNC1["torch.cuda.synchronize()"]
        RESET1["torch.cuda.reset_peak_memory_stats()"]
        BASELINE["Record baseline<br/>max_memory_allocated()"]
        RUN["Execute benchmark<br/>blocked_autorange()"]
        SYNC2["torch.cuda.synchronize()"]
        PEAK["Record peak<br/>max_memory_allocated()"]
        CALC["memory = peak - baseline"]
        STORE["measurement.mem_use = memory"]
    end
    
    SYNC1 --> RESET1
    RESET1 --> BASELINE
    BASELINE --> RUN
    RUN --> SYNC2
    SYNC2 --> PEAK
    PEAK --> CALC
    CALC --> STORE
```

The memory tracking measures the delta between baseline memory and peak memory, accounting only for memory allocated by the operation itself.

**Sources:** [xformers/benchmarks/utils.py:546-590]()

---

## Visualization

### Bar Plots for Runtime and Memory

`_render_bar_plot()` creates comparative bar charts showing speedup and memory usage relative to baseline:

```python
# Memory: normalized to baseline (lower is better)
memory_ratio = memory_values / baseline_memory

# Runtime: speedup over baseline (higher is better)
runtime_speedup = baseline_runtime / runtime_values
```

**Sources:** [xformers/benchmarks/utils.py:343-401]()

### Custom Plotting Functions

The framework also provides utilities for custom visualizations:

| Function | Purpose | Output |
|----------|---------|--------|
| `pretty_plot()` | Line plot over configurations | PNG file [xformers/benchmarks/utils.py:79-119]() |
| `pretty_barplot()` | Grouped bar chart | PNG file [xformers/benchmarks/utils.py:153-209]() |
| `pretty_print()` | Markdown-compatible table | Console output [xformers/benchmarks/utils.py:53-77]() |

---

## Regression Detection

The `_fail_if_regressions()` function provides automated performance regression testing for CI:

Title: Regression Detection Logic
```mermaid
graph TB
    START["Compare current vs reference"]
    
    subgraph "Per-Benchmark Comparison"
        ID["Get measurement ID<br/>(algorithm, label, sub_label, env)"]
        MATCH["Match with reference"]
        DELTA["delta = abs(ref.mean - curr.mean)"]
        THRESHOLD["threshold = rtol * ref.mean + atol_s"]
        CHECK{"delta > threshold?"}
        DIRECTION{"curr.mean < ref.mean?"}
        BETTER["Mark as IMPROVED"]
        WORSE["Mark as REGRESS"]
        NOCHANGE["Mark as no change"]
    end
    
    subgraph "Summary"
        COUNT["Count: better, worse, nochange, unknown"]
        FAIL{"num_worse > 1?"}
        ERROR["Raise RuntimeError"]
        SUCCESS["Pass"]
    end
    
    START --> ID
    ID --> MATCH
    MATCH --> DELTA
    DELTA --> THRESHOLD
    THRESHOLD --> CHECK
    CHECK -->|Yes| DIRECTION
    CHECK -->|No| NOCHANGE
    DIRECTION -->|Yes| BETTER
    DIRECTION -->|No| WORSE
    
    BETTER --> COUNT
    WORSE --> COUNT
    NOCHANGE --> COUNT
    
    COUNT --> FAIL
    FAIL -->|Yes| ERROR
    FAIL -->|No| SUCCESS
```

**Default Tolerance Values:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `atol_s` | 30e-6 (30 μs) | Absolute tolerance in seconds |
| `rtol` | 0.05 (5%) | Relative tolerance as fraction |

**Sources:** [xformers/benchmarks/utils.py:649-705]()

---

## Automated Benchmarking in CI

The framework is integrated into CI via wrapper scripts that compare pull request performance against a cached baseline.

- **`.github/run_benchmark_wrapper.py`**: Runs a specific benchmark, compares it against hardware-specific references in `XFORMERS_BENCHMARKS_CACHE`, and updates the reference if needed [ .github/run_benchmark_wrapper.py:21-72]().
- **`.github/gpu_benchmark_diff.py`**: Compares benchmark CSVs between `GITHUB_BASE_REF` and `GITHUB_CURRENT_REF` to report performance changes in PR comments [ .github/gpu_benchmark_diff.py:35-59]().

**Sources:** [ .github/run_benchmark_wrapper.py:1-73](), [ .github/gpu_benchmark_diff.py:1-60]()

---

# Page: Profiling Tools

# Profiling Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [requirements-benchmark.txt](requirements-benchmark.txt)
- [tests/test_fwbw_overlap.py](tests/test_fwbw_overlap.py)
- [tests/test_profiler.py](tests/test_profiler.py)
- [tests/test_tiled_matmul.py](tests/test_tiled_matmul.py)
- [xformers/fwbw_overlap.py](xformers/fwbw_overlap.py)
- [xformers/profiler/__init__.py](xformers/profiler/__init__.py)
- [xformers/profiler/api.py](xformers/profiler/api.py)
- [xformers/profiler/device_limits.py](xformers/profiler/device_limits.py)
- [xformers/profiler/find_slowest.py](xformers/profiler/find_slowest.py)
- [xformers/profiler/profile_analyzer.py](xformers/profiler/profile_analyzer.py)
- [xformers/profiler/profiler.py](xformers/profiler/profiler.py)
- [xformers/profiler/profiler_dcgm.py](xformers/profiler/profiler_dcgm.py)
- [xformers/profiler/profiler_dcgm_impl.py](xformers/profiler/profiler_dcgm_impl.py)

</details>



**Purpose**: xFormers provides a suite of profiling utilities designed to analyze operator performance, measure runtime/memory usage, and optimize model execution. These tools support automated checkpoint policy generation and general performance analysis of Transformer building blocks.

---

## Overview

The `xformers.profiler` module offers high-level utilities for capturing multi-faceted performance data during training loops. Unlike standard PyTorch profiling, it integrates specialized analyzers for FLOPs calculation in attention kernels and memory snapshotting.

**Key Features:**
- **Automated Scheduling**: Pre-configured profiling for the first ~20 steps of training.
- **Multi-Backend Support**: Integration with PyTorch Profiler, NVIDIA Nsight, and DCGM.
- **Attention FLOPs Analysis**: Automatic calculation of theoretical vs. actual FLOPs for Memory-Efficient Attention and SDPA.
- **Memory Snapshots**: Detailed tracking of tensor allocation/deallocation history.

Sources: [xformers/profiler/api.py:19-27](), [xformers/profiler/api.py:30-84]()

---

## Core Profiling API

The primary entry point is `xformers.profiler.profile`, which returns a context manager to wrap training iterations.

### Function: `profile`
[xformers/profiler/api.py:30-84]()

| Argument | Type | Description |
| :--- | :--- | :--- |
| `output_dir` | `str` | Directory where traces and CSVs will be saved. |
| `module` | `Optional[nn.Module]` | The model to profile (enables hook-based tracking). |
| `schedule` | `Sequence[Tuple]` | A list of `(ProfilerClass, start_step, end_step)`. |

### Default Profiling Schedule
The default schedule is designed to capture different metrics across early training steps to minimize overhead per step:
1. **Steps 0-2**: `MemSnapshotsProfiler` (Memory allocation history).
2. **Steps 4-6**: `NsightProfiler` (CUDA kernel level analysis).
3. **Steps 6-7**: `PyTorchProfiler` (CPU/CUDA events + FLOPs).
4. **Steps 7-8**: `PyTorchProfiler_CUDAOnly` (Low-overhead CUDA-only trace).

Sources: [xformers/profiler/api.py:19-27]()

---

## Profiler Implementations

### PyTorch Profiler & AnalyzedTrace
The `PyTorchProfiler` captures native PyTorch traces and post-processes them using `AnalyzedTrace` to calculate Hardware Flops Utilization (HFU) and Model Flops Utilization (MFU).

[xformers/profiler/profiler.py:52-149]()

**FLOPs Analysis Logic:**
The system intercepts Kineto events and manually calculates FLOPs for attention operators that lack built-in Kineto support (e.g., `flash_fwd`, `efficient_attention_forward_cutlass`).

```mermaid
graph TD
    subgraph "Trace Analysis Flow"
        EV["Kineto Events"] --> RF["_find_all_root_events_with_flops"]
        RF --> FL["_replace_if_needed"]
        FL --> AT["_attention_flops Calculation"]
        AT --> AN["AnalyzedTrace Object"]
    end

    subgraph "Metric Computation"
        AN --> HFU["Compute HFU (Total Ops / HW Peak)"]
        AN --> MFU["Compute MFU (3x FW Ops / HW Peak)"]
    end
```
Sources: [xformers/profiler/profile_analyzer.py:51-116](), [xformers/profiler/profile_analyzer.py:135-154]()

### Nsight & DCGM Profilers
- **`NsightProfiler`**: Triggers `torch.cuda.profiler.start()` and `stop()`. Requires the script to be launched with `nsys profile --capture-range=cudaProfilerApi`. [xformers/profiler/profiler.py:30-50]()
- **`DCGMProfiler`**: Collects hardware metrics via NVIDIA DCGM bindings (if available at `/usr/local/dcgm/bindings/python3`). [xformers/profiler/profiler_dcgm.py:11-45]()

---

## Performance Metrics Calculation

xFormers uses `DeviceLimit` data to normalize performance against hardware peaks.

### Hardware Constants
[xformers/profiler/device_limits.py:25-101]()

| GPU | SM | GMEM Bandwidth | Peak FP16 TFlops |
| :--- | :--- | :--- | :--- |
| H100 | 9.0 | 3.35 TB/s | 989.5 |
| A100 | 8.0 | 2.0 TB/s | 312.0 |
| V100 | 7.0 | 900 GB/s | 125.0 |

### Attention FLOPs Formula
The profiler uses a precise formula for attention FLOPs, accounting for causal masking:
- **Standard**: $2 \cdot B \cdot H \cdot M \cdot N \cdot K + 2 \cdot B \cdot H \cdot M \cdot N \cdot K_v$
- **Causal**: Roughly half of the standard FLOPs.
- **Backward Pass**: Multiplied by 2.5 ($5/2$) to account for gradient computation.

Sources: [xformers/profiler/profile_analyzer.py:23-41](), [xformers/profiler/profile_analyzer.py:110-111]()

---

## Distributed Performance Analysis

The `xformers.profiler.find_slowest` utility analyzes traces across multiple ranks to identify communication bottlenecks or load imbalances.

[xformers/profiler/find_slowest.py:116-161]()

**Analysis Capabilities:**
- **NCCL Outliers**: Identifies the longest and shortest communication kernels across ranks.
- **Jitter Detection**: Calculates the standard deviation of kernel durations across ranks.
- **Trace Parsing**: Supports `.json`, `.json.gz`, and `.csv` trace formats.

```mermaid
graph LR
    subgraph "find_slowest.py"
        FILES["Profile Files (*.pt.trace.json.gz)"] --> PARSE["parse_one_file"]
        PARSE --> COMM["NCCL Kernels"]
        PARSE --> COMP["Computation Kernels"]
        COMM --> STD["Compute Std Dev across Ranks"]
        COMP --> STD
    end
```
Sources: [xformers/profiler/find_slowest.py:61-77](), [xformers/profiler/find_slowest.py:106-113]()

---

## Communication-Computation Overlap

xFormers provides utilities in `xformers.fwbw_overlap` to profile and implement overlapping of forward and backward passes, particularly useful for distributed sequence parallelism.

### Key Components
- **`EventOverlapHolder`**: A specialized `torch.Tensor` subclass that carries CUDA events across the autograd graph. [xformers/fwbw_overlap.py:43-136]()
- **`overlap_fw_bw`**: A function that takes a forward closure and a backward closure, executing them with managed overlap. [xformers/fwbw_overlap.py:322-384]()

```mermaid
sequenceDiagram
    participant FW as Forward Pass
    participant BW as Backward Pass
    participant S as CUDA Stream
    Note over FW, BW: overlap_fw_bw execution
    FW->>S: Launch Compute Chunk 1
    BW->>S: Launch Comm Chunk 1
    Note right of S: Overlap occurs here
    FW->>S: Launch Compute Chunk 2
    BW->>S: Launch Comm Chunk 2
```
Sources: [xformers/fwbw_overlap.py:137-196](), [tests/test_fwbw_overlap.py:80-111]()

---

## Profiler Testing & Validation

The system includes rigorous tests to ensure profiling overhead is minimal and FLOPs calculations are accurate.

| Test Case | Purpose | Source |
| :--- | :--- | :--- |
| `test_profiler_overhead` | Ensures profiler hooks are removed after context exit and measures latency. | [tests/test_profiler.py:58-110]() |
| `test_analyze_prof_sdpa` | Validates FLOPs calculation for PyTorch SDPA kernels. | [tests/test_profiler.py:178-196]() |
| `test_analyze_prof_memeff` | Validates FLOPs for xFormers' `memory_efficient_attention`. | [tests/test_profiler.py:208-223]() |
| `test_fwbw_overlap` | Validates the ordering and correctness of overlapped kernels. | [tests/test_fwbw_overlap.py:22-117]() |

Sources: [tests/test_profiler.py:58-223](), [tests/test_fwbw_overlap.py:22-117]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-env-build/action.yml](.github/actions/setup-env-build/action.yml)
- [.github/run-clang-format.py](.github/run-clang-format.py)
- [.github/selective_ci/selective_ci.py](.github/selective_ci/selective_ci.py)
- [.github/workflows/gpu_test_gh.yml](.github/workflows/gpu_test_gh.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/llama_inference/README.md](examples/llama_inference/README.md)
- [requirements-test.txt](requirements-test.txt)
- [tests/multiprocessing_utils.py](tests/multiprocessing_utils.py)

</details>



This guide provides essential information for developers contributing to xFormers, covering development environment setup, CI/CD workflows, testing procedures, and code quality standards. It focuses on the infrastructure and tooling needed to effectively develop, test, and maintain the xFormers codebase.

**Key Topics:**
- **Development Environment** (8.1): Setting up with micromamba, ccache, and local testing. For details, see [Development Environment](#8.1).
- **CI/CD Pipeline** (8.2): GitHub Actions workflows and release automation. For details, see [CI/CD Pipeline](#8.2).
- **Testing Framework** (8.3): pytest structure and selective CI system. For details, see [Testing Framework](#8.3).
- **Code Quality Standards** (8.4): Pre-commit hooks and linting tools. For details, see [Code Quality Standards](#8.4).

## Development Environment

### Micromamba Environment Setup

The xFormers project uses **micromamba** for fast, reproducible environment creation with intelligent caching. The setup process is automated in CI but can be replicated locally.

**Micromamba Environment Caching:**

```mermaid
graph TB
    subgraph "Environment Hash Computation"
        CONDA_CMD["CONDA_INSTALL_CMD"]
        REQ_FILES["requirement*.txt files"]
        HASH_INPUT["Concatenate command + files"]
        SHA224["hashlib.sha224()"]
        ENV_KEY["env_name_key (8 chars)"]
    end
    
    subgraph "Environment Management"
        ENV_PATH["$GHRUNNER_SHARED_DIR/tmp/$ARCH/$RUN_ID"]
        FINAL_ENV["env_{key}.txt"]
        PKG_DIR["pkgs-sm$ARCH/"]
        CACHE_CHECK["Check if env exists"]
    end
    
    subgraph "Installation Steps"
        MICROMAMBA["micromamba create"]
        PIP_CMAKE["pip install cmake"]
        PIP_TORCH["pip install torch (nightly)"]
        PIP_REQS["pip install -r requirements-benchmark.txt"]
    end
    
    CONDA_CMD --> HASH_INPUT
    REQ_FILES --> HASH_INPUT
    HASH_INPUT --> SHA224
    SHA224 --> ENV_KEY
    
    ENV_KEY --> FINAL_ENV
    ENV_KEY --> CACHE_CHECK
    CACHE_CHECK -->|"Not cached"| MICROMAMBA
    CACHE_CHECK -->|"Cached"| ENV_PATH
    
    MICROMAMBA --> PIP_CMAKE
    PIP_CMAKE --> PIP_TORCH
    PIP_TORCH --> PIP_REQS
    PIP_REQS --> FINAL_ENV
```

**Environment Key Components:**

| Component | Format | Purpose |
|-----------|--------|---------|
| Base hash | SHA224[:8] | Content-based versioning [ .github/actions/setup-env-build/action.yml:33 ]() |
| Architecture | `sm7.5`, `sm8.0`, `sm9.0a` | GPU-specific builds [ .github/actions/setup-env-build/action.yml:34 ]() |
| Weekly rotation | `YYYY-weekWW` | Periodic refresh for nightly builds [ .github/actions/setup-env-build/action.yml:36 ]() |

Sources: [.github/actions/setup-env-build/action.yml:18-63]()

### Ccache Configuration

The build system uses **ccache** to cache compilation results for both CUDA (`nvcc`) and C++ (`g++`) compilers, dramatically reducing rebuild times.

**Ccache Wrapper Setup:**

```mermaid
graph LR
    subgraph "Ccache Wrappers"
        NVCC_CCACHE["$CONDA_PREFIX/bin/nvcc-ccache"]
        GPP_CCACHE["$CONDA_PREFIX/bin/g++-ccache"]
    end
    
    subgraph "Wrapper Implementation"
        NVCC_SCRIPT["#!/bin/bash<br/>ccache nvcc $@"]
        GPP_SCRIPT["#!/bin/bash<br/>ccache g++ $@"]
    end
    
    subgraph "Build System Integration"
        PYTORCH_NVCC["PYTORCH_NVCC=nvcc-ccache"]
        CXX_VAR["CXX=g++-ccache"]
        CCACHE_DIR["CCACHE_DIR=$SHARED_DIR/ccache"]
    end
    
    subgraph "Cache Statistics"
        CCACHE_S["ccache -s"]
        HITS["Cache hits"]
        MISSES["Cache misses"]
        SIZE["Cache size"]
    end
    
    NVCC_CCACHE --> NVCC_SCRIPT
    GPP_CCACHE --> GPP_SCRIPT
    
    NVCC_SCRIPT --> PYTORCH_NVCC
    GPP_SCRIPT --> CXX_VAR
    
    PYTORCH_NVCC --> CCACHE_DIR
    CXX_VAR --> CCACHE_DIR
    
    CCACHE_DIR --> CCACHE_S
    CCACHE_S --> HITS
    CCACHE_S --> MISSES
    CCACHE_S --> SIZE
```

Sources: [.github/actions/setup-env-build/action.yml:97-117](), [.github/actions/setup-env-build/action.yml:133-139]()

### Dependency Management

The xFormers development environment requires several categories of dependencies managed through requirements files:

| File | Purpose | Key Dependencies |
|------|---------|-----------------|
| `requirements-test.txt` | Testing and code quality | `pytest`, `black`, `mypy`, `flake8` [ requirements-test.txt:5-20 ]() |
| `requirements.txt` | Core dependencies | Base library requirements [ requirements-test.txt:2 ]() |

**Test Dependencies:**
- **pytest** (9.0.3): Test runner with extensions like `pytest-cov`, `pytest-timeout`, and `pytest-random-order` [ requirements-test.txt:17-20 ]().
- **Static Analysis**: `black` (26.3.1), `ufmt` (2.8.0), `mypy` (1.10.0), `flake8` (6.1.0) [ requirements-test.txt:6-12 ]().
- **Optional Dependencies**: `fairscale` (≥0.4.5), `scipy` (≥1.7) for MoE tests [ requirements-test.txt:23-24 ]().

Sources: [requirements-test.txt:1-28]()

## CI/CD Pipeline

### GitHub Actions Workflows

The xFormers CI/CD system uses GitHub Actions with a matrix strategy to test and build across multiple configurations.

**GPU Test Runner Configuration:**

| Runner | GPU | SM Arch | Use Case |
|--------|-----|---------|----------|
| `h100-256GB` | H100 | 9.0a | Flash Attention 3, latest features [ .github/workflows/gpu_test_gh.yml:30-31 ]() |
| `4-core-ubuntu-gpu-t4` | T4 | 7.5 | Minimum supported GPU [ .github/workflows/gpu_test_gh.yml:32-33 ]() |

Sources: [.github/workflows/gpu_test_gh.yml:1-106]()

### Build Verification Checks

The CI pipeline includes several verification steps to ensure build quality:

**PyTorch Stable API Check:**
Ensures that non-stable PyTorch symbols (e.g., from `at::`, `c10::`) do not leak into the `xformers/_C.so` shared library [ .github/workflows/gpu_test_gh.yml:91-94 ]().

**CUDA Context Initialization Check:**
Verifies that importing `xformers` does not prematurely initialize the CUDA context [ .github/workflows/gpu_test_gh.yml:86-90 ]().

Sources: [.github/workflows/gpu_test_gh.yml:86-94](), [.github/actions/setup-env-build/action.yml:144-148]()

## Testing Framework

### Selective CI System

The selective CI system analyzes code changes to determine which tests need to run, significantly reducing CI time for Pull Requests.

**Selective CI Component Mapping:**

| Component | Files Monitored | Dependencies |
|-----------|-----------------|--------------|
| `attention` | `tests/test_mem_eff_attention.py`, etc. | `xformers/ops/fmha/*`, `third_party/cutlass` [ .github/selective_ci/selective_ci.py:36-53 ]() |
| `sp24` | `tests/test_sparsity24.py` | `xformers/ops/sp24.py` [ .github/selective_ci/selective_ci.py:58-66 ]() |
| `sequence_parallel_fused` | `tests/test_seqpar.py` | `xformers/ops/sequence_parallel_fused_ops.py` [ .github/selective_ci/selective_ci.py:68-79 ]() |

**Logic Flow:**
1. Identify modified files between `HEAD` and `base_commit` [ .github/selective_ci/selective_ci.py:121-125 ]().
2. Check if modified files match a component's `files` or `dependencies` [ .github/selective_ci/selective_ci.py:134-138 ]().
3. If no match, delete the component's test files to skip them in the test runner [ .github/selective_ci/selective_ci.py:144-148 ]().

Sources: [.github/selective_ci/selective_ci.py:1-157]()

### Multiprocessing Utilities

For distributed and sequence parallel testing, xFormers uses a custom `SafeMpContext` based on the `spawn` method to manage child processes and handle clean exits [ tests/multiprocessing_utils.py:17-19 ]().

Sources: [tests/multiprocessing_utils.py:17-68]()

## Code Quality Standards

### Pre-commit Hooks

The project enforces code quality through pre-commit hooks configured in `.pre-commit-config.yaml`.

**Active Hooks:**
- **Basic Checks**: Trailing whitespace, AST validation, merge conflict detection, and large file prevention [ .pre-commit-config.yaml:10-17 ]().
- **Formatting**: `ufmt` (combining `black` and `usort`) for consistent Python styling [ .pre-commit-config.yaml:19-25 ]().
- **Linting**: `flake8` with `flake8-copyright` [ .pre-commit-config.yaml:27-31 ]().
- **Type Checking**: `mypy` integration [ .pre-commit-config.yaml:33-36 ]().

Sources: [.pre-commit-config.yaml:1-37]()

### Contribution Guidelines

Contributors are expected to follow specific commit message formats consisting of a **type** (feat, fix, cleanup, refactor, perf, test, chore, docs) and a **subject** [ CONTRIBUTING.md:119-148 ]().

Sources: [CONTRIBUTING.md:1-153]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build-cuda/action.yml](.github/actions/setup-build-cuda/action.yml)
- [.github/actions/setup-env-build/action.yml](.github/actions/setup-env-build/action.yml)
- [.github/run-clang-format.py](.github/run-clang-format.py)
- [.github/selective_ci/selective_ci.py](.github/selective_ci/selective_ci.py)
- [.github/workflows/gpu_test_gh.yml](.github/workflows/gpu_test_gh.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements-test.txt](requirements-test.txt)
- [requirements.txt](requirements.txt)
- [tests/multiprocessing_utils.py](tests/multiprocessing_utils.py)

</details>



This page describes how to set up a local development environment for contributing to xFormers. It covers dependency installation, environment configuration, compilation with ccache, and local testing procedures. For information about the CI/CD workflows that run on pull requests, see [CI/CD Pipeline](#8.2). For testing framework organization and selective CI, see [Testing Framework](#8.3). For code quality tools and pre-commit hooks usage, see [Code Quality Standards](#8.4).

## Overview

The xFormers development environment requires:
- **Python 3.11** (recommended for CI consistency) with PyTorch 2.10+ (nightly builds recommended for development) [requirements.txt:3](), [.github/actions/setup-env-build/action.yml:9]()
- **CUDA toolkit** (12.6, 12.8, or 13.0) or **ROCm** (7.0 or 7.1) for GPU support [.github/actions/setup-build-cuda/action.yml:29-43]()
- **Build tools**: `ninja`, `ccache`, `cmake` [.github/actions/setup-env-build/action.yml:27, 86]()
- **Development dependencies**: testing frameworks, linters, type checkers [requirements-test.txt:1-28]()
- **C++ compiler**: GCC 11 (for older CUDA/ROCm) or GCC 13 (for CUDA 12.6+) [.github/actions/setup-build-cuda/action.yml:91-102]()

Sources: [requirements-test.txt:1-28](), [.github/actions/setup-env-build/action.yml:27](), [pyproject.toml:3]()

## Dependency Management

### Core Dependencies

The project uses a layered dependency structure:

```mermaid
graph TB
    subgraph "Development Dependencies"
        REQ_TEST["requirements-test.txt"]
        REQ_BASE["requirements.txt"]
    end
    
    subgraph "Static Analysis Tools"
        BLACK["black==26.3.1"]
        UFMT["ufmt==2.8.0<br/>usort==1.0.8.post1"]
        FLAKE8["flake8==6.1.0<br/>flake8-copyright"]
        MYPY["mypy==1.10.0"]
        PYRE["pyre-check==0.9.16<br/>pyre-extensions==0.0.29"]
    end
    
    subgraph "Testing Tools"
        PYTEST["pytest==9.0.3"]
        PYTEST_COV["pytest-cov==6.0.0"]
        PYTEST_TIMEOUT["pytest-timeout==2.3.1"]
        PYTEST_RANDOM["pytest-random-order==1.1.1"]
    end
    
    subgraph "Optional Dependencies"
        FAIRSCALE["fairscale>=0.4.5<br/>Mixture of Experts"]
        SCIPY["scipy>=1.7"]
        CMAKE["cmake<br/>Fused layers"]
    end
    
    subgraph "Build System"
        TORCH["torch>=2.10"]
        SETUPTOOLS["setuptools>=64"]
        NINJA["ninja"]
        CCACHE["ccache=4.8"]
    end
    
    REQ_TEST --> REQ_BASE
    REQ_TEST --> BLACK
    REQ_TEST --> UFMT
    REQ_TEST --> FLAKE8
    REQ_TEST --> MYPY
    REQ_TEST --> PYRE
    REQ_TEST --> PYTEST
    REQ_TEST --> PYTEST_COV
    REQ_TEST --> PYTEST_TIMEOUT
    REQ_TEST --> PYTEST_RANDOM
    REQ_TEST --> FAIRSCALE
    REQ_TEST --> SCIPY
    REQ_TEST --> CMAKE
```

**Dependency Tiers**

| Tier | File | Purpose |
|------|------|---------|
| Base | `requirements.txt` | Core runtime dependencies (torch, numpy, mslk) [requirements.txt:3-5]() |
| Test | `requirements-test.txt` | Development + testing + linting tools [requirements-test.txt:6-21]() |
| Build | `pyproject.toml` | Build system requirements (setuptools, torch) [pyproject.toml:1-4]() |

Sources: [requirements-test.txt:1-28](), [pyproject.toml:1-4](), [requirements.txt:1-6]()

### Python Version Configuration

The project targets Python 3.10+ with Black code formatting configured for Python 3.10:

```toml
[tool.black]
target-version = ["py310"]
line-length = 88
```

Sources: [pyproject.toml:6-8]()

## Environment Setup with Micromamba

### Why Micromamba

The CI system uses **micromamba** (a lightweight conda alternative) for fast environment creation with efficient caching. Local development can use either micromamba or conda, but micromamba is recommended for consistency with CI [.github/actions/setup-env-build/action.yml:27]().

### Environment Creation Process

```mermaid
graph LR
    subgraph "Input"
        PYTHON_VER["Python version<br/>(e.g., 3.11)"]
        ARCH["GPU arch<br/>(e.g., 9.0a)"]
        REQ_FILES["requirements-*.txt"]
    end
    
    subgraph "Hash Generation"
        CONDA_CMD["CONDA_INSTALL_CMD"]
        HASH_INPUT["Command + requirements<br/>content hash"]
        ENV_KEY["Environment key<br/>hash[:8]-arch-YYYY-weekNN"]
    end
    
    subgraph "Environment Location"
        SHARED_DIR["GHRUNNER_SHARED_DIR<br/>or cwd"]
        ENV_PATH["tmp/arch/RUN_ID"]
        FINAL_ENV["env_HASH.txt"]
        PKG_DIR["pkgs-smARCH/"]
    end
    
    subgraph "Cache Check"
        CHECK{"Environment<br/>exists?"}
        REUSE["Reuse existing"]
        CREATE["micromamba create"]
    end
    
    subgraph "Environment Contents"
        PYTHON["python=$VERSION"]
        TOOLS["zlib pip ninja<br/>ccache=4.8"]
        CUDA["cuda-toolkit<br/>(if CUDA build)"]
        PACKAGES["conda-forge packages"]
    end
    
    PYTHON_VER --> CONDA_CMD
    ARCH --> CONDA_CMD
    REQ_FILES --> HASH_INPUT
    CONDA_CMD --> HASH_INPUT
    HASH_INPUT --> ENV_KEY
    ENV_KEY --> FINAL_ENV
    
    SHARED_DIR --> ENV_PATH
    SHARED_DIR --> PKG_DIR
    
    FINAL_ENV --> CHECK
    CHECK -->|Yes| REUSE
    CHECK -->|No| CREATE
    
    CREATE --> PYTHON
    CREATE --> TOOLS
    CREATE --> CUDA
    CREATE --> PACKAGES
    
    REUSE --> ENV_PATH
    CREATE --> ENV_PATH
```

The environment key is generated by hashing the install command and requirements files content, then appending architecture and week identifier for cache invalidation:

[.github/actions/setup-env-build/action.yml:27-36]()

### Local Setup Commands

**1. Install micromamba:**
```bash
curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest -o micromamba.tar.bz2
tar --extract --verbose --bzip2 --file=micromamba.tar.bz2 bin/micromamba
eval "$(./bin/micromamba shell hook --shell bash)"
```

**2. Create environment:**
```bash
micromamba config set channel_priority strict
micromamba create -n xformers-dev python=3.11 \
  zlib pip ninja ccache=4.8 \
  -c "nvidia/label/cuda-12.6" -c conda-forge -q -y
```

**3. Activate environment:**
```bash
micromamba activate xformers-dev
```

**4. Install PyTorch nightly (CUDA 12.8 example):**
```bash
pip install --pre torch torchvision torchaudio \
  --index-url https://download.pytorch.org/whl/nightly/cu128
```

**5. Install development dependencies:**
```bash
pip install -r requirements-test.txt --progress-bar off
```

Sources: [.github/actions/setup-env-build/action.yml:71-88](), [.github/workflows/gpu_test_gh.yml:51-80]()

## Build Configuration

### Compiler Caching with ccache

The build system uses **ccache 4.8** to cache compilation artifacts. Both `nvcc` (CUDA compiler) and `g++` (C++ compiler) are wrapped with ccache to speed up iterative builds [.github/actions/setup-env-build/action.yml:98-118]().

```mermaid
graph TB
    subgraph "ccache Wrapper Scripts"
        NVCC_WRAP["$CONDA_PREFIX/bin/nvcc-ccache<br/>#!/bin/bash<br/>ccache nvcc $@"]
        GXX_WRAP["$CONDA_PREFIX/bin/g++-ccache<br/>#!/bin/bash<br/>ccache g++ $@"]
    end
    
    subgraph "Environment Variables"
        PYTORCH_NVCC["PYTORCH_NVCC=<br/>$CONDA_PREFIX/bin/nvcc-ccache"]
        CXX["CXX=g++-ccache"]
        CCACHE_DIR["CCACHE_DIR=<br/>$GHRUNNER_SHARED_DIR/ccache"]
        TORCH_CUDA_ARCH["TORCH_CUDA_ARCH_LIST=<br/>7.5 or 8.0 or 9.0a"]
    end
    
    subgraph "Build Command"
        PIP_INSTALL["python -m pip install<br/>-v --no-build-isolation -e ."]
    end
    
    subgraph "Compilation"
        SETUP_PY["setup.py<br/>Extension builder"]
        NVCC["nvcc (CUDA kernels)"]
        GCC["g++ (C++ code)"]
        CACHE["ccache storage"]
    end
    
    NVCC_WRAP --> PYTORCH_NVCC
    GXX_WRAP --> CXX
    
    PYTORCH_NVCC --> PIP_INSTALL
    CXX --> PIP_INSTALL
    CCACHE_DIR --> PIP_INSTALL
    TORCH_CUDA_ARCH --> PIP_INSTALL
    
    PIP_INSTALL --> SETUP_PY
    SETUP_PY --> NVCC
    SETUP_PY --> GCC
    NVCC --> CACHE
    GCC --> CACHE
```

**Setting up ccache wrappers:**

[.github/actions/setup-env-build/action.yml:97-116]()

### Build Process

**Key environment variables:**

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `TORCH_CUDA_ARCH_LIST` | GPU architectures to compile for | `"8.0"` (A100), `"9.0a"` (H100) |
| `PYTORCH_NVCC` | Path to nvcc with ccache | `$CONDA_PREFIX/bin/nvcc-ccache` |
| `CXX` | C++ compiler with ccache | `g++-ccache` |
| `MAX_JOBS` | Parallelism limit (prevents OOM) | `2` [README.md:100]() |

**Build command:**
```bash
PYTORCH_NVCC="$CONDA_PREFIX/bin/nvcc-ccache" \
CXX="g++-ccache" \
TORCH_CUDA_ARCH_LIST="8.0" \
python -m pip install -v --no-build-isolation -e .
```

The `-e` flag installs in editable mode. The `-v` flag enables verbose output.

Sources: [.github/actions/setup-env-build/action.yml:140-144](), [README.md:99-100]()

### PyTorch Stable API Verification

The CI verifies that only stable PyTorch symbols are used in the compiled library to ensure compatibility:

```bash
bad_symbols=$(nm --dynamic --undefined-only --demangle xformers/_C.so | \
  grep --extended-regexp "(torch|at|c10|c10d)::" || true)
```

Sources: [.github/actions/setup-env-build/action.yml:144-149](), [.github/workflows/gpu_test_gh.yml:91-94]()

## Local Testing

### Running Tests

**Run all tests:**
```bash
python -m pytest --verbose --random-order-bucket=global \
  --maxfail=20 --junitxml=test-results/junit.xml \
  --cov-report=xml --cov=./ tests
```

**Test configuration options:**

| Option | Purpose |
|--------|---------|
| `--random-order-bucket=global` | Catch hidden order dependencies [requirements-test.txt:20]() |
| `--maxfail=20` | Fail fast strategy |
| `--cov=./` | Coverage tracking [requirements-test.txt:18]() |

Sources: [.github/workflows/gpu_test_gh.yml:95-97]()

### Selective Testing

Pull requests use `selective_ci.py` to identify which components (e.g., `attention`, `sp24`, `sequence_parallel_fused`) are affected by changes and only run relevant tests [.github/selective_ci/selective_ci.py:35-80]().

```mermaid
graph LR
    subgraph "Selective CI Logic"
        DIFF["git diff base_commit"]
        COMP["ComponentInfo<br/>(name, files, deps)"]
        DECIDE{"Modified?"}
        RUN["Run Tests"]
        SKIP["Unlink test files"]
    end
    
    DIFF --> DECIDE
    COMP --> DECIDE
    DECIDE -->|Yes| RUN
    DECIDE -->|No| SKIP
```

Sources: [.github/selective_ci/selective_ci.py:15-28, 128-149]()

### CUDA Context Initialization Check

A critical check ensures that importing xFormers does not initialize the CUDA context prematurely, which can interfere with multiprocessing or resource management:

```bash
XFORMERS_ENABLE_TRITON=1 python -c "import xformers; import xformers.ops; import torch; assert not torch.cuda.is_initialized()"
```

Sources: [.github/workflows/gpu_test_gh.yml:86-90]()

## Code Quality Tools

### Pre-commit Hooks

The project uses pre-commit hooks to enforce standards:

| Hook | Tool | Version |
|------|------|---------|
| Formatting | `ufmt` (black + usort) | `2.8.0` [.pre-commit-config.yaml:19-25]() |
| Linting | `flake8` | `6.1.0` [.pre-commit-config.yaml:27-31]() |
| Type Checking | `mypy` | `v1.10.0` [.pre-commit-config.yaml:33-36]() |
| C++ Formatting | `clang-format` | Wrapper script [.github/run-clang-format.py:22]() |

Sources: [.pre-commit-config.yaml:1-37](), [requirements-test.txt:6-14]()

### Multiprocessing Utilities

For tests involving distributed training or sequence parallelism, `tests/multiprocessing_utils.py` provides `SafeMpContext` and `launch_subprocesses` to manage child processes reliably and clean up resources on failure [tests/multiprocessing_utils.py:17-42, 189]().

Sources: [tests/multiprocessing_utils.py:17-68, 189]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-env-build/action.yml](.github/actions/setup-env-build/action.yml)
- [.github/selective_ci/selective_ci.py](.github/selective_ci/selective_ci.py)
- [.github/workflows/gpu_test_gh.yml](.github/workflows/gpu_test_gh.yml)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/linters_reusable.yml](.github/workflows/linters_reusable.yml)
- [.github/workflows/rocm_build.yml](.github/workflows/rocm_build.yml)
- [.github/workflows/rocm_ci.yml](.github/workflows/rocm_ci.yml)
- [.github/workflows/rocm_docker.yml](.github/workflows/rocm_docker.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/wheels_build.yml](.github/workflows/wheels_build.yml)
- [.github/workflows/win-build.yml](.github/workflows/win-build.yml)

</details>



This document covers the continuous integration and continuous deployment (CI/CD) system for xFormers, including the selective testing framework, wheel building matrix, GPU test runners, and release automation. The CI/CD system is designed to efficiently test and deploy a complex multi-platform library with CUDA/ROCm dependencies across different hardware architectures.

## Overview

The xFormers CI/CD pipeline is built around GitHub Actions and implements an intelligent selective testing system to optimize build and test times. The system handles multi-platform builds across different CUDA versions, ROCm versions, GPU architectures, and Python versions.

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request"]
        PUSH["Push to main/tags"]
        DISPATCH["workflow_dispatch"]
    end
    
    subgraph "Test Execution"
        SELECT_CI["selective_ci.py"]
        GPU_H100["H100 (SM 9.0a) Runner"]
        GPU_T4["T4 (SM 7.5) Runner"]
        ROCM_CI["ROCm CI Runner"]
    end
    
    subgraph "Build Pipeline"
        DETERMINATOR["target_determinator"]
        WHEELS_BUILD["wheels_build.yml"]
        WIN_BUILD["win-build.yml"]
    end
    
    subgraph "Release & Distribution"
        PIP_UPLOAD["wheels_upload_pip.yml"]
        S3_UPLOAD["wheels_upload_s3.yml"]
        DOCKER_ROCM["rocm_docker.yml"]
    end
    
    PR --> SELECT_CI
    SELECT_CI --> GPU_H100
    SELECT_CI --> GPU_T4
    
    PUSH --> DETERMINATOR
    DETERMINATOR --> WHEELS_BUILD
    WHEELS_BUILD --> PIP_UPLOAD
    WHEELS_BUILD --> S3_UPLOAD
    
    DISPATCH --> WIN_BUILD
```

Sources: [.github/workflows/wheels.yml:1-17](), [.github/workflows/gpu_test_gh.yml:1-18](), [.github/workflows/rocm_ci.yml:1-11]()

## Selective Testing System

The selective CI system analyzes code changes to determine which components need testing, significantly reducing execution time for targeted changes.

### Component-Based Architecture

The `selective_ci.py` script defines `ComponentInfo` objects that map source directories to specific test files [.github/selective_ci/selective_ci.py:16-28]().

| Component | Test Files | Dependencies (Source Paths) |
|-----------|------------|------------------|
| `attention` | `test_mem_eff_attention.py`, `test_fmha*.py`, `test_rope_padded.py` | `xformers/ops/fmha/*`, `third_party/cutlass`, `xformers/csrc/attention/*` |
| `sp24` | `test_sparsity24.py` | `xformers/ops/sp24.py`, `xformers/csrc/sparse24/*` |
| `sequence_parallel_fused` | `test_seqpar.py`, `test_sequence_parallel_fused_ops.py` | `xformers/ops/sequence_parallel_fused_ops.py` |

### Implementation Logic

The script compares the current `HEAD` against a `base_commit` (usually `origin/main`) [.github/selective_ci/selective_ci.py:115-125](). If no changes are detected for a component's dependencies, its test files are deleted from the workspace before `pytest` runs to skip them [.github/selective_ci/selective_ci.py:143-149](). It also sets environment variables like `XFORMERS_DISABLE_FLASH_ATTN` if the attention component is skipped [.github/selective_ci/selective_ci.py:54-57]().

Sources: [.github/selective_ci/selective_ci.py:35-80](), [.github/workflows/gpu_test_gh.yml:70-74]()

## GPU Test Runners

xFormers utilizes specialized GitHub runners equipped with high-performance GPUs to validate kernels.

### Matrix Configuration
The `gpu_test_gh.yml` workflow targets two primary NVIDIA architectures [.github/workflows/gpu_test_gh.yml:26-34]():
- **H100 (SM 9.0a)**: Using the `h100-256GB` runner.
- **T4 (SM 7.5)**: Using the `4-core-ubuntu-gpu-t4` runner.

### Environment Provisioning
The `setup-env-build` action handles complex environment setup:
1. **Micromamba**: Creates a conda-like environment with `python`, `ninja`, and `ccache` [.github/actions/setup-env-build/action.yml:27]().
2. **Ccache Wrappers**: Creates `nvcc-ccache` and `g++-ccache` scripts to wrap compilers for faster incremental builds [.github/actions/setup-env-build/action.yml:102-117]().
3. **PyTorch Nightly**: Installs the latest PyTorch nightly to ensure compatibility with upcoming features [.github/actions/setup-env-build/action.yml:87]().

### Verification Checks
After building, the pipeline performs a "Stable API" check using `nm` to ensure no non-stable PyTorch symbols (e.g., internal `at::` or `c10::` symbols) are leaked into the `xformers/_C.so` library [.github/actions/setup-env-build/action.yml:145-149](). It also verifies that importing `xformers` does not prematurely initialize the CUDA context [.github/workflows/gpu_test_gh.yml:86-90]().

Sources: [.github/workflows/gpu_test_gh.yml:36-50](), [.github/actions/setup-env-build/action.yml:1-63]()

## Wheel Building Matrix

The wheel building process is orchestrated by `wheels.yml` and `wheels_build.yml`, covering a wide matrix of platforms and toolkits.

### Target Determination
The `target_determinator` job dynamically generates a build matrix [.github/workflows/wheels.yml:18-70]():
- **Python Version**: Standardized on `3.10` for building (wheels are generally python-version agnostic) [.github/workflows/wheels.yml:33]().
- **CUDA Versions**: `12.6`, `12.8`, `13.0` [.github/workflows/wheels.yml:36]().
- **ROCm Versions**: `7.1` [.github/workflows/wheels.yml:37]().
- **OS**: `8-core-ubuntu` and `windows-8-core` [.github/workflows/wheels.yml:40]().

### Build Configuration
Building is performed using `manylinux_2_28_x86_64` containers for Linux [.github/workflows/wheels_build.yml:50](). The `TORCH_CUDA_ARCH_LIST` is dynamically adjusted based on the CUDA version [.github/workflows/wheels_build.yml:56-62]():
- For CUDA 13.0+: Includes `8.0`, `9.0a`, `10.0a`, `10.3a`, `11.0a`, `12.0a`, `12.1a`.
- For ROCm: Targets `gfx90a` and `gfx942` [.github/workflows/wheels_build.yml:34]().

### Windows Specifics
The Windows build includes a specific "HACKFIX" to delete a problematic CUTLASS header (`sm90_gemm_tma_warpspecialized_pingpong.hpp`) to avoid compiler bugs [.github/workflows/win-build.yml:53-59]().

Sources: [.github/workflows/wheels.yml:31-67](), [.github/workflows/wheels_build.yml:31-40](), [.github/workflows/win-build.yml:13-18]()

## Release Automation

Once wheels are built, they are distributed to PyPI and PyTorch S3 buckets.

```mermaid
graph TD
    subgraph "Build Stage"
        BUILD["build (wheels_build.yml)"]
    end
    
    subgraph "Upload Stage"
        PIP["upload_pip (PyPI)"]
        S3["upload_pt (S3)"]
    end
    
    BUILD -->|"Success"| PIP
    BUILD -->|"Success & Tagged"| S3
    
    PIP -->|"Filter"| PIP_COND["*torch2.10.0+cu128*"]
    S3 -->|"Matrix"| S3_VAR["cu126, cu128, cu130, rocm7.1"]
```

### Distribution Channels
1. **PyPI**: Managed by `wheels_upload_pip.yml`. It uses a filter to only upload specific versions (e.g., CUDA 12.8) to PyPI [.github/workflows/wheels.yml:91]().
2. **PyTorch S3**: Managed by `wheels_upload_s3.yml`. This uploads wheels to `s3://pytorch/whl/${suffix}/` for various CUDA and ROCm suffixes [.github/workflows/wheels.yml:106-112](). This only triggers on Git tags [.github/workflows/wheels.yml:112]().
3. **ROCm Docker**: The `rocm_docker.yml` workflow builds and pushes `rocm/xformers:latest` to Docker Hub upon changes to the `develop` branch [.github/workflows/rocm_docker.yml:1-28]().

Sources: [.github/workflows/wheels.yml:86-113](), [.github/workflows/rocm_docker.yml:9-28]()

## Code Quality Gates

The `linters_reusable.yml` workflow enforces standards before any build or test occurs [.github/workflows/linters_reusable.yml:1-62]().

- **ufmt**: Checks code formatting [.github/workflows/linters_reusable.yml:38-40]().
- **mypy**: Performs static type checking, excluding third-party and autogenerated code [.github/workflows/linters_reusable.yml:41-45]().
- **flake8**: Enforces PEP8 and other style guidelines [.github/workflows/linters_reusable.yml:46-48]().
- **clang-format**: Validates C++ source code in `xformers/csrc`, excluding `autogen` directories [.github/workflows/linters_reusable.yml:49-56]().
- **Stable API Includes**: A custom check using `git grep` ensures that C++ files do not include non-stable PyTorch headers (e.g., anything in `ATen/` not under `csrc/stable/`) [.github/workflows/linters_reusable.yml:57-61]().

Sources: [.github/workflows/linters_reusable.yml:34-61](), [.github/workflows/linters.yml:1-10]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-env-build/action.yml](.github/actions/setup-env-build/action.yml)
- [.github/run-clang-format.py](.github/run-clang-format.py)
- [.github/selective_ci/selective_ci.py](.github/selective_ci/selective_ci.py)
- [.github/workflows/gpu_test_gh.yml](.github/workflows/gpu_test_gh.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [requirements-test.txt](requirements-test.txt)
- [tests/__init__.py](tests/__init__.py)
- [tests/multiprocessing_utils.py](tests/multiprocessing_utils.py)
- [tests/test_splitk_reference.py](tests/test_splitk_reference.py)
- [tests/utils.py](tests/utils.py)
- [xformers/benchmarks/__init__.py](xformers/benchmarks/__init__.py)
- [xformers/test.py](xformers/test.py)

</details>



## Purpose and Scope

The Testing Framework in xFormers provides a comprehensive infrastructure for validating code correctness, performance, and quality across multiple GPU architectures and configurations. This document covers the pytest-based test execution system, selective CI mechanism for optimized test runs, GPU test infrastructure, static analysis tools, and environment management for reproducible testing.

For information about performance benchmarking, see [Benchmarking Framework](#7.1). For build system details, see [Build System](#6.2). For CI/CD pipeline overview, see [CI/CD Pipeline](#8.2).

## Test Infrastructure Overview

The testing framework consists of multiple layers working together to ensure code quality while minimizing CI runtime through intelligent test selection and caching.

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer"]
        PRECOMMIT["Pre-commit Hooks<br/>.pre-commit-config.yaml"]
        LOCAL_PYTEST["pytest Local Execution"]
    end
    
    subgraph "CI Trigger & Selection"
        PR["Pull Request"]
        SELECTIVE["selective_ci.py<br/>Component-based filtering"]
        SELECTIVE_REQ["selective_ci/requirements.txt<br/>GitPython"]
    end
    
    subgraph "Test Execution Matrix"
        GPU_TEST["gpu_test_gh.yml<br/>H100 + T4 runners"]
        ENV_SETUP["setup-env-build/action.yml<br/>Environment creation"]
    end
    
    subgraph "Testing Tools"
        PYTEST["pytest 9.0.3<br/>Test runner"]
        PYTEST_COV["pytest-cov 6.0.0<br/>Coverage measurement"]
        PYTEST_TIMEOUT["pytest-timeout 2.3.1<br/>Test timeouts"]
        PYTEST_RANDOM["pytest-random-order 1.1.1<br/>Order randomization"]
    end
    
    subgraph "Static Analysis"
        UFMT["ufmt 2.8.0<br/>black + usort"]
        MYPY["mypy 1.10.0<br/>Type checking"]
        FLAKE8["flake8 6.1.0<br/>Linting"]
        PYRE["pyre-check 0.9.16<br/>Additional type checking"]
    end
    
    subgraph "Environment Management"
        MICROMAMBA["micromamba<br/>Fast conda alternative"]
        ENV_CACHE["Environment Cache<br/>Hash-based reuse"]
        CCACHE["ccache 4.8<br/>Compilation cache"]
    end
    
    DEV --> PRECOMMIT
    PRECOMMIT --> LOCAL_PYTEST
    
    PR --> SELECTIVE
    SELECTIVE --> SELECTIVE_REQ
    SELECTIVE --> GPU_TEST
    
    GPU_TEST --> ENV_SETUP
    
    ENV_SETUP --> MICROMAMBA
    ENV_SETUP --> ENV_CACHE
    ENV_SETUP --> CCACHE
    
    GPU_TEST --> PYTEST
    PYTEST --> PYTEST_COV
    PYTEST --> PYTEST_TIMEOUT
    PYTEST --> PYTEST_RANDOM
    
    style SELECTIVE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GPU_TEST fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PYTEST fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Testing Framework Architecture**

The framework uses **pytest** as the primary test runner with several plugins for enhanced functionality. The **selective CI** system intelligently filters which tests to run based on code changes, significantly reducing CI runtime for pull requests.

**Sources:** [requirements-test.txt:1-28](), [.github/workflows/gpu_test_gh.yml:1-103](), [.github/selective_ci/selective_ci.py:35-80]()

## pytest Configuration and Execution

### Test Dependencies

The test suite requires several pytest plugins configured in [requirements-test.txt:16-21]():

| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | 9.0.3 | Core test framework and runner |
| `pytest-cov` | 6.0.0 | Code coverage measurement and reporting |
| `pytest-timeout` | 2.3.1 | Automatic timeout for hanging tests |
| `pytest-random-order` | 1.1.1 | Randomize test execution order to detect dependencies |

### GPU Test Execution

The main GPU test workflow is defined in [.github/workflows/gpu_test_gh.yml:1-103](). Tests execute on two GPU architectures:

```mermaid
graph LR
    subgraph "Test Matrix"
        H100["H100-256GB<br/>SM 9.0a"]
        T4["4-core-ubuntu-gpu-t4<br/>SM 7.5"]
    end
    
    subgraph "Test Execution"
        PYTEST_CMD["pytest --verbose<br/>--random-order-bucket=global<br/>--maxfail=20<br/>--junitxml=test-results/junit.xml<br/>--cov-report=xml<br/>--cov=./"]
    end
    
    subgraph "Test Discovery"
        TEST_DIR["tests/<br/>All test files"]
    end
    
    subgraph "Result Reporting"
        JUNIT["JUnit XML<br/>test-results/junit.xml"]
        COVERAGE["Coverage XML<br/>XML format"]
        ACTION_REPORT["action-junit-report@v3<br/>GitHub UI integration"]
    end
    
    H100 --> PYTEST_CMD
    T4 --> PYTEST_CMD
    
    TEST_DIR --> PYTEST_CMD
    
    PYTEST_CMD --> JUNIT
    PYTEST_CMD --> COVERAGE
    
    JUNIT --> ACTION_REPORT
    
    style PYTEST_CMD fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: pytest Execution Flow**

The test command from [.github/workflows/gpu_test_gh.yml:97]():

```bash
python -m pytest --verbose --random-order-bucket=global --maxfail=20 --junitxml=test-results/junit.xml --cov-report=xml --cov=./ tests
```

**Command-line flags:**
- `--verbose`: Detailed test output with names and status.
- `--random-order-bucket=global`: Randomize test order across entire suite to detect hidden test dependencies.
- `--maxfail=20`: Stop after 20 failures to fail fast.
- `--junitxml`: Generate JUnit XML for GitHub Actions integration.
- `--cov-report=xml --cov=./`: Generate XML coverage report for the entire codebase.

### Test Validation Checks

Before running tests, several validation checks ensure proper build configuration:

**CUDA Context Initialization Check** [.github/workflows/gpu_test_gh.yml:86-90]():
```python
# Verify that importing xformers does not initialize CUDA context
# NOTE: we check GPU version by default to determine if triton should be used
# and this initializes CUDA context, unless we set `XFORMERS_ENABLE_TRITON`
XFORMERS_ENABLE_TRITON=1 python -c "import xformers; import xformers.ops; import torch; assert not torch.cuda.is_initialized()"
```

**PyTorch Stable API Check** [.github/workflows/gpu_test_gh.yml:91-94]():
```bash
# Ensure only stable PyTorch symbols are used in compiled extensions
bad_symbols=$(nm --dynamic --undefined-only --demangle xformers/_C.so | grep --extended-regexp "(torch|at|c10|c10d)::" || true)
if [[ $bad_symbols != "" ]]; then echo "These non-stable PyTorch symbols made it into the xFormers shared library:"; echo $bad_symbols; exit 1; fi
```

**Sources:** [.github/workflows/gpu_test_gh.yml:86-97]()

## Selective CI System

The selective CI system uses `selective_ci.py` to intelligently determine which tests are required based on file changes in a pull request.

```mermaid
graph TB
    subgraph "Change Detection"
        BASE_COMMIT["Base Commit<br/>github.event.pull_request.base.sha"]
        ALL_MODIFIED["all_modified_files<br/>Git diff result"]
    end
    
    subgraph "Selective CI Logic"
        SELECTIVE_PY["selective_ci.py"]
        COMPONENT_INFO["ComponentInfo<br/>name, files, dependencies"]
        DECISION["skip_module Decision"]
    end
    
    subgraph "Test Components"
        ATTENTION["attention<br/>tests/test_mem_eff_attention.py<br/>xformers/ops/fmha/*"]
        SP24["sp24<br/>tests/test_sparsity24.py<br/>xformers/ops/sp24.py"]
        SEQPAR["sequence_parallel_fused<br/>tests/test_seqpar.py<br/>xformers/ops/sequence_parallel_fused_ops.py"]
    end
    
    subgraph "Action"
        UNLINK["Path(f).unlink()<br/>Delete test if skipped"]
        SET_ENV["GITHUB_ENV<br/>Disable features"]
    end
    
    BASE_COMMIT --> ALL_MODIFIED
    ALL_MODIFIED --> SELECTIVE_PY
    SELECTIVE_PY --> COMPONENT_INFO
    COMPONENT_INFO --> DECISION
    
    DECISION -->|"SKIP"| UNLINK
    DECISION -->|"SKIP"| SET_ENV
    
    DECISION -->|"TEST"| ATTENTION
    DECISION -->|"TEST"| SP24
    DECISION -->|"TEST"| SEQPAR
```

**Diagram: Selective CI Logic and Component Mapping**

### Selective CI Execution

The selective CI script is invoked in pull requests at [.github/workflows/gpu_test_gh.yml:70-74]():

```bash
- name: Selective build/tests
  if: github.event_name == 'pull_request'
  run: |
    pip install -r .github/selective_ci/requirements.txt
    python .github/selective_ci/selective_ci.py --base_commit ${{ github.event.pull_request.base.sha }}
```

The script defines `ComponentInfo` objects that map source patterns to test files and dependencies [.github/selective_ci/selective_ci.py:15-28](). If a component is not modified, its associated test files are deleted from the local workspace using `Path(f).unlink()` [.github/selective_ci/selective_ci.py:148](), preventing `pytest` from discovering and running them.

### Component Definitions

| Component | Test Files (`files`) | Source Dependencies (`dependencies`) |
|-----------|----------------------|---------------------------------------|
| **attention** | `tests/test_mem_eff_attention.py`, `tests/test_fmha*.py`, etc. | `xformers/ops/fmha/*`, `third_party/cutlass`, `xformers/triton/*` |
| **sp24** | `tests/test_sparsity24.py` | `xformers/ops/sp24.py`, `xformers/csrc/sparse24/*` |
| **sequence_parallel_fused** | `tests/test_seqpar.py`, `tests/test_sequence_parallel_fused_ops.py` | `xformers/ops/sequence_parallel_fused_ops.py` |

**Sources:** [.github/selective_ci/selective_ci.py:35-80](), [.github/selective_ci/selective_ci.py:133-157]()

## GPU Test Infrastructure

### Test Runner Configuration

GPU tests run on GitHub-hosted runners with specific hardware configurations defined in [.github/workflows/gpu_test_gh.yml:26-34]():

```yaml
matrix:
  gpu:
    - runner: "h100-256GB"
      sm: "9.0a"
    - runner: "4-core-ubuntu-gpu-t4"
      sm: "7.5"
```

### Environment Setup Process

The environment setup uses `micromamba` for fast dependency management and `ccache` for accelerated compilation.

```mermaid
graph TB
    subgraph "Environment Hash"
        HASH_INPUTS["requirements*.txt<br/>arch + python version"]
        ENV_NAME_KEY["env_name_key<br/>sha224 hash"]
    end
    
    subgraph "Cache Logic"
        FINAL_ENV["final_env.is_file()"]
        ENV_CACHED["ENV_CACHED=1"]
    end
    
    subgraph "Setup Steps"
        MICROMAMBA["Install micromamba"]
        PIP_DEPS["pip install torch<br/>requirements-test.txt"]
        CCACHE_WRAP["nvcc-ccache<br/>g++-ccache"]
    end
    
    subgraph "Build"
        INSTALL_E["pip install -e .<br/>TORCH_CUDA_ARCH_LIST"]
    end
    
    HASH_INPUTS --> ENV_NAME_KEY
    ENV_NAME_KEY --> FINAL_ENV
    FINAL_ENV -->|"Yes"| ENV_CACHED
    FINAL_ENV -->|"No"| MICROMAMBA
    
    MICROMAMBA --> PIP_DEPS
    PIP_DEPS --> CCACHE_WRAP
    CCACHE_WRAP --> INSTALL_E
```

**Diagram: Environment Setup and Caching Flow**

### Environment Caching Strategy

The setup uses a content-based hashing strategy to reuse environments [.github/actions/setup-env-build/action.yml:17-41]():
1. **Hash Calculation**: The hash is derived from the `micromamba create` command, the content of all `requirement*.txt` files, the GPU architecture, and the current week [.github/actions/setup-env-build/action.yml:29-36]().
2. **Reuse**: If a file `env_{hash}.txt` exists, the system skips environment creation and activates the existing path [.github/actions/setup-env-build/action.yml:45-51]().

### ccache Integration

Compilation is accelerated by wrapping compilers with `ccache` [.github/actions/setup-env-build/action.yml:98-118]():
- `nvcc-ccache`: Calls `ccache nvcc "$@"` [.github/actions/setup-env-build/action.yml:103]().
- `g++-ccache`: Calls `ccache g++ "$@"` [.github/actions/setup-env-build/action.yml:114]().

The build is then invoked using these wrappers [.github/actions/setup-env-build/action.yml:144]():
```bash
PYTORCH_NVCC="$CONDA_PREFIX/bin/nvcc-ccache" CXX="g++-ccache" TORCH_CUDA_ARCH_LIST=${{ inputs.arch }} python -m pip install -v --no-build-isolation -e .
```

**Sources:** [.github/actions/setup-env-build/action.yml:1-157](), [.github/workflows/gpu_test_gh.yml:51-85]()

## Static Analysis and Linting

Code quality is enforced through pre-commit hooks and CI linting steps.

### Tool Configuration

The project utilizes several tools for static checking as listed in [requirements-test.txt:5-14]():
- **black**: Code formatting (v26.3.1).
- **ufmt**: Unified formatter combining `black` and `usort` (v2.8.0).
- **flake8**: Linting with copyright check (v6.1.0).
- **mypy**: Static type checking (v1.10.0).
- **pyre-check**: Facebook's performant type checker (v0.9.16).

### Pre-commit Hooks

The `.pre-commit-config.yaml` file defines the local check pipeline [.pre-commit-config.yaml:1-37]():
- **Standard hooks**: `trailing-whitespace`, `check-ast`, `check-merge-conflict`, `end-of-file-fixer` [.pre-commit-config.yaml:10-17]().
- **Formatting**: `ufmt` hook using specific versions of `black` and `usort` [.pre-commit-config.yaml:19-25]().
- **Linting**: `flake8` and `mypy` [.pre-commit-config.yaml:27-37]().

**Sources:** [requirements-test.txt:5-14](), [.pre-commit-config.yaml:1-37]()

## Test Utilities

The codebase provides specialized utilities for complex testing scenarios, particularly distributed training and floating-point accuracy.

### Multiprocessing and Distributed Testing

`tests/multiprocessing_utils.py` provides a robust infrastructure for testing distributed features:
- **SafeMpContext**: A wrapper around `multiprocessing` that ensures subprocesses are killed even if tests fail or hang [tests/multiprocessing_utils.py:17-67]().
- **ProcessPoolExecutorManager**: Manages a pool of workers for distributed tests, handling cleanup of GPU memory (`torch.cuda.empty_cache()`) and process groups [tests/multiprocessing_utils.py:142-188]().
- **launch_subprocesses**: A high-level helper to spawn `world_size` processes for testing collective operations [tests/multiprocessing_utils.py:189-218]().

### Numerical Accuracy Utilities

`tests/utils.py` contains critical helpers for validating kernel outputs:
- **assert_allclose**: A custom assertion that provides detailed error messages including the location and percentage of failing elements [tests/utils.py:105-132]().
- **maybe_use_cpu_ref**: A decorator that automatically moves tensors to CPU for reference implementation execution, useful for testing MTIA or other specialized hardware [tests/utils.py:48-76]().
- **disable_tf32**: A decorator that ensures tests run with full precision by disabling TensorFloat32 on NVIDIA GPUs [tests/utils.py:79-98]().

**Sources:** [tests/multiprocessing_utils.py:1-218](), [tests/utils.py:1-132]()

---

# Page: Code Quality Standards

# Code Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.flake8](.flake8)
- [.github/run-clang-format.py](.github/run-clang-format.py)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/linters_reusable.yml](.github/workflows/linters_reusable.yml)
- [.github/workflows/rocm_docker.yml](.github/workflows/rocm_docker.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [.isort.cfg](.isort.cfg)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pyre_configuration](.pyre_configuration)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/llama_inference/README.md](examples/llama_inference/README.md)
- [requirements-test.txt](requirements-test.txt)
- [stubs/torch/fft/__init__.pyi](stubs/torch/fft/__init__.pyi)
- [stubs/torch/linalg/__init__.pyi](stubs/torch/linalg/__init__.pyi)
- [stubs/torch/nn/functional.pyi](stubs/torch/nn/functional.pyi)
- [stubs/torch/nn/functional/__init__.pyi](stubs/torch/nn/functional/__init__.pyi)
- [stubs/torch/sparse/__init__.pyi](stubs/torch/sparse/__init__.pyi)
- [stubs/torch_stub_tests.py](stubs/torch_stub_tests.py)
- [tests/multiprocessing_utils.py](tests/multiprocessing_utils.py)

</details>



## Purpose and Scope

This document describes the code quality standards enforced in the xFormers repository, including automated formatting, linting, type checking, and contribution requirements. These standards ensure consistency, maintainability, and correctness across a complex codebase that integrates C++, CUDA, Triton, and Python.

For information about the testing framework and test organization, see [Testing Framework (8.3)](). For details about the CI/CD pipeline that enforces these standards, see [CI/CD Pipeline (8.2)](). For setting up your development environment to run these tools, see [Development Environment (8.1)]().

---

## Pre-commit Hooks System

xFormers uses `pre-commit` to automatically enforce code quality standards before code is committed. The configuration is defined in [.pre-commit-config.yaml:1-37]() and runs multiple checks on every commit.

### Hook Configuration

```mermaid
graph TB
    subgraph "Git Commit Flow"
        COMMIT["git commit"]
        PRECOMMIT["pre-commit framework"]
        SUCCESS["Commit succeeds"]
        FAIL["Commit blocked"]
    end
    
    subgraph "Standard Hooks"
        TRAILING["trailing-whitespace<br/>Remove trailing spaces"]
        AST["check-ast<br/>Validate Python syntax"]
        MERGE["check-merge-conflict<br/>Detect conflict markers"]
        BRANCH["no-commit-to-branch<br/>Protect master branch"]
        LARGE["check-added-large-files<br/>Max 500KB"]
        EOF["end-of-file-fixer<br/>Ensure newline at EOF"]
    end
    
    subgraph "Formatting Hooks"
        UFMT["ufmt<br/>Unified formatter"]
        BLACK["black == 26.3.1<br/>Code formatter"]
        USORT["usort == 1.0.8.post1<br/>Import sorter"]
    end
    
    subgraph "Analysis Hooks"
        FLAKE8["flake8 == 6.1.0<br/>Linter"]
        COPYRIGHT["flake8-copyright<br/>License headers"]
        MYPY["mypy == 1.10.0<br/>Type checker"]
    end
    
    COMMIT --> PRECOMMIT
    PRECOMMIT --> TRAILING
    PRECOMMIT --> AST
    PRECOMMIT --> MERGE
    PRECOMMIT --> BRANCH
    PRECOMMIT --> LARGE
    PRECOMMIT --> EOF
    
    PRECOMMIT --> UFMT
    UFMT --> BLACK
    UFMT --> USORT
    
    PRECOMMIT --> FLAKE8
    FLAKE8 --> COPYRIGHT
    PRECOMMIT --> MYPY
    
    TRAILING --> SUCCESS
    AST --> SUCCESS
    MERGE --> SUCCESS
    BRANCH --> SUCCESS
    LARGE --> SUCCESS
    EOF --> SUCCESS
    BLACK --> SUCCESS
    USORT --> SUCCESS
    FLAKE8 --> SUCCESS
    COPYRIGHT --> SUCCESS
    MYPY --> SUCCESS
    
    TRAILING --> FAIL
    AST --> FAIL
    MERGE --> FAIL
    BRANCH --> FAIL
    LARGE --> FAIL
    FLAKE8 --> FAIL
    MYPY --> FAIL
```

**Sources:** [.pre-commit-config.yaml:1-37](), [requirements-test.txt:6-14]()

### Excluded Paths and Branch Protection
- **Excluded Paths:** Pre-commit hooks are configured to ignore `build/` and `stubs/` directories via [.pre-commit-config.yaml:1]().
- **Branch Protection:** Direct commits to the `master` branch are blocked, requiring all changes to be submitted via Pull Requests [.pre-commit-config.yaml:13-14]().
- **File Size:** Files larger than 500KB are blocked to prevent accidental commits of binary artifacts or datasets [.pre-commit-config.yaml:15-16]().

---

## Code Formatting Standards

xFormers uses a unified formatting approach with `ufmt`, which orchestrates `black` and `usort` to ensure consistent code style and import organization.

### Formatting Tool Chain

| Tool | Version | Purpose | Configuration |
|------|---------|---------|---------------|
| **ufmt** | 2.8.0 | Unified formatter orchestrator | [requirements-test.txt:8]() |
| **black** | 26.3.1 | Code formatting | [requirements-test.txt:6]() |
| **usort** | 1.0.8.post1 | Import sorting | [requirements-test.txt:9]() |
| **stdlibs** | 2024.1.28 | Standard library definitions | [requirements-test.txt:7]() |

### Import Sorting
`usort` organizes imports into standardized sections. Third-party packages recognized by the project are configured in [.isort.cfg:2](), including `torch`, `numpy`, `triton`, and `fvcore`.

### C++/CUDA Formatting
For C++ and CUDA source files located in `xformers/csrc`, the project uses `clang-format`. The CI pipeline runs a wrapper script [./.github/run-clang-format.py]() to check formatting across multiple files in parallel, excluding autogenerated files like those in `*fmha/autogen` [.github/workflows/linters_reusable.yml:56]().

**Sources:** [requirements-test.txt:6-9](), [.pre-commit-config.yaml:19-26](), [.isort.cfg:1-3](), [.github/run-clang-format.py:22-27]()

---

## Linting and Static Analysis

### Flake8 Configuration
xFormers uses `flake8` version `6.1.0` for static code analysis. The configuration in [.flake8:1-11]() defines the following rules:
- **Max Line Length:** 140 characters [.flake8:6]().
- **Error Selection:** Selects `E`, `F`, `W`, and `C` codes [.flake8:8]().
- **Ignored Rules:** Specifically ignores `W503` (line break before binary operator), `E203` (whitespace before ':'), and `E704` (multiple statements on one line - def) [.flake8:10]().
- **Copyright Check:** Enabled via `flake8-copyright` [.flake8:7]().

### Copyright Header Enforcement
The `flake8-copyright` plugin ensures all Python files contain the proper license header. The required regexp is: `Copyright \(c\) Facebook, Inc. and its affiliates. All Rights Reserved` [.flake8:9]().

### PyTorch Stable API Includes
The CI environment enforces the use of stable PyTorch include paths. It checks that C++ files do not include headers directly from `torch/`, `ATen/`, or `c10/` unless they are within `torch/headeronly/` or `torch/csrc/stable/` [.github/workflows/linters_reusable.yml:60-61]().

**Sources:** [.flake8:1-11](), [requirements-test.txt:10-11](), [.github/workflows/linters_reusable.yml:46-61]()

---

## Type Checking

xFormers employs two type checkers: `mypy` and `pyre-check`.

### Type Checking Tools

| Tool | Version | Purpose |
|------|---------|---------|
| **mypy** | 1.10.0 | Standard static type checker used in pre-commit and CI |
| **pyre-check** | 0.9.16 | Facebook's high-performance type checker |
| **pyre-extensions** | 0.0.29 | Support for advanced type features used in the codebase |

### Configuration and Stubs
- **Mypy CI Execution:** Mypy is run with `--ignore-missing-imports` and `--scripts-are-modules`, excluding `build/`, `stubs/`, `third_party/`, and `examples/` [.github/workflows/linters_reusable.yml:45]().
- **Pyre Configuration:** Configured via [.pyre_configuration:1-8](). It ignores errors in `xformers/benchmarks/` and includes the `stubs/` directory for type definitions [.pyre_configuration:2-5]().
- **Type Stubs:** The repository maintains custom type stubs for components like `torch.nn.functional` and `torch.sparse` to improve type inference accuracy [stubs/torch/nn/functional.pyi:1](), [stubs/torch/sparse/__init__.pyi:1]().

**Sources:** [requirements-test.txt:12-14](), [.pyre_configuration:1-8](), [.github/workflows/linters_reusable.yml:41-45]()

---

## Testing Standards

### Testing Framework
xFormers uses `pytest` for unit testing. The test suite is designed to handle complex scenarios, including multi-GPU distributed tests.

| Tool | Version | Purpose |
|------|---------|---------|
| **pytest** | 9.0.3 | Core testing framework |
| **pytest-cov** | 6.0.0 | Coverage measurement (excludes `docs/`, `tests/`, and `third_party/`) |
| **pytest-timeout** | 2.3.1 | Prevents tests from hanging (crucial for CUDA kernels) |
| **pytest-random-order** | 1.1.1 | Detects state leakage between tests |

### Distributed Test Isolation
For testing distributed components, xFormers utilizes a `SafeMpContext` based on the `spawn` multiprocessing method to ensure clean process termination and avoid GPU memory leaks [tests/multiprocessing_utils.py:17-41]().

```mermaid
graph TD
    subgraph "Test Execution Space"
        PYTEST["pytest process"]
        POOL["ProcessPoolExecutorManager"]
    end

    subgraph "Subprocess Environment"
        SAFE_CTX["SafeMpContext (spawn)"]
        CHILD["Child Process (Rank N)"]
        USER_FN["user_fn (Test Logic)"]
    end

    PYTEST --> POOL
    POOL --> SAFE_CTX
    SAFE_CTX --> CHILD
    CHILD --> USER_FN
    USER_FN --> GC["gc.collect() / empty_cache()"]
```

**Sources:** [requirements-test.txt:17-20](), [.coveragerc:1-10](), [tests/multiprocessing_utils.py:17-41](), [tests/multiprocessing_utils.py:142-188]()

---

## Contribution Guidelines

### Pull Request Process
1. **Fork and Branch:** Create a branch from `main` [CONTRIBUTING.md:16]().
2. **Tests and Docs:** Add tests for new features and update documentation for API changes [CONTRIBUTING.md:17-18]().
3. **CLA:** Complete the Contributor License Agreement [CONTRIBUTING.md:21]().
4. **Formatting:** Run `ufmt format`, `flake8`, and `mypy` before opening a PR [CONTRIBUTING.md:54-60]().

### Commit Message Format
xFormers follows the AngularJS commit convention [CONTRIBUTING.md:119-129](). Messages must consist of a header, body, and footer, with lines limited to 100 characters.

**Allowed Types:**
- `feat`: New feature
- `fix`: Bug fix
- `cleanup`: Formatting, dead code removal
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `perf`: Performance improvement
- `test`: Adding/fixing tests
- `chore`: Build process/auxiliary tool changes
- `docs`: Documentation only

**Sources:** [CONTRIBUTING.md:1-153]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [tests/test_mem_eff_attention.py](tests/test_mem_eff_attention.py)
- [tests/test_seqpar.py](tests/test_seqpar.py)
- [tests/test_sequence_parallel_fused_ops.py](tests/test_sequence_parallel_fused_ops.py)
- [tests/test_sparsity24.py](tests/test_sparsity24.py)
- [version.txt](version.txt)
- [xformers/attn_bias_utils.py](xformers/attn_bias_utils.py)
- [xformers/benchmarks/benchmark_sequence_parallel_fused.py](xformers/benchmarks/benchmark_sequence_parallel_fused.py)
- [xformers/csrc/sparse24/sparse24.cpp](xformers/csrc/sparse24/sparse24.cpp)
- [xformers/csrc/sparse24/sparse24_metadata.h](xformers/csrc/sparse24/sparse24_metadata.h)
- [xformers/ops/__init__.py](xformers/ops/__init__.py)
- [xformers/ops/fmha/__init__.py](xformers/ops/fmha/__init__.py)
- [xformers/ops/fmha/attn_bias.py](xformers/ops/fmha/attn_bias.py)
- [xformers/ops/fmha/ck.py](xformers/ops/fmha/ck.py)
- [xformers/ops/fmha/common.py](xformers/ops/fmha/common.py)
- [xformers/ops/seqpar.py](xformers/ops/seqpar.py)
- [xformers/ops/sequence_parallel_fused_ops.py](xformers/ops/sequence_parallel_fused_ops.py)
- [xformers/ops/sp24.py](xformers/ops/sp24.py)
- [xformers/ops/tiled_matmul.py](xformers/ops/tiled_matmul.py)

</details>



This glossary provides definitions and technical context for terms, abbreviations, and domain-specific concepts used throughout the xFormers codebase. It is intended to bridge the gap between high-level Transformer concepts and their specific implementations in xFormers.

## Core Concepts & Abbreviations

### fMHA (Fused Multi-Head Attention)
The flagship feature of xFormers, referring to a collection of kernels that compute the attention mechanism (Query-Key-Value interaction) without materializing the full $N \times N$ attention matrix in memory. 
*   **Implementation**: Dispatched via `memory_efficient_attention` [xformers/ops/fmha/__init__.py:38-38]().
*   **Mechanism**: Uses tiling and online softmax (recomputation) to reduce memory complexity from $O(N^2)$ to $O(N)$.

### BMHK / BMK
Internal tensor dimension notation used for dispatching and validation.
*   **BMHK**: Batch (B), Query Sequence Length (M), Number of Heads (H), Head Dimension (K).
*   **BMK**: A collapsed representation where $M$ and $H$ are sometimes merged or treated as a single sequence dimension for certain backends.
*   **Utility**: Functions like `bmk2bmhk` are used to reshape tensors between these formats for specific kernel requirements [xformers/ops/fmha/common.py:13-13]().

### GQA (Grouped Query Attention)
A variant of attention where multiple query heads share a single Key/Value head. xFormers backends like CUTLASS and Flash Attention support GQA by handling broadcasted KV heads internally [tests/test_mem_eff_attention.py:172-173]().

### LSE (Log-Sum-Exp)
The log-sum-exp of the attention scores, used during the forward pass to normalize the softmax and required during the backward pass for gradient computation.
*   **Code Pointer**: `VARLEN_LSE_PACKED` indicates if the backend stores LSE in a specific format for variable-length sequences [tests/test_mem_eff_attention.py:134-134]().

### Split-K
An optimization strategy for attention where the "K" dimension (sequence length of Keys/Values) is split across multiple thread blocks to increase parallelism. This is particularly effective when the query sequence length is small but the key sequence length is very large.
*   **Backends**: Implemented in Triton (`triton_splitk`) and Composable Kernel (`MemoryEfficientAttentionSplitKCkOp`) [xformers/ops/fmha/__init__.py:48-69]().

---

## Backend Frameworks

| Term | Description | Code Reference |
| :--- | :--- | :--- |
| **CUTLASS** | NVIDIA's library for high-performance GEMM and attention. xFormers uses it for various GPU architectures, including Blackwell. | [xformers/ops/fmha/cutlass.py:1-1]() |
| **CK** | Composable Kernel. AMD's library for performance-critical kernels on ROCm. | [xformers/ops/fmha/ck.py:6-6]() |
| **Triton** | A language and compiler for custom DNN kernels. Used in xFormers for the Split-K attention implementation. | [xformers/ops/fmha/triton_splitk.py:1-1]() |

---

## Distributed & Parallelism

### seqpar (Sequence Parallelism)
Distributes the sequence dimension across multiple GPUs. xFormers provides fused operations to overlap the communication (All-Gather/Reduce-Scatter) with the computation (Linear layers).
*   **Key Ops**: `fused_allgather_and_linear` and `fused_linear_and_reducescatter` [xformers/ops/sequence_parallel_fused_ops.py:100-100]().

### modpar (Model Parallelism)
Splits model weights across GPUs (Column or Row parallel).
*   **Layers**: `ColumnParallelLinear` and `RowParallelLinear` [xformers/ops/modpar_layers.py:29-29]().

### symm_mem (Symmetric Memory)
A PyTorch abstraction for low-latency communication over NVLink. xFormers uses it to manage IPC (Inter-Process Communication) buffers for fused sequence parallel operations [xformers/ops/sequence_parallel_fused_ops.py:12-12]().

---

## Specialized Terminology

### SP24 (2:4 Structured Sparsity)
NVIDIA Ampere and later architectures support 2:4 sparsity, where 2 out of every 4 elements in a weight matrix are zero.
*   **Entity**: `Sparse24Tensor` manages the metadata and packed values [xformers/ops/sp24.py:43-43]().
*   **Algorithm**: `sparsify24` converts dense tensors to the 2:4 format using algorithms like `largest_abs_values_greedy` [tests/test_sparsity24.py:109-109]().

### SwiGLU
An activation function (Swish-Gated Linear Unit) commonly used in LLMs (e.g., Llama). xFormers provides a fused implementation [xformers/ops/swiglu_op.py:44-44]().

### RoPE (Rotary Positional Embeddings)
A method of injecting positional information into the attention mechanism. xFormers includes a `rope_padded` implementation that handles sequences with varying lengths efficiently [xformers/ops/rope_padded.py:33-33]().

---

## Data Flow & Architecture Diagrams

### fMHA Operator Dispatch Flow
This diagram illustrates how a call to `memory_efficient_attention` is routed through the dispatch system to a specific hardware backend.

```mermaid
graph TD
    UserCall["memory_efficient_attention()"] --> Dispatch["dispatch._dispatch_fw()"]
    Dispatch --> PriorityList["_dispatch_fw_priority_list"]
    
    subgraph Backends ["Backend Selection"]
        FA3["flash3.FwOp (H100+)"]
        FA2["flash.FwOp (Ampere/Lovelace)"]
        CUTLASS["cutlass.FwOp (General CUDA)"]
        CK["ck.FwOp (ROCm)"]
    end

    PriorityList -->|Check hardware/Inputs| FA3
    PriorityList -->|Fallback| FA2
    PriorityList -->|Fallback| CUTLASS
    PriorityList -->|If AMD| CK

    FA3 --> Kernel["CUDA/HIP Kernel"]
    FA2 --> Kernel
    CUTLASS --> Kernel
    CK --> Kernel
```
*Sources: [xformers/ops/fmha/dispatch.py:54-54](), [xformers/ops/fmha/__init__.py:34-35](), [tests/test_mem_eff_attention.py:126-139]()*

### Sequence Parallelism Fused Communication
This diagram shows the interaction between communication and computation in the `_FusedSequenceParallel` class.

```mermaid
graph LR
    subgraph GPU_Rank_0 ["GPU Rank 0"]
        Buf0["symm_mem.get_buffer()"]
        Matmul0["my_matmul()"]
    end

    subgraph GPU_Rank_1 ["GPU Rank 1"]
        Buf1["symm_mem.get_buffer()"]
        Matmul1["my_matmul()"]
    end

    Buf0 -- "IPC / NVLink" --> Buf1
    Matmul0 -.->|Overlap| Comm0["fused_allgather_and_linear"]
    Comm0 -->|Signal| Sync["symm_mem.put_signal()"]
    Sync -->|Wait| Wait["symm_mem.wait_signal()"]
```
*Sources: [xformers/ops/sequence_parallel_fused_ops.py:26-66](), [xformers/ops/sequence_parallel_fused_ops.py:120-146]()*

### 2:4 Sparsity Metadata Structure
The relationship between a dense tensor and its sparse representation in the `sp24` module.

```mermaid
graph TD
    Dense["Dense Tensor (4 elements)"] --> Sparsify["sparsify24()"]
    Sparsify --> S24["Sparse24Tensor"]
    
    subgraph SparseRepresentation ["Sparse24Tensor Internal"]
        Packed["packed: float16 (2 non-zero values)"]
        Meta["meta: uint16 (indices)"]
        ThreadMask["threads_masks: bitmask"]
    end
    
    S24 --> Packed
    S24 --> Meta
    S24 --> ThreadMask
```
*Sources: [xformers/ops/sp24.py:123-137](), [xformers/ops/sp24.py:188-200](), [tests/test_sparsity24.py:214-221]()*