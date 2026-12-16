<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 6 Compute Kernels · fetched 2026-11-19 -->

# Compute Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/EXPERTDEC.md](docs/EXPERTDEC.md)
- [include/strata/core/bw_dense_defaults.hpp](include/strata/core/bw_dense_defaults.hpp)
- [include/strata/core/dispatch_stats.hpp](include/strata/core/dispatch_stats.hpp)
- [include/strata/hip_compat/cuda_runtime.h](include/strata/hip_compat/cuda_runtime.h)
- [include/strata/kernels/iq_kernels.hpp](include/strata/kernels/iq_kernels.hpp)
- [include/strata/kernels/pdl.hpp](include/strata/kernels/pdl.hpp)
- [include/strata/kernels/verify_kernels.hpp](include/strata/kernels/verify_kernels.hpp)
- [include/strata/kernels/window_limits.hpp](include/strata/kernels/window_limits.hpp)
- [src/core/window_limits_test.cpp](src/core/window_limits_test.cpp)
- [src/kernels/cuda/elementwise.cu](src/kernels/cuda/elementwise.cu)
- [src/kernels/cuda/iq_kernels.cu](src/kernels/cuda/iq_kernels.cu)
- [src/kernels/cuda/native_bf16.cu](src/kernels/cuda/native_bf16.cu)
- [src/kernels/cuda/native_mmvq.cu](src/kernels/cuda/native_mmvq.cu)
- [src/kernels/cuda/quantize_act.cu](src/kernels/cuda/quantize_act.cu)
- [src/kernels/cuda/s2_expert_grouped.cu](src/kernels/cuda/s2_expert_grouped.cu)
- [src/kernels/cuda/shared_expert.cu](src/kernels/cuda/shared_expert.cu)
- [src/kernels/cuda/verify_kernels.cu](src/kernels/cuda/verify_kernels.cu)

</details>



The compute kernel layer forms the core execution primitives powering Strata’s tiered runtime system. It connects model artifacts like quantized weight tensors and activation buffers to the actual computations needed during inference. This layer supplies highly optimized CUDA kernels for GPU execution alongside specialized AVX2 and AVX-512 assembly and intrinsic-based kernels for efficient CPU evaluation of offloaded experts `[src/kernels/cuda/native_bf16.cu:1-15]()`.

This page provides a high-level overview of the kernel subsystems including quantized GEMV (general matrix-vector multiplication) and dequantization, MoE routing and expert evaluation, attention and KV cache management, gated recurrence and elementwise operators, CPU kernels optimized by instruction sets, and the parity testing infrastructure that validates kernel correctness. Detailed descriptions with code-level information reside in the linked child pages.

---

## Diagram: High-Level Kernel Architecture in Strata

```mermaid
graph TD
    subgraph "Natural Language Space: Model Kernel Types"
        Q["Quantized GEMV"] -->|weight tensors + activations| R["s2_gemv, s_gemv, bf16_gemv, native_mmvq"]
        M["MoE Routing & Expert Kernels"] -->|top-k, expert dispatch| N["router_top10, native_router, native_moe, grouped experts"]
        A["Attention & RoPE/KV Cache"] --> B["qsa family, native_flash_attn, rope, kv_q8/q4"]
        G["Gated Recurrence, GDN, Elementwise"] --> H["fused_gr, native_gr_norm, gdn, elementwise"]
        C["CPU AVX Kernels"] --> D["iq_avx*, kq_avx2, nvfp4_avx2/512, native_expert"]
        P["Parity & Verification"] --> S["verify_kernels, parity binaries, tests harness"]
    end

    subgraph "Code Entity Space: Files & Functions"
        R -->|Definitions & kernels| S1["include/strata/kernels/s2_gemv.hpp"]
        N -->|Routing / gating| S2["include/strata/kernels/iq_kernels.hpp"]
        B -->|Attn kernels| S3["include/strata/kernels/verify_kernels.hpp"]
        H -->|GR, GDN & elementwise kernels| S4["include/strata/kernels/fused_gr.hpp"]
        D -->|CPU ISA kernels & layout| S5["src/kernels/cpu/iq_avx2.cpp"]
        S -->|Parity tests & verification| S6["src/kernels/native_expert_parity.cpp"]
    end
```

**Figure 1**: Mapping natural language categories of compute kernels to specific code artifacts.

Sources:
- `include/strata/kernels/s2_gemv.hpp`
- `include/strata/kernels/iq_kernels.hpp`
- `include/strata/kernels/verify_kernels.hpp`
- `include/strata/kernels/fused_gr.hpp`
- `src/kernels/cpu/iq_avx2.cpp`
- `src/kernels/native_expert_parity.cpp`

---

## 6.1 Quantized GEMV and Dequant Kernels

Quantized GEMV kernels perform efficient matrix-vector multiplications where weights are stored in very low bit-depth formats (such as Q2_0, IQ2_XS, IQ3_XXS) and activations may be in Q8 or FP16 formats `[include/strata/kernels/iq_kernels.hpp:1-12]()`. The `s2_gemv` family encodes weights with 4 codes per byte and uses one FP32 scale per 64 elements, optimizing throughput on modern GPUs `[src/kernels/cuda/iq_kernels.cu:85-106]()`. For BF16 weights, distinct `bf16_gemv` CUDA kernels handle ordinary contiguous BF16 matrices and multi-row token combinations `[src/kernels/cuda/native_bf16.cu:15-30]()`.

