<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [flash_attn/__init__.py](flash_attn/__init__.py)
- [flash_attn/cute/flash_fwd.py](flash_attn/cute/flash_fwd.py)
- [flash_attn/cute/flash_fwd_sm100.py](flash_attn/cute/flash_fwd_sm100.py)
- [flash_attn/cute/interface.py](flash_attn/cute/interface.py)
- [flash_attn/cute/mask.py](flash_attn/cute/mask.py)
- [flash_attn/cute/softmax.py](flash_attn/cute/softmax.py)
- [flash_attn/cute/utils.py](flash_attn/cute/utils.py)
- [hopper/flash.h](hopper/flash.h)
- [hopper/flash_api.cpp](hopper/flash_api.cpp)
- [hopper/flash_attn_interface.py](hopper/flash_attn_interface.py)
- [hopper/flash_fwd_launch_template.h](hopper/flash_fwd_launch_template.h)
- [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp](hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp)
- [hopper/setup.py](hopper/setup.py)
- [hopper/test_flash_attn.py](hopper/test_flash_attn.py)
- [hopper/utils.h](hopper/utils.h)
- [setup.py](setup.py)
- [tests/cute/test_flash_attn.py](tests/cute/test_flash_attn.py)
- [tests/cute/test_flash_attn_race_condition.py](tests/cute/test_flash_attn_race_condition.py)
- [training/Dockerfile](training/Dockerfile)

</details>



