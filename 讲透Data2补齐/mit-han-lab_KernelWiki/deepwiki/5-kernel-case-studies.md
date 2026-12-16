<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 5 Kernel Case Studies · fetched 2026-11-22 -->

# Kernel Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candidates/cutlass.yaml](candidates/cutlass.yaml)
- [candidates/pytorch.yaml](candidates/pytorch.yaml)
- [candidates/sglang.yaml](candidates/sglang.yaml)
- [candidates/vllm.yaml](candidates/vllm.yaml)
- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flash-attention-4.md](wiki/kernels/flash-attention-4.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



This section provides a high-level overview of the specialized GPU kernels optimized for the Blackwell (SM100) and Hopper (SM90) architectures. These case studies represent the state-of-the-art in deep learning acceleration, covering large language model (LLM) components like attention, matrix multiplication (GEMM), and Mixture-of-Experts (MoE).

The kernels are categorized into three families based on their mathematical structure and hardware utilization patterns.

### Kernel Family Overview

The following diagram maps the kernel families to their primary code entities and hardware targets.

**Kernel Family to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Attention Family"
        FA4["FlashAttention-4"]
        FMLA["FlashMLA"]
        NSA["Native Sparse Attention"]
    end

    subgraph "GEMM/GEMV Family"
        DG["DeepGEMM (FP8)"]
        NVFP4_GEMM["NVFP4 GEMM"]
        NVFP4_GEMV["NVFP4 GEMV"]
    end

    subgraph "MoE & Linear Family"
        FMOE["Fused MoE"]
        GDN["Gated Delta Net"]
        GG["Grouped GEMM"]
    end

    FA4 --> |"tcgen05.mma"| SM100["Blackwell SM100"]
    FMLA --> |"TMA + TMEM"| SM100
    DG --> |"WGMMA"| SM90["Hopper SM90"]
    NVFP4_GEMM --> |"tcgen05 + TMEM"| SM100
    GDN --> |"Triton 3.6"| SM100
```
Sources: [wiki/kernels/flash-attention-4.md:1-20](), [wiki/kernels/deepgemm.md:1-40](), [wiki/kernels/nvfp4-gemm.md:1-30](), [wiki/kernels/gated-delta-net.md:1-40]()

---

### 5.1 Attention Kernels
This family covers the evolution of the FlashAttention algorithm and specialized attention variants used in DeepSeek models. These kernels are typically compute-bound on Blackwell due to the high throughput of `tcgen05.mma`.

*   **FlashAttention-4**: The latest iteration optimized for Blackwell, achieving over 1600 TFLOPS on B200 by utilizing ping-pong TMEM scheduling and software-emulated `exp` functions [wiki/kernels/flash-attention-4.md:1-15]().
*   **FlashMLA**: Specialized for Multi-head Latent Attention (MLA). It handles the extreme KV cache compression (up to 7x) used in DeepSeek-V3 [wiki/kernels/flashmla.md:53-60]().
*   **Native Sparse Attention (NSA)**: A block-sparse attention mechanism that achieves significant speedups by combining fine-grained KV retrieval with compressed attention [wiki/kernels/nsa.md:1-10]().

For implementation details, see [Attention Kernels (FlashAttention-4, FlashMLA, NSA, Sparse MLA)](#5.1).

---

### 5.2 GEMM & GEMV Kernels
Matrix-Vector and Matrix-Matrix multiplication kernels form the backbone of all neural networks. These studies focus on low-precision formats (FP8, NVFP4) and fine-grained scaling.

*   **DeepGEMM**: DeepSeek's FP8 library that introduced "CUDA Core Promotion" (`Nc=128`) on Hopper to maintain precision during accumulation [wiki/kernels/deepgemm.md:70-80]().
*   **NVFP4 GEMM**: A Blackwell-native kernel using the 4-bit floating point format (E2M1). It leverages `tcgen05.mma.cta_group::1.kind::f8f6f4` for hardware-accelerated block scaling [wiki/kernels/nvfp4-gemm.md:45-52]().
*   **NVFP4 GEMV**: A memory-bound variant optimized for small batch sizes, focusing on PTX cache policies and 128-byte TMA alignment [wiki/kernels/nvfp4-gemm.md:176-180]().

For implementation details, see [GEMM & GEMV Kernels (DeepGEMM, NVFP4 GEMM, NVFP4 GEMV, FP8 Block-Scale GEMM)](#5.2).

---

### 5.3 MoE & Linear Attention Kernels
These kernels address the specific requirements of Mixture-of-Experts (dynamic routing) and Linear Attention (recurrent states).

*   **Fused MoE**: Fuses the router, gate-up GEMMs, and SiLU activation into a single kernel to eliminate global memory roundtrips for activations [wiki/kernels/fused-moe.md:53-58]().
*   **Grouped GEMM**: Handles variable-sized expert computations efficiently using persistent tile scheduling and the `PersistentTileSchedulerSm100` abstraction [wiki/kernels/grouped-gemm.md:1-20]().
*   **Gated Delta Net**: An $O(n)$ linear attention kernel that replaces the KV cache with a recurrent memory matrix, implemented via chunk-based parallelism in Triton 3.6 [wiki/kernels/gated-delta-net.md:42-48]().

For implementation details, see [MoE & Linear Attention Kernels (Fused MoE, Grouped GEMM, Gated Dual GEMM, Gated Delta Net)](#5.3).

---

### Hardware Interaction Patterns

The kernels across these families share common architectural patterns on Blackwell, specifically regarding how they manage the relationship between SMEM, TMEM, and the Tensor Cores.

**Data Flow in SM100 Case Studies**
```mermaid
graph LR
    subgraph "Memory Hierarchy"
        GM["Global Memory"]
        SMEM["Shared Memory (SMEM)"]
        TMEM["Tensor Memory (TMEM)"]
    end

    subgraph "Compute Engines"
        TMA["TMA (Producer)"]
        TC["tcgen05 MMA (Consumer)"]
        EPI["Epilogue (Warps 2-15)"]
    end

    GM --> |"cp.async.bulk"| SMEM
    TMA --> |"mbarrier"| TC
    SMEM --> |"tcgen05.mma"| TMEM
    TMEM --> |"Double Buffering"| TC
    TMEM --> |"tmem_load_f32"| EPI
    EPI --> |"STG"| GM
```
Sources: [wiki/techniques/double-buffering.md:19-25](), [wiki/techniques/epilogue-fusion.md:30-35](), [wiki/hardware/clc.md:105-120]()

### Summary Table

| Kernel | Primary Goal | Key SM100 Feature | Language/DSL |
| :--- | :--- | :--- | :--- |
| **FlashAttention-4** | Maximize Attention TFLOPS | TMEM Ping-Pong | CuTe DSL |
| **DeepGEMM** | High-Precision FP8 | UE8M0 Block Scale | CUDA C++ / PTX |
| **NVFP4 GEMM** | Native 4-bit Compute | tcgen05 MMA | CUTLASS 4.5 |
| **Fused MoE** | Reduce Memory Traffic | Dual TMEM Regions | Triton / CuTe |
| **Gated Delta Net** | $O(n)$ Complexity | Chunk Parallelism | Triton 3.6 |

Sources: [wiki/kernels/flash-attention-4.md:1-20](), [wiki/kernels/deepgemm.md:100-110](), [wiki/kernels/nvfp4-gemm.md:71-80](), [wiki/kernels/fused-moe.md:132-135](), [wiki/kernels/gated-delta-net.md:101-105]()

---

