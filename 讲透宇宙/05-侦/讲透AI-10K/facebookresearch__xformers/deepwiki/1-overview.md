<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 1 Overview · fetched 2026-11-19 -->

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