This page introduces the FlashAttention repository, its overall purpose, the hardware it targets, the distinct implementation paths it provides, and the major subsystems it contains. For installation steps see [Installation and Setup](#1.1). For the build system and pre-built wheel distribution see [Build System and Binary Distribution](#1.2). For a detailed per-architecture, per-feature availability matrix see [Architecture Support Matrix](#1.3).

---

## Purpose

FlashAttention is a CUDA/ROCm library that implements IO-aware scaled dot-product attention. It computes `softmax(Q @ K^T * scale) @ V` in sub-quadratic HBM traffic by tiling the computation and keeping intermediates in on-chip SRAM, avoiding materializing the full N×N attention matrix. The library exposes a Python API backed by compiled GPU kernels and integrates directly with PyTorch autograd.

The current package version is `2.8.4` ([flash_attn/__init__.py:6]()).

---

## Key Capabilities

| Feature | Supported |
|---|---|
| Data types | FP16, BF16 (all paths); FP8 forward (FA3 Hopper C++) |
| Attention variants | Standard, causal, sliding-window local |
| Sequence handling | Fixed-length batches, variable-length (`cu_seqlens`) |
| Multi-head variants | MHA, GQA, MQA |
| KV caching | Dense cache, paged (block table) cache |
| Custom score modification | `score_mod`, `mask_mod` callables (CuTe DSL path) |
| Block-sparse attention | Pre-computed sparsity patterns (CuTe DSL path) |
| Head dimensions | Up to 256; `(hdim_qk, hdim_v) = (192, 128)` on Blackwell |
| Positional encodings | RoPE, ALiBi |
| Backward pass | Full gradient support for Q, K, V |

---

## Three Implementation Variants

The repository provides three distinct FlashAttention implementations, each targeting different hardware and use cases. All three can be installed and used independently or co-installed.

**FlashAttention Implementation Variants**

```mermaid
flowchart TB
    User["User Application"]
    
    subgraph FA2["FlashAttention-2 (Production)"]
        FA2_API["flash_attn.flash_attn_func"]
        FA2_EXT["flash_attn_2_cuda\n(C++ extension)"]
        FA2_SRC["csrc/flash_attn/"]
        FA2_SETUP["setup.py"]
        FA2_API --> FA2_EXT --> FA2_SRC
    end
    
    subgraph FA3["FlashAttention-3 (Hopper Optimized)"]
        FA3_API["hopper.flash_attn_func"]
        FA3_OPS["torch.ops.flash_attn_3"]
        FA3_SRC["hopper/*.cpp, *.hpp"]
        FA3_SETUP["hopper/setup.py"]
        FA3_API --> FA3_OPS --> FA3_SRC
    end
    
    subgraph FA4["FlashAttention-4 (CuTe DSL)"]
        FA4_API["flash_attn.cute.flash_attn_func"]
        FA4_FWD["FlashAttentionForwardSm80/90/100"]
        FA4_BWD["FlashAttentionBackwardSm80/90/100"]
        FA4_CACHE["JITPersistentCache"]
        FA4_SETUP["flash_attn/cute/pyproject.toml"]
        FA4_API --> FA4_FWD
        FA4_API --> FA4_BWD
        FA4_FWD --> FA4_CACHE
        FA4_BWD --> FA4_CACHE
    end
    
    subgraph ROCm["AMD ROCm Backend"]
        ROCm_CK["Composable Kernel"]
        ROCm_Triton["Triton Backend"]
    end
    
    User --> FA2
    User --> FA3
    User --> FA4
    User --> ROCm
    
    FA2 -.->|"SM80/90/100"| NVIDIA["NVIDIA GPUs"]
    FA3 -.->|"SM90 only"| NVIDIA
    FA4 -.->|"SM80/90/100/120"| NVIDIA
    ROCm -.->|"MI200/300"| AMD["AMD GPUs"]
```

Sources: [flash_attn/__init__.py:1-17](), [flash_attn/cute/interface.py:1-65](), [hopper/flash_attn_interface.py:1-20](), [setup.py:54-73](), [hopper/setup.py:36-60]()

---

### FlashAttention-2 (FA2): Production C++/CUDA

The stable, production-grade implementation shipped as a C++ extension. Built from `csrc/flash_attn/` using CUTLASS templates.

**Package**: `flash-attn` (PyPI)  
**Import**: `from flash_attn import flash_attn_func`  
**Build**: `setup.py` with `CUDAExtension`  
**Targets**: SM80 (Ampere), SM90 (Hopper), SM100/110/120 (Blackwell family)

Public API functions from `flash_attn/__init__.py`:
- `flash_attn_func` — main entry point for Q, K, V tensors
- `flash_attn_qkvpacked_func` — QKV packed as single tensor
- `flash_attn_kvpacked_func` — KV packed, Q separate
- `flash_attn_varlen_func` — variable-length sequences with `cu_seqlens`
- `flash_attn_varlen_qkvpacked_func` — varlen + QKV packed
- `flash_attn_varlen_kvpacked_func` — varlen + KV packed
- `flash_attn_with_kvcache` — incremental decoding with KV cache

Backend implementation: `csrc/flash_attn/flash_api.cpp` dispatches to templated kernels in `csrc/flash_attn/src/`. Kernel selection via `ARCH_SWITCH` macros based on runtime architecture detection.

Compilation generates 200+ wheel variants covering: OS × Python version (3.10-3.13) × PyTorch version (2.6-2.10) × CUDA version (12.9, 13.0) × CXX11_ABI × architecture flags.

See [Installation and Build System](#2) and [FlashAttention-2 Python Interface](#3.1).

Sources: [flash_attn/__init__.py:8-16](), [setup.py:297-385](), [.github/workflows/publish.yml:32-78]()

---

### FlashAttention-3 (FA3): Hopper-Optimized C++

Standalone implementation in `hopper/` subdirectory, optimized for H100/H800 (SM90). Uses Hopper-specific instructions: TMA (Tensor Memory Accelerator) for async data movement, GMMA (Generic Matrix Multiply Accumulate), warp specialization.

**Package**: `flash_attn_3` (PyPI, co-installable with FA2)  
**Import**: `from hopper import flash_attn_func`  
**Build**: `hopper/setup.py` with SM90-only compilation  
**Targets**: SM90 (Hopper) exclusively  
**Features**: FP16/BF16 forward + backward, FP8 forward

Entry point: `hopper/flash_attn_interface.py` defines `torch.ops.flash_attn_3.fwd` and `torch.ops.flash_attn_3.bwd` custom ops. Backend implementation in `hopper/flash_fwd_launch_template.h` and `hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp`.

Provides significant speedup over FA2 on H100 for certain head dimensions and sequence lengths (see benchmarks in README.md).

See [FlashAttention-3 C++ Kernels](#5.1).

Sources: [hopper/flash_attn_interface.py:10-21](), [hopper/setup.py:36-60](), [hopper/flash_api.cpp:19-36]()

---

### FlashAttention-4 (FA4): CuTe DSL Python

Pure Python implementation using NVIDIA's `cutlass` DSL (`nvidia-cutlass-dsl==4.2.0`). Kernels authored as Python classes with `@cute.jit` decorators, JIT-compiled to CUDA on first invocation.

**Package**: `flash-attn-4` (PyPI, co-installable)  
**Import**: `from flash_attn.cute import flash_attn_func`  
**Build**: No compilation; pure Python package  
**Targets**: SM80 (Ampere), SM90 (Hopper), SM100/SM120 (Blackwell)  
**Unique Features**: `score_mod`, `mask_mod`, block sparsity, paged KV (SM100)

Entry point: `flash_attn/cute/interface.py` functions `_flash_attn_fwd` and `_flash_attn_bwd`.

Architecture dispatch at [flash_attn/cute/interface.py:666-760]():
- `arch // 10 == 8` → `FlashAttentionForwardSm80` (4 warps, SM80 MMA)
- `arch // 10 == 9` → `FlashAttentionForwardSm90` (12 warps, intra-WG overlap)
- `arch // 10 in [10, 11]` → `FlashAttentionForwardSm100` (16 warps, TMEM, 2CTA instructions)
- `arch // 10 == 12` → `FlashAttentionForwardSm120` (4 warps, SM80 MMA + SM120 SMEM capacity)

JIT compilation caching: `_flash_attn_fwd.compile_cache` dict keyed by `(dtype, head_dim, qhead_per_kvhead, causal, score_mod_hash, ...)` tuple. Persistent disk cache in `JITPersistentCache` ([flash_attn/cute/cache_utils.py]()).

Backward pass: `FlashAttentionBackwardSm80/90/100` with tile schedulers (`VarlenScheduler`, `LPTScheduler` for longest-tile-first).

See [FlashAttention-4 Python Interface](#3.2) and [JIT Compilation and Caching](#9).

Sources: [flash_attn/cute/interface.py:1-65](), [flash_attn/cute/flash_fwd_sm100.py:64-182](), [flash_attn/cute/cache_utils.py]()

---

### AMD ROCm Backend

Two sub-backends selectable at build time:

**Composable Kernel (CK)** — default ROCm backend  
- Source: `csrc/flash_attn_ck/`
- Entry points: `mha_fwd`, `mha_bwd`, `mha_varlen_fwd`, `mha_varlen_bwd`, `mha_fwd_kvcache`
- Supports: MI200x, MI250x, MI300x, MI355x
- Datatypes: FP16, BF16
- Build flag: default when `IS_HIP_EXTENSION=True`

**Triton Backend** — experimental  
- Source: `third_party/aiter` submodule
- Enable: `FLASH_ATTENTION_TRITON_AMD_ENABLE=TRUE`
- Supports: CDNA (MI200, MI300), RDNA
- Datatypes: FP16, BF16, FP32, FP8
- Features: MQA/GQA, dropout, RoPE, ALiBi, paged attention

Dispatcher: `flash_attn/flash_attn_interface.py` detects ROCm environment and routes to appropriate backend.

See [AMD ROCm Backend](#6.3).

Sources: [setup.py:386-446](), [README.md:131-200]()

---

## Hardware Architecture Support

**Architecture vs. Implementation Path**

```mermaid
flowchart LR
    subgraph "NVIDIA CUDA"
        SM80["SM80 Ampere\n(A100, A10, RTX 30xx)"]
        SM90["SM90 Hopper\n(H100, H800)"]
        SM100["SM100 Blackwell\n(B100, B200)"]
        SM110["SM110 Thor / SM103 GB10x"]
        SM120["SM120 Blackwell variant"]
    end

    subgraph "AMD ROCm"
        CDNA["CDNA\n(MI200x, MI300x, MI355x)"]
        RDNA["RDNA"]
    end

    subgraph "Implementation Classes"
        P1["flash_attn_2_cuda\n(C++ CUTLASS)"]
        P2SM90["FlashAttentionForwardSm90\nFlashAttentionBackwardSm90"]
        P2SM100["FlashAttentionForwardSm100\nFlashAttentionBackwardSm100"]
        P2SM80["FlashAttentionForwardSm80\nFlashAttentionBackwardSm80"]
        P3["hopper/ FA3 C++\nFlashAttnFwdSm90"]
        P4CK["csrc/flash_attn_ck CK kernels"]
        P4T["Triton AMD kernels"]
    end

    SM80 --> P1
    SM90 --> P1
    SM90 --> P2SM90
    SM90 --> P3
    SM100 --> P2SM100
    SM110 --> P2SM100
    SM120 --> P1
    SM80 --> P2SM80
    CDNA --> P4CK
    CDNA --> P4T
    RDNA --> P4T
```

Sources: [flash_attn/cute/interface.py:251-495](), [flash_attn/cute/flash_fwd_sm100.py:110-111](), [setup.py:98-148]()

| Architecture | Compute | FA2 | FA3 | FA4 Fwd | FA4 Bwd | FP8 |
|---|---|---|---|---|---|---|
| Ampere | SM80 | ✓ | — | ✓ | ✓ | — |
| Hopper | SM90 | ✓ | ✓ | ✓ | ✓ | ✓ (FA3) |
| Blackwell | SM100 | ✓ | — | ✓ | ✓ | — |
| Thor | SM110 | ✓ | — | ✓ | ✓ | — |
| Blackwell GeForce | SM120 | ✓ | — | ✓ | — | — |
| AMD CDNA | — | ✓ (CK/Triton) | — | — | — | ✓ (Triton) |

**Head Dimension Support by Implementation:**

| Head Dim | FA2 | FA3 | FA4 SM90 | FA4 SM100 |
|---|---|---|---|---|
| 32-128 | ✓ | ✓ | ✓ | ✓ |
| 192 | ✓ | ✓ | ✓ | ✓ (hdim_v=128) |
| 256 | ✓ | ✓ | ✓ | — |
| (192, 128) | — | — | — | ✓ (DeepSeek) |

**Feature Availability:**

| Feature | FA2 | FA3 | FA4 |
|---|---|---|---|
| Variable-length sequences | ✓ | ✓ | ✓ |
| Causal / local attention | ✓ | ✓ | ✓ |
| GQA / MQA | ✓ | ✓ | ✓ |
| KV cache (dense) | ✓ | ✓ | ✓ |
| Paged KV cache | ✓ | ✓ | ✓ (SM100) |
| Split-KV | ✓ | ✓ | ✓ (SM100) |
| RoPE | ✓ | ✓ | — |
| ALiBi | ✓ | ✓ | — |
| `score_mod` / `mask_mod` | — | — | ✓ |
| Block sparsity | — | — | ✓ |
| Deterministic backward | ✓ | ✓ | ✓ |

Sources: [flash_attn/cute/interface.py:101-117](), [flash_attn/cute/flash_fwd_sm100.py:64-113](), [hopper/flash_attn_interface.py](), [setup.py:100-150]()

---

## Repository Structure

```mermaid
flowchart TD
    ROOT["flash-attention/"]

    ROOT --> FA["flash_attn/\nPython package"]
    ROOT --> CSRC["csrc/\nC++ / CUDA source"]
    ROOT --> HOPPER["hopper/\nFA3 standalone"]
    ROOT --> TESTS["tests/"]
    ROOT --> SETUP["setup.py"]

    FA --> FAI["flash_attn_interface.py\nC++ extension wrapper"]
    FA --> CUTE["cute/\nCuTe DSL kernels"]
    FA --> MODULES["modules/\nMHA, GPT models"]
    FA --> LAYERS["layers/\nRoPE, ALiBi"]
    FA --> OPS["ops/\nfused_dense, rms_norm"]

    CUTE --> CIFACE["interface.py\n_flash_attn_fwd / _flash_attn_bwd"]
    CUTE --> CFWD["flash_fwd.py\nFlashAttentionForwardSm90/Sm80"]
    CUTE --> CFWD100["flash_fwd_sm100.py\nFlashAttentionForwardSm100"]
    CUTE --> CBWD["flash_bwd.py / flash_bwd_sm90.py\nflash_bwd_sm100.py"]
    CUTE --> COMBINE["flash_fwd_combine.py\nFlashAttentionForwardCombine"]

    CSRC --> FA_CSRC["flash_attn/\nflash_api.cpp\nflash_fwd_kernel.h\nflash_bwd_kernel.h"]
    CSRC --> CK["flash_attn_ck/\nROCm CK backend"]
    CSRC --> CUTLASS_LIB["cutlass/\n(submodule)"]
    CSRC --> CK_LIB["composable_kernel/\n(submodule)"]
```

Sources: [flash_attn/__init__.py:1-11](), [flash_attn/cute/interface.py:43-60](), [setup.py:282-440]()

---

## Major Subsystems

The following subsystems are documented in separate wiki pages.

| Subsystem | Entry Points | Wiki Page |
|---|---|---|
| Core FlashAttention API | `flash_attn_func`, `_flash_attn_fwd`, `hopper/flash_attn_interface.py` | [Core FlashAttention API](#2) |
| GPU Kernel Implementations | `FlashAttentionForwardSm100`, `FlashAttentionForwardSm90`, CK kernels | [GPU Architecture Implementations](#3) |
| Attention Algorithms | Online softmax, tiled fwd/bwd, split-KV | [Core Attention Algorithms](#4) |
| Advanced Features | Varlen, causal, GQA, KV cache, block-sparse, `score_mod` | [Advanced Attention Features](#5) |
| Positional Encodings | `RotaryEmbedding`, ALiBi, `apply_rotary_emb` | [Positional Encodings](#6) |
| Model Integration | `MHA`, `GPTLMHeadModel`, HuggingFace loaders | [Model Integration Layer](#7) |
| Text Generation | `decode`, `InferenceParams`, CUDA graphs | [Text Generation and Inference](#8) |
| Auxiliary Operations | LayerNorm, cross-entropy, fused MLP, padding utils | [Auxiliary Operations](#9) |
| Testing & Benchmarking | `attention_ref`, benchmark scripts | [Testing and Performance](#10) |

---

## Quickstart

```python
from flash_attn import flash_attn_func

# q, k, v: (batch, seqlen, nheads, headdim) in fp16 or bf16 on CUDA
out = flash_attn_func(q, k, v, causal=True)
```

The import resolves to `flash_attn/flash_attn_interface.py` which dispatches to the compiled C++ extension `flash_attn_2_cuda`. To use the CuTe DSL path (required for Blackwell or for `score_mod`/`mask_mod`):

```python
from flash_attn.cute.interface import flash_attn_func, flash_attn_varlen_func
```

Sources: [flash_attn/__init__.py:1-11](), [README.md:180-242]()

---

