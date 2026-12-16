# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [sageattention/__init__.py](sageattention/__init__.py)

</details>



SageAttention is a high-performance attention mechanism library that accelerates inference in transformer models through quantization-based optimizations. The system provides GPU architecture-specific implementations across NVIDIA's Ampere (SM80/86), Ada (SM89), Hopper (SM90), and Blackwell (SM120) architectures, achieving 1.5-2.7x speedups over FlashAttention2/3 while maintaining accuracy through automated kernel dispatch and plug-and-play integration.

## Library Versions

The repository implements four major versions with progressively aggressive quantization strategies:

| Version | Quantization | Target Hardware | Key Features |
|---------|--------------|-----------------|--------------|
| **SageAttention (v1.0.6)** | INT8 QK | Cross-platform | Triton-based, baseline performance [README.md:80-80]() |
| **SageAttention2 (v2.0)** | INT8 QK + FP8/FP16 PV | SM80/86/89/90 | Per-thread INT4, outlier smoothing, CUDA kernels [README.md:11-13]() |
| **SageAttention2++ (v2.2.0)** | INT8 QK + FP8 PV | SM89/90 | FP32+FP16 accumulation, highest speed [README.md:21-21]() |
| **SageAttention3 (v3)** | FP4 Microscaling | SM120 (Blackwell) | Experimental, 8-bit training exploration [README.md:15-17]() |

Core functionality is exposed through the `sageattn()` function in [sageattention/__init__.py:1-5]() with automatic backend selection in `sageattention/core.py`. The build system in [setup.py:1-285]() conditionally compiles architecture-specific CUDA extensions (`_qattn_sm80`, `_qattn_sm89`, `_qattn_sm90`, `_fused`) based on detected GPU capabilities.

