<!-- source: DeepWiki mcp.deepwiki.com · repo thu-ml/SageAttention · page 1 Overview · fetched 2026-11-17 -->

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