These kernels are responsible for decoding quantized weights, applying scales, and performing fused multiply-add reduction operations. Activation quantization and dequantization utilities complement these GEMV kernels, facilitating seamless conversion between float representations and quantized formats `[include/strata/kernels/iq_kernels.hpp:20-42]()`.

For details, see [Quantized GEMV and Dequant Kernels](#6.1).

Sources:
- `include/strata/kernels/iq_kernels.hpp`
- `src/kernels/cuda/iq_kernels.cu`
- `src/kernels/cuda/native_bf16.cu`

---

## 6.2 MoE Routing and Expert Kernels

The MoE routing subsystem dynamically selects expert sub-networks for each token through learned gating mechanisms. Routing kernels compute gating probabilities, select the top-k experts per token, and dispatch token batches to grouped per-expert kernels `[include/strata/kernels/iq_kernels.hpp:80-95]()`. Shared expert components execute parallel feed-forward projections combined with scalar gating `[src/kernels/cuda/shared_expert.cu:1-22]()`, while grouped native paths like `native_expert_grouped` compute matrix-vector products using optimized int8 dot instructions `[src/kernels/cuda/s2_expert_grouped.cu:1-20]()`.

This subsystem is critical to scale large MoE transformer models, balancing GPU and CPU resource utilization via selective expert evaluation.

For details, see [MoE Routing and Expert Kernels](#6.2).

Sources:
- `include/strata/kernels/iq_kernels.hpp`
- `src/kernels/cuda/shared_expert.cu`
- `src/kernels/cuda/s2_expert_grouped.cu`

---

## 6.3 Attention, RoPE and KV Cache Kernels

Attention kernels implement the core mechanisms for transformer self-attention, including query-key scoring, softmax, and context value accumulation. This subsystem supports multiple innovations such as FlashAttention, Rotary Position Embeddings (RoPE), Multi-RoPE (M-RoPE), and various quantized key-value cache (KV) formats (e.g., KV_Q8 and KV_Q4) `[include/strata/kernels/verify_kernels.hpp:1-25]()`. The `qsa` family of kernels covers query selection, score computation, and indexing needed in prompt-attention and decode-time attention windows.

For details, see [Attention, RoPE and KV Cache Kernels](#6.3).

Sources:
- `include/strata/kernels/verify_kernels.hpp`
- `include/strata/kernels/window_limits.hpp`

---

## 6.4 Gated Recurrence, GDN and Elementwise

This kernel group handles recurrent and normalization layers including Gated Recurrence (GR) and Gated Depthwise Normalization (GDN), alongside elementwise operations and coupled draft sampling used within speculative decoding `[include/strata/kernels/verify_kernels.hpp:30-65]()`. Strata implements multi-token fused verification kernels (`gdn_conv_l2_multi`, `gdn_step_norm_multi`) that process verification windows without altering underlying recurrent states until acceptance is committed.

Similarly, GDN operations and elementwise post-ops have multi-token fused CUDA kernels optimized for persistent states and token batch processing.

For details, see [Gated Recurrence, GDN, Elementwise and Sampling](#6.4).

Sources:
- `include/strata/kernels/verify_kernels.hpp`
- `src/core/window_limits_test.cpp`

---

## 6.5 CPU Kernels (AVX2/AVX-512)

Strata makes extensive use of highly optimized CPU kernels to evaluate offloaded MoE experts with minimal latency. These kernels are carefully handcrafted and compiled with AVX2 and AVX-512 instruction sets based on runtime CPU feature checks `[include/strata/core/bw_dense_defaults.hpp:1-12]()`. They employ instructions like `vpdpbusd` for int8 multiply-accumulate and SIMD intrinsics for unpacking 2-bit quant codes across CPU worker pools.

---

## Diagram: CPU VNNI Expert Execution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space: CPU Expert Execution"
        M["Runtime CPU Feature Check"] --> N["Quantize Activation to Q8_0 act_quant_q8_1"]
        N --> O["Execute AVX-512 VNNI Dot Products s2_expert_vnni"]
        O --> P["Row-wise Accumulator Reduction ExpertScratch"]
    end

    subgraph "Code Entity Space"
        M --> Q["strata::kernels::cpu::CpuFeatures"]
        N --> R["strata::kernels::cpu::act_quant_q8_1"]
        O --> S["strata::kernels::cpu::s2_expert_vnni"]
        P --> T["strata::kernels::cpu::ExpertScratch"]
    end
```

**Figure 2**: CPU offload path for expert evaluation using AVX-512 VNNI instructions and aligned memory buffers.

For details, see [CPU Kernels (AVX2/AVX-512)](#6.5).

Sources:
- `include/strata/core/bw_dense_defaults.hpp`
- `src/core/window_limits_test.cpp`

---

## 6.6 Parity Tests and Verification Kernels

To ensure numerical correctness and bitwise parity between GPU and CPU kernel implementations, Strata employs a rigorous parity testing suite using specialized verification kernels `[src/kernels/cuda/verify_kernels.cu:1-15]()`. These kernels run on the speculative verify window with multiple tokens in parallel, comparing GPU outputs bitwise to scalar reference CPU computations. The verification utilities include various CUDA kernels optimized for checking fused-dense layers, MoE experts, attention, and other critical primitives `[include/strata/kernels/verify_kernels.hpp:60-90]()`.

For details, see [Parity Tests and Verification Kernels](#6.6).

Sources:
- `src/kernels/cuda/verify_kernels.cu`
- `include/strata/kernels/verify_kernels.hpp`

---

This parent-level overview summarizes the compute kernel subsystems of Strata. For technical details, algorithmic explanations, and low-level code analysis, consult the individual child pages linked above.

---