**Documentation Structure**: This overview introduces the system architecture and integration approaches.
- For details on API and components, see [Core Components](#2).
- For details on CUDA and Triton backends, see [Implementation Details](#3).
- For installation and benchmarks, see [Building and Installation](#4) and [Performance and Benchmarking](#6).

Sources: [README.md:1-21](), [README.md:80-84](), [sageattention/__init__.py:1-5]()

## System Architecture

SageAttention implements a three-layer architecture with automatic GPU-specific kernel selection:

**Layered Architecture Diagram**

```mermaid
graph TB
    subgraph API["API Layer - sageattention/__init__.py"]
        sageattn["sageattn()"]
        sageattn_varlen["sageattn_varlen()"]
        backend_apis["sageattn_qk_int8_pv_fp16_triton()<br/>sageattn_qk_int8_pv_fp16_cuda()<br/>sageattn_qk_int8_pv_fp8_cuda()<br/>sageattn_qk_int8_pv_fp8_cuda_sm90()"]
    end
    
    subgraph Dispatch["Dispatch Layer - sageattention/core.py"]
        get_cuda_arch["get_cuda_arch_versions()"]
        dispatch_logic["Architecture Selection Logic"]
    end
    
    subgraph Quant["Quantization - sageattention/quant*.py"]
        quant_funcs["per_block_int8()<br/>per_warp_int8()<br/>per_thread_int8()<br/>per_channel_fp8()"]
        smooth_funcs["smooth_k()<br/>smooth_v()"]
    end
    
    subgraph Backends["Implementation Layer"]
        subgraph CUDA["CUDA Extensions"]
            qattn_sm80["_qattn_sm80.so<br/>SM80/SM86"]
            qattn_sm89["_qattn_sm89.so<br/>SM89/SM120"]
            qattn_sm90["_qattn_sm90.so<br/>SM90"]
            fused_ext["_fused.so<br/>All architectures"]
        end
        
        subgraph Triton["Triton Kernels"]
            triton_std["attn_qk_int8_per_block.py"]
            triton_causal["attn_qk_int8_per_block_causal.py"]
            triton_varlen["attn_qk_int8_block_varlen.py"]
        end
    end
    
    sageattn --> get_cuda_arch
    get_cuda_arch --> dispatch_logic
    
    dispatch_logic -->|"SM80/86"| qattn_sm80
    dispatch_logic -->|"SM89/120"| qattn_sm89
    dispatch_logic -->|"SM90"| qattn_sm90
    dispatch_logic -->|"Fallback"| triton_std
    
    backend_apis --> quant_funcs
    backend_apis --> smooth_funcs
    
    quant_funcs --> qattn_sm80
    quant_funcs --> qattn_sm89
    quant_funcs --> qattn_sm90
    quant_funcs --> triton_std
    
    sageattn_varlen --> triton_varlen
```

### Architecture Layers

1. **API Layer** ([sageattention/__init__.py:1-5]()): Exports user-facing functions `sageattn()`, `sageattn_varlen()`, and architecture-specific variants.
2. **Dispatch Layer** ([sageattention/core.py]()): Queries GPU compute capability at runtime and selects the optimal kernel implementation.
3. **Quantization Layer**: Provides INT8 quantization functions with varying granularities and FP8 quantization for PV operations. Includes preprocessing functions `smooth_k()` and `smooth_v()` for outlier handling [README.md:27-29]().
4. **Implementation Layer**: 
   - **CUDA Extensions**: Architecture-specific compiled kernels in `csrc/qattn/` subdirectories.
   - **Triton Kernels**: Portable Python implementations for cross-platform support [README.md:113-113]().

For details, see [System Architecture](#1.2).

Sources: [README.md:105-117](), [sageattention/__init__.py:1-5]()

### Attention Computation Pipeline

The attention computation follows a quantized multi-stage pipeline with architecture-specific optimizations:

**Data Flow Through Quantization and Compute Stages**

```mermaid
graph TB
    subgraph Input["Input Tensors - FP16/BF16"]
        Q["Q: (B, H, N, D) or (B, N, H, D)"]
        K["K: (B, H, N, D) or (B, N, H, D)"]
        V["V: (B, H, N, D) or (B, N, H, D)"]
    end
    
    subgraph Preprocessing["Preprocessing - sageattention/quant.py"]
        smooth_k["smooth_k()<br/>Subtract K mean<br/>Compute lse_correction"]
        smooth_v["smooth_v()<br/>Optional V mean subtraction"]
    end
    
    subgraph QK_Quant["QK Quantization - quant.py"]
        per_block["per_block_int8()<br/>SM80/SM86"]
        per_warp["per_warp_int8()<br/>SM89/SM120"]
        per_thread["per_thread_int8()<br/>SM90"]
    end
    
    subgraph V_Quant["V Quantization - quant.py"]
        per_channel["per_channel_fp8()<br/>SM89/SM90/SM120"]
        v_fp16["Keep FP16<br/>SM80/SM86"]
    end
    
    subgraph Compute["Attention Kernels - csrc/qattn/"]
        qk_matmul["QK^T: INT8×INT8→INT32<br/>Dequant to FP32"]
        softmax["Online Softmax<br/>FP32 precision"]
        pv_matmul["P*V: FP16/FP8→FP16<br/>Two-level accum (v2++)"]
    end
    
    subgraph Output["Output Tensors"]
        O["O: FP16/BF16"]
        LSE["Optional: LSE (FP32)"]
    end
    
    Q --> smooth_k
    K --> smooth_k
    V --> smooth_v
    
    smooth_k -->|"SM80/86"| per_block
    smooth_k -->|"SM89/120"| per_warp
    smooth_k -->|"SM90"| per_thread
    
    smooth_v -->|"SM89/90/120"| per_channel
    smooth_v -->|"SM80/86"| v_fp16
    
    per_block --> qk_matmul
    per_warp --> qk_matmul
    per_thread --> qk_matmul
    
    qk_matmul --> softmax
    softmax --> pv_matmul
    
    per_channel --> pv_matmul
    v_fp16 --> pv_matmul
    
    pv_matmul --> O
    softmax --> LSE
```

Sources: [README.md:25-29](), [README.md:105-112]()

## Technical Features and Capabilities

SageAttention implements multiple quantization strategies and hardware optimizations:

- **Quantization Techniques**: Supports `per_block_int8`, `per_warp_int8`, and `per_thread_int8` for QK, plus `per_channel_fp8` for PV [README.md:27-28]().
- **Hardware Optimizations**: Leverages Tensor Cores (MMA/WGMMA), two-level accumulation for accuracy [README.md:29-29](), and asynchronous memory copies.
- **Advanced Features**: Support for Grouped Query Attention (GQA), variable sequence lengths [README.md:64-65](), and `torch.compile` compatibility [README.md:30-30]().

For details, see [Key Features and Capabilities](#1.1).

Sources: [README.md:25-30](), [README.md:64-65]()

## GPU Architecture Support

SageAttention provides architecture-specific optimizations across NVIDIA GPU generations:

| Architecture | Compute Capability | Primary Function | CUDA Extension |
|--------------|-------------------|------------------|----------------|
| **Ampere** | SM80 | `sageattn_qk_int8_pv_fp16_cuda()` | `_qattn_sm80` |
| **Ada Lovelace** | SM89 | `sageattn_qk_int8_pv_fp8_cuda()` | `_qattn_sm89` |
| **Hopper** | SM90 | `sageattn_qk_int8_pv_fp8_cuda_sm90()` | `_qattn_sm90` |
| **Blackwell** | SM120 | `sageattn_qk_int8_pv_fp8_cuda()` | `_qattn_sm89` |

For Blackwell GPUs, SageAttention3 introduces microscaling FP4 attention for further acceleration [README.md:15-17]().

Sources: [README.md:26-26](), [README.md:71-75](), [sageattention/__init__.py:1-5]()

## Integration Patterns

SageAttention provides multiple integration approaches:

1. **Direct API Integration**: Use `sageattn()` directly in model code [README.md:104-107]().
2. **Plug-and-Play**: Globally replace `torch.nn.functional.scaled_dot_product_attention` with `sageattn`.
3. **Variable Length**: Use `sageattn_varlen` for efficient batch processing of unequal sequences [README.md:64-64]().

Sources: [README.md:104-107](), [README.md:64-64]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/4090_sageattn2++.png](assets/4090_sageattn2++.png)
- [assets/5090_sageattn2++.png](assets/5090_sageattn2++.png)
- [sageattention3_blackwell/README.md](sageattention3_blackwell/README.md)

</details>



## Purpose and Scope

This page details the key features and capabilities of the SageAttention library, including the different versions (v1, v2, v2++, v3), their quantization strategies (INT8, FP8, FP4), supported GPU architectures (Ampere through Blackwell), and performance characteristics. For information about the high-level system architecture and component interactions, see [System Architecture](#1.2). For practical usage examples and integration patterns, see [Usage and Integration](#5).

---

## SageAttention Version Evolution

SageAttention has evolved through multiple versions, each introducing progressively aggressive quantization techniques while maintaining accuracy. The version selection is automatically handled by `sageattn` [sageattention/__init__.py:5]() based on GPU architecture, or users can explicitly select a version via specialized APIs.

### Version Comparison

```mermaid
graph LR
    subgraph "Version 1.0.6"
        V1["INT8 QK Quantization<br/>Triton Backend<br/>Per-block Granularity"]
    end
    
    subgraph "Version 2.0"
        V2["INT8 QK + Per-thread INT4<br/>Outlier Smoothing<br/>CUDA Kernels for SM80/89/90"]
    end
    
    subgraph "Version 2++ 2.2.0"
        V2PP["FP32+FP16 Accumulation<br/>FP8 PV Quantization<br/>Highest Speed/Accuracy Trade-off"]
    end
    
    subgraph "Version 3 (NeurIPS 2025)"
        V3["Microscaling FP4<br/>8-bit Training Support<br/>Blackwell SM120 Only"]
    end
    
    V1 -->|Evolution| V2
    V2 -->|Enhanced| V2PP
    V2 -.->|Experimental| V3
    
    V1 -.->|API| T1["sageattn_qk_int8_pv_fp16_triton"]
    V2 -.->|API| T2["sageattn_qk_int8_pv_fp16_cuda"]
    V2PP -.->|API| T3["sageattn_qk_int8_pv_fp8_cuda<br/>pv_accum_dtype=fp32+fp16"]
    V2PP -.->|API| T4["sageattn_qk_int8_pv_fp8_cuda_sm90"]
    V3 -.->|API| T5["sageattn3_blackwell"]
```

**Sources:** [README.md:5-22](), [README.md:34-36](), [sageattention3_blackwell/README.md:1-10]()

### Version 1.0.6 - Triton INT8

The initial release implemented INT8 quantization for the $QK^\top$ computation using the Triton backend for portability. This version uses per-block quantization granularity.

**Key Characteristics:**
- **Quantization:** INT8 for Query-Key multiplication, FP16 for Probability-Value multiplication [README.md:113]().
- **Backend:** Pure Triton implementation in `sageattention/triton/` [README.md:80]().
- **Granularity:** Per-block.
- **Performance:** Baseline performance, slower than v2/v2++.
- **Installation:** `pip install sageattention==1.0.6` [README.md:80]().

**Sources:** [README.md:79-80](), [README.md:113]()

### Version 2.0 - CUDA Kernels with Per-thread INT4

Version 2.0 introduced architecture-specific CUDA kernels with finer quantization granularity and outlier smoothing techniques.

**Key Characteristics:**
- **Quantization:** INT8 QK with per-thread quantization support [README.md:62](), FP16/FP8 PV.
- **Backend:** CUDA kernels for SM80, SM89, and SM90 [README.md:26]().
- **Granularity Options:** Per-warp, per-thread (configurable via `quant_gran` parameter) [README.md:62]().
- **Preprocessing:** Outlier smoothing for $QK^\top$ [README.md:27]().
- **Speedup:** 2.1x vs FlashAttention2 on RTX 4090 [README.md:63]().

**Sources:** [README.md:11-13](), [README.md:60-63]()

### Version 2++ - Enhanced Accumulation Strategy

Version 2++ (current release 2.2.0) improves upon v2 with a two-level accumulation strategy for better accuracy in FP8 tensor core operations.

**Key Characteristics:**
- **Quantization:** INT8 QK + FP8 PV with dual accumulation (FP32+FP16) [README.md:28-29]().
- **Accumulation:** Two-level strategy using `pv_accum_dtype="fp32+fp16"` parameter [README.md:115]().
- **API Configuration:** Set via `sageattn_qk_int8_pv_fp8_cuda(pv_accum_dtype="fp32+fp16")` [README.md:115]().
- **Performance:** Reaches 560T on RTX 5090, 2.7x faster than FlashAttention2 [README.md:45]().
- **Recommended:** Default choice for precision-sensitive applications.

**Sources:** [README.md:21](), [README.md:28-29](), [README.md:45](), [README.md:115]()

### Version 3 - Microscaling FP4

Version 3 introduces microscaling FP4 quantization exclusively for Blackwell architecture (SM120), enabling the most aggressive quantization with specialized hardware support.

**Key Characteristics:**
- **Quantization:** Microscaling FP4 attention [sageattention3_blackwell/README.md:7-8]().
- **Architecture:** Blackwell (SM120, RTX 5090) only [sageattention3_blackwell/README.md:48]().
- **Requirements:** CUDA >= 12.8, Python >= 3.13, PyTorch >= 2.8.0 [sageattention3_blackwell/README.md:26]().
- **API:** `sageattn3_blackwell()` [sageattention3_blackwell/README.md:40]().
- **Limitations:** Not guaranteed lossless for all models; works well for CogVideoX, HunyuanVideo, Mochi, Flux, and SD3.5 [sageattention3_blackwell/README.md:12-14]().
- **Hybrid Strategy:** Recommended to use SageAttention2++ at critical timesteps (e.g., first and last), and v3 for others [sageattention3_blackwell/README.md:16-20]().

**Sources:** [README.md:15-17](), [README.md:34-35](), [sageattention3_blackwell/README.md:11-26](), [sageattention3_blackwell/README.md:40-48]()

---

## Quantization Strategies

SageAttention employs multi-level quantization with configurable granularity to balance performance and accuracy.

### Quantization Methods by Tensor

| Tensor | Quantization | Precision | Accumulator | Purpose |
|--------|-------------|-----------|--------------|---------|
| Query (Q) | INT8 | Per-block/warp/thread | INT32/FP32 | $QK^\top$ computation |
| Key (K) | INT8 | Per-block/warp/thread | INT32/FP32 | $QK^\top$ computation |
| Value (V) | FP8 / FP16 | Per-channel/block | FP16/FP32 | $PV$ computation |
| Attention Scores (P) | FP8 / FP16 | - | - | Softmax result |

**Sources:** [README.md:27-29]()

### Quantization Granularity and Preprocessing

```mermaid
graph TB
    subgraph "Quantization Pipeline"
        Input["FP16/BF16 Input"]
        Smoothing["Outlier Smoothing<br/>(Thorough Smoothing)"]
        Quant["Quantization Engine"]
        
        Input --> Smoothing
        Smoothing --> Quant
        
        Quant --> QK["INT8 QK Quantization<br/>(Per-block/Warp/Thread)"]
        Quant --> PV["FP8 PV Quantization<br/>(Per-channel)"]
    end
    
    subgraph "Accumulation Logic"
        QK --> INT32["INT32 Accumulation"]
        PV --> TwoLevel["Two-level Accumulation<br/>(FP32+FP16)"]
    end
```

**Sources:** [README.md:27-29](), [README.md:62]()

### Granularity Options
- **Per-block:** Standard granularity for v1 and Triton kernels.
- **Per-warp:** Finer granularity for balanced performance.
- **Per-thread:** Introduced in v2.0 for maximum accuracy while maintaining hardware efficiency [README.md:62]().

### Outlier Smoothing
Thorough outlier smoothing is applied to $QK^\top$ to ensure accuracy in 8-bit quantization [README.md:11](). This is a core feature enabling plug-and-play usage without retraining.

---

## GPU Architecture Support

SageAttention provides architecture-specific optimizations automatically selected by the `sageattn` dispatch layer.

### Architecture Support Matrix

| GPU Family | Compute Capability | CUDA Requirement | Quantization | Performance |
|------------|-------------------|------------------|--------------|-------------|
| **Ampere** (A100, 3090) | SM80 | >= 12.0 | INT8 QK, FP16 PV | 2.0x vs FA2 |
| **Ada Lovelace** (4090, L40) | SM89 | >= 12.4 | INT8 QK, FP8 PV | 2.1x vs FA2 |
| **Hopper** (H100, H20) | SM90 | >= 12.3 | INT8 QK, FP8 PV | 1.5x vs FA3 |
| **Blackwell** (5090) | SM120 | >= 12.8 | FP4 Microscaling | 2.7x vs FA2 |

**Sources:** [README.md:26](), [README.md:45-46](), [README.md:71-75](), [sageattention3_blackwell/README.md:26]()

---

## Performance Characteristics

### Kernel Throughput
SageAttention achieves significant speedups over FlashAttention2 and FlashAttention3:
- **RTX 5090:** 560T (2.7x faster than FA2) [README.md:45]().
- **H100:** Matches FA3-FP8 speed but with significantly better accuracy [README.md:46]().
- **RTX 4090:** 2.1x faster than FA2 [README.md:63]().

### End-to-End Application Speed
In the [CogVideoX1.5-5B](https://huggingface.co/THUDM/CogVideoX1.5-5B) model on an NVIDIA H20 GPU:
- **FlashAttention2:** 25'34''
- **FlashAttention3:** 17'32''
- **FlashAttention3-FP8:** 12'14''
- **SageAttention:** 12'07''

**Sources:** [README.md:45-53]()

---

## API Surface and Function Mapping

The library exposes a high-level API that abstracts away the complexity of version and kernel selection.

### Primary Entry Points

```mermaid
graph TD
    User["User Call"] --> sageattn["sageattn()"]
    
    subgraph "Dispatch Layer"
        sageattn --> V1["sageattn_qk_int8_pv_fp16_triton"]
        sageattn --> V2["sageattn_qk_int8_pv_fp16_cuda"]
        sageattn --> V2PP["sageattn_qk_int8_pv_fp8_cuda"]
        sageattn --> SM90["sageattn_qk_int8_pv_fp8_cuda_sm90"]
        sageattn --> V3["sageattn3_blackwell"]
    end
```

**Sources:** [README.md:112-117](), [sageattention3_blackwell/README.md:40]()

### API Parameters
- `tensor_layout`: Supports `HND` (batch, head, seq, dim) and `NHD` (batch, seq, head, dim) [README.md:108]().
- `is_causal`: Boolean flag for causal masking [README.md:109]().
- `pv_accum_dtype`: Configures the accumulation strategy (e.g., `fp32+fp16` for v2++) [README.md:115]().
- `return_lse`: Optional return of Log-Sum-Exp for distributed inference [README.md:65]().

**Sources:** [README.md:105-116]()

### Specialized APIs
- `sageattn_varlen`: Optimized for variable-length sequence attention [README.md:64]().
- `sageattn3_blackwell`: Specialized for Blackwell FP4 support [sageattention3_blackwell/README.md:40]().

**Sources:** [README.md:64](), [sageattention3_blackwell/README.md:40]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [sageattention/core.py](sageattention/core.py)
- [sageattention/sm80_compile.py](sageattention/sm80_compile.py)
- [sageattention/sm89_compile.py](sageattention/sm89_compile.py)

</details>



This document describes the overall system architecture of SageAttention, including the kernel dispatch mechanism, backend implementations, build system, and quantization strategies. The architecture is designed to automatically select the optimal attention kernel based on GPU compute capabilities while providing multiple precision and accumulation options.

For information about building and installing the system, see [4.2 Compilation Process](). For details about individual kernel implementations, see [3.1 CUDA Kernels]() and [3.2 Triton Kernels]().

## Architecture Overview

SageAttention employs a layered architecture with automatic GPU-specific kernel dispatch at its core. The system provides a unified API that abstracts the complexity of selecting appropriate kernels based on hardware capabilities and user requirements.

```mermaid
graph TB
    subgraph "Public API Layer"
        sageattn["sageattn()"]
        sageattn_variants["sageattn_qk_int8_pv_fp16_triton()<br/>sageattn_qk_int8_pv_fp16_cuda()<br/>sageattn_qk_int8_pv_fp8_cuda()<br/>sageattn_varlen()"]
    end
    
    subgraph "Dispatch Logic"
        get_cuda_arch["get_cuda_arch_versions()"]
        core_dispatch["Architecture-based<br/>kernel selection"]
    end
    
    subgraph "Backend Implementations"
        triton_backend["Triton Kernels<br/>attn_qk_int8_per_block"]
        cuda_sm80["_qattn_sm80<br/>SM80 CUDA kernels"]
        cuda_sm89["_qattn_sm89<br/>SM89 CUDA kernels"]
        cuda_sm90["_qattn_sm90<br/>SM90 CUDA kernels"]
    end
    
    subgraph "Quantization System"
        quant_funcs["per_block_int8()<br/>per_warp_int8()<br/>per_thread_int8()"]
        fp8_quant["per_channel_fp8()"]
    end
    
    subgraph "Low-level Utilities"
        fused_kernels["_fused extension<br/>Quantization kernels"]
        math_utils["CUDA math utilities<br/>MMA operations"]
    end
    
    sageattn --> get_cuda_arch
    get_cuda_arch --> core_dispatch
    core_dispatch --> triton_backend
    core_dispatch --> cuda_sm80
    core_dispatch --> cuda_sm89
    core_dispatch --> cuda_sm90
    
    sageattn_variants --> quant_funcs
    sageattn_variants --> fp8_quant
    
    cuda_sm80 --> fused_kernels
    cuda_sm89 --> fused_kernels
    cuda_sm90 --> fused_kernels
    
    triton_backend --> quant_funcs
    cuda_sm80 --> quant_funcs
    cuda_sm89 --> quant_funcs
    cuda_sm90 --> quant_funcs
```

**Sources:** [sageattention/core.py:79-157](), [sageattention/__init__.py](), [sageattention/core.py:20-50]()

## Kernel Dispatch System

The kernel dispatch system automatically selects the optimal attention implementation based on GPU architecture. The selection logic is centralized in the `sageattn` function and uses runtime GPU capability detection via `torch.cuda.get_device_capability`.

```mermaid
graph TD
    user_call["User calls sageattn()"]
    
    user_call --> get_arch["get_cuda_arch_versions()"]
    get_arch --> arch_check{"GPU Architecture<br/>Detection"}
    
    arch_check -->|"sm80"| sm80_path["sageattn_qk_int8_pv_fp16_cuda()<br/>pv_accum_dtype='fp32'"]
    arch_check -->|"sm86"| sm86_path["sageattn_qk_int8_pv_fp16_triton()"]
    arch_check -->|"sm89"| sm89_path["sageattn_qk_int8_pv_fp8_cuda()<br/>pv_accum_dtype='fp32+fp16'"]
    arch_check -->|"sm90"| sm90_path["sageattn_qk_int8_pv_fp8_cuda_sm90()<br/>pv_accum_dtype='fp32+fp32'"]
    arch_check -->|"sm120/sm121"| sm120_path["sageattn_qk_int8_pv_fp8_cuda()<br/>qk_quant_gran='per_warp'"]
    
    sm80_path --> sm80_backend["_qattn_sm80 extension"]
    sm86_path --> triton_backend["Triton kernels"]
    sm89_path --> sm89_backend["_qattn_sm89 extension"]
    sm90_path --> sm90_backend["_qattn_sm90 extension"]
    sm120_path --> sm89_backend
    
    subgraph "Quantization Components"
        per_block["per_block_int8_cuda"]
        per_warp["per_warp_int8_cuda"] 
        per_thread["per_thread_int8_triton"]
    end
    
    sm80_backend --> per_thread
    sm89_backend --> per_warp
    sm90_backend --> per_thread
    triton_backend --> per_block
```

**Sources:** [sageattention/core.py:71-76](), [sageattention/core.py:143-157]()

## Backend Implementation Architecture

The system supports multiple backend implementations, each optimized for specific GPU architectures and precision requirements. The backends are conditionally compiled and dynamically imported based on available hardware.

| Backend | File / Extension | Target Architectures | Quantization | PV Precision |
| :--- | :--- | :--- | :--- | :--- |
| **CUDA SM80** | `_qattn_sm80` | Ampere (A100) | INT8 (per-thread) | FP16 |
| **CUDA SM89** | `_qattn_sm89` | Ada (RTX 4090), Blackwell | INT8 (per-warp) | FP8 |
| **CUDA SM90** | `_qattn_sm90` | Hopper (H100) | INT8 (per-thread) | FP8 |
| **Triton** | `sageattention/triton/` | SM86 (RTX 3090) | INT8 (per-block) | FP16 |

```mermaid
graph LR
    subgraph "Triton Backend"
        triton_quant["per_block_int8_triton"]
        triton_attn["attn_qk_int8_per_block"]
        triton_varlen["attn_qk_int8_block_varlen"]
    end
    
    subgraph "CUDA SM80 Backend"
        sm80_kernels["qk_int8_sv_f16_accum_f32_attn"]
        sm80_fuse["qk_int8_sv_f16_accum_f16_fuse_v_mean_attn"]
    end
    
    subgraph "CUDA SM89 Backend"
        sm89_kernels["qk_int8_sv_f8_accum_f32_fuse_v_scale_attn"]
        sm89_inst["qk_int8_sv_f8_accum_f16_fuse_v_scale_attn_inst_buf"]
    end
    
    subgraph "CUDA SM90 Backend"
        sm90_kernels["qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf"]
    end
    
    subgraph "Quantization Support"
        quant_cuda["per_warp_int8_cuda<br/>per_channel_fp8"]
        quant_triton["per_thread_int8_triton"]
    end
    
    triton_quant --> triton_attn
    sm80_kernels --> quant_cuda
    sm89_kernels --> quant_cuda
    sm90_kernels --> quant_cuda
    triton_attn --> quant_triton
```

**Sources:** [sageattention/core.py:29-50](), [sageattention/sm80_compile.py:5-95](), [sageattention/sm89_compile.py:5-124](), [sageattention/core.py:143-157]()

## Build System Architecture

The build system dynamically detects available GPU architectures and conditionally compiles appropriate CUDA extensions. This ensures that only relevant kernels are built for the target hardware.

```mermaid
graph TB
    subgraph "Build Detection"
        setup_py["setup.py"]
        gpu_detect["torch.cuda.device_count()<br/>torch.cuda.get_device_capability()"]
    end
    
    subgraph "Extension Compilation"
        sm80_ext["sageattention._qattn_sm80"]
        sm89_ext["sageattention._qattn_sm89"]
        sm90_ext["sageattention._qattn_sm90"]
        fused_ext["sageattention._fused"]
    end
    
    subgraph "Runtime Import"
        dynamic_import["Conditional imports in core.py<br/>SM80_ENABLED, SM89_ENABLED<br/>SM90_ENABLED"]
        fallback["Triton fallback for<br/>unsupported architectures"]
    end
    
    setup_py --> gpu_detect
    gpu_detect --> sm80_ext
    gpu_detect --> sm89_ext  
    gpu_detect --> sm90_ext
    gpu_detect --> fused_ext
    
    sm80_ext --> dynamic_import
    sm89_ext --> dynamic_import
    sm90_ext --> dynamic_import
    fused_ext --> dynamic_import
    
    dynamic_import --> fallback
```

**Sources:** [sageattention/core.py:29-45](), [README.md:87-93]()

## Quantization System Architecture

The quantization system provides multiple granularities and precision options. It integrates outlier smoothing for K and V tensors to maintain accuracy.

### Data Flow and Preprocessing
1.  **Smoothing**: K-tensors undergo `sub_mean` or `smooth_k` operations to reduce outliers [sageattention/quant.py:49]().
2.  **Quantization**: Tensors are quantized to INT8 for the QK matrix multiplication.
3.  **Accumulation**: SageAttention2++ uses a two-level accumulation strategy (e.g., `pv_accum_dtype="fp32+fp16"`) to improve accuracy in FP8 MMA operations [README.md:29](), [sageattention/core.py:149]().

```mermaid
graph TD
    subgraph "Input Processing"
        input_tensors["Q, K, V tensors<br/>FP16/BF16 input"]
    end
    
    subgraph "QK Quantization"
        qk_smooth["K smoothing<br/>sub_mean()"]
        qk_quant_options{"Quantization Granularity"}
        qk_quant_options --> per_block_qk["per_block_int8"]
        qk_quant_options --> per_warp_qk["per_warp_int8"]  
        qk_quant_options --> per_thread_qk["per_thread_int8"]
    end
    
    subgraph "Value Processing"
        v_quant_check{"Architecture"}
        v_quant_check --> fp16_v["FP16 Values<br/>(Ampere)"]
        v_quant_check --> fp8_v["FP8 Values<br/>(Ada/Hopper)"]
    end
    
    subgraph "Accumulation"
        accum_options{"pv_accum_dtype"}
        accum_options --> fp32_accum["fp32"]
        accum_options --> mixed_accum["fp32+fp16<br/>(SageAttention2++)"]
        accum_options --> double_fp32["fp32+fp32<br/>(Hopper)"]
    end
    
    input_tensors --> qk_smooth
    qk_smooth --> qk_quant_options
    input_tensors --> v_quant_check
    
    qk_quant_options --> accum_options
    v_quant_check --> accum_options
```

**Sources:** [sageattention/quant.py:47-50](), [sageattention/core.py:143-157](), [README.md:27-30]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [sageattention/__init__.py](sageattention/__init__.py)
- [sageattention/core.py](sageattention/core.py)

</details>



This document describes the fundamental architectural components that comprise the SageAttention system. It covers the main dispatch mechanisms, backend detection systems, implementation variants, and build infrastructure that work together to provide optimized attention computation across different GPU architectures.

For detailed information about the public API functions, see [SageAttention API](#2.1). For specifics on how kernels are selected and dispatched, see [Kernel Dispatch System](#2.2). For quantization implementation details, see [Quantization System](#2.3). For the latest Blackwell-specific optimizations, see [SageAttention3 (Blackwell FP4)](#2.4).

## System Architecture Overview

The SageAttention system is built around a modular architecture that automatically selects optimal implementations based on the target GPU architecture. The core components work together to provide a unified interface while leveraging architecture-specific optimizations.

```mermaid
graph TB
    subgraph "Core Dispatch Layer"
        MAIN_API["sageattn()"]
        ARCH_DETECT["get_cuda_arch_versions()"]
        CAPABILITY_FLAGS["SM80_ENABLED, SM89_ENABLED, SM90_ENABLED"]
    end
    
    subgraph "Implementation Backends"
        TRITON_IMPL["sageattn_qk_int8_pv_fp16_triton()"]
        SM80_IMPL["sageattn_qk_int8_pv_fp16_cuda()"]
        SM89_IMPL["sageattn_qk_int8_pv_fp8_cuda()"]
        SM90_IMPL["sageattn_qk_int8_pv_fp8_cuda_sm90()"]
        VARLEN_IMPL["sageattn_varlen()"]
    end
    
    subgraph "CUDA Extensions"
        SM80_EXT["_qattn_sm80"]
        SM89_EXT["_qattn_sm89"] 
        SM90_EXT["_qattn_sm90"]
        FUSED_EXT["_fused"]
    end
    
    subgraph "Triton Kernels"
        TRITON_QUANT["per_block_int8_triton"]
        TRITON_ATTN["attn_qk_int8_per_block"]
        TRITON_CAUSAL["attn_qk_int8_per_block_causal"]
    end
    
    subgraph "Quantization System"
        QUANT_CUDA["per_block_int8_cuda, per_warp_int8_cuda"]
        QUANT_UTILS["sub_mean, per_channel_fp8"]
    end
    
    MAIN_API --> ARCH_DETECT
    ARCH_DETECT --> CAPABILITY_FLAGS
    MAIN_API --> TRITON_IMPL
    MAIN_API --> SM80_IMPL
    MAIN_API --> SM89_IMPL
    MAIN_API --> SM90_IMPL
    
    SM80_IMPL --> SM80_EXT
    SM89_IMPL --> SM89_EXT
    SM90_IMPL --> SM90_EXT
    
    TRITON_IMPL --> TRITON_QUANT
    TRITON_IMPL --> TRITON_ATTN
    TRITON_IMPL --> TRITON_CAUSAL
    
    SM80_IMPL --> QUANT_CUDA
    SM89_IMPL --> QUANT_CUDA
    SM90_IMPL --> QUANT_CUDA
    
    TRITON_IMPL --> QUANT_UTILS
    SM80_IMPL --> QUANT_UTILS
    SM89_IMPL --> QUANT_UTILS
    SM90_IMPL --> QUANT_UTILS
```

**Sources:** [sageattention/core.py:20-51](), [sageattention/core.py:79-157]()

## Main Dispatch System

The central dispatch system provides a unified entry point that automatically selects the optimal backend implementation based on the detected GPU architecture. The system uses runtime capability detection to route calls to the most appropriate kernel implementation.

| Component | Function | Location |
|-----------|----------|----------|
| Primary API | `sageattn()` | [sageattention/core.py:79-157]() |
| Architecture Detection | `get_cuda_arch_versions()` | [sageattention/core.py:71-76]() |
| CUDA Version Detection | `get_cuda_version()` | [sageattention/core.py:59-68]() |

The main dispatch logic follows this pattern:

```mermaid
graph TD
    ENTRY["sageattn(q, k, v, ...)"] --> GET_ARCH["arch = get_cuda_arch_versions()[q.device.index]"]
    GET_ARCH --> ARCH_SWITCH{"Architecture Switch"}
    
    ARCH_SWITCH -->|"sm80"| SM80_CALL["sageattn_qk_int8_pv_fp16_cuda()"]
    ARCH_SWITCH -->|"sm86"| TRITON_CALL["sageattn_qk_int8_pv_fp16_triton()"]
    ARCH_SWITCH -->|"sm89"| SM89_CALL["sageattn_qk_int8_pv_fp8_cuda()"]
    ARCH_SWITCH -->|"sm90"| SM90_CALL["sageattn_qk_int8_pv_fp8_cuda_sm90()"]
    ARCH_SWITCH -->|"sm120"| SM120_CALL["sageattn_qk_int8_pv_fp8_cuda() with per_warp"]
    ARCH_SWITCH -->|"other"| ERROR["ValueError: Unsupported CUDA architecture"]
    
    SM80_CALL --> RESULT["Return output tensor(s)"]
    TRITON_CALL --> RESULT
    SM89_CALL --> RESULT
    SM90_CALL --> RESULT
    SM120_CALL --> RESULT
```

**Sources:** [sageattention/core.py:143-157]()

## Backend Availability Detection

The system dynamically detects which CUDA extensions are available at runtime through a series of import attempts. This allows the library to gracefully handle missing extensions and fallback to alternative implementations.

```mermaid
graph LR
    subgraph "Extension Import Attempts"
        IMPORT_SM80["try: from . import sm80_compile"]
        IMPORT_SM89["try: from . import sm89_compile"]
        IMPORT_SM90["try: from . import sm90_compile"]
    end
    
    subgraph "Capability Flags"
        FLAG_SM80["SM80_ENABLED = True/False"]
        FLAG_SM89["SM89_ENABLED = True/False"]
        FLAG_SM90["SM90_ENABLED = True/False"]
    end
    
    subgraph "Runtime Usage"
        CALL_SM80["sageattn_qk_int8_pv_fp16_cuda"]
        CALL_SM89["sageattn_qk_int8_pv_fp8_cuda"] 
        CALL_SM90["sageattn_qk_int8_pv_fp8_cuda_sm90"]
    end
    
    IMPORT_SM80 --> FLAG_SM80
    IMPORT_SM89 --> FLAG_SM89
    IMPORT_SM90 --> FLAG_SM90
    
    FLAG_SM80 -.-> CALL_SM80
    FLAG_SM89 -.-> CALL_SM89
    FLAG_SM90 -.-> CALL_SM90
```

**Sources:** [sageattention/core.py:29-45]()

## Implementation Backend Components

The system provides multiple backend implementations tailored for different GPU architectures and use cases. Each backend optimizes for specific hardware capabilities and precision requirements.

| Backend | Target Architecture | Precision | Key Features |
|---------|-------------------|-----------|--------------|
| `sageattn_qk_int8_pv_fp16_triton` | SM86 (Ampere/Ada) | INT8 QK, FP16 PV | Cross-platform Triton implementation |
| `sageattn_qk_int8_pv_fp16_cuda` | SM80 (Ampere) | INT8 QK, FP16 PV | Optimized CUDA with FP32 accumulation |
| `sageattn_qk_int8_pv_fp8_cuda` | SM89 (Ada/Blackwell) | INT8 QK, FP8 PV | FP8 value processing with efficient accumulation |
| `sageattn_qk_int8_pv_fp8_cuda_sm90` | SM90 (Hopper) | INT8 QK, FP8 PV | WGMMA instruction optimization |
| `sageattn_varlen` | All | INT8 QK, FP16 PV | Variable-length sequence support |

Each backend implementation follows a consistent pattern:

```mermaid
graph TD
    INPUT["Input Validation"] --> PADDING["Head Dimension Padding"]
    PADDING --> SMOOTH["Optional K/V Smoothing"]
    SMOOTH --> QUANTIZE["Quantization (per_block/per_warp/per_thread)"]
    QUANTIZE --> KERNEL["Architecture-Specific Kernel Call"]
    KERNEL --> OUTPUT["Output Trimming & LSE Calculation"]
```

**Sources:** [sageattention/core.py:160-317](), [sageattention/core.py:320-434](), [sageattention/core.py:437-610](), [sageattention/core.py:613-794](), [sageattention/core.py:797-955]()

## Component Interaction Patterns

The core components interact through well-defined interfaces that maintain modularity while enabling efficient dispatch. The system uses a layered approach where higher-level components delegate to lower-level implementations based on runtime conditions.

### Import and Initialization Flow

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant CORE as "sageattention.core"
    participant EXT as "CUDA Extensions"
    participant TRITON as "Triton Kernels"
    
    USER->>CORE: import sageattention
    CORE->>EXT: try import sm80/89/90_compile
    EXT-->>CORE: Success/Failure -> Set capability flags
    CORE->>TRITON: import triton kernels
    TRITON-->>CORE: Import quantization and attention kernels
    
    USER->>CORE: sageattn(q, k, v, ...)
    CORE->>CORE: get_cuda_arch_versions()
    CORE->>CORE: Select backend based on architecture
    CORE->>EXT: Call architecture-specific implementation
    EXT-->>CORE: Return attention output
    CORE-->>USER: Return result
```

### Fallback Mechanism

When specialized CUDA extensions are not preferred for specific architectures, the system defaults to Triton or broader CUDA kernels:

| Condition | Primary Backend | Fallback/Alternative |
|-----------|----------------|------------------|
| SM80 (A100) | `sageattn_qk_int8_pv_fp16_cuda` | Triton kernels |
| SM86 (RTX 30) | `sageattn_qk_int8_pv_fp16_triton` | Standard Triton flow |
| SM89 (RTX 40) | `sageattn_qk_int8_pv_fp8_cuda` | Triton kernels |
| SM120 (B200) | `sageattn_qk_int8_pv_fp8_cuda` | Uses `per_warp` quantization |

**Sources:** [sageattention/core.py:144-155](), [sageattention/core.py:20-25]()

---

# Page: SageAttention API

# SageAttention API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [sageattention/__init__.py](sageattention/__init__.py)
- [sageattention/core.py](sageattention/core.py)

</details>



This document covers the public API functions provided by SageAttention, including their parameters, usage patterns, and how they interface with the underlying kernel implementations. The API is designed to be a drop-in replacement for standard PyTorch attention functions while providing significant acceleration through optimized quantization.

## API Function Hierarchy

The SageAttention API is structured around a main dispatch function `sageattn` that automatically selects the optimal backend based on the GPU architecture. It also provides specialized variants for variable-length sequences and explicit backend control.

### API Entity Map
The following diagram associates the user-facing API names with their internal dispatch targets and hardware requirements.

```mermaid
graph TD
    subgraph "Public API [sageattention/__init__.py]"
        SAGEATTN["sageattn()"]
        VARLEN["sageattn_varlen()"]
        EXPLICIT_TRITON["sageattn_qk_int8_pv_fp16_triton()"]
        EXPLICIT_CUDA80["sageattn_qk_int8_pv_fp16_cuda()"]
        EXPLICIT_CUDA89["sageattn_qk_int8_pv_fp8_cuda()"]
        EXPLICIT_CUDA90["sageattn_qk_int8_pv_fp8_cuda_sm90()"]
    end
    
    subgraph "Dispatch Logic [sageattention/core.py]"
        DETECT["get_cuda_arch_versions()"]
        DISPATCH{"Architecture Switch"}
    end

    subgraph "Backend Kernels"
        TRITON_K["Triton Backends"]
        SM80_K["_qattn_sm80 (CUDA)"]
        SM89_K["_qattn_sm89 (CUDA)"]
        SM90_K["_qattn_sm90 (CUDA)"]
    end

    SAGEATTN --> DETECT
    DETECT --> DISPATCH
    
    DISPATCH -- "sm80" --> EXPLICIT_CUDA80
    DISPATCH -- "sm86" --> EXPLICIT_TRITON
    DISPATCH -- "sm89" --> EXPLICIT_CUDA89
    DISPATCH -- "sm90" --> EXPLICIT_CUDA90
    DISPATCH -- "sm120/121" --> EXPLICIT_CUDA89

    VARLEN --> TRITON_K
    EXPLICIT_TRITON --> TRITON_K
    EXPLICIT_CUDA80 --> SM80_K
    EXPLICIT_CUDA89 --> SM89_K
    EXPLICIT_CUDA90 --> SM90_K
```

**Sources:** [sageattention/__init__.py:1-5](), [sageattention/core.py:79-88](), [sageattention/core.py:143-157]()

## Main API Functions

### Primary Interface

| Function | Purpose | Backend Selection |
|----------|---------|-------------------|
| `sageattn` | Main entry point with automatic hardware-based dispatch. | Runtime detection via `torch.cuda.get_device_capability`. |
| `sageattn_varlen` | Designed for variable-length sequences (e.g., packed batches) where sequence lengths are provided via `cu_seqlens_q` and `cu_seqlens_k`. | Triton-based variable length kernels. |

**Sources:** [sageattention/core.py:79-141](), [sageattention/core.py:279-323]()

### Specialized Backend Functions

For advanced users requiring manual control over quantization precision and accumulation types:

| Function | Quantization Strategy | Target Architecture |
|----------|----------------------|---------------------|
| `sageattn_qk_int8_pv_fp16_triton` | INT8 QK, FP16 PV | SM86 (Ampere/Ada Triton) |
| `sageattn_qk_int8_pv_fp16_cuda` | INT8 QK, FP16 PV | SM80 (A100) |
| `sageattn_qk_int8_pv_fp8_cuda` | INT8 QK, FP8 PV | SM89 (RTX 4090) / SM120 (Blackwell) |
| `sageattn_qk_int8_pv_fp8_cuda_sm90` | INT8 QK, FP8 PV | SM90 (H100) |

**Sources:** [sageattention/core.py:144-155](), [sageattention/core.py:160-277]()

## Function Parameters and Data Flow

The SageAttention API uses a unified set of parameters to control the behavior of the attention mechanism.

### Parameter Definitions

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `q`, `k`, `v` | `torch.Tensor` | N/A | Input tensors in `float16` or `bfloat16`. [sageattention/core.py:139]() |
| `tensor_layout` | `str` | `"HND"` | `"HND"`: `[B, H, N, D]` or `"NHD"`: `[B, N, H, D]`. [sageattention/core.py:92-107]() |
| `is_causal` | `bool` | `False` | Applies a causal mask. Applicable when `qo_len == kv_len`. [sageattention/core.py:113-115]() |
| `sm_scale` | `float` | `1/sqrt(D)` | Softmax scaling factor. [sageattention/core.py:117-119]() |
| `return_lse` | `bool` | `False` | Returns LogSumExp for use in Ring Attention or backprop. [sageattention/core.py:120-122]() |
| `qk_quant_gran` | `str` | `"per_block"` | Quantization granularity for QK: `"per_block"`, `"per_warp"`, or `"per_thread"`. [sageattention/core.py:205]() |
| `pv_accum_dtype` | `str` | `"fp32"` | Accumulator precision (e.g., `"fp32"`, `"fp32+fp16"`, `"fp32+fp32"`). [sageattention/core.py:206]() |

### Data Transformation Flow
The API acts as a high-level orchestrator that prepares tensors for low-level CUDA/Triton kernels.

```mermaid
graph LR
    subgraph "Input Processing"
        IN["q, k, v (FP16/BF16)"]
        TRANS["Layout Transpose<br/>(if NHD)"]
    end

    subgraph "Quantization [sageattention/quant.py]"
        QK_Q["INT8 Quantization<br/>(Q & K)"]
        PV_Q["FP8 Quantization<br/>(V)"]
    end

    subgraph "Execution"
        KERN["Backend Kernel<br/>(CUDA/Triton)"]
        LSE["LogSumExp Calc"]
    end

    IN --> TRANS
    TRANS --> QK_Q
    QK_Q --> KERN
    PV_Q --> KERN
    KERN --> LSE
    LSE --> OUT["Output Tensor"]
```

**Sources:** [sageattention/core.py:126-135](), [sageattention/core.py:228-258]()

## Implementation Details

### The `sageattn` Dispatcher
The primary entry point `sageattn` performs runtime architecture detection using `torch.cuda.get_device_capability`. It maps specific SM versions to the most performant implementation:
- **SM80 (A100):** Uses CUDA FP16 PV with FP32 accumulation. [sageattention/core.py:144-145]()
- **SM86 (RTX 30-series):** Uses Triton FP16 PV. [sageattention/core.py:146-147]()
- **SM89 (RTX 40-series):** Uses CUDA FP8 PV with hybrid `fp32+fp16` accumulation. [sageattention/core.py:148-149]()
- **SM90 (H100):** Uses specialized CUDA FP8 PV for Hopper WGMMA. [sageattention/core.py:150-151]()
- **SM120/121 (Blackwell):** Uses SM89 CUDA kernels with `per_warp` granularity. [sageattention/core.py:152-155]()

### Variable Length Support
`sageattn_varlen` handles packed sequences where multiple sequences are concatenated in a single batch. It requires `cu_seqlens_q` and `cu_seqlens_k` (cumulative sequence lengths) to define sequence boundaries. This is implemented exclusively via Triton kernels `attn_true_varlen` and `attn_false_varlen`.

**Sources:** [sageattention/core.py:24-25](), [sageattention/core.py:279-323]()

### Return Values
All API functions return:
1. `attn_output`: The result tensor, matching the input `tensor_layout` and `dtype`. [sageattention/core.py:126-129]()
2. `lse` (Optional): The LogSumExp tensor of shape `[batch_size, num_heads, seq_len]`, returned only if `return_lse=True`. [sageattention/core.py:131-134]()

**Sources:** [sageattention/core.py:124-135]()

---

# Page: Kernel Dispatch System

# Kernel Dispatch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sageattention/core.py](sageattention/core.py)
- [sageattention/sm80_compile.py](sageattention/sm80_compile.py)
- [sageattention/sm89_compile.py](sageattention/sm89_compile.py)
- [sageattention/sm90_compile.py](sageattention/sm90_compile.py)

</details>



## Purpose and Scope

The Kernel Dispatch System automatically selects the optimal SageAttention kernel implementation based on the target GPU's compute capability and available compiled extensions. This system ensures maximum performance by leveraging architecture-specific optimizations while providing fallback mechanisms for broader compatibility.

For information about the specific kernel implementations, see [CUDA Kernels](3.1) and [Triton Kernels](3.2). For details about the build process that determines which kernels are available, see [Compilation Process](4.2).

## Architecture Detection and Dispatch Flow

The dispatch system operates through a two-stage process: GPU architecture detection followed by kernel selection based on capability and availability.

### GPU Architecture Detection

The system detects GPU compute capabilities using PyTorch's CUDA interface to determine the appropriate kernel implementation. The `get_cuda_arch_versions()` function queries each available GPU and formats its compute capability as a string identifier.

Title: GPU Architecture Detection Flow
```mermaid
graph TD
    START["sageattn(q, k, v, ...)"] --> GET_DEVICE["q.device.index"]
    GET_DEVICE --> DETECT["get_cuda_arch_versions()[device_idx]"]
    DETECT --> LOOP["for i in range(torch.cuda.device_count())"]
    LOOP --> QUERY["major, minor = torch.cuda.get_device_capability(i)"]
    QUERY --> FORMAT["cuda_archs.append(f'sm{major}{minor}')"]
    FORMAT --> RETURN_ARCH["Return 'sm80', 'sm86', 'sm89', 'sm90', 'sm120', or 'sm121'"]
    
    RETURN_ARCH --> USE_ARCH["Use arch string for dispatch"]
```

**Architecture String Mapping:**

| Compute Capability | Architecture String | GPU Examples |
|--------------------|---------------------|--------------|
| 8.0 | `sm80` | A100, A6000, RTX 3090 |
| 8.6 | `sm86` | RTX 3060, RTX 3070, RTX 3080 |
| 8.9 | `sm89` | RTX 4090, L40, L20, Ada |
| 9.0 | `sm90` | H100, H800, H20 |
| 12.0 | `sm120` | RTX 5090, Blackwell GPUs |
| 12.1 | `sm121` | Blackwell GPUs |

Sources: [sageattention/core.py:71-76](), [sageattention/core.py:143]()

### Kernel Selection Logic

The `sageattn()` function implements a switch-case pattern to dispatch to architecture-specific implementations. Each branch calls a different specialized function with optimized parameters.

Title: SageAttention Runtime Dispatch Logic
```mermaid
graph TD
    SAGEATTN["sageattn(q, k, v, tensor_layout, is_causal, sm_scale, return_lse)"] --> GET_ARCH["arch = get_cuda_arch_versions()[q.device.index]"]
    GET_ARCH --> DISPATCH{arch value}
    
    DISPATCH -->|"arch == 'sm80'"| SM80_CALL["sageattn_qk_int8_pv_fp16_cuda(..., pv_accum_dtype='fp32')"]
    DISPATCH -->|"arch == 'sm86'"| SM86_CALL["sageattn_qk_int8_pv_fp16_triton(...)"]
    DISPATCH -->|"arch == 'sm89'"| SM89_CALL["sageattn_qk_int8_pv_fp8_cuda(..., pv_accum_dtype='fp32+fp16')"]
    DISPATCH -->|"arch == 'sm90'"| SM90_CALL["sageattn_qk_int8_pv_fp8_cuda_sm90(..., pv_accum_dtype='fp32+fp32')"]
    DISPATCH -->|"arch == 'sm120' or 'sm121'"| SM120_CALL["sageattn_qk_int8_pv_fp8_cuda(..., qk_quant_gran='per_warp', pv_accum_dtype='fp32+fp16')"]
    DISPATCH -->|"else"| ERROR_RAISE["raise ValueError(f'Unsupported CUDA architecture: {arch}')"]
    
    SM80_CALL --> SM80_NOTE["Uses sm80_compile / _qattn_sm80"]
    SM86_CALL --> SM86_NOTE["Uses Triton backend"]
    SM89_CALL --> SM89_NOTE["Uses sm89_compile / _qattn_sm89"]
    SM90_CALL --> SM90_NOTE["Uses sm90_compile / _qattn_sm90"]
    SM120_CALL --> SM120_NOTE["Uses sm89_compile / _qattn_sm89 with per_warp"]
```

**Dispatch Parameter Differences:**

| Architecture | Function Called | QK Quantization | PV Accumulation | Backend |
|--------------|-----------------|-----------------|-----------------|---------|
| `sm80` | `sageattn_qk_int8_pv_fp16_cuda` | `per_thread` | `fp32` | `_qattn_sm80` |
| `sm86` | `sageattn_qk_int8_pv_fp16_triton` | `per_block` | `fp16→fp32` | Triton |
| `sm89` | `sageattn_qk_int8_pv_fp8_cuda` | `per_thread` | `fp32+fp16` | `_qattn_sm89` |
| `sm90` | `sageattn_qk_int8_pv_fp8_cuda_sm90` | `per_thread` | `fp32+fp32` | `_qattn_sm90` |
| `sm120`/`sm121`| `sageattn_qk_int8_pv_fp8_cuda` | `per_warp` | `fp32+fp16` | `_qattn_sm89` |

Sources: [sageattention/core.py:143-157]()

## Backend Implementation Selection

The system supports multiple backend implementations with different optimization characteristics and hardware requirements.

| Architecture | Backend Type | Quantization Strategy | Value Processing | Accumulation Type |
|--------------|--------------|----------------------|------------------|-------------------|
| SM80 | CUDA Extension | per_thread | FP16 | FP32 |
| SM86 | Triton Kernels | per_block | FP16 | FP16→FP32 |
| SM89 | CUDA Extension | per_thread | FP8 | FP32+FP16 |
| SM90 | CUDA Extension | per_thread | FP8 | FP32+FP32 |
| SM120/121 | CUDA Extension | per_warp | FP8 | FP32+FP16 |

### Backend Availability Checking

The system uses try-except blocks at module import time to determine which CUDA extensions were successfully compiled and are available for use. These module-level flags are checked within the architecture-specific functions.

Title: Compilation Availability Check
```mermaid
graph TD
    MODULE_LOAD["sageattention/core.py loads"] --> IMPORT_SM80["try:<br/>from . import sm80_compile<br/>SM80_ENABLED = True"]
    MODULE_LOAD --> IMPORT_SM89["try:<br/>from . import sm89_compile<br/>SM89_ENABLED = True"]
    MODULE_LOAD --> IMPORT_SM90["try:<br/>from . import sm90_compile<br/>SM90_ENABLED = True"]
    
    IMPORT_SM80 --> SM80_CHECK{Import Success?}
    IMPORT_SM89 --> SM89_CHECK{Import Success?}
    IMPORT_SM90 --> SM90_CHECK{Import Success?}
    
    SM80_CHECK -->|"Success"| SM80_TRUE["SM80_ENABLED = True"]
    SM80_CHECK -->|"Exception"| SM80_FALSE["SM80_ENABLED = False"]
    
    SM89_CHECK -->|"Success"| SM89_TRUE["SM89_ENABLED = True"]
    SM89_CHECK -->|"Exception"| SM89_FALSE["SM89_ENABLED = False"]
    
    SM90_CHECK -->|"Success"| SM90_TRUE["SM90_ENABLED = True"]
    SM90_CHECK -->|"Exception"| SM90_FALSE["SM90_ENABLED = False"]
    
    SM80_TRUE --> RUNTIME["Runtime functions check flags"]
    SM89_TRUE --> RUNTIME
    SM90_TRUE --> RUNTIME
```

**Availability Assertions in Functions:**

Each architecture-specific function asserts that its required extension is available:

| Function | Assertion Statement | Line Reference |
|----------|-------------------|----------------|
| `sageattn_qk_int8_pv_fp16_cuda` | `assert SM80_ENABLED, "SM80 kernel is not available..."` | [sageattention/core.py:536]() |
| `sageattn_qk_int8_pv_fp8_cuda` | `assert SM89_ENABLED, "SM89 kernel is not available..."` | [sageattention/core.py:720]() |
| `sageattn_qk_int8_pv_fp8_cuda_sm90` | `assert SM90_ENABLED, "SM90 kernel is not available..."` | [sageattention/core.py:907]() |

Sources: [sageattention/core.py:29-45](), [sageattention/core.py:536](), [sageattention/core.py:720](), [sageattention/core.py:907]()

## Architecture-Specific Optimizations

Each GPU architecture leverages specific hardware features and optimization strategies.

### SM80 (Ampere) Implementation

The `sageattn_qk_int8_pv_fp16_cuda()` function implements attention for SM80 GPUs using FP16 value processing with configurable accumulation strategies. It wraps the custom operators defined in `sm80_compile.py`.

Title: SM80 Dispatch and Kernel Selection
```mermaid
graph TB
    FUNC_CALL["sageattn_qk_int8_pv_fp16_cuda(q, k, v, ..., pv_accum_dtype)"] --> VALIDATE["Assert SM80_ENABLED == True"]
    VALIDATE --> PAD_HEAD["Pad head_dim to 64 or 128 if needed"]
    PAD_HEAD --> SMOOTH["if smooth_k:<br/>km = k.mean(dim=seq_dim, keepdim=True)"]
    SMOOTH --> QUANTIZE_QK["if qk_quant_gran == 'per_warp':<br/>per_warp_int8_cuda(q, k, km, ...)<br/>elif qk_quant_gran == 'per_thread':<br/>per_thread_int8_triton(q, k, km, ...)"]
    
    QUANTIZE_QK --> DISPATCH_ACCUM{pv_accum_dtype?}
    
    DISPATCH_ACCUM -->|"'fp32'"| KERNEL_FP32["sm80_compile.qk_int8_sv_f16_accum_f32_attn(...)"]
    DISPATCH_ACCUM -->|"'fp16' + smooth_v"| KERNEL_FP16_SMOOTH["sm80_compile.qk_int8_sv_f16_accum_f16_fuse_v_mean_attn(...)"]
    DISPATCH_ACCUM -->|"'fp16'"| KERNEL_FP16["sm80_compile.qk_int8_sv_f16_accum_f16_attn(...)"]
    DISPATCH_ACCUM -->|"'fp16+fp32'"| KERNEL_MIXED["sm80_compile.qk_int8_sv_f16_accum_f16_attn_inst_buf(...)"]
    
    KERNEL_FP32 --> OUTPUT["Return o[..., :head_dim_og], optional lse"]
```

**Kernel Variant Selection:**

| `pv_accum_dtype` | `smooth_v` | Custom Operator Called | Description |
|------------------|------------|------------------------|-------------|
| `"fp32"` | - | `qk_int8_sv_f16_accum_f32_attn` | Full FP32 accumulation |
| `"fp16"` | `True` | `qk_int8_sv_f16_accum_f16_fuse_v_mean_attn` | FP16 accum with V smoothing |
| `"fp16"` | `False` | `qk_int8_sv_f16_accum_f16_attn` | Pure FP16 accumulation |
| `"fp16+fp32"` | - | `qk_int8_sv_f16_accum_f16_attn_inst_buf` | FP16 with FP32 buffer |

Sources: [sageattention/core.py:446-628](), [sageattention/sm80_compile.py:5-95]()

### SM89 (Ada) Implementation

The `sageattn_qk_int8_pv_fp8_cuda()` function implements attention for SM89 GPUs with FP8 value quantization. This function is also used for SM120/121 (Blackwell) GPUs with modified quantization granularity (`per_warp`).

Title: SM89/SM120 Dispatch and Kernel Selection
```mermaid
graph TB
    FUNC_CALL["sageattn_qk_int8_pv_fp8_cuda(q, k, v, ..., pv_accum_dtype)"] --> VALIDATE["Assert SM89_ENABLED == True"]
    VALIDATE --> PAD_HEAD["Pad head_dim to 64 or 128 if needed"]
    PAD_HEAD --> SMOOTH_K["if smooth_k:<br/>km = k.mean(dim=seq_dim, keepdim=True)"]
    SMOOTH_K --> QUANTIZE_QK["Quantize Q, K to INT8<br/>(per_warp or per_thread)"]
    
    QUANTIZE_QK --> SCALE_MAX["quant_v_scale_max = 448.0<br/>if pv_accum_dtype == 'fp32+fp16': scale_max = 2.25"]
    SCALE_MAX --> QUANTIZE_V["v_fp8, v_scale, vm = per_channel_fp8(v, ..., scale_max, smooth_v)"]
    
    QUANTIZE_V --> DISPATCH_ACCUM{pv_accum_dtype?}
    
    DISPATCH_ACCUM -->|"'fp32' + smooth_v"| K1["sm89_compile.qk_int8_sv_f8_accum_f32_fuse_v_scale_fuse_v_mean_attn(...)"]
    DISPATCH_ACCUM -->|"'fp32'"| K2["sm89_compile.qk_int8_sv_f8_accum_f32_fuse_v_scale_attn(...)"]
    DISPATCH_ACCUM -->|"'fp32+fp32'"| K3["sm89_compile.qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf(...)"]
    DISPATCH_ACCUM -->|"'fp32+fp16'"| K4["sm89_compile.qk_int8_sv_f8_accum_f16_fuse_v_scale_attn_inst_buf(...)"]
```

**Kernel Variants and FP8 Scale Limits:**

| `pv_accum_dtype` | `smooth_v` | FP8 `scale_max` | Custom Operator Called | Notes |
|------------------|------------|-----------------|------------------------|-------|
| `"fp32"` | `True` | 448.0 | `qk_int8_sv_f8_accum_f32_fuse_v_scale_fuse_v_mean_attn` | FP8 V with mean subtraction |
| `"fp32"` | `False` | 448.0 | `qk_int8_sv_f8_accum_f32_fuse_v_scale_attn` | Standard FP8 V |
| `"fp32+fp32"` | - | 448.0 | `qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf` | Buffered accumulation |
| `"fp32+fp16"` | - | 2.25 | `qk_int8_sv_f8_accum_f16_fuse_v_scale_attn_inst_buf` | Lower scale limit for FP16 |

Sources: [sageattention/core.py:631-821](), [sageattention/sm89_compile.py:5-124]()

### SM90 (Hopper WGMMA) Implementation

The `sageattn_qk_int8_pv_fp8_cuda_sm90()` function implements attention optimized for Hopper's WGMMA instructions. It enforces specific block sizes and sequence length padding to align with hardware requirements.

Title: SM90 Dispatch and WGMMA Optimization
```mermaid
graph TB
    FUNC_CALL["sageattn_qk_int8_pv_fp8_cuda_sm90(q, k, v, ..., pv_accum_dtype)"] --> VALIDATE["Assert SM90_ENABLED == True"]
    VALIDATE --> PAD_HEAD["Pad head_dim to 64 or 128 if needed"]
    PAD_HEAD --> SMOOTH_K["if smooth_k:<br/>km = k.mean(dim=seq_dim, keepdim=True)"]
    
    SMOOTH_K --> QK_PARAMS{qk_quant_gran?}
    QK_PARAMS -->|"'per_warp'"| QK_WARP["per_warp_int8_cuda(q, k, km, ...,<br/>BLKQ=64, WARPQ=16, BLKK=128)"]
    QK_PARAMS -->|"'per_thread'"| QK_THREAD["per_thread_int8_triton(q, k, km, ...,<br/>BLKQ=64, WARPQ=16, BLKK=128, WARPK=128)"]
    
    QK_WARP --> PAD_V["v_pad_len = 128 - (kv_len % 128)<br/>Pad V along sequence dimension"]
    QK_THREAD --> PAD_V
    PAD_V --> QUANTIZE_V["v_fp8, v_scale, _ = per_channel_fp8(v, ..., smooth_v=False)"]
    
    QUANTIZE_V --> DISPATCH_PV{pv_accum_dtype?}
    
    DISPATCH_PV -->|"'fp32+fp32'"| KERNEL_SM90["sm90_compile.qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf(...)"]
```

**SM90-Specific Configuration:**

| Parameter | SM80/SM89 Value | SM90 Value | Reason |
|-----------|-----------------|------------|---------|
| `BLKQ` | 128 | 64 | Optimized for WGMMA tile sizes |
| `WARPQ` | 32 | 16 | Matches Hopper warp scheduling |
| `BLKK` | 64 | 128 | Larger K blocks for WGMMA |
| `WARPK` | 64 | 128 | Larger K warps for WGMMA |
| Sequence padding | None | Must pad to multiple of 128 | Required by SM90 kernel |

Sources: [sageattention/core.py:824-991](), [sageattention/sm90_compile.py:5-73]()

## Runtime Fallback Mechanisms

### Extension Availability Fallback

The `sageattn()` dispatcher uses SM86 (Triton backend) as the fallback for architectures where CUDA extensions are not compiled.

Title: Backend Fallback Logic
```mermaid
graph TD
    SAGEATTN_CALL["sageattn(q, k, v, ...)"] --> GET_ARCH["arch = get_cuda_arch_versions()[q.device.index]"]
    GET_ARCH --> SM86_CHECK{arch == 'sm86'?}
    
    SM86_CHECK -->|"Yes"| USE_TRITON["return sageattn_qk_int8_pv_fp16_triton(...)"]
    SM86_CHECK -->|"No, arch='sm80'"| CHECK_SM80["sageattn_qk_int8_pv_fp16_cuda(...)<br/>assert SM80_ENABLED"]
    
    USE_TRITON --> TRITON_IMPORTS["from .triton.quant_per_block import per_block_int8<br/>from .triton.attn_qk_int8_per_block import forward"]
    TRITON_IMPORTS --> TRITON_RUN["Run Triton kernels"]
```

**Why SM86 Uses Triton:**

SM86 (RTX 3060/3070/3080) does not support FP8 operations. The Triton backend provides better portability for consumer-grade Ampere GPUs without requiring separate CUDA kernel variants for every minor architecture revision.

Sources: [sageattention/core.py:146-147](), [sageattention/core.py:20-25](), [sageattention/core.py:536]()

### Head Dimension Padding

The system automatically handles unsupported head dimensions through padding strategies to ensure alignment with Tensor Core requirements.

| Original Head Dim | Padded To | Reason |
|-------------------|-----------|---------|
| < 64 | 64 | Minimum supported size |
| 64 < dim < 128 | 128 | Optimal tensor core utilization |
| > 128 | Error | Unsupported configuration |

Sources: [sageattention/core.py:257-266](), [sageattention/core.py:549-558]()

---

# Page: Quantization System

# Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/dispatch_utils.h](csrc/dispatch_utils.h)
- [csrc/fused/fused.cu](csrc/fused/fused.cu)
- [csrc/fused/fused.h](csrc/fused/fused.h)
- [csrc/fused/pybind.cpp](csrc/fused/pybind.cpp)
- [sageattention/core.py](sageattention/core.py)
- [sageattention/quant.py](sageattention/quant.py)
- [sageattention/triton/quant_per_block.py](sageattention/triton/quant_per_block.py)
- [sageattention/triton/quant_per_thread.py](sageattention/triton/quant_per_thread.py)

</details>



## Purpose and Scope

The Quantization System converts full-precision (FP16/BF16) query, key, and value tensors into lower-precision representations (INT8 for Q/K, FP8 for V) to accelerate attention computation while maintaining acceptable accuracy. This system is implemented through a combination of Python APIs in [sageattention/quant.py](), Triton kernels in [sageattention/triton/quant_per_thread.py](), and high-performance CUDA operations in the `_fused` extension [csrc/fused/fused.cu](). It includes preprocessing techniques such as `smooth_k` and `smooth_v` (mean subtraction) to mitigate quantization errors.

**Sources:** [sageattention/quant.py:1-297](), [sageattention/triton/quant_per_thread.py:1-204](), [csrc/fused/fused.cu:1-200]()

---

## Quantization API Structure

The following diagram maps quantization functions to their code entities and shows their relationships:

```mermaid
graph TB
    subgraph "Python API Layer"
        PB["per_block_int8()<br/>sageattention/quant.py:22"]
        PW["per_warp_int8()<br/>sageattention/quant.py:105"]
        PT["per_thread_int8()<br/>triton/quant_per_thread.py:154"]
        SM["sub_mean()<br/>sageattention/quant.py:182"]
        PC["per_channel_fp8()<br/>sageattention/quant.py:224"]
    end
    
    subgraph "CUDA Backend (fused.cu)"
        CUDA1["quant_per_block_int8_cuda<br/>csrc/fused/fused.cu:65"]
        CUDA2["quant_per_block_int8_fuse_sub_mean_cuda"]
        CUDA3["quant_per_warp_int8_cuda"]
        CUDA4["sub_mean_cuda<br/>csrc/fused/fused.cu:201"]
        CUDA5["transpose_pad_permute_cuda"]
        CUDA6["mean_scale_fuse_quant_cuda"]
        CUDA7["scale_fuse_quant_cuda"]
    end
    
    subgraph "Triton Backend"
        TK1["quant_query_per_thread_int8_kernel<br/>triton/quant_per_thread.py:21"]
        TK2["quant_key_per_thread_int8_kernel<br/>triton/quant_per_thread.py:48"]
    end
    
    subgraph "Output Tensors"
        QI["q_int8: torch.int8"]
        QS["q_scale: torch.float32"]
        KI["k_int8: torch.int8"]
        KS["k_scale: torch.float32"]
        VF["v_fp8: torch.float8_e4m3fn"]
        VS["v_scale: torch.float32"]
        VM["vm: torch.float32 (mean)"]
    end
    
    PB --> CUDA1
    PB --> CUDA2
    PB --> QI
    PB --> QS
    PB --> KI
    PB --> KS
    
    PW --> CUDA3
    PW --> CUDA2
    PW --> QI
    PW --> QS
    PW --> KI
    PW --> KS
    
    PT --> TK1
    PT --> TK2
    PT --> QI
    PT --> QS
    PT --> KI
    PT --> KS
    
    SM --> CUDA4
    SM --> VM
    
    PC --> CUDA5
    PC --> CUDA6
    PC --> CUDA7
    PC --> VF
    PC --> VS
    PC --> VM
```

**Sources:** [sageattention/quant.py:22-293](), [sageattention/triton/quant_per_thread.py:21-204](), [csrc/fused/fused.cu:65-200](), [csrc/fused/pybind.cpp:21-33]()

---

## Quantization Granularities

SageAttention supports three quantization granularities for Query and Key tensors, trading off accuracy for performance. The choice is typically handled by the dispatch system [sageattention/core.py:143-157]().

| Granularity | Q Scale Shape | K Scale Shape | Implementation | Performance | Accuracy | Use Case |
|-------------|---------------|---------------|----------------|-------------|----------|----------|
| **per_block** | `[B, H_q, (L_q+BLKQ-1)//BLKQ]` | `[B, H_k, (L_k+BLKK-1)//BLKK]` | CUDA/Triton | Fastest | Lower | Default for most GPUs |
| **per_warp** | `[B, H_q, blocks*(BLKQ//WARPQ)]` | `[B, H_k, (L_k+BLKK-1)//BLKK]` | CUDA | Medium | Medium | Default for Blackwell (SM120) |
| **per_thread** | `[B, H_q, blocks*(BLKQ//WARPQ)*8]` | `[B, H_k, blocks*(BLKK//WARPK)*4]` | Triton | Slower | Higher | Highest accuracy needed |

**Sources:** [sageattention/quant.py:22-180](), [sageattention/triton/quant_per_thread.py:154-204](), [sageattention/core.py:153-155]()

---

## QK Quantization APIs

### per_block_int8

```python
def per_block_int8(q, k, km=None, BLKQ=128, BLKK=64, sm_scale=None, tensor_layout="HND")
```

Quantizes Q and K tensors to INT8 with per-block granularity.

**Implementation Details:**
- **CUDA Path:** [sageattention/quant.py:96-101]() calls the `_fused` extension. It uses `QuantInt8Kernel` in [csrc/fused/fused.cu:65](), which computes the `amax` of a block using `vllm::blockReduceMax` [csrc/fused/fused.cu:160]() and stores the scale as `amax / 127.0f` [csrc/fused/fused.cu:164]().
- **Triton Path:** [sageattention/triton/quant_per_block.py:49-101]() implements a similar logic where `scale = tl.max(tl.abs(x)) / 127.` [sageattention/triton/quant_per_block.py:42]().
- **Mean Subtraction:** If `km` is provided, the CUDA backend uses `quant_per_block_int8_fuse_sub_mean_cuda` [sageattention/quant.py:99]() to perform fused subtraction and quantization.

**Sources:** [sageattention/quant.py:22-103](), [csrc/fused/fused.cu:65-198](), [sageattention/triton/quant_per_block.py:22-48]()

### per_warp_int8

```python
def per_warp_int8(q, k, km=None, BLKQ=128, WARPQ=32, BLKK=64, tensor_layout="HND")
```

Finer granularity for Q. The scale tensor shape is expanded by a factor of `BLKQ // WARPQ` [sageattention/quant.py:169](). This is the default for newer architectures like SM120 [sageattention/core.py:153]().

**Sources:** [sageattention/quant.py:105-180](), [sageattention/core.py:153]()

### per_thread_int8 (Triton)

Implemented in [sageattention/triton/quant_per_thread.py](), this version provides the highest precision.
- **Query:** 8 threads share one scale [sageattention/triton/quant_per_thread.py:27-28]().
- **Key:** 4 threads (processing 2 rows each) share one scale [sageattention/triton/quant_per_thread.py:54-55]().

**Sources:** [sageattention/triton/quant_per_thread.py:21-98]()

---

## V Quantization: per_channel_fp8

```python
def per_channel_fp8(v, tensor_layout="HND", scale_max=448.0, smooth_v=True)
```

Value quantization is specialized for FP8 E4M3 format. It involves a complex layout transformation required by hardware MMA instructions.

**Transformation Pipeline:**
1. **Layout Change:** Transposes and pads V to `[B, H, D, padded_L]` [sageattention/quant.py:273-279]().
2. **Permutation:** Applies a specific permutation pattern to the sequence dimension [sageattention/quant.py:233]() using `_fused.transpose_pad_permute_cuda` [sageattention/quant.py:281]().
3. **Quantization:** Uses `mean_scale_fuse_quant_cuda` [sageattention/quant.py:289]() if `smooth_v` is enabled, otherwise `scale_fuse_quant_cuda` [sageattention/quant.py:292]().

**Sources:** [sageattention/quant.py:224-293](), [csrc/fused/fused.h:61-76]()

---

## Preprocessing: Smoothing

### K-Smoothing (smooth_k)
Smoothing for K is integrated into the `per_block_int8` and `per_warp_int8` calls. If `km` (mean of K) is provided, the kernel subtracts it before quantization [csrc/fused/fused.cu:121-126]().

### V-Smoothing (smooth_v)
Handled via the `sub_mean` function or fused within `per_channel_fp8`.
- **sub_mean:** Explicitly subtracts mean and casts to FP16 [sageattention/quant.py:182-222]().
- **Implementation:** The CUDA kernel `SubMeanKernel` [csrc/fused/fused.cu:201]() performs this operation.

**Sources:** [sageattention/quant.py:97-99](), [csrc/fused/fused.cu:201-220]()

---

## Dispatch and Macros

The quantization system is tightly coupled with the dispatch logic via macros in [csrc/dispatch_utils.h]():

- `DISPATCH_QK_QUANT_GRAN`: Selects between `per_warp` (2) and `per_thread` (3) granularities [csrc/dispatch_utils.h:49-60]().
- `DISPATCH_BLOCK_SIZE`: Handles different block sizes (64, 128) used in scale computation [csrc/dispatch_utils.h:88-99]().

**Sources:** [csrc/dispatch_utils.h:49-112]()

---

# Page: SageAttention3 (Blackwell FP4)

# SageAttention3 (Blackwell FP4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/sage3_result.png](assets/sage3_result.png)
- [assets/sage3_speed.png](assets/sage3_speed.png)
- [sageattention3_blackwell/README.md](sageattention3_blackwell/README.md)
- [sageattention3_blackwell/sageattn3/api.py](sageattention3_blackwell/sageattn3/api.py)
- [sageattention3_blackwell/sageattn3/blackwell/api.cu](sageattention3_blackwell/sageattn3/blackwell/api.cu)
- [sageattention3_blackwell/setup.py](sageattention3_blackwell/setup.py)

</details>



## Purpose and Scope

SageAttention3 is a specialized attention implementation that uses **microscaling FP4 quantization** for maximum inference speed on **NVIDIA Blackwell GPUs** (SM120). It represents the most aggressive quantization approach in the SageAttention family, quantizing Query, Key, and Value tensors to 4-bit floating-point format using per-block microscaling factors [sageattention3_blackwell/README.md:5-9]().

**Important Limitations**: SageAttention3 does **not guarantee lossless acceleration** for all models [sageattention3_blackwell/README.md:16](). While it works well for video generation models (CogVideoX-2B, HunyuanVideo, Mochi) and most image generation models (Flux, Stable Diffusion 3.5), other models may experience accuracy degradation [sageattention3_blackwell/README.md:12-14](). For such cases, a **hybrid strategy** combining SageAttention2++ and SageAttention3 is recommended [sageattention3_blackwell/README.md:18-22]().

**Sources**: [sageattention3_blackwell/README.md:1-23]()

---

## Hardware and Software Requirements

### GPU Architecture Requirements

SageAttention3 exclusively supports **Blackwell architecture** GPUs with the following compute capabilities [sageattention3_blackwell/setup.py:60-73]():

| Compute Capability | GPU Examples | Architecture Flag |
|-------------------|--------------|-------------------|
| SM100 (10.0) | Blackwell B100 | `arch=compute_100a,code=sm_100a` |
| SM120 (12.0) | RTX 5090 | `arch=compute_120a,code=sm_120a` |

The implementation performs runtime validation and will raise an error if executed on non-Blackwell GPUs [sageattention3_blackwell/setup.py:73]().

**Sources**: [sageattention3_blackwell/setup.py:60-73](), [sageattention3_blackwell/sageattn3/blackwell/api.cu:219-221]()

### Software Dependencies

```
Python >= 3.13
PyTorch >= 2.8.0
CUDA >= 12.8
```

The CUDA 12.8+ requirement is strictly enforced during compilation [sageattention3_blackwell/setup.py:60-61](). Earlier CUDA versions lack the necessary FP4 and microscaling instructions introduced in Blackwell.

**Sources**: [sageattention3_blackwell/README.md:26](), [sageattention3_blackwell/setup.py:60-61]()

---

## FP4 Microscaling Architecture

### Overview

SageAttention3 introduces **microscaling** where tensors are divided into blocks, and each block has its own FP8 scaling factor. This differs from SageAttention2++ which uses INT8/FP8 quantization with coarser granularity.

```mermaid
graph TB
    subgraph "Input: Full Precision"
        QFP16["Q: FP16/BF16<br/>[B, H, S, D]"]
        KFP16["K: FP16/BF16<br/>[B, H, S, D]"]
        VFP16["V: FP16/BF16<br/>[B, H, S, D]"]
    end
    
    subgraph "Python Dispatch & Preprocessing"
        SA3["sageattn3_blackwell"]
        PreProc["preprocess_qkv"]
        Mean["group_mean_kernel"]
    end
    
    subgraph "FP4 Quantization Extensions"
        QuantExt["fp4quant_cuda"]
        SFP4["scaled_fp4_quant"]
        SFP4P["scaled_fp4_quant_permute"]
        SFP4T["scaled_fp4_quant_trans"]
    end
    
    subgraph "Quantized Tensors"
        QINT["Q: uint8 (packed FP4)"]
        KINT["K: uint8 (packed FP4)"]
        VINT["V: uint8 (packed FP4)"]
        SFQ["sfq: float8_e4m3fn scales"]
        SFK["sfk: float8_e4m3fn scales"]
        SFV["sfv: float8_e4m3fn scales"]
        DS["delta_s: FP32 corrections"]
    end
    
    subgraph "FP4 Attention Kernel"
        AttnExt["fp4attn_cuda.fwd"]
        Launch["run_mha_fwd_"]
    end
    
    QFP16 --> SA3
    KFP16 --> SA3
    VFP16 --> SA3
    
    SA3 --> PreProc
    PreProc --> Mean
    
    SA3 --> QuantExt
    QuantExt --> SFP4
    QuantExt --> SFP4P
    QuantExt --> SFP4T
    
    SFP4 --> QINT
    SFP4 --> SFQ
    SFP4P --> KINT
    SFP4P --> SFK
    SFP4T --> VINT
    SFP4T --> SFV
    Mean --> DS
    
    QINT --> AttnExt
    KINT --> AttnExt
    VINT --> AttnExt
    SFQ --> AttnExt
    SFK --> AttnExt
    SFV --> AttnExt
    DS --> AttnExt
    
    AttnExt --> Launch
```

**Diagram: FP4 Microscaling Quantization and Attention Pipeline**

The microscaling approach packs two FP4 values into each `uint8` byte, reducing memory footprint by 4x compared to FP16 [sageattention3_blackwell/sageattn3/api.py:97-100](). Each block (default 128 elements) has an associated `float8_e4m3fn` scaling factor stored separately [sageattention3_blackwell/setup.py:103-106]().

**Sources**: [sageattention3_blackwell/sageattn3/api.py:75-152](), [sageattention3_blackwell/sageattn3/blackwell/api.cu:34-185](), [sageattention3_blackwell/setup.py:103-106]()

---

## Quantization Data Formats

### Packed FP4 Format

The FP4 values are packed into `uint8` containers via specialized CUDA kernels [sageattention3_blackwell/sageattn3/api.py:94-116]():

| Tensor | Original Shape | Quantized Shape | Dtype | Function |
|--------|---------------|----------------|-------|---------|
| Q | `[B, H, S, D]` | `[B, H, S, D/2]` | `uint8` | `scaled_fp4_quant` |
| K | `[B, H, S, D]` | `[B, H, S, D/2]` | `uint8` | `scaled_fp4_quant_permute` |
| V | `[B, H, S, D]` | `[B, H, D, S/2]` | `uint8` | `scaled_fp4_quant_trans` |

Note that V is transposed to `[B, H, D, S/2]` format for efficient memory access patterns during the PV matmul [sageattention3_blackwell/sageattn3/api.py:113-115]().

**Sources**: [sageattention3_blackwell/sageattn3/api.py:94-116](), [sageattention3_blackwell/sageattn3/blackwell/api.cu:244-263]()

### Microscaling Factors

Each block of the quantized tensor has an associated scaling factor stored in `float8_e4m3fn` format [sageattention3_blackwell/sageattn3/api.py:98-100]():

```python
# Scale factor tensors (float8_e4m3fn)
fp8_scale = torch.empty((B, H, N, D // 16), dtype=torch.float8_e4m3fn)
```

The block size for microscaling is configured at compile time via the `QBLKSIZE` and `KBLKSIZE` macros (both set to 128) [sageattention3_blackwell/setup.py:106-107]().

**Sources**: [sageattention3_blackwell/sageattn3/api.py:98-100](), [sageattention3_blackwell/setup.py:103-107]()

### Delta-S Correction Tensor

The `delta_s` tensor stores per-block mean corrections to improve numerical accuracy, calculated in `preprocess_qkv` [sageattention3_blackwell/sageattn3/api.py:75-92]():

```python
delta_s = torch.matmul(qm, k.transpose(-2, -1)).to(torch.float32)
```

This parameter enables the `per_block_mean` option, which subtracts the mean from each block before quantization and applies a correction during attention computation [sageattention3_blackwell/sageattn3/api.py:86-92]().

**Sources**: [sageattention3_blackwell/sageattn3/api.py:75-92](), [sageattention3_blackwell/sageattn3/blackwell/api.cu:164-169]()

---

## Build System and Installation

### Package Structure

The SageAttention3 package is independently built and distributed as `sageattn3` [sageattention3_blackwell/setup.py:14]():

```mermaid
graph TB
    subgraph "Package: sageattn3"
        Setup["setup.py"]
        
        subgraph "Source Files"
            API_CU["sageattn3/blackwell/api.cu"]
            Quant_CU["sageattn3/quantization/fp4_quantization_4d.cu"]
            API_PY["sageattn3/api.py"]
        end
        
        subgraph "Dependencies"
            CUTLASS["CUTLASS Library"]
            CUDA["CUDA 12.8+"]
        end
        
        subgraph "Compiled Extensions"
            Ext1["fp4attn_cuda"]
            Ext2["fp4quant_cuda"]
        end
    end
    
    Setup --> API_CU
    Setup --> Quant_CU
    Setup --> API_PY
    Setup --> CUTLASS
    Setup --> CUDA
    
    API_CU --> Ext1
    Quant_CU --> Ext2
    API_PY -- calls --> Ext1
    API_PY -- calls --> Ext2
```

**Diagram: SageAttention3 Code to Extension Mapping**

**Sources**: [sageattention3_blackwell/setup.py:1-187](), [sageattention3_blackwell/sageattn3/api.py:22-23]()

### Compilation Configuration

The build process applies Blackwell-specific compiler flags [sageattention3_blackwell/setup.py:103-110]():

```cpp
-DQBLKSIZE=128      // Q/K block size for microscaling
-DKBLKSIZE=128      // K block size
-DCTA256            // 256 threads per CTA
-DDQINRMEM          // Dequantize in register memory
```

Architecture flags are determined by GPU detection [sageattention3_blackwell/setup.py:63-71]():

```python
if (cc_major, cc_minor) == (10, 0):  # SM100
    cc_flag.append("arch=compute_100a,code=sm_100a")
elif (cc_major, cc_minor) == (12, 0):  # SM120
    cc_flag.append("arch=compute_120a,code=sm_120a")
```

**Sources**: [sageattention3_blackwell/setup.py:58-71](), [sageattention3_blackwell/setup.py:85-110]()

---

## API Reference

### Main Function: `sageattn3_blackwell`

```python
from sageattn3 import sageattn3_blackwell

attn_output = sageattn3_blackwell(q, k, v, is_causal=False)
```

The function handles preprocessing, quantization, and extension invocation [sageattention3_blackwell/sageattn3/api.py:131-152]():

1.  **Preprocessing**: `preprocess_qkv` pads sequence length to 128 and calculates `delta_s` [sageattention3_blackwell/sageattn3/api.py:138]().
2.  **Quantization**: Tensors are quantized to packed FP4 using `fp4quant_cuda` [sageattention3_blackwell/sageattn3/api.py:139-141]().
3.  **Attention**: The `fp4attn_cuda.fwd` kernel is executed [sageattention3_blackwell/sageattn3/api.py:142-151]().

**Sources**: [sageattention3_blackwell/sageattn3/api.py:131-152](), [sageattention3_blackwell/README.md:38-44]()

### Parameter Details

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `q, k, v` | `Tensor` | - | FP16/BF16 inputs `(B, H, L, D)` |
| `is_causal` | `bool` | `False` | Apply causal mask |
| `per_block_mean` | `bool` | `True` | Enable microscaling correction |

**Sources**: [sageattention3_blackwell/sageattn3/api.py:131-152](), [sageattention3_blackwell/README.md:43-44]()

---

## Hybrid Deployment Strategies

SageAttention3's FP4 quantization may cause accuracy degradation. A **hybrid strategy** combines SageAttention2++ (INT8/FP8) for critical stages with SageAttention3 for the majority of computation [sageattention3_blackwell/README.md:16-22]().

### Recommended Use Cases

| Model Category | Examples | Recommended Strategy |
|----------------|----------|---------------------|
| Video Generation | CogVideoX-2B, HunyuanVideo, Mochi | Hybrid (SA2++ at first/last timesteps) |
| Image Generation | Flux, Stable Diffusion 3.5 | Pure SA3 |

**Sources**: [sageattention3_blackwell/README.md:11-22]()

---

## Performance Characteristics

Performance measurements on Blackwell GPUs show significant speedups over prior attention implementations [sageattention3_blackwell/README.md:46-48]().

The kernel template `run_mha_fwd_` is specialized for head dimensions 64 and 128 [sageattention3_blackwell/sageattn3/blackwell/api.cu:187-195]():

```cpp
if (params.d == 64) {
    run_mha_fwd_<cutlass::nv_float4_t<cutlass::float_e2m1_t>, 64, OType>(params, stream);
} else if (params.d == 128) {
    run_mha_fwd_<cutlass::nv_float4_t<cutlass::float_e2m1_t>, 128, OType>(params, stream);
}
```

**Sources**: [sageattention3_blackwell/sageattn3/blackwell/api.cu:187-195](), [sageattention3_blackwell/README.md:46-48]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/cp_async.cuh](csrc/cp_async.cuh)
- [csrc/math.cuh](csrc/math.cuh)
- [csrc/mma.cuh](csrc/mma.cuh)
- [csrc/numeric_conversion.cuh](csrc/numeric_conversion.cuh)
- [csrc/permuted_smem.cuh](csrc/permuted_smem.cuh)

</details>



This page documents the low-level kernel implementations that power SageAttention's attention computation. It covers the architecture-specific CUDA kernels (SM80, SM89, SM90) and the portable Triton kernels, along with the utility functions and data structures they depend on.

For high-level API usage and integration patterns, see [Usage and Integration](#5). For quantization preprocessing, see [Quantization System](#2.3). For kernel selection logic, see [Kernel Dispatch System](#2.2).

## Overview of Kernel Architecture

SageAttention implements attention computation using two backend approaches:

1. **CUDA Kernels**: Hand-optimized CUDA/C++ implementations targeting specific GPU architectures with specialized instructions (tensor cores, TMA, WGMMA). For details, see [CUDA Kernels](#3.1).
2. **Triton Kernels**: Higher-level Python-based implementations using Triton that compile to efficient GPU code across multiple architectures. For details, see [Triton Kernels](#3.2).

Both backends compute attention using the same mathematical approach: quantize Q and K to INT8, compute QK^T using integer tensor cores, apply softmax, then compute P*V. The key differences lie in memory management strategies, instruction selection, and accumulation precision.

### Natural Language to Code Entity Space: Dispatch and Kernels

```mermaid
graph TB
    subgraph "Kernel Selection"
        Dispatch["core.py<br/>sageattn() dispatcher"]
    end
    
    subgraph "CUDA Backend"
        SM80["qk_int_sv_f16_cuda_sm80.cu<br/>qk_int_sv_f16_attn_kernel<br/>INT8 QK + FP16 PV<br/>Ampere Tensor Cores"]
        SM89["qk_int_sv_f8_cuda_sm89.cu<br/>qk_int_sv_f8_attn_kernel<br/>INT8 QK + FP8 PV<br/>Ada Tensor Cores"]
        SM90["qk_int_sv_f8_cuda_sm90.cu<br/>qk_int8_sv_f8_attn_kernel<br/>INT8 QK + FP8 PV<br/>TMA + WGMMA"]
    end
    
    subgraph "Triton Backend"
        TritonStd["attn_qk_int8_per_block.py<br/>_attn_fwd kernel<br/>Standard Attention"]
        TritonCausal["attn_qk_int8_per_block_causal.py<br/>_attn_fwd kernel<br/>Causal Masking"]
        TritonVarlen["attn_qk_int8_block_varlen.py<br/>_attn_fwd kernel<br/>Variable Length"]
    end
    
    Dispatch -->|"SM80/81"| SM80
    Dispatch -->|"SM86"| TritonStd
    Dispatch -->|"SM89/120"| SM89
    Dispatch -->|"SM90"| SM90
    Dispatch -->|"causal=True"| TritonCausal
    Dispatch -->|"varlen=True"| TritonVarlen
    
    SM80 -->|"CTA_Q=128<br/>CTA_K=64<br/>WARP_Q=32"| TensorOps80["MMA m16n16k32<br/>INT8xINT8→INT32"]
    SM90 -->|"CTA_Q=64<br/>CTA_K=128<br/>NUM_THREADS=128"| TensorOps90["WGMMA<br/>Warpgroup Operations"]
    
    TritonStd -->|"BLOCK_M=128<br/>BLOCK_N=64"| TritonOps["tl.dot<br/>tl.math.exp2"]
```

**Sources:** [sageattention/core.py](), [csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:1-1380](), [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:1-916](), [sageattention/triton/attn_qk_int8_per_block.py:1-184]()

---

## CUDA Kernel Implementations

The CUDA backend provides specialized implementations for different NVIDIA architectures. These kernels utilize low-level PTX instructions and manual memory management to achieve peak performance.

- **SM80 (Ampere)**: Uses `mma.sync.aligned.m16n16k32.row.col.s32.s8.s8.s32` for INT8 QK computation and `mma.sync.aligned.m16n16k16.row.col.f32.f16.f16.f32` for PV computation [csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:34-42]().
- **SM89 (Ada)**: Optimizes for RTX 40-series by using FP8 for the value matrix and PV computation.
- **SM90 (Hopper)**: Leverages **TMA (Tensor Memory Accelerator)** for bulk data movement [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:68-82]() and **WGMMA (Warpgroup MMA)** for high-throughput computation [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:270-283]().

For details on architecture-specific optimizations, see [CUDA Kernels](#3.1).

**Sources:** [csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:44-53](), [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:29-51]()

---

## Triton Kernel Implementations

Triton kernels provide high-performance, portable attention implementations. They are particularly used for SM86 (Ampere RTX 30-series) and for features like causal masking and variable-length sequences.

- **Standard Attention**: Implemented in `attn_qk_int8_per_block.py`, using `tl.dot` for INT8 matrix multiplication [sageattention/triton/attn_qk_int8_per_block.py:21-73]().
- **Causal Attention**: Uses a two-stage approach in `attn_qk_int8_per_block_causal.py` to handle the triangular mask efficiently without redundant computation [sageattention/triton/attn_qk_int8_per_block_causal.py:21-66]().
- **Variable Length**: Uses cumulative sequence length indices (`cu_seqlens_q`, `cu_seqlens_k`) to process batches of sequences with different lengths [sageattention/triton/attn_qk_int8_block_varlen.py:59-122]().

For details on the Triton implementation logic and software pipelining, see [Triton Kernels](#3.2).

**Sources:** [sageattention/triton/attn_qk_int8_per_block.py:1-184](), [sageattention/triton/attn_qk_int8_per_block_causal.py:1-160](), [sageattention/triton/attn_qk_int8_block_varlen.py:1-151]()

---

## Low-level Utilities

The CUDA kernels rely on a set of common utilities and headers that abstract hardware-specific instructions and provide optimized math operations.

### Math and Conversion Space

```mermaid
graph LR
    subgraph "Math Utilities (math.cuh)"
        EXP["ptx_exp2<br/>ex2.approx.f32"]
        LOG["ptx_log2<br/>lg2.approx.f32"]
        TANH["tanh<br/>tanh.approx.f32"]
    end

    subgraph "Numeric Conversion (numeric_conversion.cuh)"
        F32_TO_I8["float_to_int8_rn<br/>cvt.rni.sat.s8.f32"]
        F32_TO_FP8["floatx4_to_e4m3x4<br/>cvt.rn.satfinite.e4m3x2.f32"]
    end

    subgraph "MMA Abstractions (mma.cuh / wgmma.cuh)"
        LDM["ldmatrix_m8n8x4<br/>ldmatrix.sync.aligned"]
        MMA80["mma_sync_m16n8k16_row_col_f16f16f32"]
    end

    EXP -->|Used in| Softmax["Online Softmax Update"]
    F32_TO_I8 -->|Used in| Quant["Quantization Pipeline"]
    LDM -->|Used in| SM80_K["SM80 Kernel"]
```

**Key Utility Components:**
- **PTX Math**: Wrappers for fast hardware approximations like `ptx_exp2`, `ptx_log2`, and `tanh` in `csrc/math.cuh` [csrc/math.cuh:43-57]().
- **Numeric Conversion**: Optimized routines for casting between FP32, FP16, INT8, and FP8 formats in `csrc/numeric_conversion.cuh` [csrc/numeric_conversion.cuh:144-149]().
- **Memory Helpers**: `cp_async.cuh` provides wrappers for asynchronous global-to-shared memory copies [csrc/cp_async.cuh:71-85](), while `permuted_smem.cuh` handles swizzled shared memory layouts to avoid bank conflicts [csrc/permuted_smem.cuh:86-94]().
- **Dispatching**: `csrc/dispatch_utils.h` contains macros like `DISPATCH_HEAD_DIM` to instantiate kernel templates for various runtime parameters.

For details on these low-level building blocks, see [Low-level Utilities](#3.3).

**Sources:** [csrc/math.cuh:1-154](), [csrc/numeric_conversion.cuh:1-149](), [csrc/mma.cuh:74-103](), [csrc/cp_async.cuh:1-140](), [csrc/permuted_smem.cuh:1-180]()

---

# Page: CUDA Kernels

# CUDA Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/qattn/attn_cuda_sm89.h](csrc/qattn/attn_cuda_sm89.h)
- [csrc/qattn/attn_utils.cuh](csrc/qattn/attn_utils.cuh)
- [csrc/qattn/pybind_sm89.cpp](csrc/qattn/pybind_sm89.cpp)
- [csrc/qattn/qk_int_sv_f16_cuda_sm80.cu](csrc/qattn/qk_int_sv_f16_cuda_sm80.cu)
- [csrc/qattn/qk_int_sv_f8_cuda_sm89.cuh](csrc/qattn/qk_int_sv_f8_cuda_sm89.cuh)
- [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu](csrc/qattn/qk_int_sv_f8_cuda_sm90.cu)
- [csrc/qattn/sm89_qk_int8_sv_f8_accum_f16_attn_inst_buf.cu](csrc/qattn/sm89_qk_int8_sv_f8_accum_f16_attn_inst_buf.cu)
- [csrc/qattn/sm89_qk_int8_sv_f8_accum_f32_attn.cu](csrc/qattn/sm89_qk_int8_sv_f8_accum_f32_attn.cu)
- [csrc/qattn/sm89_qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf.cu](csrc/qattn/sm89_qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf.cu)
- [sageattention/sm80_compile.py](sageattention/sm80_compile.py)
- [sageattention/sm89_compile.py](sageattention/sm89_compile.py)
- [sageattention/sm90_compile.py](sageattention/sm90_compile.py)

</details>



## Purpose and Scope

This page documents the architecture-specific CUDA kernel implementations that form the performance-critical core of SageAttention. These kernels implement quantized attention computation optimized for specific NVIDIA GPU architectures using low-level CUDA features like tensor cores, shared memory optimizations, and advanced memory operations.

For the high-level dispatch logic that selects these kernels, see [Kernel Dispatch System](2.2). For portable Triton-based implementations, see [Triton Kernels](3.2). For the quantization system that prepares inputs for these kernels, see [Quantization System](2.3).

---

## Architecture Support and Compilation

SageAttention compiles different CUDA extensions conditionally based on detected GPU compute capabilities. The build system creates separate binary modules for each supported architecture.

### Extension Compilation Strategy

The setup system detects GPU architectures at compile time and builds corresponding extensions:

| Extension | GPU Architecture | Compute Capability | Minimum CUDA | Features |
|-----------|-----------------|-------------------|--------------|----------|
| `_qattn_sm80` | Ampere/Ada/Hopper/Blackwell | 8.0, 8.6, 8.9, 9.0, 12.0 | 12.0 | INT8 QK, FP16 PV |
| `_qattn_sm89` | Ada/Blackwell | 8.9, 12.0 | 12.4 | INT8 QK, FP8 PV, multiple accumulation modes |
| `_qattn_sm90` | Hopper | 9.0 | 12.3 | TMA, WGMMA, optimized for H100 |

**Compilation Process Diagram:**

```mermaid
graph TD
    Setup["setup.py"] --> Detect["Detect GPU Compute Capability"]
    Detect --> Validate{"Validate CUDA Version"}
    
    Validate -->|"CC 8.0/8.6/8.9/9.0/12.0<br/>CUDA >= 12.0"| CompileSM80["Compile _qattn_sm80<br/>qk_int_sv_f16_cuda_sm80.cu"]
    Validate -->|"CC 8.9/12.0<br/>CUDA >= 12.4"| CompileSM89["Compile _qattn_sm89<br/>sm89_qk_int8_sv_f8_*.cu"]
    Validate -->|"CC 9.0<br/>CUDA >= 12.3"| CompileSM90["Compile _qattn_sm90<br/>qk_int_sv_f8_cuda_sm90.cu"]
    
    CompileSM80 --> Ext80["_qattn_sm80.so"]
    CompileSM89 --> Ext89["_qattn_sm89.so"]
    CompileSM90 --> Ext90["_qattn_sm90.so"]
    
    Ext80 --> Install["Installed Package"]
    Ext89 --> Install
    Ext90 --> Install
```

**Sources:** `[setup.py:99-169]()`, `[setup.py:34]()`

The architecture detection uses NVCC flags to specify target architectures. For SM90 (Hopper), the build system uses `sm90a` to enable WGMMA PTX instructions. For SM120 (Blackwell), it uses the full `sm120` target for mxfp8/mxfp4/nvfp4 instruction support.

**Sources:** `[setup.py:100-117]()`

---

## SM80 Kernels (Ampere Architecture)

The SM80 kernel implementation targets Ampere GPUs (A100, RTX 3090, RTX 4090 via compatibility) and provides the baseline quantized attention implementation using INT8 for Query-Key products and FP16 for values.

### Kernel Template Configuration

The main kernel template is `qk_int_sv_f16_attn_kernel` with extensive compile-time configuration:

```mermaid
graph TB
    subgraph "Template Parameters"
        CTA["CTA_Q, CTA_K<br/>Thread Block Dimensions<br/>Default: 128x64"]
        WARP["WARP_Q, WARP_K<br/>Warp Tile Dimensions<br/>Default: 32x64"]
        HEAD["head_dim<br/>Must be multiple of 64"]
        DTYPE["DTypeQK<br/>kInt8 or kInt4"]
        QGRAN["Q_GRAN, K_GRAN<br/>kPerBlock/kPerWarp/kPerThread"]
        ACCUM["DTypeSVAccum<br/>float or half"]
        INSTBUF["use_inst_buffer<br/>bool flag"]
        OUT["DTypeOut<br/>half or nv_bfloat16"]
        DENOM["DenominatorAccumUnit<br/>kCudaCore or kTensorCore"]
        MASK["mask_mode<br/>kNone or kCausal"]
    end
    
    Kernel["qk_int_sv_f16_attn_kernel"] --> CTA
    Kernel --> WARP
    Kernel --> HEAD
    Kernel --> DTYPE
    Kernel --> QGRAN
    Kernel --> ACCUM
    Kernel --> INSTBUF
    Kernel --> OUT
    Kernel --> DENOM
    Kernel --> MASK
```

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:44-54]()`

### Memory Layout and Shared Memory Organization

The SM80 kernel uses a sophisticated shared memory layout with swizzling to avoid bank conflicts:

**Shared Memory Allocation:**

```mermaid
graph LR
    subgraph "Shared Memory Layout"
        Q["Query (Q)<br/>CTA_Q × head_dim × int8<br/>offset: 0"]
        K["Key (K)<br/>CTA_K × head_dim × int8<br/>offset: CTA_Q × head_dim"]
        V["Value (V)<br/>CTA_K × head_dim × half<br/>offset: (CTA_Q + CTA_K) × head_dim"]
    end
    
    subgraph "Reused for Output"
        O["Output (O)<br/>CTA_Q × head_dim × half<br/>Same memory as Q/K/V"]
    end
    
    Q -.->|"After QKV computation"| O
    K -.->|"After QKV computation"| O
    V -.->|"After QKV computation"| O
```

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:80-81]()`, `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:172-181]()`

The kernel uses permuted shared memory access patterns (`smem_t` template) to enable efficient swizzled layouts that maximize memory bandwidth:

| Data Type | Stride | Swizzle Mode | Pack Size |
|-----------|--------|--------------|-----------|
| QK (INT8) | `head_dim` or `head_dim/2` | 32B/64B/128B | 16 bytes |
| V (FP16) | `head_dim` | 64B/128B | 8 bytes |
| O (FP16) | `head_dim` | 64B/128B | 8 bytes |

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:30-32]()`, `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:76-79]()`, `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:175-181]()`

### Computation Flow

The SM80 kernel implements the attention computation in a tiled, pipelined manner:

```mermaid
graph TD
    Start["Kernel Launch"] --> InitReg["Initialize Registers<br/>RO, m, d arrays"]
    InitReg --> LoadQ["Load Q to Shared Memory<br/>With predicates for bounds"]
    LoadQ --> PreloadQReg{"head_dim == 32?"}
    
    PreloadQReg -->|"Yes"| CacheQ["Cache Q in Registers<br/>RQ array"]
    PreloadQReg -->|"No"| MainLoop
    CacheQ --> MainLoop
    
    MainLoop["Main Iteration Loop<br/>(iter = 0 to num_iterations-2)"]
    
    MainLoop --> LoadK["Async Load K"]
    LoadK --> WaitK["Wait for K"]
    WaitK --> ComputeQK["Compute QK^T<br/>INT8×INT8→INT32<br/>via MMA instructions"]
    
    ComputeQK --> Dequant["Dequantize to FP32<br/>Apply sm_scale"]
    Dequant --> UpdateMDO["Update m, d, RO<br/>Online Softmax Algorithm"]
    UpdateMDO --> AccumD["Accumulate Denominator<br/>CudaCore or TensorCore"]
    AccumD --> ConvertFP16["Convert to FP16<br/>for PV multiplication"]
    
    ConvertFP16 --> LoadV["Async Load V"]
    LoadV --> WaitV["Wait for V"]
    WaitV --> ComputePV["Compute P×V<br/>FP16×FP16→FP32/FP16<br/>via MMA instructions"]
    
    ComputePV --> CheckIter{"More iterations?"}
    CheckIter -->|"Yes"| MainLoop
    CheckIter -->|"No"| LastIter["Last Iteration<br/>Apply causal mask<br/>Apply bounds mask"]
    
    LastIter --> Normalize["Normalize Output<br/>RO = RO / d"]
    Normalize --> ConvertOut["Convert to Output Type<br/>half or bfloat16"]
    ConvertOut --> WriteSmem["Write to Shared Memory"]
    WriteSmem --> WriteGlobal["Write to Global Memory<br/>With predicates"]
    WriteGlobal --> WriteLSE["Optional: Write LSE<br/>log2(d) + m"]
    WriteLSE --> End["End"]
```

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:136-536]()`

### Tensor Core Operations

The SM80 kernel uses MMA (Matrix Multiply Accumulate) tensor core instructions through wrapper functions:

**QK Computation (INT8×INT8→INT32):**
- Matrix dimensions: 16×16×32 per MMA operation
- Query tiles: 16×16, Key tiles: 16×16
- Inner dimension: 32 (or 16 for INT4 mode)
- Result: 16×16 INT32 accumulation

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:35-42]()`, `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:270-280]()`

**PV Computation (FP16×FP16→FP32/FP16):**
- Matrix dimensions: 16×16×16 per MMA operation
- Attention tiles: 16×16, Value tiles: 16×16
- Result: Accumulated in FP32 or FP16 based on `DTypeSVAccum` parameter

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:39-42]()`, `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:337-346]()`

### Quantization Granularity Support

The kernel supports three quantization granularities with different scale indexing:

| Granularity | Scale Storage | Q Scale Index Calculation | K Scale Index Calculation |
|-------------|--------------|---------------------------|---------------------------|
| `kPerBlock` | One per CTA block | `batch × heads × num_blocks + ...` | Same pattern |
| `kPerWarp` | One per warp tile | `batch × heads × (num_blocks × warps_per_block) + ...` | Includes warp offset |
| `kPerThread` | Multiple per thread | `... × 8 + lane_id / 4` for Q | `... × 4 + lane_id % 4` for K |

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:100-134]()`

### Accumulation Strategies

The kernel provides three accumulation modes via function variants:

1. **`qk_int8_sv_f16_accum_f32_attn`**: FP32 accumulation for P×V, no instruction buffer
2. **`qk_int8_sv_f16_accum_f16_attn`**: FP16 accumulation for P×V, no instruction buffer
3. **`qk_int8_sv_f16_accum_f16_attn_inst_buf`**: FP16 accumulation with instruction-level buffer optimization

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:674]()`, `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:848]()`, `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:1023]()`

---

## SM89 Kernels (Ada Lovelace Architecture)

The SM89 kernels extend support to RTX 40-series GPUs, introducing FP8 for the P×V product while maintaining INT8 for Q×K.

### Fused Scaling and Mean Subtraction

SM89 implementations often fuse quantization scaling and value mean subtraction directly into the attention kernel to minimize global memory round-trips.

**Key SM89 Functions:**
- `qk_int8_sv_f8_accum_f32_fuse_v_scale_attn`: Fuses per-channel scaling for FP8 values.
- `qk_int8_sv_f8_accum_f32_fuse_v_scale_fuse_v_mean_attn`: Fuses both per-channel scaling and mean subtraction.

**Sources:** `[csrc/qattn/pybind_sm89.cpp:23-30]()`, `[csrc/qattn/attn_cuda_sm89.h:19-56]()`

### SM89 Dispatch and Instantiation

The SM89 kernels use similar dispatch macros to SM80 but include additional logic for FP8 accumulation types and fused scaling flags.

**Sources:** `[csrc/qattn/sm89_qk_int8_sv_f8_accum_f32_attn.cu:114-177]()`, `[csrc/qattn/sm89_qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf.cu:118-181]()`

---

## SM90 Kernels (Hopper Architecture)

The SM90 kernel implementation leverages Hopper-specific features for maximum performance on H100/H800 GPUs, including TMA (Tensor Memory Accelerator) and WGMMA (Warp Group Matrix Multiply Accumulate).

### Advanced Memory Operations

**TMA (Tensor Memory Accelerator):**

The SM90 kernel uses TMA for asynchronous bulk data transfers with hardware-managed address generation:

```mermaid
graph TB
    subgraph "TMA Tensor Map Creation"
        Create["create_tensor_map_4D"]
        Create --> MapQ["tensorMapQ<br/>batch × heads × seq × dim"]
        Create --> MapK["tensorMapK<br/>batch × heads × seq × dim"]
        Create --> MapV["tensorMapV<br/>batch × heads × dim × padded_seq"]
    end
    
    subgraph "Asynchronous Loading"
        Thread0["Thread 0<br/>Issues TMA Load"]
        Thread0 --> ExpectBytes["expect_bytes<br/>Register expected bytes"]
        ExpectBytes --> LoadAsync["load_async_4D<br/>DMA via TMA"]
        LoadAsync --> Barrier["Barrier Signal"]
    end
    
    subgraph "All Threads"
        AllThreads["All Threads"] --> Wait["wait<br/>on barrier"]
        Wait --> Compute["Compute on<br/>Loaded Data"]
    end
    
    MapQ --> Thread0
    MapK --> Thread0
    MapV --> Thread0
```

**Sources:** `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:29-51]()`, `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:69-82]()`, `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:235-244]()`

**Barrier Synchronization:**

The kernel uses hardware barriers for efficient producer-consumer synchronization:

```c++
// Barrier operations
init_barrier(&barrier_Q, 1);        // Initialize with thread count
expect_bytes<SIZE>(&barrier_Q);     // Register expected bytes
load_async_4D(dst, &tensorMap, &barrier_Q, ...);  // Async load
wait(&barrier_Q, phase_bit);        // Wait for completion
```

**Sources:** `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:53-113]()`

### WGMMA Operations

Hopper introduces warp-group level matrix operations that operate on 4 warps (128 threads) simultaneously:

**WGMMA Configuration:**

```mermaid
graph LR
    subgraph "QK Computation"
        WGMMA_S8["wgmma_s8s8s32<br/>CTA_K, accumulate_flag, head_dim"]
        WGMMA_S8 --> QK["INT8×INT8→INT32<br/>64×K×32 tiles"]
    end
    
    subgraph "PV Computation"
        WGMMA_F8["wgmma_f8f8f32<br/>head_dim, accumulate_flag, CTA_K"]
        WGMMA_F8 --> PV["FP8×FP8→FP32<br/>64×head_dim tiles"]
    end
    
    subgraph "Warp Group Coordination"
        Arrive["warpgroup_arrive"]
        Commit["warpgroup_commit_batch"]
        Wait["warpgroup_wait<0>"]
        
        Arrive --> Compute["Issue WGMMA ops"]
        Compute --> Commit
        Commit --> Wait
    end
```

**Sources:** `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:270-283]()`, `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:329-342]()`

### SM90 Computation Pipeline

The SM90 kernel uses a double-buffered approach with phase bits:

```mermaid
graph TD
    Init["Initialize<br/>Barriers & Phase p=1"] --> LoadInit["Thread 0: Load Q, K, V<br/>with expect_bytes"]
    LoadInit --> WaitQ["Wait for Q<br/>phase 0"]
    WaitQ --> IterLoop["Iteration Loop<br/>iter = 1 to num_iterations-1"]
    
    IterLoop --> PhaseFlip["Phase Flip: p ^= 1"]
    PhaseFlip --> WaitK["Wait for K<br/>phase p"]
    WaitK --> QK["WGMMA: QK^T<br/>64 warps, INT8×INT8"]
    QK --> LoadNextK["Thread 0: Load K[iter]<br/>phase p"]
    
    LoadNextK --> Dequant["Dequantize & Scale<br/>INT32→FP32"]
    Dequant --> UpdateMDO["Update m, d, RO<br/>Online Softmax"]
    UpdateMDO --> ConvertFP8["Convert to FP8<br/>RS_f32→RS_f8"]
    
    ConvertFP8 --> WaitV["Wait for V<br/>phase p"]
    WaitV --> PV["WGMMA: P×V<br/>FP8×FP8→FP32"]
    PV --> LoadNextV["Thread 0: Load V[iter]<br/>phase p"]
    LoadNextV --> CheckMore{"More iterations?"}
    
    CheckMore -->|"Yes"| IterLoop
    CheckMore -->|"No"| LastIter["Last Iteration<br/>Apply masking"]
    LastIter --> FinalPV["Final P×V<br/>WGMMA"]
    FinalPV --> Normalize["Normalize: RO/d"]
    Normalize --> Scale{"fuse_v_scale?"}
    
    Scale -->|"Yes"| ApplyVScale["Apply V_scale<br/>Element-wise multiply"]
    Scale -->|"No"| WriteOut
    ApplyVScale --> WriteOut["Write Output<br/>Direct to Global Memory"]
    WriteOut --> End["End"]
```

**Sources:** `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:258-488]()`

### SM90 Kernel Variants

The SM90 implementation provides two main kernel entry points:

| Function | Features | V Quantization | Use Case |
|----------|----------|----------------|----------|
| `qk_int8_sv_f8_accum_f32_attn_inst_buf` | TMA, WGMMA, FP32 accum | FP8 | General attention, highest accuracy |
| `qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf` | Same + fused scaling | FP8 + per-channel scales | Reduces memory access overhead |

**Sources:** `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:569]()`, `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:740]()`

---

## Common Kernel Features

### Online Softmax Algorithm

Both SM80 and SM90 kernels implement the online softmax algorithm with running max (`m`) and denominator (`d`) tracking:

**Algorithm Structure:**

```mermaid
graph TD
    Start["For each KV block"] --> ComputeS["Compute S = QK^T<br/>Dequantize to FP32"]
    ComputeS --> UpdateM["m_new = max(m_old, S)"]
    UpdateM --> ScaleO["RO = RO × exp2(m_old - m_new)"]
    ScaleO --> ScaleS["S_scaled = exp2(S - m_new)"]
    ScaleS --> UpdateD["d_new = d_old × exp2(m_old - m_new) + sum(S_scaled)"]
    UpdateD --> AccumO["RO += S_scaled × V"]
    AccumO --> NextBlock{"More blocks?"}
    NextBlock -->|"Yes"| Start
    NextBlock -->|"No"| Normalize["O = RO / d"]
    Normalize --> End["End"]
```

The implementation uses `exp2` (base-2 exponential) instead of `exp` for numerical efficiency, requiring conversion of the softmax scale: `sm_scale *= log2e`.

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:92]()`, `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:153]()`

### Causal Masking

Causal attention is implemented by applying a mask during the last iterations:

**Masking Logic:**

```c++
// Per-element causal mask check
bool is_out_of_bounds = (k_idx > q_idx) || (k_idx >= kv_len);
if (is_out_of_bounds) {
    RS_f32[fq][fk][k] = -5000000.0f;  // Large negative value
}
```

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:392-396]()`, `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:422-434]()`

The kernel optimizes causal masking by only applying it in the last 1-2 iterations where Q and K indices may overlap, avoiding unnecessary work in earlier iterations.

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:218-222]()`, `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:358-453]()`

### Return LSE (Log-Sum-Exp)

When `return_lse=true`, kernels compute and return the log-sum-exp for each query:

```
LSE[q] = log2(d[q]) + m[q]
```

**Sources:** `[csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:657-668]()`, `[csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:553-565]()`

---

## PyTorch Custom Op Registration

SageAttention registers its CUDA kernels as PyTorch custom operators to ensure compatibility with TorchScript, `torch.compile`, and fake tensor implementation for shape inference.

### SM90 Registration Example

```python
@torch.library.custom_op("sageattention_sm90::qk_int8_sv_f8_accum_f32_attn_inst_buf", mutates_args=("output",), device_types="cuda")
def qk_int8_sv_f8_accum_f32_attn_inst_buf(query, key, value, output, ...):
    return _qattn_sm90.qk_int8_sv_f8_accum_f32_attn_inst_buf(query, key, value, output, ...)

@torch.library.register_fake("sageattention_sm90::qk_int8_sv_f8_accum_f32_attn_inst_buf")
def qk_int8_sv_f8_accum_f32_attn_inst_buf_fake_impl(query, ...):
    # Returns empty LSE tensor with correct shape for inference
    return torch.empty((batch_size, num_qo_heads, qo_len), dtype=torch.float32, device=query.device)
```

**Sources:** `[sageattention/sm90_compile.py:5-22]()`, `[sageattention/sm90_compile.py:25-52]()`

Similar registrations exist for SM80 and SM89 architectures.

**Sources:** `[sageattention/sm80_compile.py:5-25]()`, `[sageattention/sm89_compile.py:5-23]()`

---

# Page: Triton Kernels

# Triton Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/dispatch_utils.h](csrc/dispatch_utils.h)
- [sageattention/quant.py](sageattention/quant.py)
- [sageattention/triton/attn_qk_int8_block_varlen.py](sageattention/triton/attn_qk_int8_block_varlen.py)
- [sageattention/triton/attn_qk_int8_per_block.py](sageattention/triton/attn_qk_int8_per_block.py)
- [sageattention/triton/attn_qk_int8_per_block_causal.py](sageattention/triton/attn_qk_int8_per_block_causal.py)
- [sageattention/triton/attn_qk_int8_per_block_causal_varlen.py](sageattention/triton/attn_qk_int8_per_block_causal_varlen.py)
- [sageattention/triton/quant_per_block.py](sageattention/triton/quant_per_block.py)
- [sageattention/triton/quant_per_thread.py](sageattention/triton/quant_per_thread.py)

</details>



This document describes the Triton-based kernel implementations in SageAttention. These kernels provide portable attention computation across NVIDIA GPU architectures, serving as fallback implementations for hardware where specialized CUDA kernels are not available (e.g., SM86 Ampere GPUs like RTX 3080/3080 Ti). For architecture-specific CUDA kernel implementations optimized for SM80, SM89, and SM90, see [CUDA Kernels](#3.1).

## Overview

The Triton kernel backend implements quantized attention using OpenAI's Triton language, which provides GPU programming with Python-like syntax and automatic optimization. These kernels perform INT8-quantized QK multiplication followed by FP16 PV multiplication, maintaining compatibility across multiple GPU architectures without requiring architecture-specific compilation.

**Key Characteristics:**
- **Quantization**: Per-block INT8 quantization for Q and K tensors [sageattention/triton/attn_qk_int8_per_block.py:41-45]().
- **Block Dimensions**: BLOCK_M=128, BLOCK_N=64 for tiling [sageattention/triton/attn_qk_int8_per_block.py:131-132]().
- **Precision**: FP16 accumulation for PV [sageattention/triton/attn_qk_int8_per_block.py:68](), FP32 for softmax [sageattention/triton/attn_qk_int8_per_block.py:45]().
- **Portability**: Single implementation works across Ampere, Ada, and Hopper.
- **Performance**: Used when CUDA kernels unavailable or for rapid prototyping.

Sources: [sageattention/triton/attn_qk_int8_per_block.py:1-184](), [sageattention/triton/attn_qk_int8_per_block_causal.py:1-175]()

## Kernel Variants

SageAttention provides four Triton kernel variants to support different attention patterns and sequence handling strategies:

```mermaid
graph TB
    subgraph "Triton Kernel Variants"
        Base["attn_qk_int8_per_block.py<br/>Standard Non-Causal Attention"]
        Causal["attn_qk_int8_per_block_causal.py<br/>Causal Attention"]
        VarLen["attn_qk_int8_block_varlen.py<br/>Variable-Length Non-Causal"]
        VarLenCausal["attn_qk_int8_per_block_causal_varlen.py<br/>Variable-Length Causal"]
    end
    
    subgraph "Features"
        MaskSupport["Optional Attention Mask<br/>Boolean or Float"]
        CausalMask["Lower Triangular Masking<br/>Two-Stage Processing"]
        CuSeqLens["cu_seqlens_q / cu_seqlens_k<br/>Variable Sequence Lengths"]
        LSEReturn["Return LogSumExp<br/>For Ring Attention"]
    end
    
    Base --> MaskSupport
    Base --> LSEReturn
    Causal --> CausalMask
    Causal --> LSEReturn
    VarLen --> CuSeqLens
    VarLenCausal --> CuSeqLens
    VarLenCausal --> CausalMask
```

Sources: [sageattention/triton/attn_qk_int8_per_block.py:1-184](), [sageattention/triton/attn_qk_int8_per_block_causal.py:1-175](), [sageattention/triton/attn_qk_int8_block_varlen.py:1-151](), [sageattention/triton/attn_qk_int8_per_block_causal_varlen.py:1-166]()

### Standard Non-Causal Attention

The base implementation in `attn_qk_int8_per_block.py` handles standard bidirectional attention with optional mask support.

**Entry Point**: `forward(q, k, v, q_scale, k_scale, tensor_layout="HND", attn_mask=None, output_dtype=torch.float16, return_lse=False)` [sageattention/triton/attn_qk_int8_per_block.py:130]()

**Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `q`, `k`, `v` | `torch.Tensor` | Quantized INT8 query, key, value tensors |
| `q_scale`, `k_scale` | `torch.Tensor` | Per-block quantization scales |
| `tensor_layout` | `str` | "HND" (batch, heads, seq, dim) or "NHD" (batch, seq, heads, dim) |
| `attn_mask` | `torch.Tensor` | Optional mask: boolean (True=attend) or float (additive) |
| `return_lse` | `bool` | Whether to return log-sum-exp for distributed attention |

**Mask Handling**: [sageattention/triton/attn_qk_int8_per_block.py:33-53]()
- Boolean masks (`tl.int1`): Checked for all-zero blocks to skip computation [sageattention/triton/attn_qk_int8_per_block.py:36-37]().
- Float masks: Added to QK scores before softmax [sageattention/triton/attn_qk_int8_per_block.py:51]().
- Missing positions automatically masked with `-1.0e6` [sageattention/triton/attn_qk_int8_per_block.py:53]().

Sources: [sageattention/triton/attn_qk_int8_per_block.py:130-184](), [sageattention/triton/attn_qk_int8_per_block.py:76-129]()

### Causal Attention

The causal variant (`attn_qk_int8_per_block_causal.py`) implements autoregressive attention with lower-triangular masking.

**Two-Stage Processing**: [sageattention/triton/attn_qk_int8_per_block_causal.py:28-36]()
1. **STAGE 1**: Process K/V blocks before current Q block (fully visible).
2. **STAGE 2**: Process K/V within current Q block (diagonal masking).

The kernel calls `_attn_fwd_inner` twice [sageattention/triton/attn_qk_int8_per_block_causal.py:105-115]():
- First call with `STAGE=4-stage` for pre-diagonal blocks.
- Second call with `STAGE=2` for diagonal block with masking.

**Causal Mask Logic**: [sageattention/triton/attn_qk_int8_per_block_causal.py:44-46]()
```python
if STAGE == 2:
    mask &= offs_m[:, None] >= (start_n + offs_n[None, :])
```

Sources: [sageattention/triton/attn_qk_int8_per_block_causal.py:21-67](), [sageattention/triton/attn_qk_int8_per_block_causal.py:68-123]()

### Variable-Length Attention

Variable-length kernels (`attn_qk_int8_block_varlen.py` and `attn_qk_int8_per_block_causal_varlen.py`) efficiently handle batches with sequences of different lengths using cumulative offsets.

**Entry Point**: `forward(q, k, v, cu_seqlens_q, cu_seqlens_k, max_seqlen_q, q_scale, k_scale, cu_seqlens_q_scale, cu_seqlens_k_scale, output_dtype=torch.float16)` [sageattention/triton/attn_qk_int8_block_varlen.py:123]()

**Cumulative Sequence Lengths**:
- `cu_seqlens_q`: Tensor of shape `[batch+1]` with cumulative query sequence starts/ends [sageattention/triton/attn_qk_int8_block_varlen.py:79-80]().
- `cu_seqlens_k`: Tensor of shape `[batch+1]` with cumulative key/value sequence starts/ends [sageattention/triton/attn_qk_int8_block_varlen.py:93-94]().
- Sequence `i` spans `[cu_seqlens_q[i], cu_seqlens_q[i+1])`.

**Pointer Calculation**: [sageattention/triton/attn_qk_int8_block_varlen.py:79-106]()
```python
cu_seqlens_q_start = tl.load(cu_seqlens_q + off_z)
cu_seqlens_q_end = tl.load(cu_seqlens_q + off_z + 1)
qo_len = cu_seqlens_q_end - cu_seqlens_q_start

# Early exit for padding blocks
if (start_m * BLOCK_M) >= qo_len:
    return
```

This approach eliminates wasted computation on padded sequences by skipping thread blocks that fall entirely outside valid sequence ranges.

Sources: [sageattention/triton/attn_qk_int8_block_varlen.py:59-122](), [sageattention/triton/attn_qk_int8_per_block_causal_varlen.py:69-137]()

## Core Algorithm: Online Softmax with Quantized QK

The Triton kernels implement the Flash Attention online softmax algorithm adapted for quantized inputs. The attention computation is decomposed into tiled blocks to fit within GPU shared memory and register constraints.

```mermaid
graph TB
    subgraph "Outer Loop: Query Blocks"
        LoadQ["Load Q Block<br/>BLOCK_M × HEAD_DIM<br/>Load q_scale"]
        InitAcc["Initialize:<br/>m_i = -inf<br/>l_i = 1.0<br/>acc = 0"]
    end
    
    subgraph "Inner Loop: Key/Value Blocks - _attn_fwd_inner"
        LoadK["Load K Block<br/>HEAD_DIM × BLOCK_N<br/>Load k_scale"]
        QKMul["QK Matmul<br/>INT8 × INT8 → INT32<br/>Dequantize with scales"]
        ApplyMask["Apply Mask<br/>Causal/Custom/Padding"]
        UpdateMax["Update Max<br/>m_ij = max(m_i, max(qk))"]
        Softmax["Softmax<br/>p = exp2(qk - m_ij)"]
        UpdateStats["Update Statistics<br/>alpha = exp2(m_i - m_ij)<br/>l_i = l_i * alpha + l_ij"]
        RescaleAcc["Rescale Accumulator<br/>acc = acc * alpha"]
        LoadV["Load V Block<br/>BLOCK_N × HEAD_DIM"]
        PVMul["PV Matmul<br/>FP16 × FP16 → FP16<br/>acc += p @ v"]
        AdvancePtr["Advance Pointers<br/>K_ptrs += BLOCK_N<br/>K_scale_ptr += 1<br/>V_ptrs += BLOCK_N"]
    end
    
    subgraph "Finalization"
        Normalize["Normalize<br/>acc = acc / l_i"]
        StoreOut["Store Output<br/>O Block"]
        StoreLSE["Optional: Store LSE<br/>lse = log2(l_i) + m_i"]
    end
    
    LoadQ --> InitAcc
    InitAcc --> LoadK
    LoadK --> QKMul
    QKMul --> ApplyMask
    ApplyMask --> UpdateMax
    UpdateMax --> Softmax
    Softmax --> UpdateStats
    UpdateStats --> RescaleAcc
    RescaleAcc --> LoadV
    LoadV --> PVMul
    PVMul --> AdvancePtr
    AdvancePtr -->|Next K/V Block| LoadK
    AdvancePtr -->|All Blocks Done| Normalize
    Normalize --> StoreOut
    StoreOut --> StoreLSE
```

Sources: [sageattention/triton/attn_qk_int8_per_block.py:21-73](), [sageattention/triton/attn_qk_int8_per_block.py:75-129]()

### Inner Kernel: `_attn_fwd_inner`

The inner kernel [sageattention/triton/attn_qk_int8_per_block.py:22-73]() processes all K/V blocks for a single Q block:

**Function Signature**:
```python
@triton.jit
def _attn_fwd_inner(acc, l_i, m_i, q, q_scale, qo_len, kv_len,
                    K_ptrs, K_scale_ptr, V_ptrs, stride_kn, stride_vn, 
                    start_m, mask_ptrs, stride_maskn,
                    BLOCK_M: tl.constexpr, HEAD_DIM: tl.constexpr, BLOCK_N: tl.constexpr,  
                    STAGE: tl.constexpr, offs_m: tl.constexpr, offs_n: tl.constexpr)
```

**Computation Steps**:

1. **QK Computation** [sageattention/triton/attn_qk_int8_per_block.py:41-45]():
   ```python
   k = tl.load(K_ptrs, mask=k_mask)
   k_scale = tl.load(K_scale_ptr)
   qk = tl.dot(q, k).to(tl.float32) * (q_scale * k_scale)
   ```
   - INT8 dot product produces INT32 intermediate.
   - Dequantized to FP32 by multiplying with per-block scales.

2. **Masking** [sageattention/triton/attn_qk_int8_per_block.py:47-53]():
   - Custom masks applied additively or via substitution.
   - Padding positions masked with `-1.0e6`.

3. **Online Softmax Update** [sageattention/triton/attn_qk_int8_per_block.py:55-62]():
   ```python
   m_ij = tl.maximum(m_i, tl.max(qk, 1))
   qk = qk - m_ij[:, None]
   p = tl.math.exp2(qk)
   l_ij = tl.sum(p, 1)
   
   alpha = tl.math.exp2(m_i - m_ij)
   l_i = l_i * alpha + l_ij
   acc = acc * alpha[:, None]
   ```
   - Maintains running maximum `m_i` for numerical stability.
   - Rescales accumulator `acc` when max changes.

4. **PV Accumulation** [sageattention/triton/attn_qk_int8_per_block.py:65-68]():
   ```python
   v = tl.load(V_ptrs, mask = offs_n[:, None] < (kv_len - start_n))
   p = p.to(tl.float16)
   acc += tl.dot(p, v, out_dtype=tl.float16)
   ```
   - V tensor remains FP16 (not quantized).
   - FP16 accumulation for PV matmul.

Sources: [sageattention/triton/attn_qk_int8_per_block.py:21-73]()

### Outer Kernel: `_attn_fwd`

The outer kernel [sageattention/triton/attn_qk_int8_per_block.py:75-129]() orchestrates the computation:

**Grid Configuration** [sageattention/triton/attn_qk_int8_per_block.py:169-182]():
```python
grid = (triton.cdiv(qo_len, BLOCK_M), h_qo, b)
```
- Dimension 0: Query sequence blocks.
- Dimension 1: Attention heads.
- Dimension 2: Batch elements.

**Pointer Setup** [sageattention/triton/attn_qk_int8_per_block.py:94-109]():
- Computes offsets for current batch, head, and block.
- Handles grouped-query attention (GQA) via `num_kv_groups`.
- Supports both HND and NHD tensor layouts.

**Finalization** [sageattention/triton/attn_qk_int8_per_block.py:122-128]():
```python
acc = acc / l_i[:, None]
tl.store(O_block_ptr, acc.to(Out.type.element_ty), mask = (offs_m[:, None] < qo_len))

if RETURN_LSE:
    l_i = tl.log2(l_i) + m_i
    tl.store(lse_ptrs, l_i, mask = (offs_m < qo_len))
```

Sources: [sageattention/triton/attn_qk_int8_per_block.py:75-129]()

## Quantization Kernels

SageAttention includes specialized Triton kernels for per-block, per-warp, and per-thread quantization.

### Per-Block Quantization
Implemented in `quant_per_block.py`, this kernel quantizes tensors into INT8 with a single scale per block.

**Functionality**: [sageattention/triton/quant_per_block.py:40-47]()
- Loads a block of data.
- Applies `sm_scale` to Q.
- Computes `scale = max(abs(x)) / 127.0`.
- Quantizes to INT8 and stores scales.

Sources: [sageattention/triton/quant_per_block.py:22-48]()

### Per-Thread Quantization
Implemented in `quant_per_thread.py`, this variant provides finer granularity for quantization.

**Functionality**: [sageattention/triton/quant_per_thread.py:41-46]()
- Each thread computes its own scale based on its assigned data segment.
- Supports both INT8 and INT4 quantization kernels [sageattention/triton/quant_per_thread.py:101-125]().

Sources: [sageattention/triton/quant_per_thread.py:22-47](), [sageattention/triton/quant_per_thread.py:101-125]()

## Grouped-Query Attention (GQA)

All Triton kernels support GQA, where multiple query heads share the same key/value heads.

**Implementation** [sageattention/triton/attn_qk_int8_per_block.py:162-163]():
```python
num_kv_groups = h_qo // h_kv
```

**Pointer Indexing** [sageattention/triton/attn_qk_int8_per_block.py:102-104]():
```python
K_ptrs = K + (off_z * stride_kz + (off_h // num_kv_groups) * stride_kh) + ...
K_scale_ptr = K_scale + k_scale_offset
V_ptrs = V + (off_z * stride_vz + (off_h // num_kv_groups) * stride_vh) + ...
```

Query head `off_h` maps to KV head `off_h // num_kv_groups`, ensuring multiple query heads read from the same KV pair.

Sources: [sageattention/triton/attn_qk_int8_per_block.py:94-104](), [sageattention/triton/attn_qk_int8_per_block.py:162-163]()

## Block Dimensions and Tiling Strategy

```mermaid
graph LR
    subgraph "Memory Hierarchy"
        QBlock["Q Block in Registers<br/>BLOCK_M × HEAD_DIM<br/>128 × {64,96,128}"]
        KBlock["K Block in Shared Memory<br/>HEAD_DIM × BLOCK_N<br/>{64,96,128} × 64"]
        VBlock["V Block in Shared Memory<br/>BLOCK_N × HEAD_DIM<br/>64 × {64,96,128}"]
    end
    
    subgraph "Configuration"
        BLOCKM["BLOCK_M = 128<br/>Query Sequence Tile"]
        BLOCKN["BLOCK_N = 64<br/>Key/Value Sequence Tile"]
        HEADDIM["HEAD_DIM = {64, 96, 128}<br/>Embedding Dimension"]
    end
    
    subgraph "Tuning Parameters"
        Warps["num_warps<br/>4 (head_dim=64)<br/>8 (head_dim≥96)"]
        Stages["num_stages<br/>3-4 pipeline stages"]
    end
    
    BLOCKM --> QBlock
    BLOCKN --> KBlock
    BLOCKN --> VBlock
    HEADDIM --> QBlock
    HEADDIM --> KBlock
    HEADDIM --> VBlock
    
    Warps --> QBlock
    Stages --> KBlock
    Stages --> VBlock
```

Sources: [sageattention/triton/attn_qk_int8_per_block.py:131-133](), [sageattention/triton/attn_qk_int8_per_block.py:181-182]()

**Block Size Choices**:
- **BLOCK_M=128**: Balances occupancy and register pressure.
- **BLOCK_N=64**: Fits K/V blocks in shared memory efficiently.
- **Fixed across variants**: Consistent tiling simplifies optimization.

**Warp and Stage Tuning** [sageattention/triton/attn_qk_int8_per_block.py:181-182]():
```python
num_warps=4 if head_dim == 64 else 8,
num_stages=3 if head_dim == 64 else 4
```
- Smaller head dimensions use fewer warps (4) for better occupancy.
- Larger head dimensions need more warps (8) for sufficient parallelism.
- Pipeline stages overlap memory loads with computation.

Sources: [sageattention/triton/attn_qk_int8_per_block.py:131-133](), [sageattention/triton/attn_qk_int8_per_block.py:169-183]()

## Tensor Layout Flexibility

Both HND and NHD layouts are supported [sageattention/triton/attn_qk_int8_per_block.py:137-154]():

| Layout | Shape | Description |
|--------|-------|-------------|
| **HND** | `[batch, heads, seq_len, head_dim]` | Heads-first, common in Transformers |
| **NHD** | `[batch, seq_len, heads, head_dim]` | Sequence-first, common in diffusion models |

**Stride Computation**:
```python
if tensor_layout == "HND":
    stride_bz_q, stride_h_q, stride_seq_q = q.stride(0), q.stride(1), q.stride(2)
elif tensor_layout == "NHD":
    stride_bz_q, stride_h_q, stride_seq_q = q.stride(0), q.stride(2), q.stride(1)
```

The kernel adapts stride indexing to match the provided layout, eliminating the need for explicit transpose operations.

Sources: [sageattention/triton/attn_qk_int8_per_block.py:137-154]()

## Performance Characteristics

**Advantages**:
- **Portability**: Single codebase works across SM70-SM90.
- **Maintainability**: Python-like syntax easier to modify than CUDA.
- **Automatic Optimization**: Triton compiler handles low-level details.

**Limitations**:
- **Slower than CUDA**: Typically 10-30% slower than hand-tuned CUDA kernels.
- **FP16 PV Only**: Cannot leverage FP8 tensor cores on Ada/Hopper (CUDA kernels do).
- **Limited Tuning**: Fewer knobs for architecture-specific optimization.

**When Triton Kernels Are Used**:
1. SM86 GPUs (RTX 3080/3080 Ti) - No specialized CUDA kernel available.
2. Development/testing - Faster iteration than CUDA.
3. Fallback - When CUDA compilation fails.

Sources: [sageattention/triton/attn_qk_int8_per_block.py:1-184](), [sageattention/triton/attn_qk_int8_per_block_causal.py:1-175]()

## Code-to-Kernel Mapping

```mermaid
graph TB
    subgraph "Python Entry Points"
        ForwardStd["forward() in<br/>attn_qk_int8_per_block.py"]
        ForwardCausal["forward() in<br/>attn_qk_int8_per_block_causal.py"]
        ForwardVarLen["forward() in<br/>attn_qk_int8_block_varlen.py"]
        ForwardVarLenCausal["forward() in<br/>attn_qk_int8_per_block_causal_varlen.py"]
    end
    
    subgraph "Triton Kernels"
        KernelStd["@triton.jit<br/>_attn_fwd"]
        KernelCausal["@triton.jit<br/>_attn_fwd"]
        KernelVarLen["@triton.jit<br/>_attn_fwd"]
        KernelVarLenCausal["@triton.jit<br/>_attn_fwd"]
    end
    
    subgraph "Inner Computation"
        InnerStd["@triton.jit<br/>_attn_fwd_inner"]
        InnerCausal["@triton.jit<br/>_attn_fwd_inner<br/>Called 2x for causal"]
        InnerVarLen["@triton.jit<br/>_attn_fwd_inner"]
        InnerVarLenCausal["@triton.jit<br/>_attn_fwd_inner<br/>Called 2x for causal"]
    end
    
    ForwardStd --> KernelStd
    ForwardCausal --> KernelCausal
    ForwardVarLen --> KernelVarLen
    ForwardVarLenCausal --> KernelVarLenCausal
    
    KernelStd --> InnerStd
    KernelCausal --> InnerCausal
    KernelVarLen --> InnerVarLen
    KernelVarLenCausal --> InnerVarLenCausal
```

**File-to-Function Mapping**:

| File | Entry Function | Kernel Function | Inner Function | Lines |
|------|----------------|-----------------|----------------|-------|
| `attn_qk_int8_per_block.py` | `forward` | `_attn_fwd` | `_attn_fwd_inner` | [sageattention/triton/attn_qk_int8_per_block.py:1-184]() |
| `attn_qk_int8_per_block_causal.py` | `forward` | `_attn_fwd` | `_attn_fwd_inner` | [sageattention/triton/attn_qk_int8_per_block_causal.py:1-175]() |
| `attn_qk_int8_block_varlen.py` | `forward` | `_attn_fwd` | `_attn_fwd_inner` | [sageattention/triton/attn_qk_int8_block_varlen.py:1-151]() |
| `attn_qk_int8_per_block_causal_varlen.py` | `forward` | `_attn_fwd` | `_attn_fwd_inner` | [sageattention/triton/attn_qk_int8_per_block_causal_varlen.py:1-166]() |

Sources: [sageattention/triton/attn_qk_int8_per_block.py:1-184](), [sageattention/triton/attn_qk_int8_per_block_causal.py:1-175](), [sageattention/triton/attn_qk_int8_block_varlen.py:1-151](), [sageattention/triton/attn_qk_int8_per_block_causal_varlen.py:1-166]()

---

# Page: Low-level Utilities

# Low-level Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/cp_async.cuh](csrc/cp_async.cuh)
- [csrc/dispatch_utils.h](csrc/dispatch_utils.h)
- [csrc/fused/fused.cu](csrc/fused/fused.cu)
- [csrc/fused/fused.h](csrc/fused/fused.h)
- [csrc/fused/pybind.cpp](csrc/fused/pybind.cpp)
- [csrc/math.cuh](csrc/math.cuh)
- [csrc/mma.cuh](csrc/mma.cuh)
- [csrc/numeric_conversion.cuh](csrc/numeric_conversion.cuh)
- [csrc/permuted_smem.cuh](csrc/permuted_smem.cuh)
- [sageattention/quant.py](sageattention/quant.py)
- [sageattention/triton/quant_per_thread.py](sageattention/triton/quant_per_thread.py)

</details>



This document covers the low-level CUDA utilities that form the foundation of SageAttention's optimized attention kernels. These utilities provide hardware-specific optimizations including PTX instruction wrappers, memory management primitives, mathematical operations, and dispatch macros used by the higher-level attention implementations.

## Matrix Multiply Accumulate (MMA) Operations

The `mma` namespace in [csrc/mma.cuh]() provides wrappers around NVIDIA's Tensor Core MMA (Matrix Multiply Accumulate) PTX instructions. These operations are fundamental to achieving high throughput in the attention computation across different architectures.

### Supported MMA Variants

```mermaid
graph TB
    subgraph "MMA Operations [csrc/mma.cuh]"
        LDMATRIX["ldmatrix Operations"]
        F16_MMA["FP16 MMA"]
        INT8_MMA["INT8 MMA"] 
        INT4_MMA["INT4 MMA"]
        FP8_MMA["FP8 MMA"]
    end
    
    subgraph "Data Loading"
        LDMATRIX --> M8N8X2["ldmatrix_m8n8x2"]
        LDMATRIX --> M8N8X4["ldmatrix_m8n8x4"]
        LDMATRIX --> M8N8X4T["ldmatrix_m8n8x4_trans"]
    end
    
    subgraph "Compute Variants"
        F16_MMA --> F16F16F32["mma_sync_m16n8k16_row_col_f16f16f32"]
        F16_MMA --> F16F16F16["mma_sync_m16n8k16_row_col_f16f16f16"]
        INT8_MMA --> S8S8S32["mma_sync_m16n8k32_row_col_s8s8s32"]
        INT4_MMA --> S4S4S32["mma_sync_m16n8k64_row_col_s4s4s32"]
        FP8_MMA --> F8F8F32["mma_sync_m16n8k16_row_col_f8f8f32"]
        FP8_MMA --> F8F8F16["mma_sync_m16n8k16_row_col_f8f8f16"]
    end
    
    subgraph "Modes"
        INIT["MMAMode::kInit"]
        UPDATE["MMAMode::kInplaceUpdate"]
    end
    
    F16F16F32 --> INIT
    F16F16F32 --> UPDATE
    S8S8S32 --> INIT
    S8S8S32 --> UPDATE
```

The MMA operations support two execution modes defined by the `MMAMode` enum [csrc/mma.cuh:62-65]():
- `kInit`: Initialize accumulator with zero (uses `0.f` in PTX).
- `kInplaceUpdate`: Add to existing accumulator values.

### Key MMA Functions

| Function | Purpose | Input Types | Output Type | Matrix Size |
|----------|---------|-------------|-------------|-------------|
| `mma_sync_m16n8k16_row_col_f16f16f32` | FP16 multiply with FP32 accumulation | FP16 | FP32 | 16×8×16 |
| `mma_sync_m16n8k32_row_col_s8s8s32` | INT8 multiply with INT32 accumulation | INT8 | INT32 | 16×8×32 |
| `mma_sync_m16n8k64_row_col_s4s4s32` | INT4 multiply with INT32 accumulation | INT4 | INT32 | 16×8×64 |
| `mma_sync_m16n8k16_row_col_f8f8f32` | FP8 multiply with FP32 accumulation | FP8 | FP32 | 16×8×16 |

Sources: [csrc/mma.cuh:62-65](), [csrc/mma.cuh:132-164](), [csrc/mma.cuh:328-359](), [csrc/mma.cuh:428-459](), [csrc/mma.cuh:528-559]()

## Mathematical Utilities

The `math` namespace in [csrc/math.cuh]() provides optimized mathematical functions using PTX instructions for fast approximate computations.

```mermaid
graph LR
    subgraph "PTX Math Functions [csrc/math.cuh]"
        EXP2["ptx_exp2<br/>2^x approximation"]
        LOG2["ptx_log2<br/>log2(x) approximation"] 
        RCP["ptx_rcp<br/>1/x approximation"]
        RSQRT["rsqrt<br/>1/sqrt(x) approximation"]
        TANH["tanh<br/>tanh(x) approximation"]
        SHFL["shfl_xor_sync<br/>Warp shuffle"]
    end
    
    subgraph "Data Types"
        FLOAT32["float"]
        HALF["half"]
        HALF2["half2"]
    end
    
    EXP2 --> FLOAT32
    EXP2 --> HALF
    EXP2 --> HALF2
    TANH --> FLOAT32
    TANH --> HALF
    TANH --> HALF2
    SHFL --> FLOAT32
    SHFL --> HALF2
```

These functions are critical for the attention softmax computation. For example, `ptx_exp2` wraps the `ex2.approx` instruction [csrc/math.cuh:43-47](), which is used to compute exponentials in the online softmax algorithm.

Sources: [csrc/math.cuh:43-47](), [csrc/math.cuh:63-68](), [csrc/math.cuh:84-88](), [csrc/math.cuh:96-102](), [csrc/math.cuh:128-132]()

## Numeric Type Conversions

The [csrc/numeric_conversion.cuh]() file provides efficient conversions between different numerical formats, particularly for FP8 and INT8 operations.

### Conversion Primitives

- **FP8 Support**: Includes functions like `floatx4_to_e4m3x4` and `halfx4_to_e4m3x4` for casting to FP8 formats (E4M3/E5M2) [csrc/numeric_conversion.cuh:46-112]().
- **INT8 Support**: `float_to_int8_rn` uses `cvt.rni.sat.s8.f32` to convert floats to INT8 with rounding to nearest and saturation [csrc/numeric_conversion.cuh:144-149]().

These conversions are essential for the quantization kernels defined in [csrc/fused/fused.cu](), where `QuantInt8Kernel` uses `float_to_int8_rn` to produce quantized outputs [csrc/fused/fused.cu:174-186]().

Sources: [csrc/numeric_conversion.cuh:46-61](), [csrc/numeric_conversion.cuh:144-149](), [csrc/fused/fused.cu:174-186]()

## Asynchronous Memory Operations

The `cp_async` namespace in [csrc/cp_async.cuh]() provides wrappers for asynchronous copy operations between global and shared memory using PTX instructions (`cp.async`).

### Memory Copy Pipeline

```mermaid
graph LR
    subgraph "Global Memory"
        GMEM["Global Memory<br/>Tensors"]
    end
    
    subgraph "Async Pipeline [csrc/cp_async.cuh]"
        LOAD["load_128b<br/>cp.async.cg.shared.global"]
        PRED["pred_load_128b<br/>with predicate"]
        COMMIT["commit_group<br/>cp.async.commit_group"]
        WAIT["wait_group<br/>cp.async.wait_group"]
    end
    
    subgraph "Shared Memory"
        SMEM["Shared Memory<br/>Tiles"]
    end
    
    GMEM --> LOAD --> SMEM
    GMEM --> PRED --> SMEM
    LOAD --> COMMIT
    PRED --> COMMIT
    COMMIT --> WAIT
```

The `pred_load_128b` function supports conditional loading with an optional `kFillZero` mode, which fills shared memory with zeros when the predicate is false [csrc/cp_async.cuh:98-139]().

Sources: [csrc/cp_async.cuh:46-50](), [csrc/cp_async.cuh:56-61](), [csrc/cp_async.cuh:71-85](), [csrc/cp_async.cuh:98-139]()

## Shared Memory Management

The `smem_t` template in [csrc/permuted_smem.cuh]() provides a stateless shared memory wrapper that avoids bank conflicts through data permutation (swizzling).

### Swizzle Modes

The implementation supports three modes defined by the `SwizzleMode` enum [csrc/permuted_smem.cuh:30-34]():
- **k32B**: No permutation (`offset = i * stride + j`) [csrc/permuted_smem.cuh:91-93]().
- **k64B**: Permutes based on row index (`j ^ ((i / 2) % 4)`) [csrc/permuted_smem.cuh:89-90]().
- **k128B**: Standard 128-bit bank conflict avoidance (`j ^ (i % 8)`) [csrc/permuted_smem.cuh:87-88]().

Sources: [csrc/permuted_smem.cuh:30-34](), [csrc/permuted_smem.cuh:86-94]()

## Dispatch Macros

The [csrc/dispatch_utils.h]() file defines a set of C++ macros used to bridge the gap between runtime PyTorch variables and compile-time template parameters in CUDA kernels.

| Macro | Dispatched Variable | Template Parameter | Supported Values |
|-------|---------------------|--------------------|------------------|
| `DISPATCH_HEAD_DIM` | `head_dim` | `HEAD_DIM` | 64, 128 |
| `DISPATCH_CAUSAL` | `is_causal` | `IS_CAUSAL` | true, false |
| `DISPATCH_QK_QUANT_GRAN` | `qk_quant_gran` | `QK_QUANT_GRAN` | 2 (per-block), 3 (per-warp) |
| `DISPATCH_BLOCK_SIZE` | `block_size` | `BLOCK_SIZE` | 64, 128 |
| `DISPATCH_WARP_BLOCK_SIZE` | `warp_block_size` | `WARP_BLOCK_SIZE` | 16, 32 |

These macros use `if-else` chains to check runtime values and then execute a code block (typically a kernel launch) with the corresponding `constexpr` value [csrc/dispatch_utils.h:23-34](), [csrc/dispatch_utils.h:49-60]().

Sources: [csrc/dispatch_utils.h:23-34](), [csrc/dispatch_utils.h:36-47](), [csrc/dispatch_utils.h:49-60](), [csrc/dispatch_utils.h:88-99]()

## Quantization Utilities

The `sageattention/quant.py` file provides the high-level Python entry points for quantization, which wrap the fused CUDA kernels.

### Fused Quantization Kernels

```mermaid
graph TD
    subgraph "Python API [sageattention/quant.py]"
        PB["per_block_int8"]
        PW["per_warp_int8"]
        PT["per_thread_int8"]
    end

    subgraph "CUDA Backend [csrc/fused/fused.cu]"
        QPB["quant_per_block_int8_cuda"]
        QPW["quant_per_warp_int8_cuda"]
        QSM["quant_per_block_int8_fuse_sub_mean_cuda"]
    end

    PB --> QPB
    PB --> QSM
    PW --> QPW
    PW --> QSM
```

- **`per_block_int8`**: Quantizes Q and K tensors with a single scale per block [sageattention/quant.py:22-103]().
- **`per_warp_int8`**: Uses finer granularity for Q (per-warp) while keeping K per-block [sageattention/quant.py:105-180]().
- **`sub_mean`**: Pre-calculates the mean of the K tensor to center values before quantization, improving INT8 accuracy [sageattention/quant.py:182-225]().

Sources: [sageattention/quant.py:96-101](), [sageattention/quant.py:172-178](), [csrc/fused/fused.h:19-48](), [csrc/fused/fused.cu:64-198]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers the build system and installation process for SageAttention, including system requirements, compilation procedures, and the architecture-specific extension system. The build process automatically detects available GPU architectures and compiles optimized CUDA kernels accordingly.

For details on hardware and software prerequisites, see [System Requirements](#4.1). For an in-depth explanation of the compilation logic, see [Compilation Process](#4.2).

## System Requirements

SageAttention requires specific hardware and software components to build and run effectively. The build system in `setup.py` performs automatic detection and validation of these requirements during installation.

### Hardware Requirements

| Component | Requirement | Supported GPUs | Detected by |
|-----------|-------------|----------------|-------------|
| GPU Architecture | SM 8.0+ (compute capability) | Ampere, Ada, Hopper, Blackwell | `torch.cuda.get_device_capability()` |
| Supported Compute Capabilities | 8.0, 8.6, 8.9, 9.0, 10.0, 12.0, 12.1 | A100, RTX 30/40/50 series, H100, B200, etc. | [setup.py:48-48]() |
| Minimum Device Count | 1 GPU | Build requires at least one supported GPU | [setup.py:113-119]() |

The build system iterates through all available GPUs and collects their compute capabilities. GPUs with compute capability below 8.0 are skipped with a warning [setup.py:116-118]().

### Software Requirements

| Component | Version Requirement | Validation Method | Purpose |
|-----------|---------------------|-------------------|---------|
| Python | `>=3.9` | Package metadata | Runtime and build environment |
| PyTorch | `>=2.3.0` (recommended) | Import torch | CUDA extension compilation framework |
| Triton | `>=3.0.0` (recommended) | Import triton | Portable kernel backend |
| CUDA Toolkit | Version-dependent (see below) | `get_nvcc_cuda_version()` | Kernel compilation |

**CUDA Version Requirements by Architecture:**

| CUDA Version | Required For | Architectures | Validation |
|--------------|--------------|---------------|------------|
| `>= 12.0` | Base requirement | SM 8.0 (Ampere) | [setup.py:130-131]() |
| `>= 12.3` | Hopper support | SM 9.0 | [setup.py:135-137]() |
| `>= 12.4` | Ada FP8 support | SM 8.9 | [setup.py:132-134]() |
| `>= 12.8` | Blackwell support | SM 12.0 | [setup.py:138-140]() |

For details, see [System Requirements](#4.1).

**GPU Architecture Detection Flow**

```mermaid
flowchart TD
    START["setup.py execution"] --> CHECK_ENV{"TORCH_CUDA_ARCH_LIST set?"}
    CHECK_ENV -->|Yes| PARSE_ENV["Parse architectures from env"]
    CHECK_ENV -->|No| DETECT_LOCAL["torch.cuda.get_device_capability()"]
    PARSE_ENV --> VALIDATE_CUDA["get_nvcc_cuda_version(CUDA_HOME)"]
    DETECT_LOCAL --> VALIDATE_CUDA
    VALIDATE_CUDA --> CHECK_COMPAT{"Check CUDA version vs Arch"}
    CHECK_COMPAT -->|Fail| ERROR["RuntimeError"]
    CHECK_COMPAT -->|Pass| SET_FLAGS["Set HAS_SM80/89/90/120 flags"]
    SET_FLAGS --> BUILD["Build ext_modules"]
```

Sources: [setup.py:79-89](), [setup.py:95-109](), [setup.py:113-121](), [setup.py:130-141]()

## Extension Architecture

The SageAttention build system creates multiple architecture-specific extensions that are conditionally compiled based on detected GPU compute capabilities. These extensions are dynamically loaded at runtime by `sageattention/core.py`.

### Extension Compilation Matrix

| GPU Architecture | Extension Module | Compiled When | Key Features |
|------------------|------------------|---------------|--------------|
| SM 8.0+ | `sageattention._qattn_sm80` | `HAS_SM80` or higher | INT8 QK, FP16 PV [setup.py:177-184]() |
| SM 8.9+ | `sageattention._qattn_sm89` | `HAS_SM89` or higher | FP8 PV, Fused V scaling [setup.py:189-204]() |
| SM 9.0 | `sageattention._qattn_sm90` | `HAS_SM90` | WGMMA, TMA access [setup.py:206-216]() |
| All | `sageattention._fused` | Always | Quantization utilities [setup.py:220-227]() |

The `_qattn_sm89` extension includes multiple kernel variants for different accumulation strategies, such as `sm89_qk_int8_sv_f8_accum_f16_attn_inst_buf.cu` for SageAttention2++ [setup.py:193-193]().

For details, see [Compilation Process](#4.2).

## Compilation Process

The build system uses PyTorch's `CUDAExtension` with architecture-specific compiler flags and source files. The process supports parallel compilation for faster builds.

### Installation Methods

**Method 1: Build from Source**

```bash
git clone https://github.com/thu-ml/SageAttention.git
cd SageAttention 
python setup.py install
```

**Method 2: Development Install**

```bash
pip install -e .
```

### Compiler Configuration

The build process configures C++ and NVCC compiler flags for optimal performance:

| Flag Category | Flags | Purpose |
|---------------|-------|---------|
| CXX Optimization | `-O3`, `-fopenmp` | Maximum optimization, OpenMP support [setup.py:51-51]() |
| NVCC Optimization | `--use_fast_math`, `--threads=8` | Fast math, parallel NVCC threads [setup.py:57-58]() |
| ABI Compatibility | `-D_GLIBCXX_USE_CXX11_ABI` | Matches PyTorch ABI [setup.py:71-73]() |

**Parallel Build Support**

The build system uses a custom `BuildExtensionSeparateDir` class to handle parallel compilation and prevent file conflicts when building multiple extensions simultaneously [setup.py:236-262]().

**Build System to Code Entity Mapping**

```mermaid
flowchart LR
    subgraph "Build System"
        SETUP["setup.py"]
        PYPROJ["pyproject.toml"]
        MANIFEST["MANIFEST.in"]
    end

    subgraph "Code Entities"
        SM80_EXT["_qattn_sm80"]
        SM89_EXT["_qattn_sm89"]
        SM90_EXT["_qattn_sm90"]
        FUSED_EXT["_fused"]
    end

    SETUP -->|compiles| SM80_EXT
    SETUP -->|compiles| SM89_EXT
    SETUP -->|compiles| SM90_EXT
    SETUP -->|compiles| FUSED_EXT
    PYPROJ -->|defines backend| SETUP
    MANIFEST -->|includes| SM80_EXT
```

Sources: [setup.py:174-233](), [pyproject.toml:1-7](), [MANIFEST.in:1-7]()

For details, see [Compilation Process](#4.2).

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document specifies the hardware and software requirements for building and running SageAttention. These requirements are validated during the installation process by `setup.py` and determine which kernel extensions will be compiled for your system.

For information about the actual compilation process and how extensions are built, see [Compilation Process](#4.2). For usage instructions after installation, see [Basic Usage](#5.1).

---

## Base Software Requirements

SageAttention requires specific versions of Python, PyTorch, and CUDA to function correctly. These requirements are enforced at both compile-time and runtime.

### Required Dependencies

| Component | Minimum Version | Notes |
|-----------|----------------|-------|
| Python | `>=3.9` | Specified in `setup.py:246` |
| PyTorch | `>=2.3.0` | Required for modern CUDA extension support |
| Triton | `>=3.0.0` | Used for portable kernel implementations (SM86) |
| CUDA Toolkit | `>=12.0` | Architecture-specific requirements detailed below |

### Build System Requirements

The build system requires modern packaging tools to handle the complex C++/CUDA extension compilation.

| Tool | Version Range | Source |
|------|---------------|--------|
| `setuptools` | `62 <= v < 75` | [pyproject.toml:3]() |
| `wheel` | `0.38 <= v < 0.44` | [pyproject.toml:4]() |
| `packaging` | `21 <= v < 24` | [pyproject.toml:5]() |

**Sources:** [setup.py:246](), [pyproject.toml:1-7]()

---

## GPU Architecture Support

SageAttention supports NVIDIA GPUs from the Ampere architecture (2020) through Blackwell (2024). Each architecture has specific compute capability codes that determine feature availability.

### Supported Compute Capabilities

```mermaid
graph TB
    subgraph "GPU Architectures"
        Ampere["Ampere<br/>SM 8.0"]
        Ada89["Ada Lovelace<br/>SM 8.9"]
        Ada86["Ada Lovelace<br/>SM 8.6"]
        Hopper["Hopper<br/>SM 9.0"]
        Blackwell["Blackwell<br/>SM 12.0"]
    end
    
    subgraph "Representative GPU Models"
        A100["A100, A6000<br/>RTX 3090, RTX A5000"]
        RTX40["RTX 4090, L40, L20"]
        RTX4070["RTX 4070"]
        H100["H100, H800, H20"]
        RTX50["RTX 5090, RTX 5080"]
    end
    
    subgraph "Feature Sets"
        INT8_FP16["INT8 QK + FP16 PV<br/>Basic quantization"]
        INT8_FP8["INT8 QK + FP8 PV<br/>Advanced quantization"]
        FP4["FP4 Microscaling<br/>Experimental"]
    end
    
    Ampere --> A100
    Ada86 --> RTX4070
    Ada89 --> RTX40
    Hopper --> H100
    Blackwell --> RTX50
    
    Ampere --> INT8_FP16
    Ada86 --> INT8_FP16
    Ada89 --> INT8_FP8
    Hopper --> INT8_FP8
    Blackwell --> FP4
```

**Diagram: GPU Architecture to Feature Mapping**

### Architecture Detection and Validation

During installation, `setup.py` iterates through all available GPUs and collects their compute capabilities. If no GPUs are found, it checks the `TORCH_CUDA_ARCH_LIST` environment variable to support cross-compilation [setup.py:95-110]().

```mermaid
graph LR
    Start["setup.py execution"]
    EnvCheck{"TORCH_CUDA_ARCH_LIST set?"}
    ParseEnv["Parse env var string"]
    DeviceCount["torch.cuda.device_count()"]
    Loop["For each GPU device"]
    GetCap["torch.cuda.get_device_capability(i)<br/>Returns (major, minor)"]
    Check{"{major.minor} >= 8.0?"}
    Skip["warnings.warn()<br/>Skip this GPU"]
    Add["Add to compute_capabilities set"]
    Validate["Validate against<br/>SUPPORTED_ARCHS"]
    
    Start --> EnvCheck
    EnvCheck -->|Yes| ParseEnv
    EnvCheck -->|No| DeviceCount
    ParseEnv --> Validate
    DeviceCount --> Loop
    Loop --> GetCap
    GetCap --> Check
    Check -->|No| Skip
    Check -->|Yes| Add
    Add --> Loop
    Loop -->|Done| Validate
```

**Diagram: GPU Detection Flow in setup.py**

The supported architecture set includes:
- **Ampere:** 8.0, 8.6 [setup.py:48]()
- **Ada Lovelace:** 8.9 [setup.py:48]()
- **Hopper:** 9.0 [setup.py:48]()
- **Blackwell:** 12.0, 12.1 [setup.py:48]()

GPUs with compute capability below 8.0 (pre-Ampere) are explicitly rejected with a warning [setup.py:116-118]().

**Sources:** [setup.py:47-49](), [setup.py:92-120]()

---

## CUDA Version Requirements

Different GPU architectures require specific minimum CUDA toolkit versions to access hardware features used by SageAttention kernels.

### CUDA Version Matrix

| GPU Architecture | Compute Capability | Minimum CUDA | Reason |
|-----------------|-------------------|--------------|--------|
| Ampere | 8.0, 8.6 | **12.0** | Basic tensor core operations, INT8 support [setup.py:130-131]() |
| Ada Lovelace (FP8) | 8.9 | **12.4** | FP8 tensor core instructions [setup.py:132-134]() |
| Hopper | 9.0 | **12.3** | TMA async memory copy, WGMMA instructions [setup.py:135-137]() |
| Blackwell | 12.0 | **12.8** | FP4 microscaling formats [setup.py:138-140]() |

### CUDA Version Validation Logic

The validation process in `setup.py` uses `get_nvcc_cuda_version` [setup.py:79-89]() to parse the version from the `nvcc` compiler:

```mermaid
graph TD
    Start["get_nvcc_cuda_version(CUDA_HOME)"]
    Parse["Parse 'nvcc -V' output"]
    Version["Extract version number"]
    
    Check1{{"Version >= 12.0?"}}
    Err1["RuntimeError:<br/>CUDA 12.0+ required"]
    
    Check2{{"Has SM 8.9<br/>AND Version < 12.4?"}}
    Err2["RuntimeError:<br/>CUDA 12.4+ required<br/>for compute capability 8.9"]
    
    Check3{{"Has SM 9.0<br/>AND Version < 12.3?"}}
    Err3["RuntimeError:<br/>CUDA 12.3+ required<br/>for compute capability 9.0"]
    
    Check4{{"Has SM 12.0<br/>AND Version < 12.8?"}}
    Err4["RuntimeError:<br/>CUDA 12.8+ required<br/>for compute capability 12.0"]
    
    Success["Proceed with compilation"]
    
    Start --> Parse
    Parse --> Version
    Version --> Check1
    Check1 -->|No| Err1
    Check1 -->|Yes| Check2
    Check2 -->|Yes| Err2
    Check2 -->|No| Check3
    Check3 -->|Yes| Err3
    Check3 -->|No| Check4
    Check4 -->|Yes| Err4
    Check4 -->|No| Success
```

**Diagram: CUDA Version Validation Flow**

The validation logic ensures that the CUDA toolkit version is compatible with all detected GPUs. If any GPU requires a newer CUDA version than what is installed, the build process terminates with a clear error message.

**Sources:** [setup.py:79-89](), [setup.py:129-140]()

---

## SageAttention Version-Specific Requirements

Different SageAttention versions have different system requirements based on their feature sets:

### Version Compatibility Table

| Version | Minimum CUDA | Minimum Architecture | Key Features |
|---------|--------------|---------------------|--------------|
| **v1 (Triton)** | 12.0 | SM 8.0 (Ampere) | Triton INT8 QK only |
| **v2 (CUDA)** | 12.0 | SM 8.0 (Ampere) | CUDA kernels, per-thread INT4 |
| **v2++** | 12.4 | SM 8.9 (Ada) | FP8 PV, dual accumulation |
| **v3 (Blackwell)** | 12.8 | SM 12.0 (Blackwell) | FP4 microscaling |

### SageAttention3 (Blackwell) Specific Requirements

SageAttention3 has stricter requirements. It targets compute capabilities `12.0` and `12.1` [setup.py:48](). The build process conditionally includes Blackwell-specific extensions like `_qattn_sm120` when `HAS_SM120` or `HAS_SM121` is true [setup.py:214-224]().

```mermaid
graph TB
    Check["setup.py Architecture Check"]
    SM{"capability starts with 12.0?"}
    Flag["Set HAS_SM120 = True<br/>Set arch=compute_120a"]
    Ext["Append CUDAExtension:<br/>sageattention._qattn_sm120"]
    
    Check --> SM
    SM -->|Yes| Flag
    Flag --> Ext
```

**Diagram: SageAttention3 Blackwell Extension Dispatch**

**Sources:** [setup.py:159-164](), [setup.py:214-224]()

---

## Runtime vs. Compile-Time Requirements

SageAttention enforces requirements at two distinct phases:

### Compile-Time Checks (setup.py)

Performed once during `pip install` or `python setup.py install`:

1. **CUDA_HOME Detection:** [setup.py:75-77]() verifies that `CUDA_HOME` is available.
2. **CUDA Version Extraction:** [setup.py:121]() runs `get_nvcc_cuda_version`.
3. **GPU Detection:** [setup.py:113-119]() enumerates all GPUs via `torch.cuda.device_count()`.
4. **Compute Capability Validation:** [setup.py:116-118]() warns about GPUs with SM < 8.0.
5. **Version Matrix Validation:** [setup.py:129-140]() ensures CUDA version meets requirements for all detected GPUs.
6. **Conditional Compilation:** [setup.py:174-228]() appends architecture-specific `CUDAExtension` modules (e.g., `_qattn_sm80`, `_qattn_sm89`, `_qattn_sm90`, `_qattn_sm120`) to `ext_modules`.

### Runtime Checks

Performed during `import sageattention` and before each kernel invocation:

1. **GPU Architecture Query:** Runtime detection of the active device capability.
2. **Kernel Dispatch:** Logic selects between Triton, SM80, SM89, SM90, or SM120 implementations based on the current GPU.
3. **Feature Availability:** Validates that requested features (e.g., FP8) are supported on the current GPU.

**Sources:** [setup.py:75-228]()

---

## Troubleshooting Common Requirement Issues

### Issue: "CUDA 12.0 or higher is required"

**Cause:** Your CUDA toolkit version is older than 12.0.
**Solution:** Upgrade CUDA toolkit. Ampere GPUs require at least CUDA 12.0 [setup.py:130-131]().

---

### Issue: "CUDA 12.4 or higher is required for compute capability 8.9"

**Cause:** You have an Ada Lovelace GPU (RTX 4090) but CUDA < 12.4.
**Solution:** FP8 tensor core operations require CUDA 12.4+ [setup.py:132-134]().

---

### Issue: "No target compute capabilities"

**Cause:** `torch.cuda.device_count()` returns 0 and `TORCH_CUDA_ARCH_LIST` is not set.
**Solution:** Set `TORCH_CUDA_ARCH_LIST="8.0;8.9;9.0;12.0"` before installing [setup.py:95-110]().

---

## Summary of Key Validation Points

| File | Line(s) | Purpose |
|------|---------|---------|
| `setup.py` | 48 | Defines `SUPPORTED_ARCHS` |
| `setup.py` | 79-89 | `get_nvcc_cuda_version` implementation |
| `setup.py` | 113-120 | Runtime GPU detection |
| `setup.py` | 129-140 | CUDA version compatibility matrix |
| `setup.py` | 143-170 | Mapping capabilities to `NVCC_FLAGS` |
| `pyproject.toml` | 1-7 | Build-system tool version requirements |

**Sources:** [setup.py:48-170](), [pyproject.toml:1-7]()

---

# Page: Compilation Process

# Compilation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [sageattention3_blackwell/sageattn3/blackwell/api.cu](sageattention3_blackwell/sageattn3/blackwell/api.cu)
- [sageattention3_blackwell/setup.py](sageattention3_blackwell/setup.py)
- [setup.py](setup.py)

</details>



This page explains the SageAttention build system, covering how CUDA extensions are compiled, GPU architectures are detected, and extensions are configured for optimal performance across different hardware configurations.

## Overview

The SageAttention compilation process dynamically detects available GPU hardware and builds architecture-specific CUDA extensions. The build system, orchestrated by `setup.py`, performs hardware detection, CUDA version validation, and selective compilation of optimized kernels.

Build System Architecture:
```mermaid
flowchart TD
    setup_py["setup.py"] --> detect_gpu["torch.cuda.get_device_capability()"]
    setup_py --> validate_cuda["get_nvcc_cuda_version()"]
    setup_py --> configure_flags["Configure NVCC_FLAGS"]
    
    detect_gpu --> set_flags["Set HAS_SM80/89/90/120 flags"]
    validate_cuda --> check_requirements["Validate CUDA version requirements"]
    
    set_flags --> build_extensions["Build CUDAExtension modules"]
    check_requirements --> build_extensions
    configure_flags --> build_extensions
    
    build_extensions --> qattn_sm80["sageattention._qattn_sm80"]
    build_extensions --> qattn_sm89["sageattention._qattn_sm89"] 
    build_extensions --> qattn_sm90["sageattention._qattn_sm90"]
    build_extensions --> fused["sageattention._fused"]
    
    qattn_sm80 --> runtime_import["Runtime Import in core.py"]
    qattn_sm89 --> runtime_import
    qattn_sm90 --> runtime_import
    fused --> runtime_import
```

Sources: [setup.py:35-181](), [sageattention/core.py:29-45]()

## GPU Detection and Hardware Validation

Hardware Detection Process:
```mermaid
flowchart TD
    device_count["torch.cuda.device_count()"] --> iterate_gpus["Iterate over all GPUs"]
    iterate_gpus --> get_capability["torch.cuda.get_device_capability(i)"]
    get_capability --> check_minimum["Check major >= 8"]
    check_minimum -->|"Skip GPU"| unsupported["warnings.warn() and continue"]
    check_minimum -->|"Supported"| add_capability["compute_capabilities.add(f'{major}.{minor}')"]
    
    add_capability --> determine_flags["Set HAS_SM flags"]
    determine_flags --> has_sm80["HAS_SM80 = capability.startswith('8.0')"]
    determine_flags --> has_sm86["HAS_SM86 = capability.startswith('8.6')"]
    determine_flags --> has_sm89["HAS_SM89 = capability.startswith('8.9')"]
    determine_flags --> has_sm90["HAS_SM90 = capability.startswith('9.0')"]
    determine_flags --> has_sm120["HAS_SM120 = capability.startswith('12.0')"]
```

The build system iterates through all available GPUs using `torch.cuda.device_count()` and `torch.cuda.get_device_capability()` to detect compute capabilities. Only GPUs with compute capability 8.0 or higher are supported. Users can override detection by setting the `TORCH_CUDA_ARCH_LIST` environment variable.

Sources: [setup.py:95-120](), [setup.py:143-170]()

### CUDA Version Requirements

CUDA version validation ensures compatibility between the CUDA toolkit and target GPU architectures:

| GPU Architecture | Compute Capability | Required CUDA Version | Extension Built |
|------------------|--------------------|-----------------------|-----------------|
| Ampere | SM80 (8.0) | CUDA 12.0+ | `_qattn_sm80` |
| Ampere Refresh | SM86 (8.6) | CUDA 12.0+ | `_qattn_sm80` |
| Ada Lovelace | SM89 (8.9) | CUDA 12.4+ | `_qattn_sm89` |
| Hopper | SM90 (9.0) | CUDA 12.3+ | `_qattn_sm90` |
| Blackwell | SM120 (12.0) | CUDA 12.8+ | `_qattn_sm89` |

The `get_nvcc_cuda_version()` function parses NVCC output to validate requirements:

```python
nvcc_cuda_version = get_nvcc_cuda_version(CUDA_HOME)
if nvcc_cuda_version < Version("12.4") and any(cc.startswith("8.9") for cc in compute_capabilities):
    raise RuntimeError("CUDA 12.4 or higher is required for compute capability 8.9.")
```

Sources: [setup.py:79-89](), [setup.py:129-141]()

## Compiler Configuration

### Compilation Flags

The build system configures optimized compilation flags for both C++ and CUDA compilation:

```python
CXX_FLAGS = ["-g", "-O3", "-fopenmp", "-lgomp", "-std=c++17", "-DENABLE_BF16"]
NVCC_FLAGS = [
    "-O3", "-std=c++17", 
    "-U__CUDA_NO_HALF_OPERATORS__", "-U__CUDA_NO_HALF_CONVERSIONS__",
    "--use_fast_math", "--threads=8", "-Xptxas=-v", "-diag-suppress=174"
]
```

| Flag Category | Key Flags | Purpose |
|---------------|-----------|---------|
| C++ Optimization | `-O3`, `-fopenmp`, `-lgomp` | Maximum optimization, OpenMP parallelization |
| CUDA Precision | `-U__CUDA_NO_HALF_OPERATORS__`, `-U__CUDA_NO_HALF_CONVERSIONS__` | Enable half-precision operations |
| CUDA Performance | `--use_fast_math`, `--threads=8` | Fast math operations, parallel compilation |
| C++17 Support | `-std=c++17` | Modern C++ features |
| BF16 Support | `-DENABLE_BF16` | Enable BFloat16 data type |

Sources: [setup.py:51-61]()

### Architecture-Specific Compilation

Architecture Target Configuration:
```mermaid
flowchart TD
    compute_capabilities["compute_capabilities set"] --> iterate_caps["for capability in compute_capabilities"]
    
    iterate_caps --> check_80["capability.startswith('8.0')"]
    iterate_caps --> check_86["capability.startswith('8.6')"]
    iterate_caps --> check_89["capability.startswith('8.9')"] 
    iterate_caps --> check_90["capability.startswith('9.0')"]
    iterate_caps --> check_120["capability.startswith('12.0')"]
    
    check_80 --> nvcc_80["NVCC_FLAGS += ['-gencode', 'arch=compute_80,code=sm_80']"]
    check_86 --> nvcc_86["NVCC_FLAGS += ['-gencode', 'arch=compute_86,code=sm_86']"]
    check_89 --> nvcc_89["NVCC_FLAGS += ['-gencode', 'arch=compute_89,code=sm_89']"]
    check_90 --> nvcc_90a["NVCC_FLAGS += ['-gencode', 'arch=compute_90a,code=sm_90a']"]
    check_120 --> nvcc_120["NVCC_FLAGS += ['-gencode', 'arch=compute_120a,code=sm_120a']"]
```

Note that SM90 uses `sm_90a` and SM120 uses `sm_120a` to enable architecture-specific features like WGMMA PTX instructions.

Sources: [setup.py:143-170](), [setup.py:71-73]()

## Extension Compilation Strategy

The build system uses conditional compilation to build only required extensions based on detected hardware.

### Extension Build Logic

Extension Compilation Decision Tree:
```mermaid
flowchart TD
    check_extensions["Check HAS_SM flags"] --> build_sm80_check["HAS_SM80 or HAS_SM86 or HAS_SM89 or HAS_SM90 or HAS_SM100 or HAS_SM120"]
    build_sm80_check -->|"True"| create_sm80["CUDAExtension(name='sageattention._qattn_sm80')"]
    
    check_extensions --> build_sm89_check["HAS_SM89 or HAS_SM90 or HAS_SM100 or HAS_SM120"]
    build_sm89_check -->|"True"| create_sm89["CUDAExtension(name='sageattention._qattn_sm89')"]
    
    check_extensions --> build_sm90_check["HAS_SM90"]
    build_sm90_check -->|"True"| create_sm90["CUDAExtension(name='sageattention._qattn_sm90')"]
    
    check_extensions --> always_build["Always build _fused extension"]
    always_build --> create_fused["CUDAExtension(name='sageattention._fused')"]
    
    create_sm80 --> ext_modules["ext_modules.append()"]
    create_sm89 --> ext_modules
    create_sm90 --> ext_modules
    create_fused --> ext_modules
```

Sources: [setup.py:174-217]()

### Blackwell-Specific Compilation (SageAttention3)

SageAttention3 for Blackwell GPUs is handled in a separate setup script located in `sageattention3_blackwell/setup.py`. This build process has a hard dependency on the NVIDIA **CUTLASS** library.

CUTLASS Dependency Handling:
```mermaid
flowchart TD
    check_cutlass["Check if csrc/cutlass exists"] -->|"No"| clone_cutlass["git clone --depth 1 NVIDIA/cutlass"]
    check_cutlass -->|"Yes"| set_include["Add cutlass/include to include_dirs"]
    clone_cutlass --> set_include
    set_include --> build_fp4["Build fp4attn_cuda & fp4quant_cuda"]
```

Sources: [sageattention3_blackwell/setup.py:81-87](), [sageattention3_blackwell/setup.py:111-146]()

## Packaging and Build System

### Build Backend
SageAttention uses `setuptools.build_meta` as the build backend, configured in `pyproject.toml`. It requires `setuptools`, `wheel`, and `packaging` for the build process.

Sources: [pyproject.toml:1-7]()

### Source Distribution
The `MANIFEST.in` file ensures that all necessary C++ and CUDA source files are included in the source distribution (`sdist`), allowing users to compile the library from source.

```
include README.md
include LICENSE
recursive-include sageattention *.py
recursive-include csrc *.h *.hpp *.cuh *.cu *.cpp
recursive-include sageattention/triton *.py
```

Sources: [MANIFEST.in:1-7]()

### CI/CD and PyPI Publishing
The repository includes a GitHub Action for publishing to PyPI. To avoid complex environment setup for various CUDA versions in CI, the workflow builds a **source distribution only** by setting `SAGEATTN_SKIP_CUDA_BUILD: "1"`.

Sources: [.github/workflows/publish.yml:28-32](), [setup.py:27-30]()

## Build Process Flow

The complete build process follows this sequence:

Complete Build Pipeline:
```mermaid
flowchart TD
    start["python setup.py install"] --> init_setup["setup() function"]
    init_setup --> cuda_check["CUDA_HOME validation"]
    cuda_check -->|"None"| error_no_cuda["RuntimeError: Cannot find CUDA_HOME"]
    cuda_check --> detect_gpus["torch.cuda.device_count()"]
    
    detect_gpus --> gpu_loop["for i in range(device_count)"]
    gpu_loop --> get_cap["torch.cuda.get_device_capability(i)"]
    get_cap --> filter_arch["Filter major >= 8"]
    filter_arch --> add_cap["compute_capabilities.add()"]
    
    add_cap --> validate_cuda_ver["get_nvcc_cuda_version(CUDA_HOME)"]
    validate_cuda_ver --> check_reqs["Validate version requirements"]
    check_reqs -->|"Failed"| error_cuda_ver["RuntimeError: CUDA version too old"]
    
    check_reqs --> set_arch_flags["Set HAS_SM80/89/90/120 flags"]
    set_arch_flags --> config_nvcc["Configure NVCC_FLAGS with -gencode"]
    config_nvcc --> create_extensions["Create CUDAExtension objects"]
    
    create_extensions --> build_ext["BuildExtension.build_extension()"]
    build_ext --> compile_cpp["Compile C++ sources"]
    build_ext --> compile_cuda["NVCC compile .cu sources"]
    
    compile_cpp --> link["Link shared libraries"]
    compile_cuda --> link
    link --> install["Install .so files to site-packages"]
```

Sources: [setup.py:113-141](), [setup.py:220-233]()

---

# Page: Usage and Integration

# Usage and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [example/README.md](example/README.md)
- [example/hunyuan_infer.py](example/hunyuan_infer.py)

</details>



This page provides practical guidance on integrating SageAttention into PyTorch models and workflows. SageAttention offers multiple integration approaches ranging from single-line drop-in replacements to custom attention processor modifications for specific model architectures.

## Overview

SageAttention can be integrated into existing models in three primary ways:

1.  **Direct API usage**: Explicit function calls with full parameter control.
2.  **Plug-and-play replacement**: Global override of PyTorch's attention function.
3.  **Custom integration**: Model-specific attention class modifications for complex architectures.

The choice of integration method depends on model architecture, level of control required, and deployment constraints. All approaches maintain accuracy while providing significant speedups (1.5-2.7x) across GPU architectures from Ampere to Blackwell.

Sources: [README.md:96-142](), [example/README.md:1-32]()

## Available APIs

SageAttention provides multiple API functions for different use cases:

| Function | Backend | Description | Recommended For |
| :--- | :--- | :--- | :--- |
| `sageattn` | Auto-selected | Automatically selects optimal kernel based on GPU | General usage, best performance-accuracy trade-off |
| `sageattn_qk_int8_pv_fp16_triton` | Triton | INT8 QK, FP16 PV | Portability across GPU architectures (SM80+) |
| `sageattn_qk_int8_pv_fp16_cuda` | CUDA | INT8 QK, FP16 PV | Ampere GPUs (A100, RTX 3090) |
| `sageattn_qk_int8_pv_fp8_cuda` | CUDA | INT8 QK, FP8 PV | Ada/Hopper GPUs (RTX 4090, H100) |
| `sageattn_qk_int8_pv_fp8_cuda_sm90` | CUDA | INT8 QK, FP8 PV, TMA/WGMMA | Hopper-specific optimization (H100) |
| `sageattn_varlen` | Triton | Variable sequence lengths | Batches with different sequence lengths |

**Note**: Setting `pv_accum_dtype="fp32+fp16"` in `sageattn_qk_int8_pv_fp8_cuda` enables **SageAttention2++** mode for maximum speed on Ada/Hopper/Blackwell.

Sources: [README.md:104-116](), [sageattention/core.py:1-100]()

### Integration Methods Overview

**Integration Method Comparison**

```mermaid
graph TB
    subgraph "Integration Methods"
        METHOD1["Method 1: Direct API"]
        METHOD2["Method 2: Global Override"]
        METHOD3["Method 3: Class Modification"]
    end
    
    subgraph "Method 1 Details"
        M1_CODE["output = sageattn(q, k, v)"]
        M1_USE["Explicit control per call"]
    end
    
    subgraph "Method 2 Details"
        M2_CODE["F.scaled_dot_product_attention = sageattn"]
        M2_USE["Automatic replacement"]
    end
    
    subgraph "Method 3 Details"
        M3_CODE["class.attn.processor = SageAttnProcessor"]
        M3_USE["Custom attention processors"]
    end
    
    METHOD1 --> M1_CODE
    METHOD1 --> M1_USE
    METHOD2 --> M2_CODE
    METHOD2 --> M2_USE
    METHOD3 --> M3_CODE
    METHOD3 --> M3_USE
    
    M1_USE --> APP1["LLMs, Custom Models"]
    M2_USE --> APP2["CogVideoX, Standard Models"]
    M3_USE --> APP3["DiT, Mochi, Flux, Wan"]
```

Sources: [README.md:118-142](), [example/README.md:1-32]()

## Basic Usage

### Direct API Calls

The `sageattn` function provides explicit control over attention computation with automatic kernel selection:

```python
from sageattention import sageattn

# Basic usage with default parameters
attn_output = sageattn(q, k, v, tensor_layout="HND", is_causal=False)

# With causal masking for autoregressive models
attn_output = sageattn(q, k, v, is_causal=True)

# With custom scaling
attn_output = sageattn(q, k, v, sm_scale=0.125)

# Return LogSumExp for Ring Attention patterns
attn_output, lse = sageattn(q, k, v, return_lse=True)
```

Sources: [README.md:96-103]()

### Input Tensor Requirements

**Tensor Shapes and Layouts**

| Layout | Shape | Description |
| :--- | :--- | :--- |
| `tensor_layout="HND"` | `(batch_size, head_num, seq_len, head_dim)` | Default layout, heads-first ordering |
| `tensor_layout="NHD"` | `(batch_size, seq_len, head_num, head_dim)` | Sequence-first ordering |

**Data Types**
*   **Input**: `FP16` or `BF16`.
*   **Output**: Returns `FP16` or `BF16` (matching input).
*   **Internal**: Uses INT8 (QK) and FP16/FP8 (PV) quantization depending on the backend.

Sources: [README.md:101-116]()

## Plug-and-Play Integration

### Global Function Replacement

The simplest integration approach is a single-line global replacement of PyTorch's attention function. This works with models that call `F.scaled_dot_product_attention` internally, such as CogVideoX.

```python
import torch.nn.functional as F
from sageattention import sageattn

# Replace PyTorch's attention globally
F.scaled_dot_product_attention = sageattn
```

Sources: [example/README.md:14-23]()

### Compatibility and Limitations
*   **Supported**: CogVideoX, WAN (via helper), and models using standard `scaled_dot_product_attention`.
*   **Unsupported**: `sageattn` does not currently support `attention_mask`. For models like **HunyuanVideo** that require masks, selective integration is needed to separate mask-free image tokens from masked text tokens.

Sources: [example/README.md:41-42](), [example/hunyuan_infer.py:6-16]()

## Advanced Integration Examples

### Custom Attention Processor (Mochi)

For models like Mochi that use custom attention processors in Diffusers, you must define a custom class that wraps `sageattn`.

```python
# example/mochi.py
from sageattention import sageattn

class MochiAttnProcessor2_0:
    def __call__(self, attn, hidden_states, encoder_hidden_states, ...):
        # ... Projection logic ...
        # Apply SageAttention to combined sequences
        attn_output = sageattn(valid_query, valid_key, valid_value, is_causal=False)
        # ... Post-processing ...
        return hidden_states, encoder_hidden_states
```

Sources: [example/mochi.py:11-147](), [example/README.md:38-42]()

### Parallel Inference with xDiT

SageAttention can be used in distributed environments (Sequence Parallelism) using the xDiT framework.

```python
# example/parallel_sageattn_cogvideo.py
from xfuser import xFuserCogVideoXPipeline
from sageattention import sageattn_qk_int8_pv_fp8_cuda

# Use SageAttention2++ in distributed pipeline
F.scaled_dot_product_attention = partial(
    sageattn_qk_int8_pv_fp8_cuda, 
    pv_accum_dtype="fp32+fp32"
)
```

Sources: [example/parallel_sageattn_cogvideo.py:1-113](), [example/run_parallel.sh:1-61]()

### Variable-Length Sequences

For batches where sequence lengths differ, use the `sageattn_varlen` API. This is common in LLM serving where prompts have different lengths.

```python
from sageattention import sageattn_varlen
# q, k, v are stacked tensors; cu_seqlens define boundaries
output = sageattn_varlen(q, k, v, cu_seqlens_q, cu_seqlens_k, max_seqlen_q, max_seqlen_k)
```

Sources: [README.md:64-65](), [README.md:116-117]()

## torch.compile Integration

SageAttention supports `torch.compile` in `non-cudagraphs` mode.

```python
pipe.transformer = torch.compile(pipe.transformer, mode="max-autotune-no-cudagraphs")
```

**Note**: `torch.compile` is generally incompatible with `enable_sequential_cpu_offload()`.

Sources: [README.md:29](), [example/README.md:34-36]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [sageattention/core.py](sageattention/core.py)

</details>



This page demonstrates simple, direct usage of SageAttention's API for accelerating attention computation. It covers the basic `sageattn` function call, parameter configuration, and tensor layout conventions.

For drop-in replacement of existing attention mechanisms without code changes, see [Plug-and-Play Integration](5.2). For detailed model-specific integration patterns, see [Advanced Integration Examples](5.3).

---

## Minimal Working Example

The simplest way to use SageAttention is to call the `sageattn` function directly with query, key, and value tensors. SageAttention automatically selects the optimal kernel for your GPU architecture.

```python
from sageattention import sageattn
import torch

# Assume tensors are already on GPU in FP16 or BF16
q = torch.randn(batch_size, num_heads, seq_len, head_dim, 
                dtype=torch.float16, device='cuda')
k = torch.randn(batch_size, num_heads, seq_len, head_dim, 
                dtype=torch.float16, device='cuda')
v = torch.randn(batch_size, num_heads, seq_len, head_dim, 
                dtype=torch.float16, device='cuda')

# Compute attention
output = sageattn(q, k, v, tensor_layout="HND", is_causal=False)
```

**Sources:** [README.md:104-107](), [sageattention/core.py:79-141]()

---

## Function Signature and Core Parameters

The main entry point is the `sageattn` function, defined in `sageattention/core.py`. It serves as a dispatcher that detects the GPU compute capability and routes the tensors to the appropriate backend (Triton or CUDA).

```python
def sageattn(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    tensor_layout: str = "HND",
    is_causal: bool = False,
    sm_scale: Optional[float] = None,
    return_lse: bool = False,
    **kwargs: Any,
)
```

### Parameter Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `q` | `torch.Tensor` | Required | Query tensor in FP16/BF16. |
| `k` | `torch.Tensor` | Required | Key tensor in FP16/BF16. |
| `v` | `torch.Tensor` | Required | Value tensor in FP16/BF16. |
| `tensor_layout` | `str` | `"HND"` | Layout convention: `"HND"` (Heads-N-Dim) or `"NHD"` (N-Heads-Dim). |
| `is_causal` | `bool` | `False` | Apply causal masking for autoregressive tasks. |
| `sm_scale` | `Optional[float]` | `None` | Softmax scale; defaults to `1.0 / sqrt(head_dim)`. |
| `return_lse` | `bool` | `False` | Return log-sum-exp for Ring Attention patterns. |

**Sources:** [sageattention/core.py:79-135]()

---

## Tensor Layout Conventions

SageAttention supports two tensor layout conventions to accommodate different model architectures.

### HND Layout (Default)
**"Heads-N-Dimension"**: `[batch_size, num_heads, seq_len, head_dim]`

```mermaid
graph LR
    subgraph InputSpace ["Natural Language Space (Layout: HND)"]
        direction LR
        Q_desc["Query: Batch x Heads x Seq x Dim"]
        K_desc["Key: Batch x Heads x Seq x Dim"]
        V_desc["Value: Batch x Heads x Seq x Dim"]
    end

    subgraph CodeSpace ["Code Entity Space (sageattn)"]
        direction TB
        q_tensor["q: torch.Tensor"]
        k_tensor["k: torch.Tensor"]
        v_tensor["v: torch.Tensor"]
        dispatch["sageattn(..., tensor_layout='HND')"]
    end

    Q_desc -.-> q_tensor
    K_desc -.-> k_tensor
    V_desc -.-> v_tensor
    q_tensor --> dispatch
    k_tensor --> dispatch
    v_tensor --> dispatch
```
**Diagram: HND Tensor Layout Association**

**Sources:** [sageattention/core.py:94-107]()

### NHD Layout
**"N-Heads-Dimension"**: `[batch_size, seq_len, num_heads, head_dim]`

```mermaid
graph LR
    subgraph InputSpace ["Natural Language Space (Layout: NHD)"]
        direction LR
        Q_desc["Query: Batch x Seq x Heads x Dim"]
        K_desc["Key: Batch x Seq x Heads x Dim"]
        V_desc["Value: Batch x Seq x Heads x Dim"]
    end

    subgraph CodeSpace ["Code Entity Space (sageattn)"]
        direction TB
        q_tensor["q: torch.Tensor"]
        k_tensor["k: torch.Tensor"]
        v_tensor["v: torch.Tensor"]
        dispatch["sageattn(..., tensor_layout='NHD')"]
    end

    Q_desc -.-> q_tensor
    K_desc -.-> k_tensor
    V_desc -.-> v_tensor
    q_tensor --> dispatch
    k_tensor --> dispatch
    v_tensor --> dispatch
```
**Diagram: NHD Tensor Layout Association**

**Sources:** [sageattention/core.py:94-107]()

### Key Constraints
1. **Dtype Requirement**: All tensors must be `torch.float16` or `torch.bfloat16` [sageattention/core.py:139]().
2. **Device Requirement**: All tensors must be on the same CUDA device [sageattention/core.py:140]().
3. **Contiguity**: The last dimension (`head_dim`) must be contiguous [sageattention/core.py:269]().
4. **Head Divisibility**: `num_qo_heads` must be divisible by `num_kv_heads` (GQA support) [sageattention/core.py:138]().
5. **Sequence Lengths**: Query and key/value can have different sequence lengths [sageattention/core.py:65]().

---

## Architecture-Specific Dispatch

The `sageattn` function detects the GPU architecture via `get_cuda_arch_versions()` [sageattention/core.py:71-76]() and selects the most efficient kernel.

| Architecture | Example GPUs | Implementation Selected |
|--------------|--------------|-------------------------|
| **SM80** | A100, A6000 | `sageattn_qk_int8_pv_fp16_cuda` (INT8 QK, FP16 PV) |
| **SM86** | RTX 3090, 3080 | `sageattn_qk_int8_pv_fp16_triton` (Triton backend) |
| **SM89** | RTX 4090, L40 | `sageattn_qk_int8_pv_fp8_cuda` (INT8 QK, FP8 PV, FP32+FP16 accum) |
| **SM90** | H100, H20 | `sageattn_qk_int8_pv_fp8_cuda_sm90` (Hopper optimized) |
| **SM120** | RTX 5090, B200 | `sageattn_qk_int8_pv_fp8_cuda` (Per-warp QK quantization) |

**Sources:** [sageattention/core.py:143-157]()

---

## FlashAttention3 Compatibility Wrapper

For users transitioning from FlashAttention3, SageAttention provides a compatibility wrapper in `sageattention/fa3_wrapper.py`. This allows SageAttention to be used in environments expecting the FA3 interface.

```python
from sageattention.fa3_wrapper import flash_attn_func

# Use like FlashAttention3
output = flash_attn_func(q, k, v, causal=True, softmax_scale=0.125)
```

The wrapper maps FA3 arguments (like `causal`, `softmax_scale`) to SageAttention parameters (`is_causal`, `sm_scale`).

**Sources:** [sageattention/fa3_wrapper.py:1-51]()

---

## Common Usage Patterns

### Pattern 1: Causal Attention (Autoregressive)
```python
# For decoder-only models
output = sageattn(q, k, v, is_causal=True)
```
**Note**: Causal masking is only valid when `qo_len == kv_len` [sageattention/core.py:114]().

### Pattern 2: Group Query Attention (GQA)
```python
# q: [batch, 32, seq, 128], k: [batch, 8, seq, 128]
# SageAttention handles broadcasting internally
output = sageattn(q, k, v)
```
**Sources:** [sageattention/core.py:138]()

### Pattern 3: Returning Log-Sum-Exp (LSE)
```python
# Useful for Ring Attention or distributed inference
output, lse = sageattn(q, k, v, return_lse=True)
# lse shape: [batch_size, num_heads, seq_len]
```
**Sources:** [sageattention/core.py:120-134]()

---

## Data Flow Diagram

```mermaid
graph TD
    subgraph Entry ["sageattn Entry"]
        Q["q [B, H, N, D]"]
        K["k [B, H, N, D]"]
        V["v [B, H, N, D]"]
    end

    subgraph PreProc ["Preprocessing (core.py)"]
        Check["Validation & Padding<br/>(head_dim to 64/128)"]
        Arch["Architecture Detection<br/>(get_cuda_arch_versions)"]
    end

    subgraph Kernels ["Kernel Dispatch"]
        K80["sageattn_qk_int8_pv_fp16_cuda"]
        K86["sageattn_qk_int8_pv_fp16_triton"]
        K89["sageattn_qk_int8_pv_fp8_cuda"]
        K90["sageattn_qk_int8_pv_fp8_cuda_sm90"]
    end

    Q --> Check
    K --> Check
    V --> Check
    Check --> Arch
    Arch -->|"SM80"| K80
    Arch -->|"SM86"| K86
    Arch -->|"SM89/120"| K89
    Arch -->|"SM90"| K90

    K80 --> Out["Output [B, H, N, D]"]
    K86 --> Out
    K89 --> Out
    K90 --> Out
```
**Diagram: SageAttention Dispatch and Data Flow**

**Sources:** [sageattention/core.py:143-157](), [sageattention/core.py:238-270]()

---

# Page: Plug-and-Play Integration

# Plug-and-Play Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [example/README.md](example/README.md)
- [example/cogvideox_infer.py](example/cogvideox_infer.py)
- [example/hunyuan_infer.py](example/hunyuan_infer.py)

</details>



This page documents the global function replacement method for integrating SageAttention into existing PyTorch models without modifying their source code. This is the simplest and fastest way to accelerate attention operations for compatible models.

For more granular control over which attention operations to replace, see [Advanced Integration Examples](5.3). For basic API usage without global replacement, see [Basic Usage](5.1).

---

## Overview of the Replacement Pattern

The plug-and-play integration works by replacing PyTorch's `torch.nn.functional.scaled_dot_product_attention` with SageAttention's implementation at runtime. This causes all calls to `F.scaled_dot_product_attention` throughout a model to automatically use SageAttention's optimized kernels.

### Integration Mechanism

```mermaid
graph TD
    subgraph "Before Integration"
        ModelCode1["Model Code:<br/>F.scaled_dot_product_attention(q, k, v)"]
        PyTorchImpl["PyTorch SDPA<br/>torch.nn.functional.scaled_dot_product_attention"]
        ModelCode1 --> PyTorchImpl
    end
    
    subgraph "After Integration"
        ReplaceStmt["F.scaled_dot_product_attention = sageattn"]
        ModelCode2["Model Code:<br/>F.scaled_dot_product_attention(q, k, v)"]
        SageImpl["SageAttention<br/>sageattn function<br/>from sageattention/__init__.py"]
        
        ReplaceStmt -.replaces.-> ModelCode2
        ModelCode2 --> SageImpl
    end
    
    subgraph "SageAttention Dispatch"
        SageImpl --> CoreDispatch["core.py: sageattn()"]
        CoreDispatch --> SM80Kernel["SM80: CUDA INT8 QK / FP16 PV"]
        CoreDispatch --> SM89Kernel["SM89/120: CUDA INT8 QK / FP8 PV"]
        CoreDispatch --> SM90Kernel["SM90: Hopper-optimized FP8"]
        CoreDispatch --> TritonKernel["Triton: QK INT8 per-block"]
    end
```

**Diagram: Global Function Replacement Flow**

The replacement intercepts all existing calls to PyTorch's attention function without requiring any changes to the model's attention implementation. When the model executes `F.scaled_dot_product_attention(q, k, v)`, it now invokes SageAttention's dispatch logic instead.

Sources: [README.md:105-116](), [example/README.md:14-23]()

---

## Basic Plug-and-Play Usage

### Single-Line Integration

The simplest form of integration requires only two lines added before model instantiation:

```python
import torch.nn.functional as F
from sageattention import sageattn

F.scaled_dot_product_attention = sageattn
```

After this replacement, all subsequent attention operations in the model automatically use SageAttention with default settings optimized for the detected GPU architecture.

### Complete Example

```mermaid
graph LR
    subgraph "User Code"
        Import["import torch.nn.functional as F<br/>from sageattention import sageattn"]
        Replace["F.scaled_dot_product_attention = sageattn"]
        LoadModel["Load model<br/>(e.g., CogVideoX, Wan)"]
        RunInference["Run inference<br/>pipe()"]
    end
    
    Import --> Replace
    Replace --> LoadModel
    LoadModel --> RunInference
    
    RunInference -.automatic acceleration.-> Output["Accelerated output<br/>1.5-2.7x speedup"]
    
    style Replace fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Integration Workflow**

The replacement must occur before the model is instantiated or moved to GPU, ensuring all attention layers receive the patched function.

Sources: [README.md:105-107](), [example/README.md:18-22](), [example/cogvideox_infer.py:34-35]()

---

## Advanced Configuration with functools.partial

For more control over quantization strategies and accumulation precision, use `functools.partial` to bind specific parameters before the replacement. This is particularly useful for enabling SageAttention2++ features.

### Parameter Options

| Parameter | Valid Values | Purpose |
|-----------|-------------|---------|
| `pv_accum_dtype` | `"fp32"`, `"fp32+fp32"`, `"fp32+fp16"` | Controls accumulation precision for P*V multiplication. `"fp32+fp16"` enables SageAttention2++. |
| `quant_gran` | `"per_warp"`, `"per_thread"` | Quantization granularity for Q,K (finer = more accurate). |
| `smooth_k` | `True`, `False` | Enable outlier smoothing for K matrix. |
| `smooth_v` | `True`, `False` | Enable outlier smoothing for V matrix. |

```mermaid
graph TD
    subgraph "Configuration Options"
        PartialImport["from functools import partial<br/>import sageattention"]
        
        ConfigFP16["Configuration 1: FP16 PV<br/>partial(sageattn_qk_int8_pv_fp16_cuda,<br/>pv_accum_dtype='fp32')"]
        ConfigFP8["Configuration 2: FP8 PV<br/>partial(sageattn_qk_int8_pv_fp8_cuda,<br/>pv_accum_dtype='fp32+fp32')"]
        ConfigFP8FP16["Configuration 3: SageAttention2++<br/>partial(sageattn_qk_int8_pv_fp8_cuda,<br/>pv_accum_dtype='fp32+fp16')"]
        
        PartialImport --> ConfigFP16
        PartialImport --> ConfigFP8
        PartialImport --> ConfigFP8FP16
    end
    
    subgraph "Performance Characteristics"
        ConfigFP16 --> PerfFP16["Baseline accuracy<br/>Good for Ampere GPUs"]
        ConfigFP8 --> PerfFP8["Balanced speed/accuracy<br/>Best for Ada/Hopper"]
        ConfigFP8FP16 --> PerfFP8FP16["Highest speed<br/>Maintained accuracy"]
    end
    
    subgraph "Assignment"
        PerfFP16 --> Assign["F.scaled_dot_product_attention = configured_function"]
        PerfFP8 --> Assign
        PerfFP8FP16 --> Assign
    end
```

**Diagram: Advanced Configuration Patterns**

Sources: [README.md:28-29](), [README.md:115-116]()

---

## Compatibility and Limitations

### When Plug-and-Play Works

The global replacement method is compatible with models that:

1. **Use standard PyTorch attention**: Models calling `F.scaled_dot_product_attention` directly.
2. **Have compatible tensor layouts**: Expect `(batch, heads, seq, dim)` or `(batch, seq, heads, dim)` shapes.
3. **Support dynamic function replacement**: Do not cache or inline the attention function reference before the replacement occurs.

### Verified Compatible Models

| Model Type | Model Examples | Integration Success |
|------------|---------------|---------------------|
| Video Generation | CogVideoX-2B, CogVideoX1.5-5B | ✅ Full compatibility |
| Video Generation | Wan2.1 (1.3B, 14B), Wan2.2 | ✅ Full compatibility |
| Video Generation | Mochi, LTX-Video | ✅ Full compatibility |
| Video Generation | HunyuanVideo | ⚠️ Partial (see note below) |

> **Note on HunyuanVideo:** Diffusers pipelines for HunyuanVideo commonly use `attention_mask`, which is not supported by the `sageattn` API. A naive global replacement may fall back to SDPA or produce incorrect results. For HunyuanVideo, it is recommended to use the official implementation flags or split text/image tokens manually.

Sources: [example/README.md:6-12](), [example/README.md:41-42](), [example/hunyuan_infer.py:6-7]()

### Known Limitations

```mermaid
graph TD
    PlugPlay["Plug-and-Play<br/>F.scaled_dot_product_attention = sageattn"]
    
    PlugPlay --> Works["Works for:"]
    PlugPlay --> NotWorks["Does NOT work for:"]
    
    Works --> W1["Models using F.scaled_dot_product_attention"]
    Works --> W2["Standard diffusion models<br/>(Wan, CogVideoX)"]
    
    NotWorks --> N1["Models with custom attention processors<br/>(e.g., some DiT-based architectures)"]
    NotWorks --> N2["Models using unsupported masks<br/>(e.g., non-causal attention masks)"]
    NotWorks --> N3["Models caching function references<br/>before replacement"]
    
    N1 --> Solution1["Solution: Modify Attention Class<br/>(e.g., modify_mochi.py)"]
    N2 --> Solution2["Solution: Keep SDPA for masked parts"]
```

**Diagram: Compatibility Decision Tree**

Sources: [example/README.md:38-41](), [example/hunyuan_infer.py:14-16]()

---

## Implementation Reference

The global replacement leverages Python's dynamic function assignment. When you execute `F.scaled_dot_product_attention = sageattn`, you are modifying the `torch.nn.functional` module's namespace.

All subsequent calls will resolve to the `sageattn` function defined in the library. The dispatch logic then handles architecture detection and kernel execution:

1. **GPU Detection**: Identifies if the hardware is Ampere, Ada, Hopper, or Blackwell.
2. **Kernel Selection**:
   - `sageattn_qk_int8_pv_fp16_cuda` for SM80 (Ampere).
   - `sageattn_qk_int8_pv_fp8_cuda` for SM89 (Ada) or SM90 (Hopper).
   - `sageattn_qk_int8_pv_fp8_cuda_sm90` for optimized Hopper execution.
3. **Execution**: Performs the fused quantization, smoothing, and attention computation.

This single point of replacement enables system-wide acceleration without touching model implementations, provided the model adheres to standard PyTorch functional calls.

Sources: [README.md:112-117](), [example/README.md:14-23]()

---

# Page: Advanced Integration Examples

# Advanced Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/README.md](example/README.md)
- [example/hunyuan_infer.py](example/hunyuan_infer.py)
- [example/ltx_infer.py](example/ltx_infer.py)
- [example/mochi_infer.py](example/mochi_infer.py)
- [example/modify_model/modify_hunyuan.py](example/modify_model/modify_hunyuan.py)
- [example/modify_model/modify_ltx.py](example/modify_model/modify_ltx.py)
- [example/modify_model/modify_mochi.py](example/modify_model/modify_mochi.py)
- [example/modify_model/modify_wan.py](example/modify_model/modify_wan.py)
- [example/parallel_sageattn_cogvideo.py](example/parallel_sageattn_cogvideo.py)
- [example/run_parallel.sh](example/run_parallel.sh)
- [example/wan_infer.py](example/wan_infer.py)

</details>



This document covers advanced integration patterns for SageAttention across different model architectures and deployment scenarios. It demonstrates custom attention processor implementations, model-specific integrations, and parallel inference setups that go beyond the basic plug-and-play approach covered in [Plug-and-Play Integration](#5.2).

## Integration Approaches Overview

SageAttention supports multiple integration strategies depending on the level of control and optimization required:

Title: SageAttention Integration Landscape
```mermaid
flowchart TD
    subgraph "Integration Strategies"
        PLUGIN["Plug-and-Play<br/>F.scaled_dot_product_attention = sageattn"]
        CUSTOM["Custom Processors<br/>Model-specific implementations"]
        SOURCE["Source Modification<br/>Direct attention layer replacement"]
        PARALLEL["Parallel Inference<br/>Multi-GPU with xDiT/xFuser"]
    end
    
    subgraph "Target Models"
        COGVIDEO["CogVideoX<br/>Text-to-Video"]
        WAN["WAN Models<br/>Video Generation"]
        HUNYUAN["HunyuanVideo<br/>Video Generation"]
        MOCHI["Mochi<br/>Video Generation"]
        LTX["LTX-Video<br/>Video Generation"]
    end
    
    subgraph "Implementation Classes"
        WANPROC["SageWanAttnProcessor"]
        MOCHIPROC["MochiAttnProcessor2_0"]
        LTXPROC["SageLTXVideoAttnProcessor"]
        XFUSER["xFuserCogVideoXPipeline"]
    end
    
    PLUGIN --> COGVIDEO
    CUSTOM --> WAN
    CUSTOM --> WANPROC
    CUSTOM --> LTX
    CUSTOM --> LTXPROC
    SOURCE --> MOCHI
    SOURCE --> MOCHIPROC
    PARALLEL --> XFUSER
    PARALLEL --> COGVIDEO
    
    WAN --> WANPROC
    HUNYUAN --> WANPROC
    LTX --> LTXPROC
```

Sources: [example/README.md:2-12](), [example/README.md:38-46](), [example/README.md:47-59](), [example/modify_model/modify_wan.py:8-99](), [example/modify_model/modify_ltx.py:11-85]()

## Custom Attention Processor Implementation

For fine-grained control over attention behavior, SageAttention can be integrated through custom attention processors. This approach allows model-specific optimizations, such as handling dual-stream latents or selective attention replacement.

### SageWanAttnProcessor Implementation

The `SageWanAttnProcessor` class in [example/modify_model/modify_wan.py:8-99]() demonstrates how to create a custom attention processor that integrates SageAttention with specific model architectures:

Title: SageWanAttnProcessor Logic Flow
```mermaid
flowchart TD
    subgraph "SageWanAttnProcessor Flow"
        INPUT["hidden_states<br/>encoder_hidden_states"]
        QKV["Query/Key/Value Projection<br/>_get_qkv_projections"]
        NORM["Normalization<br/>norm_q, norm_k"]
        RESHAPE["Tensor Reshaping<br/>unflatten + transpose to NHD"]
        ROTARY["Rotary Embeddings<br/>apply_rotary_emb"]
        
        subgraph "Dual Attention Paths"
            IMG_PATH["Image-to-Video Path<br/>_get_added_kv_projections"]
            MAIN_PATH["Main Transformer Path<br/>Primary computation"]
        end
        
        ATTN_FUNC["self.attn_func<br/>SageAttention call"]
        COMBINE["Attention Combination<br/>hidden_states + hidden_states_img"]
        OUTPUT["Output Projection<br/>to_out[0], to_out[1]"]
    end
    
    INPUT --> QKV
    QKV --> NORM
    NORM --> RESHAPE
    RESHAPE --> ROTARY
    ROTARY --> IMG_PATH
    ROTARY --> MAIN_PATH
    IMG_PATH --> ATTN_FUNC
    MAIN_PATH --> ATTN_FUNC
    ATTN_FUNC --> COMBINE
    COMBINE --> OUTPUT
```

The processor handles dual attention paths for image-to-video tasks and integrates rotary position embeddings with SageAttention. Note that `sageattn` expects the `NHD` layout (Batch, Heads, Sequence, Dim), which requires a transpose in the processor [example/modify_model/modify_wan.py:59-61]().

Sources: [example/modify_model/modify_wan.py:8-99]()

### Integration with LTX-Video

The `SageLTXVideoAttnProcessor` in [example/modify_model/modify_ltx.py:11-85]() shows a similar pattern for LTX-Video. A key detail is the explicit `tensor_layout="NHD"` argument passed to the attention function to ensure compatibility with SageAttention's optimized kernels [example/modify_model/modify_ltx.py:78]().

Sources: [example/modify_model/modify_ltx.py:11-85]()

## Model-Specific Integration Examples

### WAN Model Integration

The WAN pipeline integration demonstrates advanced usage with text-to-video generation models. The `set_sage_attn_wan` function replaces the processor in every transformer block [example/modify_model/modify_wan.py:102-108]().

The inference script [example/wan.py:32-96]() supports:
- Automatic model selection (1.3B, 14B, A14B) [example/wan.py:35-37]().
- Mixed precision with `torch.bfloat16` and `torch.autocast` [example/wan.py:49-67]().
- Configurable attention backends (Sage vs SDPA) [example/wan.py:11-14]().
- Memory optimizations like `enable_sequential_cpu_offload()` and VAE tiling [example/wan.py:61-63]().

Sources: [example/wan.py:32-96](), [example/modify_model/modify_wan.py:102-108]()

### HunyuanVideo Integration

HunyuanVideo commonly uses `attention_mask`, which is not natively supported by the `sageattn` API [example/hunyuan_infer.py:6-7](). 

Recommended workarounds include:
1. **Official Support**: Using the official HunyuanVideo-1.5 implementation via CLI flags `--use_sageattn` and `--sage_blocks_range` [example/hunyuan_infer.py:10-12]().
2. **Selective SageAttention**: Splitting text vs image tokens and applying SageAttention only to the large, mask-free image-token self-attention while keeping masked text tokens on SDPA [example/hunyuan_infer.py:14-16]().

Sources: [example/hunyuan_infer.py:1-17](), [example/modify_model/modify_hunyuan.py:1-17]()

### Mochi Source Modification

For Mochi, the integration selectively skips the last layer to maintain output quality, applying the `MochiAttnProcessor2_0` only to `model.transformer_blocks[:-1]` [example/modify_model/modify_mochi.py:112-119](). It also handles variable-length sequences by padding the output of the attention function back to the total length [example/modify_model/modify_mochi.py:88-93]().

Sources: [example/modify_model/modify_mochi.py:7-119]()

## Parallel Inference with xDiT (xFuser)

SageAttention integrates with xDiT (xFuser) for distributed inference across multiple GPUs, enabling sequence and classifier-free guidance (CFG) parallelism.

### Parallel Architecture

Title: xFuser Distributed Integration
```mermaid
flowchart TD
    subgraph "xFuser Parallel Framework"
        XFUSER_ARGS["xFuserArgs<br/>CLI argument parsing"]
        ENGINE_CONFIG["engine_config<br/>Model and parallel configuration"]
        PIPELINE["xFuserCogVideoXPipeline<br/>Distributed pipeline"]
    end
    
    subgraph "SageAttention Integration"
        SAGE_FP16["sageattn_qk_int8_pv_fp16_cuda<br/>FP16 precision mode"]
        SAGE_FP8["sageattn_qk_int8_pv_fp8_cuda<br/>FP8 precision mode"]
        REPLACEMENT["F.scaled_dot_product_attention<br/>Function replacement"]
    end
    
    subgraph "Parallelism Degrees"
        CFG_PARALLEL["CFG Parallel<br/>--use_cfg_parallel"]
        ULYSSES["Ulysses Degree<br/>--ulysses_degree"]
        RING["Ring Degree<br/>--ring_degree"]
    end
    
    XFUSER_ARGS --> ENGINE_CONFIG
    ENGINE_CONFIG --> PIPELINE
    
    SAGE_FP16 --> REPLACEMENT
    SAGE_FP8 --> REPLACEMENT
    REPLACEMENT --> PIPELINE
    
    CFG_PARALLEL --> ENGINE_CONFIG
    ULYSSES --> ENGINE_CONFIG
    RING --> ENGINE_CONFIG
```

Sources: [example/parallel_sageattn_cogvideo.py:24-58](), [example/run_parallel.sh:37-43]()

### Precision Configuration in Parallel Inference

SageAttention supports specific precision modes for parallel inference, often used via `partial` application to override `F.scaled_dot_product_attention`:

| Flag | Attention Function | Accumulation Dtype |
| :--- | :--- | :--- |
| `--use_sage_attn_fp16` | `sageattn_qk_int8_pv_fp16_cuda` | `fp32` |
| `--use_sage_attn_fp8` | `sageattn_qk_int8_pv_fp8_cuda` | `fp32+fp32` |

Sources: [example/parallel_sageattn_cogvideo.py:43-52](), [example/run_parallel.sh:46-47]()

### Execution and Performance Monitoring

The `parallel_sageattn_cogvideo.py` script tracks peak memory and execution time to benchmark the benefits of SageAttention in distributed settings [example/parallel_sageattn_cogvideo.py:85-87](). 

Key execution steps:
1. Initialize distributed environment via `xFuserArgs` [example/parallel_sageattn_cogvideo.py:30-40]().
2. Apply SageAttention global override [example/parallel_sageattn_cogvideo.py:43-52]().
3. Load pipeline with `torch_dtype=torch.bfloat16` [example/parallel_sageattn_cogvideo.py:54-58]().
4. Enable memory savings (`enable_slicing`, `enable_tiling`) [example/parallel_sageattn_cogvideo.py:66-68]().
5. Execute inference and export results from the last DP group [example/parallel_sageattn_cogvideo.py:73-105]().

Sources: [example/parallel_sageattn_cogvideo.py:24-110](), [example/run_parallel.sh:1-61]()

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/H800_hd128.png](assets/H800_hd128.png)
- [assets/H800_hd64.png](assets/H800_hd64.png)
- [bench/README.md](bench/README.md)
- [bench/bench_baseline.py](bench/bench_baseline.py)
- [bench/bench_qk_int8_pv_fp16_cuda.py](bench/bench_qk_int8_pv_fp16_cuda.py)
- [bench/bench_qk_int8_pv_fp16_triton.py](bench/bench_qk_int8_pv_fp16_triton.py)
- [bench/bench_qk_int8_pv_fp8_cuda.py](bench/bench_qk_int8_pv_fp8_cuda.py)

</details>



## Overview

The benchmarking system in SageAttention provides a comprehensive suite of tools to evaluate the performance of optimized attention kernels across multiple NVIDIA GPU architectures (Ampere, Ada Lovelace, Hopper, and Blackwell). It measures computational throughput in **TOPS** (Tera Operations Per Second) for the core attention computation, enabling direct comparisons against state-of-the-art baselines like FlashAttention2 and FlashAttention3.

For detailed information on the specific sub-topics, please refer to the following child pages:
- **[Benchmarking Setup](#6.1)**: Explains the scripts, command-line arguments, and environmental requirements.
- **[Performance Analysis](#6.2)**: Analyzes TOPS measurements, quantization overhead, and the impact of accumulation strategies.
- **[Hardware-Specific Results](#6.3)**: Provides detailed performance charts and data for RTX 4090, A100, H100, and other GPUs.

Sources: [bench/README.md:1-63]()

## Benchmarking Architecture

The benchmarking suite is structured to target specific hardware capabilities by dispatching to architecture-specific modules (e.g., `_qattn_sm80`, `_qattn_sm89`). Each script facilitates testing across varying sequence lengths, batch sizes, and head dimensions.

### System Entity Mapping

```mermaid
flowchart TD
    subgraph "Benchmark Entry Points"
        Script1["bench_qk_int8_pv_fp16_cuda.py"]
        Script2["bench_qk_int8_pv_fp8_cuda.py"]
        Script3["bench_baseline.py"]
    end

    subgraph "SageAttention Core Dispatch"
        Core["sageattention/core.py"]
        SM80["sageattention._qattn_sm80"]
        SM89["sageattention._qattn_sm89"]
        SM90["sageattention._qattn_sm90"]
    end

    subgraph "External Baselines"
        FA2["FlashAttention 2"]
        FA3["FlashAttention 3"]
        SDPA["torch.nn.functional.scaled_dot_product_attention"]
    end

    Script1 --> SM80
    Script2 --> SM89
    Script2 --> SM90
    Script3 --> FA2
    Script3 --> SDPA
    
    SM80 --> Kernel1["qk_int8_sv_f16_accum_f16_attn"]
    SM89 --> Kernel2["qk_int8_sv_f8_accum_f16_attn_inst_buf"]
```

Sources: [bench/bench_qk_int8_pv_fp16_cuda.py:4-31](), [bench/bench_qk_int8_pv_fp8_cuda.py:4-63](), [bench/bench_baseline.py:1-23]()

## Benchmarking Methodology

SageAttention benchmarks follow a standardized protocol to ensure reproducibility and accuracy:

1.  **Warm-up**: The kernel is executed 5 times to eliminate cold-start latency and trigger GPU frequency scaling [bench/bench_qk_int8_pv_fp16_cuda.py:56-56]().
2.  **Execution**: The `flash_attn.utils.benchmark.benchmark_forward` utility is used to run the kernel for 100 iterations, providing a mean execution time [bench/bench_qk_int8_pv_fp16_cuda.py:58-58]().
3.  **Throughput Calculation**: Throughput is calculated based on theoretical FLOPs for the attention operation:
    *   **Non-Causal**: $4 \times B \times H \times D \times L^2$
    *   **Causal**: $2 \times B \times H \times D \times L^2$ (halved to account for the mask)
    *   Final TOPS = $FLOPs / (Time \times 10^{12})$ [bench/bench_qk_int8_pv_fp16_cuda.py:39-59]().

For details, see **[Benchmarking Setup](#6.1)**.

## Key Performance Factors

Performance is highly dependent on the choice of quantization granularity and accumulation precision:

*   **Quantization Granularity**: Controlled via `--quant_gran`. Options include `per_warp` and `per_thread`, which affect how scale tensors are indexed and applied during the kernel execution [bench/bench_qk_int8_pv_fp16_cuda.py:12-12]().
*   **Accumulation Precision**: Controlled via `--pv_accum_dtype`. Strategies like `fp32+fp16` (SageAttention2++) utilize a two-level accumulation to balance speed and numerical stability [bench/README.md:19-19]().
*   **Fusing Operations**: On Ada/Hopper architectures, the `--fused_v` flag allows testing of kernels that fuse V-scaling directly into the attention loop [bench/bench_qk_int8_pv_fp8_cuda.py:27-27]().

For details, see **[Performance Analysis](#6.2)**.

## Performance Across Architectures

SageAttention demonstrates significant speedups over standard FP16/BF16 baselines:

| Architecture | Implementation | Target Baseline | Peak Speedup |
| :--- | :--- | :--- | :--- |
| **RTX 4090 (SM89)** | INT8 QK + FP8 PV | FlashAttention2 | ~2.1x |
| **H100 (SM90)** | INT8 QK + FP8 PV | FlashAttention3 | ~1.5x |
| **A100 (SM80)** | INT8 QK + FP16 PV | FlashAttention2 | ~2.0x |

### Throughput Calculation Logic

```mermaid
graph LR
    subgraph "Metric Calculation"
        direction TB
        A["Batch, Heads, Dim, SeqLen"] --> B["Theoretical FLOPs"]
        C["benchmark_forward()"] --> D["Mean Time (ms)"]
        B & D --> E["TOPS (TFLOPS)"]
    end

    subgraph "Kernel Inputs"
        direction TB
        Q["Int8 Q"]
        K["Int8 K"]
        V["FP8/FP16 V"]
        Scales["Q/K Scales"]
    end

    E -.-> |"Represents"| Kernel["Attention Kernel Throughput"]
```

Note that the TOPS results reported in benchmarks typically refer only to the attention kernel itself, excluding the quantization and smoothing overhead [bench/README.md:63-63]().

For details, see **[Hardware-Specific Results](#6.3)**.

Sources: [bench/README.md:30-63](), [bench/bench_qk_int8_pv_fp8_cuda.py:36-36]()

---

# Page: Benchmarking Setup

# Benchmarking Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/H800_hd128.png](assets/H800_hd128.png)
- [assets/H800_hd64.png](assets/H800_hd64.png)
- [bench/README.md](bench/README.md)
- [bench/bench_baseline.py](bench/bench_baseline.py)
- [bench/bench_fa3.py](bench/bench_fa3.py)
- [bench/bench_fa3_fp8.py](bench/bench_fa3_fp8.py)
- [bench/bench_qk_int8_pv_fp16_cuda.py](bench/bench_qk_int8_pv_fp16_cuda.py)
- [bench/bench_qk_int8_pv_fp16_triton.py](bench/bench_qk_int8_pv_fp16_triton.py)
- [bench/bench_qk_int8_pv_fp8_cuda.py](bench/bench_qk_int8_pv_fp8_cuda.py)
- [bench/utils.py](bench/utils.py)

</details>



This section covers the setup and configuration required to benchmark SageAttention performance against other attention mechanisms, specifically FlashAttention2 and FlashAttention3. The benchmarking system provides comprehensive performance evaluation across different GPU architectures and kernel configurations.

For detailed performance results and analysis, see [Performance Analysis](#6.2). For hardware-specific benchmark results, see [Hardware-Specific Results](#6.3). For information about the actual kernel implementations being benchmarked, see [CUDA Kernels](#3.1) and [Triton Kernels](#3.2).

## Dependencies and Installation Requirements

The benchmarking system requires several dependencies to enable fair comparison between different attention implementations.

### Core Dependencies

The primary requirement is the `flash-attn` package, which provides both FlashAttention2 implementations and the benchmark API infrastructure (`benchmark_forward`) used for performance evaluation [bench/bench_qk_int8_pv_fp16_cuda.py:2](), [bench/bench_baseline.py:3]().

### FlashAttention3 Installation

FlashAttention3 requires specific installation steps due to its unstable interface. The benchmark system targets a specific commit to ensure reproducible results:

```bash
git clone https://github.com/Dao-AILab/flash-attention.git --recursive
git checkout b7d29fb3b79f0b78b1c369a52aaa6628dabfb0d7 # 2.7.2 release
cd hopper
python setup.py install
```

This installation provides access to FlashAttention3 kernels including FP8 variants for comparison with SageAttention's quantized implementations [bench/README.md:5-14]().

**Sources:** [bench/README.md:5-14](), [bench/bench_qk_int8_pv_fp16_cuda.py:2](), [bench/bench_baseline.py:3]()

## Benchmark Script Architecture

The benchmarking system consists of scripts targeting specific kernel implementations and GPU architectures.

### Script-to-Kernel Mapping

| Script | GPU Architectures | Extension Module | Kernels Benchmarked |
|--------|-------------------|------------------|---------------------|
| `bench_qk_int8_pv_fp16_cuda.py` | SM80 (A100, A6000, RTX 3090) | `sageattention._qattn_sm80` | `qk_int8_sv_f16_accum_f32_attn`<br/>`qk_int8_sv_f16_accum_f16_attn_inst_buf`<br/>`qk_int8_sv_f16_accum_f16_attn` |
| `bench_qk_int8_pv_fp8_cuda.py` | SM89 (RTX 4090, L20, L40) | `sageattention._qattn_sm89` | `qk_int8_sv_f8_accum_f32_attn`<br/>`qk_int8_sv_f8_accum_f32_attn_inst_buf`<br/>`qk_int8_sv_f8_accum_f16_attn_inst_buf` |
| `bench_qk_int8_pv_fp16_triton.py` | SM86+ (portable) | `sageattention.triton` | `attn_qk_int8_per_block.forward`<br/>`attn_qk_int8_per_block_causal.forward` |
| `bench_baseline.py` | All architectures | PyTorch/flash-attn | FlashAttention2, PyTorch SDPA, xformers |
| `bench_fa3.py` / `bench_fa3_fp8.py` | SM90 (Hopper) | `flash_attn_interface` | `flash_attn_func_v3` (FP16 and FP8) |

### Architecture Coverage Diagram

```mermaid
graph TB
    subgraph "Benchmark Scripts"
        FP16_SCRIPT["bench_qk_int8_pv_fp16_cuda.py"]
        FP8_SCRIPT["bench_qk_int8_pv_fp8_cuda.py"]
        TRITON_SCRIPT["bench_qk_int8_pv_fp16_triton.py"]
        BASELINE_SCRIPT["bench_baseline.py"]
        FA3_SCRIPT["bench_fa3.py"]
    end
    
    subgraph "GPU Architectures"
        SM80["SM80: A100, A6000, RTX 3090"]
        SM89["SM89: RTX 4090, L20, L40"]
        SM90["SM90: H100, H800, H20"]
        PORTABLE["SM86+: Portable Triton"]
    end
    
    subgraph "Code Entities"
        MOD_SM80["sageattention._qattn_sm80"]
        MOD_SM89["sageattention._qattn_sm89"]
        MOD_FA3["flash_attn_interface.flash_attn_func"]
        MOD_TRITON["sageattention.triton.attn_qk_int8_per_block"]
    end
    
    FP16_SCRIPT --> SM80
    FP8_SCRIPT --> SM89
    FA3_SCRIPT --> SM90
    TRITON_SCRIPT --> PORTABLE
    BASELINE_SCRIPT --> SM80
    BASELINE_SCRIPT --> SM89
    BASELINE_SCRIPT --> SM90
    
    SM80 --> MOD_SM80
    SM89 --> MOD_SM89
    SM90 --> MOD_FA3
    PORTABLE --> MOD_TRITON
```

**Sources:** [bench/bench_qk_int8_pv_fp16_cuda.py:4](), [bench/bench_qk_int8_pv_fp8_cuda.py:4](), [bench/bench_qk_int8_pv_fp16_triton.py:4-5](), [bench/bench_baseline.py:1](), [bench/bench_fa3.py:3](), [bench/README.md:31-61]()

## Configuration Options

The benchmark scripts support various configuration parameters to test different optimization strategies and quantization approaches.

### Command-Line Arguments

| Parameter | Description | Values | Scripts Supporting |
|-----------|-------------|--------|-------------------|
| `--batch_size` | Batch size for benchmark | Integer (default: 4) | All SageAttention scripts |
| `--num_heads` | Number of attention heads | Integer (default: 32) | All SageAttention scripts |
| `--head_dim` | Head dimension | Integer (default: 128) | All SageAttention scripts |
| `--quant_gran` | Quantization granularity for Q and K | `per_warp`, `per_thread` | `bench_qk_int8_pv_fp16_cuda.py`, `bench_qk_int8_pv_fp8_cuda.py` |
| `--pv_accum_dtype` | PV accumulation data type | `fp16`, `fp16+fp32`, `fp32` (SM80)<br/>`fp32`, `fp32+fp32`, `fp32+fp16` (SM89) | `bench_qk_int8_pv_fp16_cuda.py`, `bench_qk_int8_pv_fp8_cuda.py` |
| `--fused_v` | Enable fused V scaling kernel | Flag (default: False) | `bench_qk_int8_pv_fp8_cuda.py` |
| `--method` | Baseline implementation to test | `fa2`, `torch`, `xformers` | `bench_baseline.py` |

**Sources:** [bench/bench_qk_int8_pv_fp16_cuda.py:8-14](), [bench/bench_qk_int8_pv_fp8_cuda.py:21-28](), [bench/bench_baseline.py:7-12](), [bench/README.md:17-20]()

### Kernel Selection Logic

The scripts select the specific low-level kernel based on the provided arguments. For example, in `bench_qk_int8_pv_fp16_cuda.py`, the selection logic is as follows:

```mermaid
graph TD
    subgraph "SM80 PV Accumulation Logic"
        ARG_PV["pv_accum_dtype"]
        ARG_PV -->|"fp32"| K_F32["qattn.qk_int8_sv_f16_accum_f32_attn"]
        ARG_PV -->|"fp16+fp32"| K_BUF["qattn.qk_int8_sv_f16_accum_f16_attn_inst_buf"]
        ARG_PV -->|"fp16"| K_F16["qattn.qk_int8_sv_f16_accum_f16_attn"]
    end
    
    subgraph "Quantization Mapping"
        ARG_GRAN["quant_gran"]
        ARG_GRAN -->|"per_thread"| VAL_3["_qk_quant_gran = 3"]
        ARG_GRAN -->|"per_warp"| VAL_2["_qk_quant_gran = 2"]
    end
```

**Sources:** [bench/bench_qk_int8_pv_fp16_cuda.py:26-33](), [bench/bench_qk_int8_pv_fp8_cuda.py:52-65]()

### Accumulation Strategy Details

The `pv_accum_dtype` parameter controls the precision used during the `P*V` matrix multiplication:

- **`fp16`** (SM80 only): Fully FP16 accumulator. Fastest but lowest precision [bench/bench_qk_int8_pv_fp16_cuda.py:31]().
- **`fp32`**: Fully FP32 accumulator (FP22 on SM89 due to hardware limitations). Highest precision but slower [bench/bench_qk_int8_pv_fp16_cuda.py:27](), [bench/bench_qk_int8_pv_fp8_cuda.py:54]().
- **`fp16+fp32`** (SM80) or **`fp32+fp16`** (SM89): Two-level accumulation with high-precision long-term buffer and lower-precision short-term accumulator. **`fp32+fp16` on SM89 corresponds to SageAttention2++** [bench/README.md:19]().
- **`fp32+fp32`**: Two-level accumulation with both buffers in FP32. Best accuracy for SM89 [bench/bench_qk_int8_pv_fp8_cuda.py:56]().

The `--fused_v` flag in `bench_qk_int8_pv_fp8_cuda.py` enables kernels that fuse V quantization scaling directly into the attention kernel [bench/bench_qk_int8_pv_fp8_cuda.py:61-63]().

## Running Benchmark Comparisons

### RTX 4090 Example

For RTX 4090 GPUs, use the SM89 CUDA benchmark script with per-warp quantization and SageAttention2++ accumulation:

```bash
python bench_qk_int8_pv_fp8_cuda.py --pv_accum_dtype fp32+fp16 --quant_gran per_warp
```

### Baseline Comparison

To run FlashAttention2 as a baseline:

```bash
python bench_baseline.py --method fa2 --batch_size 4 --num_heads 32 --head_dim 128
```

**Sources:** [bench/README.md:22-24](), [bench/bench_baseline.py:8-12]()

## Utility Functions

The `bench/utils.py` file provides the underlying measurement infrastructure:

- **`bench`**: Measures execution time by flushing L2 cache (256 MB) before each test to ensure cold-cache performance and using CUDA events for timing [bench/utils.py:7-33]().
- **`bench_kineto`**: Provides deeper profiling using the PyTorch Kineto profiler, capable of exporting chrome traces and parsing kernel-specific timing from the profiling table [bench/utils.py:79-137]().
- **`calc_diff`**: Calculates the difference between two tensors using a similarity metric [bench/utils.py:140-144]().

### Performance Measurement Scope

The benchmark system measures TOPS (Tera Operations Per Second) specifically for the attention kernel operations, excluding quantization and smoothing preprocessing steps. This provides a focused comparison of the core computational efficiency of different attention implementations [bench/README.md:63]().

**Sources:** [bench/utils.py:7-33](), [bench/utils.py:79-137](), [bench/README.md:63]()

---

# Page: Performance Analysis

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/4090_sageattn2++.png](assets/4090_sageattn2++.png)
- [assets/5090_sageattn2++.png](assets/5090_sageattn2++.png)
- [assets/H800_hd128.png](assets/H800_hd128.png)
- [assets/H800_hd64.png](assets/H800_hd64.png)
- [bench/README.md](bench/README.md)
- [bench/bench_baseline.py](bench/bench_baseline.py)
- [bench/bench_qk_int8_pv_fp16_cuda.py](bench/bench_qk_int8_pv_fp16_cuda.py)
- [bench/bench_qk_int8_pv_fp16_triton.py](bench/bench_qk_int8_pv_fp16_triton.py)
- [bench/bench_qk_int8_pv_fp8_cuda.py](bench/bench_qk_int8_pv_fp8_cuda.py)

</details>



This page analyzes the TOPS (tera-operations per second) measurements reported by SageAttention benchmarks, explaining the performance characteristics of different quantization granularities and accumulation strategies. For information on how to run the benchmarks, see **6.1 Benchmarking Setup**. For detailed results on specific GPU architectures, see **6.3 Hardware-Specific Results**.

**Scope:** This analysis focuses on understanding the kernel performance metrics, the impact of different configuration parameters, and the trade-offs between speed and accuracy. The performance characteristics discussed here apply to the attention kernel computation only, excluding quantization and preprocessing overhead.

---

## TOPS Measurement Methodology

The benchmark scripts report performance in TOPS (tera-operations per second), which measures the computational throughput of the attention kernel. Understanding what this metric includes and excludes is critical for interpreting results.

### Calculation Formula

The calculation for theoretical floating point operations (FLOPS) follows the standard attention formula, where each matrix multiplication (QK and PV) involves a multiply-accumulate (2 operations) per element.

```
FLOPS = 4 × batch_size × num_heads × head_dim × seq_len × seq_len
TOPS = FLOPS / (execution_time_seconds × 10^12)
```

For causal attention, FLOPS is divided by 2 since approximately half the attention matrix is masked.

**Sources:** [bench/bench_qk_int8_pv_fp16_cuda.py:39-40](), [bench/bench_qk_int8_pv_fp8_cuda.py:71](), [bench/bench_baseline.py:31](), [bench/bench_qk_int8_pv_fp16_triton.py:39]()

### Measurement Scope

```mermaid
graph TB
    subgraph "Full Attention Pipeline"
        Input["Input Tensors<br/>Q, K, V (FP16/BF16)"]
        
        subgraph "Preprocessing - NOT MEASURED"
            Quant["Quantization<br/>per_block_int8<br/>per_warp_int8<br/>per_thread_int8"]
            Smooth["Smoothing<br/>smooth_k<br/>smooth_v"]
        end
        
        subgraph "Attention Kernel - MEASURED FOR TOPS"
            QK["QK^T Multiplication<br/>INT8 × INT8 → INT32"]
            Softmax["Softmax<br/>FP32 online algorithm"]
            PV["P*V Multiplication<br/>FP16/FP8 depending on arch"]
        end
        
        subgraph "Postprocessing - NOT MEASURED"
            Dequant["Dequantization<br/>Scale application"]
        end
        
        Output["Output Tensor<br/>(FP16/BF16)"]
    end
    
    Input --> Quant
    Input --> Smooth
    Quant --> QK
    Smooth --> QK
    QK --> Softmax
    Softmax --> PV
    PV --> Dequant
    Dequant --> Output
    
    style QK stroke-width:4px
    style Softmax stroke-width:4px
    style PV stroke-width:4px
```

**Key Point:** TOPS measurements **exclude** the time spent on:
- Quantizing Q and K to INT8.
- Quantizing V to FP8 (for SM89/SM90 kernels).
- Computing smoothing factors (`smooth_k`, `smooth_v`).
- Applying quantization scales.

This explains why end-to-end speedup may be lower than the TOPS ratio would suggest, particularly for smaller sequence lengths where quantization overhead is proportionally larger.

**Sources:** [bench/README.md:63]()

---

## Quantization Granularity Analysis

The `--quant_gran` parameter controls the granularity at which quantization scales are computed for Q and K tensors. This affects both accuracy and performance.

### Granularity Options

| Granularity | Q Scale Shape | K Scale Shape | Description |
|-------------|---------------|---------------|-------------|
| `per_warp` | `[B, H, S//WARP_Q]` | `[B, H, S//WARP_K]` | One scale per warp of elements |
| `per_thread` | `[B, H, S//WARP_Q*8]` | `[B, H, S//WARP_K*4]` | One scale per thread of elements |

Where:
- `WARP_Q` = 16 or 32 depending on head dimension and accumulation type [bench/bench_qk_int8_pv_fp16_cuda.py:23]().
- `WARP_K` = 64 [bench/bench_qk_int8_pv_fp16_cuda.py:24]().
- B = batch size, H = num_heads, S = seq_len.

**Sources:** [bench/bench_qk_int8_pv_fp16_cuda.py:23-24](), [bench/bench_qk_int8_pv_fp8_cuda.py:38-39](), [bench/bench_qk_int8_pv_fp16_cuda.py:46-51]()

### Performance Characteristics

```mermaid
graph LR
    subgraph "Quantization Granularity Trade-offs"
        PW["per_warp<br/>Coarser Granularity"]
        PT["per_thread<br/>Finer Granularity"]
        
        PW -->|"Fewer scales to compute"| Speed1["Faster Quantization"]
        PW -->|"Less scale sharing overhead"| Speed2["Better Kernel Performance"]
        PW -->|"Wider quantization bins"| Acc1["Lower Accuracy"]
        
        PT -->|"More scales to compute"| Speed3["Slower Quantization"]
        PT -->|"More scale memory access"| Speed4["More Memory Traffic"]
        PT -->|"Narrower quantization bins"| Acc2["Higher Accuracy"]
    end
```

**Kernel Selection by Granularity:**

```python
# In benchmarking scripts
_qk_quant_gran = 3 if args.quant_gran == 'per_thread' else 2
```

This parameter is passed to CUDA kernels which dispatch to different implementations:
- `_qk_quant_gran=2`: Uses warp-level quantization paths.
- `_qk_quant_gran=3`: Uses thread-level quantization paths.

**Sources:** [bench/bench_qk_int8_pv_fp16_cuda.py:33](), [bench/bench_qk_int8_pv_fp8_cuda.py:65]()

---

## Accumulation Strategy Analysis

The `--pv_accum_dtype` parameter controls how the P*V multiplication accumulates results. This has significant implications for both speed and accuracy.

### Accumulation Strategy Comparison

```mermaid
graph TB
    subgraph "FP16 Kernels - SM80 (Ampere)"
        K16_1["qk_int8_sv_f16_accum_f16_attn<br/>Single-Level: FP16 accumulator"]
        K16_2["qk_int8_sv_f16_accum_f16_attn_inst_buf<br/>Two-Level: FP32 buffer + FP16 accumulator"]
        K16_3["qk_int8_sv_f16_accum_f32_attn<br/>Single-Level: FP32 accumulator"]
        
        K16_1 -->|"pv_accum_dtype=fp16"| S1["Fastest"]
        K16_2 -->|"pv_accum_dtype=fp16+fp32"| S2["Balanced Speed"]
        K16_3 -->|"pv_accum_dtype=fp32"| S3["Slowest"]
    end
    
    subgraph "FP8 Kernels - SM89/SM90 (Ada/Hopper)"
        K8_1["qk_int8_sv_f8_accum_f32_attn<br/>Single-Level: FP32 (fp22) accumulator"]
        K8_2["qk_int8_sv_f8_accum_f32_attn_inst_buf<br/>Two-Level: FP32 buffer + FP32 accumulator"]
        K8_3["qk_int8_sv_f8_accum_f16_attn_inst_buf<br/>Two-Level: FP32 buffer + FP16 accumulator<br/>(SageAttention2++)"]
        
        K8_1 -->|"pv_accum_dtype=fp32"| S4["Baseline Speed"]
        K8_2 -->|"pv_accum_dtype=fp32+fp32"| S5["Moderate Speed"]
        K8_3 -->|"pv_accum_dtype=fp32+fp16"| S6["Fastest (SageAttention2++)"]
    end
    
    style K16_2 stroke-width:4px
    style K8_3 stroke-width:4px
```

**Sources:** [bench/bench_qk_int8_pv_fp16_cuda.py:26-31](), [bench/bench_qk_int8_pv_fp8_cuda.py:53-63]()

### Two-Level Accumulation Strategy

The two-level accumulation (indicated by `+` in the dtype name) is a key innovation introduced in SageAttention2++.

- **Long-term buffer (FP32):** Stores accumulated results across blocks to prevent precision drift.
- **Short-term accumulator:** Accumulates within a block using faster hardware instructions (FP16 or FP32).

**SageAttention2++ (`fp32+fp16`)** is the optimal configuration for most use cases:
- Uses FP16 short-term accumulation for maximum throughput on modern Tensor Cores.
- Uses FP32 long-term buffer to maintain high numerical precision.
- **CUDA Version Requirements:** The `fp32+fp16` strategy requires CUDA 12.8+ for optimized FP16 tensor core instruction support on certain kernels [bench/bench_qk_int8_pv_fp8_cuda.py:46-49]().

**Sources:** [bench/bench_qk_int8_pv_fp8_cuda.py:46-49](), [bench/README.md:19]()

### Fused V Scaling

For FP8 kernels (SM89/SM90), the `--fused_v` flag enables fusing V quantization scaling directly into the attention kernel.

```python
if fused_v and args.pv_accum_dtype == "fp32":
    raise SystemExit("Error: fused_v must be used with pv_accum_dtype of fp32+fp32 or fp32+fp16")
```

When enabled:
- **Kernel Functions:** `qk_int8_sv_f8_accum_f32_fuse_v_scale_attn_inst_buf` or `qk_int8_sv_f8_accum_f16_fuse_v_scale_attn_inst_buf` [bench/bench_qk_int8_pv_fp8_cuda.py:61-63]().
- **Performance:** Reduces global memory traffic by applying scales within the kernel rather than as a separate pass.

**Sources:** [bench/bench_qk_int8_pv_fp8_cuda.py:43-44](), [bench/bench_qk_int8_pv_fp8_cuda.py:60-63]()

---

## Interpreting Benchmark Results

When analyzing benchmark output, several factors affect the interpretation of the reported TOPS.

### Sustained Throughput

The benchmark scripts use the `benchmark_forward` utility from `flash_attn.utils.benchmark` to measure the mean execution time over 100 repeats, ensuring stable results.

```python
_, time = benchmark_forward(kernel, q, k, v, o, q_scale, k_scale, 0, _is_causal, _qk_quant_gran, sm_scale, 0, repeats=100, verbose=False, desc='Triton')
print(f'{seq_len} flops:{flops/time.mean*1e-12}')
```

**Sources:** [bench/bench_qk_int8_pv_fp16_cuda.py:58-59](), [bench/bench_qk_int8_pv_fp8_cuda.py:92-93]()

### Sequence Length Scaling

Performance characteristics vary significantly with sequence length:

| Sequence Length | Bottleneck Type | TOPS Efficiency |
|-----------------|-----------------|-----------------|
| 1K - 2K | Memory Bound / Latency | Moderate |
| 4K - 8K | Compute Bound | High |
| 16K - 32K | Compute Bound | Very High |

**Observation:** Longer sequences benefit more from SageAttention because the quadratic compute complexity ($O(S^2)$) dominates the linear quantization overhead ($O(S)$).

### Hardware-Specific Backends

The performance is also dictated by which backend is used. For example, Triton-based kernels are used for general compatibility and variable length, while specialized CUDA kernels (SM80, SM89, SM90) are used for peak performance on specific NVIDIA architectures.

- **Triton Benchmarks:** [bench/bench_qk_int8_pv_fp16_triton.py:32-36]()
- **CUDA SM80 (Ampere):** [bench/bench_qk_int8_pv_fp16_cuda.py:4]()
- **CUDA SM89 (Ada):** [bench/bench_qk_int8_pv_fp8_cuda.py:4]()

**Sources:** [bench/bench_qk_int8_pv_fp16_triton.py:4-5](), [bench/bench_qk_int8_pv_fp16_cuda.py:4](), [bench/bench_qk_int8_pv_fp8_cuda.py:4]()

---

# Page: Hardware-Specific Results

# Hardware-Specific Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/3090_hd128.png](assets/3090_hd128.png)
- [assets/4090_hd128.png](assets/4090_hd128.png)
- [assets/4090_hd64.png](assets/4090_hd64.png)
- [assets/A100_hd128.png](assets/A100_hd128.png)
- [assets/H100_hd128.png](assets/H100_hd128.png)
- [assets/H100_hd64.png](assets/H100_hd64.png)
- [assets/H800_hd128.png](assets/H800_hd128.png)
- [assets/H800_hd64.png](assets/H800_hd64.png)
- [assets/L20_hd128.png](assets/L20_hd128.png)
- [assets/sage3_result.png](assets/sage3_result.png)
- [assets/sage3_speed.png](assets/sage3_speed.png)
- [bench/README.md](bench/README.md)

</details>



This page presents detailed performance benchmarking results for SageAttention across different NVIDIA GPU architectures. Results are organized by GPU family (Blackwell, Hopper, Ada, Ampere) and include TOPS measurements, speedup ratios versus FlashAttention2/3, and optimal configuration recommendations for each architecture.

For information about the benchmarking methodology and scripts, see [6.1 Benchmarking Setup](). For analysis of the performance characteristics and measurement methodology, see [6.2 Performance Analysis]().

---

## Test Matrix Overview

All benchmarks measure attention kernel TOPS (tera-operations per second) **excluding quantization and smoothing overhead**. The test matrix varies:

| Parameter | Values Tested |
|-----------|---------------|
| Sequence Length | 1024, 2048, 4096, 8192, 16384, 32768 |
| Head Dimension | 64, 96, 128 |
| Attention Mode | Causal, Non-Causal |
| Quantization Granularity | `per_warp`, `per_thread`, `per_block` |
| PV Accumulation | `fp32`, `fp32+fp32`, `fp32+fp16` (SageAttention2++) |
| Baselines | FlashAttention2, FlashAttention3, FlashAttention3-FP8 |

**Sources:** [bench/README.md:16-28](), [bench/README.md:63-63]()

---

## Benchmark Script to Architecture Mapping

The following diagram maps benchmark scripts to the specific hardware architectures and the underlying CUDA extensions they exercise.

```mermaid
graph TB
    subgraph "Benchmark Scripts"
        B1["bench_qk_int8_pv_fp8_cuda.py<br/>SM89/SM120 Ada/Blackwell"]
        B2["bench_qk_int8_pv_fp8_cuda_sm90.py<br/>SM90 Hopper"]
        B3["bench_qk_int8_pv_fp16_triton.py<br/>SM86 Triton Fallback"]
        B4["bench_baseline.py<br/>FlashAttention Baselines"]
    end
    
    subgraph "GPU Architectures"
        BW["Blackwell SM120<br/>RTX 5090"]
        HP["Hopper SM90<br/>H100, H800, H20"]
        AD["Ada SM89<br/>RTX 4090, L40, L20"]
        AM["Ampere SM80<br/>A100, A800, A6000, RTX 3090"]
    end
    
    subgraph "CUDA Extensions"
        E89["_qattn_sm89<br/>sageattn_qk_int8_pv_fp8_cuda"]
        E90["_qattn_sm90<br/>sageattn_qk_int8_pv_fp8_cuda_sm90"]
        E80["_qattn_sm80<br/>sageattn_qk_int8_pv_fp16_cuda"]
    end
    
    B1 --> BW
    B1 --> AD
    B2 --> HP
    B3 --> AM
    
    BW --> E89
    HP --> E90
    AD --> E89
    AM --> E80
    
    B4 -.-> BW
    B4 -.-> HP
    B4 -.-> AD
    B4 -.-> AM
```

**Sources:** [bench/README.md:1-28](), [sageattention/core.py:46-79]()

---

## Hopper Architecture Results (SM90)

Hopper GPUs feature specialized TMA (Tensor Memory Accelerator) and WGMMA (Warp Group Matrix Multiply Accumulate) instructions, optimized by the `_qattn_sm90` extension.

### H100 & H800 Performance

| Sequence Length | Head Dim 64 | Head Dim 128 | vs FA3 |
|-----------------|-------------|--------------|---------|
| 4096 | ~440 TOPS | ~460 TOPS | ~1.5x |
| 8192 | ~460 TOPS | ~480 TOPS | ~1.5x |
| 16384 | ~470 TOPS | ~495 TOPS | ~1.5x |
| 32768 | ~480 TOPS | ~500 TOPS | ~1.5x |

### H20 Performance

The H20 achieves similar relative speedups but with lower absolute TOPS due to hardware constraints.
- **Head Dim 128:** Peaks at ~260 TOPS.
- **Head Dim 64:** Peaks at ~240 TOPS.

**Key Characteristics:**
- Uses `_qattn_sm90` extension with TMA and WGMMA optimizations.
- **Accuracy:** H100 results demonstrate that SageAttention matches FlashAttention3-FP8 speed while providing significantly better accuracy for models like CogVideoX1.5-5B.
- **Recommended Granularity:** `per_thread` for maximum precision.

**Sources:** [bench/README.md:55-61](), [bench/README.md:51-53](), [bench/README.md:26-28]()

---

## Ada Architecture Results (SM89)

Ada GPUs support FP8 tensor core operations, enabling aggressive quantization with maintained accuracy.

### RTX 4090

| Sequence Length | Head Dim 64 | Head Dim 128 | vs FA2 |
|-----------------|-------------|--------------|---------|
| 4096 | ~380 TOPS | ~420 TOPS | 2.1x |
| 8192 | ~400 TOPS | ~450 TOPS | 2.1x |
| 16384 | ~410 TOPS | ~460 TOPS | 2.1x |
| 32768 | ~420 TOPS | ~470 TOPS | 2.1x |

### L20

| Sequence Length | Head Dim 64 | Head Dim 128 | Notes |
|-----------------|-------------|--------------|-------|
| 16384 | ~220 TOPS | ~240 TOPS | High efficiency |

**Key Characteristics:**
- Uses `_qattn_sm89` extension.
- Supports FP8 quantization for PV computation via `per_channel_fp8`.
- **Optimal Configuration:** `per_warp` granularity with `fp32+fp16` accumulation (SageAttention2++).

**Sources:** [bench/README.md:33-35](), [bench/README.md:37-39](), [bench/README.md:23-24]()

---

## Ampere Architecture Results (SM80)

Ampere GPUs use INT8 for QK and FP16 for PV, as they lack native FP8 tensor core support.

### A100 / A800

| Sequence Length | Head Dim 128 | vs FA2 |
|-----------------|--------------|---------|
| 4096 | ~240 TOPS | 2.0x |
| 8192 | ~255 TOPS | 2.0x |
| 16384 | ~265 TOPS | 2.0x |

### RTX 3090

| Sequence Length | Head Dim 64 | Head Dim 128 | vs FA2 |
|-----------------|-------------|--------------|---------|
| 16384 | ~190 TOPS | ~230 TOPS | ~1.9x |

### A6000

| Sequence Length | Head Dim 128 | Notes |
|-----------------|--------------|-------|
| 16384 | ~260 TOPS | Stable performance |

**Key Characteristics:**
- Uses `_qattn_sm80` extension.
- INT8 quantization for QK only (via `per_block_int8`, `per_warp_int8`).
- PV computation remains in FP16 for accuracy.

**Sources:** [bench/README.md:41-41](), [bench/README.md:45-49](), [bench/README.md:43-43]()

---

## Performance Summary by Head Dimension

The following diagram illustrates how performance (TOPS) scales across different GPU architectures as head dimension increases from 64 to 128.

```mermaid
graph LR
    subgraph "Head Dimension Scaling (16K Seq)"
        HD64["Head Dim 64"]
        HD128["Head Dim 128"]
    end
    
    subgraph "GPU Peak TOPS"
        H100_P["H100: ~500T"]
        RTX4090_P["RTX 4090: ~470T"]
        A100_P["A100: ~265T"]
        RTX3090_P["RTX 3090: ~230T"]
    end
    
    HD64 -->|"+5-10%"| HD128
    HD128 --> H100_P
    HD128 --> RTX4090_P
    HD128 --> A100_P
    HD128 --> RTX3090_P
```

**Key Observation:** All architectures show a performance gain when moving from head dimension 64 to 128, with 128 being the optimal configuration for maximum throughput.

**Sources:** [bench/README.md:33-61]()

---

## Quantization Granularity Comparison

| Granularity | Speed Impact | Accuracy Impact | Recommended Architecture |
|-------------|--------------|-----------------|--------------------------|
| `per_block` | Fastest | Lowest Accuracy | Fallback/Legacy |
| `per_warp` | Balanced | High Accuracy | RTX 4090, A100 |
| `per_thread` | Slight Overhead| Highest Accuracy | H100 |

**Note:** On H100, the `per_thread` granularity combined with `fp32+fp32` accumulation is recommended to ensure high precision for large models.

**Sources:** [bench/README.md:18-28](), [bench/README.md:63-63]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [csrc/cp_async.cuh](csrc/cp_async.cuh)
- [csrc/math.cuh](csrc/math.cuh)
- [csrc/mma.cuh](csrc/mma.cuh)
- [csrc/numeric_conversion.cuh](csrc/numeric_conversion.cuh)
- [csrc/permuted_smem.cuh](csrc/permuted_smem.cuh)
- [sageattention/core.py](sageattention/core.py)
- [sageattention/sm80_compile.py](sageattention/sm80_compile.py)
- [sageattention/sm89_compile.py](sageattention/sm89_compile.py)
- [sageattention/sm90_compile.py](sageattention/sm90_compile.py)
- [sageattention3_blackwell/sageattn3/blackwell/api.cu](sageattention3_blackwell/sageattn3/blackwell/api.cu)
- [sageattention3_blackwell/setup.py](sageattention3_blackwell/setup.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the SageAttention library. It serves as a reference for understanding the quantization strategies, hardware-specific optimizations, and kernel naming conventions.

## Hardware Architectures

SageAttention employs architecture-specific kernels to leverage specialized hardware features like Tensor Cores and TMA (Tensor Memory Accelerator).

| Term | Architecture | Compute Capability | Key Features Used |
|:---|:---|:---|:---|
| **SM80** | Ampere | `sm80` | Tensor Cores (INT8/FP16), `ldmatrix` [csrc/mma.cuh:30-41](), `cp.async` [csrc/permuted_smem.cuh:27]() |
| **SM86** | Ampere (Consumer) | `sm86` | Optimized via Triton backend in SageAttention [sageattention/core.py:146-147]() |
| **SM89** | Ada Lovelace | `sm89` | FP8 Tensor Cores, FP8 accumulation [sageattention/core.py:148-149]() |
| **SM90** | Hopper | `sm90` | WGMMA (Warpgroup MMA), TMA, FP8 support [sageattention/core.py:150-151]() |
| **SM120** | Blackwell | `sm120` | FP4 Tensor Cores, Microscaling [sageattention3_blackwell/setup.py:66-68]() |

**Sources:** [sageattention/core.py:143-157](), [sageattention3_blackwell/setup.py:59-73](), [csrc/mma.cuh:28-54]()

---

## Quantization Terminology

SageAttention uses various quantization granularities to balance accuracy and hardware efficiency.

### Quantization Granularity
*   **Per-block:** Scales are calculated for each block of the tensor. This is the default for SageAttention V1 and Triton kernels [sageattention/core.py:20-25]().
*   **Per-warp:** Scales are calculated for each warp within a thread block, providing finer precision than per-block. Used in SM120/SM121 dispatch [sageattention/core.py:153-155]().
*   **Per-thread:** Introduced in SageAttention2 to offer even finer granularity while maintaining hardware efficiency [README.md:62](). Implemented in `per_thread_int8_triton` [sageattention/core.py:27]().
*   **Per-channel:** Typically used for FP8 quantization of the Value ($V$) tensor [sageattention/core.py:50]().

### Quantization Types
*   **INT8 Quantization:** Used for $Q$ and $K$ tensors to accelerate the $QK^\top$ matrix multiplication [README.md:27]().
*   **FP8 Quantization:** Used for $P$ (Softmax output) and $V$ tensors [README.md:28](). Supports `e4m3` and `e5m2` formats via PTX instructions [csrc/numeric_conversion.cuh:46-78]().
*   **Microscaling FP4:** A specialized quantization for Blackwell (SM120) that uses microscales to represent values in 4 bits [README.md:15-17]().

**Sources:** [README.md:23-30](), [sageattention/core.py:20-50](), [csrc/numeric_conversion.cuh:46-78]()

---

## Kernel Naming Conventions

The codebase uses a descriptive naming scheme for CUDA kernels registered via `torch.library`.

### Structure: `qk_[quant]_[pv_dtype]_accum_[accum_dtype]_[variant]`

*   **`qk_int8`**: $Q$ and $K$ are INT8 quantized.
*   **`sv_f16` / `sv_f8`**: $S$ (Softmax output, also referred to as $P$) and $V$ are FP16 or FP8.
*   **`accum_f16` / `accum_f32`**: The accumulation register precision for the $PV$ (or $SV$) product.
*   **`inst_buf`**: Indicates the kernel uses an "instant buffer" or specialized shared memory management for accumulation.
*   **`fuse_v_scale`**: Indicates the $V$ tensor's quantization scales are fused into the attention computation [sageattention/sm89_compile.py:5-23]().
*   **`fuse_v_mean`**: Indicates that the mean of $V$ (used in SageAttention2 smoothing) is subtracted and fused into the kernel [sageattention/sm80_compile.py:74-95]().

**Sources:** [sageattention/sm80_compile.py:5-95](), [sageattention/sm89_compile.py:5-66](), [sageattention/sm90_compile.py:5-73]()

---

## Data Layout and Accumulation

### Tensor Layouts
*   **HND**: `(batch, head, seq, dim)`. The internal default layout [sageattention/core.py:83-111]().
*   **NHD**: `(batch, seq, head, dim)`. Common in some transformer implementations; handled by the dispatch layer [sageattention/core.py:109-110]().

### Accumulation Strategies
*   **Two-level Accumulation:** Used in SageAttention2++ to improve accuracy in FP8 MMA and WGMMA by using a mix of FP32 and FP16/FP32 buffers [README.md:29]().
*   **`pv_accum_dtype`**: A parameter in the API to select the strategy:
    *   `fp32`: Standard high-precision accumulation [sageattention/core.py:145]().
    *   `fp32+fp16`: SageAttention2++ strategy for SM89 [sageattention/core.py:149]().
    *   `fp32+fp32`: High-precision strategy for SM90 [sageattention/core.py:151]().

**Sources:** [README.md:29](), [sageattention/core.py:83-157]()

---

## System Mapping Diagrams

### Architecture Dispatch Mapping
This diagram maps the high-level GPU architecture detection to the specific CUDA and Triton kernel implementations.

```mermaid
graph TD
    subgraph "Natural Language / Hardware Space"
        A["Ampere (A100)"]
        B["Ampere (RTX 3090)"]
        C["Ada (RTX 4090)"]
        D["Hopper (H100)"]
        E["Blackwell (B200)"]
    end

    subgraph "Code Entity Space (sageattention/core.py)"
        F["sageattn_qk_int8_pv_fp16_cuda"]
        G["sageattn_qk_int8_pv_fp16_triton"]
        H["sageattn_qk_int8_pv_fp8_cuda"]
        I["sageattn_qk_int8_pv_fp8_cuda_sm90"]
        J["sageattn3_blackwell (Package)"]
    end

    A -->|"arch == 'sm80'"| F
    B -->|"arch == 'sm86'"| G
    C -->|"arch == 'sm89'"| H
    D -->|"arch == 'sm90'"| I
    E -->|"arch == 'sm120'"| J
```
**Sources:** [sageattention/core.py:143-157](), [README.md:34-36]()

### Quantization API Mapping
This diagram maps the logical quantization concepts to the internal functions and CUDA extensions.

```mermaid
graph LR
    subgraph "Quantization Logic"
        Q1["Per-Block INT8"]
        Q2["Per-Thread INT8"]
        Q3["Per-Channel FP8"]
        Q4["Microscaling FP4"]
    end

    subgraph "Implementation Entities"
        F1["quant.py: per_block_int8"]
        F2["triton/quant_per_thread.py"]
        F3["quant.py: per_channel_fp8"]
        F4["fp4quant_cuda (Extension)"]
    end

    Q1 --> F1
    Q2 --> F2
    Q3 --> F3
    Q4 --> F4
```
**Sources:** [sageattention/core.py:20-50](), [sageattention3_blackwell/setup.py:133-146]()

---

## Low-level Components

### Math and MMA Utilities
*   **`ptx_exp2` / `ptx_log2`**: PTX wrappers for hardware-accelerated exponential and logarithm functions used in softmax [csrc/math.cuh:43-57]().
*   **`ldmatrix_m8n8x4`**: Loads data from shared memory to registers in a layout compatible with Tensor Cores [csrc/mma.cuh:94-103]().
*   **`SwizzleMode`**: Defines how shared memory is permuted (`k32B`, `k64B`, `k128B`) to avoid bank conflicts [csrc/permuted_smem.cuh:30-34]().
*   **`floatx4_to_e4m3x4`**: Fused conversion of four floats to four FP8 (E4M3) values using PTX `cvt` instructions [csrc/numeric_conversion.cuh:46-61]().

**Sources:** [csrc/math.cuh:43-57](), [csrc/mma.cuh:94-103](), [csrc/permuted_smem.cuh:30-34](), [csrc/numeric_conversion.cuh:46-61]()