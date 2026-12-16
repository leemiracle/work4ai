<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 4 GPU Acceleration · fetched 2026-11-19 -->

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/selective_scan/selective_scan.cpp](csrc/selective_scan/selective_scan.cpp)
- [csrc/selective_scan/selective_scan.h](csrc/selective_scan/selective_scan.h)
- [csrc/selective_scan/selective_scan_bwd_bf16_complex.cu](csrc/selective_scan/selective_scan_bwd_bf16_complex.cu)
- [mamba_ssm/ops/triton/__init__.py](mamba_ssm/ops/triton/__init__.py)

</details>



This page provides an overview of the GPU acceleration strategies used in the Mamba codebase. Mamba achieves high performance through a multi-backend approach: specialized CUDA C++ extensions for core sequential operations, Triton kernels for flexible auto-tunable blocks, and modern DSLs like TileLang and CuTe for Mamba3's high-throughput requirements.

## GPU Acceleration Architecture

Mamba's GPU acceleration strategy employs complementary approaches: CUDA extensions for maximum performance on critical scan operations, and Triton/TileLang kernels for maintainable implementations of complex fused blocks.

**GPU Acceleration Stack**

```mermaid
flowchart TD
    subgraph "Python API Layer"
        selective_scan_fn["selective_scan_fn()"]
        mamba_inner_fn["mamba_inner_fn()"]
        mamba_split_conv1d_scan_combined["mamba_split_conv1d_scan_combined()"]
    end
    
    subgraph "PyTorch Autograd & Dispatch"
        SelectiveScanFn["SelectiveScanFn"]
        MambaInnerFn["MambaInnerFn"]
        Mamba3Backend["Mamba3 Backend Dispatch"]
    end
    
    subgraph "Kernel Backends"
        CUDA_Ext["CUDA C++ Extension<br/>(selective_scan_cuda)"]
        Triton_Kernels["Triton Kernels<br/>(SSD/Mamba3 SISO)"]
        TileLang_Kernels["TileLang Kernels<br/>(Mamba3 MIMO)"]
        CuTe_Kernels["CuTe Kernels<br/>(Mamba3 Step)"]
    end
    
    selective_scan_fn --> SelectiveScanFn
    mamba_inner_fn --> MambaInnerFn
    SelectiveScanFn --> CUDA_Ext
    MambaInnerFn --> CUDA_Ext
    MambaInnerFn --> Triton_Kernels
    Mamba3Backend --> Triton_Kernels
    Mamba3Backend --> TileLang_Kernels
    Mamba3Backend --> CuTe_Kernels
```

The architecture consists of three layers:
1.  **Python API Layer**: User-facing functions that provide high-level interfaces for model blocks.
2.  **PyTorch Autograd Integration**: Custom autograd functions that manage forward/backward logic and workspace allocation.
3.  **Kernel Backends**: Hardware-optimized kernels spanning multiple technologies to balance development speed and execution performance.

Sources: [csrc/selective_scan/selective_scan.cpp:7-10](), [csrc/selective_scan/selective_scan.h:26-69]()

## CUDA Extensions

CUDA extensions provide maximum performance for the most critical operations, specifically the original selective scan. The primary extension, `selective_scan_cuda`, handles the core recurrence logic that is difficult to parallelize efficiently in higher-level DSLs.

**selective_scan_cuda Implementation**

The extension uses a C++ dispatch layer to route calls to specialized CUDA kernels based on data type (FP32, FP16, BF16) and whether the SSM parameters are real or complex.

```mermaid
flowchart LR
    subgraph "selective_scan.cpp Dispatch"
        itype_check{"Input Type?"}
        wtype_check{"Weight Type?"}
    end
    
    subgraph "Specialized Kernels"
        fwd_bf16["selective_scan_fwd_cuda<br/>(at::BFloat16)"]
        bwd_bf16_complex["selective_scan_bwd_cuda<br/>(BFloat16, complex_t)"]
    end
    
    itype_check -- "BFloat16" --> fwd_bf16
    wtype_check -- "Complex" --> bwd_bf16_complex
```

The extension manages complex state via `SSMParamsBase` and `SSMParamsBwd` structs, which encapsulate device pointers and strides for $u, \Delta, A, B, C, D$, and $z$ tensors.

- For details on the C++ dispatch and multi-precision support, see [CUDA Extension Compilation](#4.3).

Sources: [csrc/selective_scan/selective_scan.cpp:14-51](), [csrc/selective_scan/selective_scan.cpp:59-141](), [csrc/selective_scan/selective_scan_bwd_bf16_complex.cu:9](), [csrc/selective_scan/selective_scan.h:71-101]()

## Triton Kernels

Triton kernels provide flexible, maintainable GPU implementations for operations that benefit from dynamic optimization (autotuning). Mamba uses Triton for normalization layers, activation functions, and the "State Space Dual" (SSD) chunked-scan logic.

**Triton Infrastructure**
- **Activation Functions**: Optimized SwiGLU and Softplus kernels.
- **Normalization**: Fused LayerNorm and RMSNorm that handle gated residual connections.
- **Mamba3 SISO**: Single-Input Single-Output kernels for Mamba3's specialized architecture.

For details on Triton kernel design patterns and autotuning, see [Triton Kernel Architecture](#4.1). For activation details, see [Activation Functions and Utilities](#4.2).

## Mamba3 Specialized Backends

Mamba3 introduces a more complex architecture requiring three distinct backend technologies to optimize different execution modes:

1.  **Triton (SISO/MIMO)**: Used for general training and forward passes where flexibility in head-based parameterization is required.
2.  **TileLang (MIMO)**: High-performance kernels specifically for Multi-Input Multi-Output training modes.
3.  **CuTe (Step)**: Low-latency kernels based on NVIDIA's CuTe library, specifically optimized for the `step()` function used during autoregressive inference.

**Mamba3 Kernel Selection**

```mermaid
flowchart TD
    Mode{"Mamba3 Mode?"}
    Mode -- "SISO Training" --> Triton["Triton SISO Kernels"]
    Mode -- "MIMO Training" --> TileLang["TileLang MIMO Kernels"]
    Mode -- "Inference Step" --> CuTe["CuTe mamba3_step_fn"]
```

- For details on SISO vs MIMO modes and the specific Mamba3 backends, see [Mamba3 Kernel Backends](#4.4).

Sources: [mamba_ssm/ops/triton/__init__.py:1]()

## Implementation Trade-offs

The codebase balances several engineering trade-offs across its GPU backends:

| Feature | CUDA C++ | Triton | TileLang / CuTe |
| :--- | :--- | :--- | :--- |
| **Primary Use** | Core Selective Scan | SSD, Norms, Activations | Mamba3 MIMO & Inference |
| **Development** | High Complexity | Medium (Python-like) | High (Template-heavy) |
| **Performance** | Peak (Sequential) | High (Parallel/Tiled) | Peak (Tiled/Inference) |
| **Flexibility** | Low | High (Autotuning) | Medium |

These backends are orchestrated to ensure that Mamba remains efficient across the entire lifecycle, from large-scale training to high-throughput deployment.

---

