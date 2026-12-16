<!-- source: DeepWiki mcp.deepwiki.com · repo alesha-pro/llm.asm · page 2 Shared Assembly Core · fetched 2026-12-07 -->

# Shared Assembly Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shared/constants.inc](shared/constants.inc)
- [shared/transformer.asm](shared/transformer.asm)

</details>



The `shared/` directory contains the foundational, zero-dependency x86-64 NASM assembly primitives that power all three execution phases of `alesha-pro/llm.asm`: Phase 1 (Linux Inference), Phase 2 (Bare-Metal OS), and Phase 3 (Training Engine). By stripping out any reliance on standard libraries (`libc`) or external runtime environments, the core library directly manages memory mapping, hardware intrinsics, AVX2 vectorization, multi-threading synchronization, and tensor transformations.

The orchestration of these shared components is anchored by constants defined in `shared/constants.inc` [shared/constants.inc:1-157]() and the top-level transformer model initialization loop in `shared/transformer.asm` [shared/transformer.asm:69-222]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Constants & Layout"] --> B["Transformer Pipeline"]
        B --> C["SIMD Math Operations"]
        B --> D["Quantized Matrix Multiply"]
        B --> E["Multithreaded Execution"]
        F["Text Tokenization"] --> B
    end
    subgraph "Code Entity Space"
        G["shared/constants.inc"] --> H["shared/transformer.asm"]
        H --> I["shared/math.asm"]
        H --> J["shared/matmul.asm"]
        H --> K["shared/threads.asm"]
        H --> L["shared/tokenizer.asm"]
    end
```
Sources: `shared/constants.inc:1-158`, `shared/transformer.asm:1-222`

---

## 2.1 SIMD Math Kernels

The SIMD math layer provides optimized AVX2 routines for neural network activation functions, normalization, and sampling. Central routines include `fast_expf_avx2`, `fast_sincosf`, `init_rope_freqs`, `rmsnorm_avx2`, `silu_mul_avx2`, `softmax`, `argmax`, and top-p sampling. These kernels heavily leverage AVX2 256-bit registers (`ymm0`-`ymm15`) to process multiple single-precision floating-point values concurrently without scalar fallback overhead.

For full details on implementation, polynomial approximations for exponential and trigonometric functions, and vector strip-mining strategies, see [SIMD Math Kernels](#2.1).

Sources: `shared/transformer.asm:30-36`

---

## 2.2 Quantized Matmul Engine

Quantized matrix multiplication is the primary performance bottleneck during LLM inference. The engine defined in `shared/matmul.asm` implements the Q8_0 row-split layout, where weights are quantized to 8-bit integers alongside FP32 or FP16 block scales. When `FAST_Q8` is enabled, the engine executes high-throughput INT8xINT8 AVX2 dot products coupled with efficient scale handling (`matmul_set_fp16`), dequantization, and `saxpy` operations.

For details on the block layout, register blocking, and execution paths, see [Quantized Matmul Engine](#2.2).

Sources: `shared/constants.inc:41-47`, `shared/transformer.asm:38-46`

---

## 2.3 Transformer Forward Pass

The complete Qwen3-0.6B transformer forward pass and model loader are implemented in `shared/transformer.asm`. It handles file parsing, memory mapping of the `.asmbin` container, scale mode discovery (`model_init`), and the 28-layer execution loop. Each layer sequences RMSNorm, Q/K/V projections, QK-Norm, NeoX RoPE application, Grouped-Query Attention (GQA), O-projection, and SwiGLU MLP blocks with residual connections.

For detailed breakdown of tensor layouts, GQA head interleaving, and KV-cache management, see [Transformer Forward Pass](#2.3).

Sources: `shared/constants.inc:41-71`, `shared/transformer.asm:1-222`

---

## 2.4 Threading & Syscalls

To scale across multiple CPU cores without operating system abstractions (or via raw Linux interfaces), the core provides both a bare-metal and Linux-compatible primitives layer. `shared/threads.asm` implements a spin-then-futex thread pool using Linux `clone()` and `SYS_futex` primitives for work dispatch. `shared/syscalls.asm` provides raw Linux syscall wrappers and string formatting utilities.

For deeper coverage of thread pool worker loops, atomic task queues, and bare-metal SMP spin-barriers, see [Threading & Syscalls](#2.4).

Sources: `shared/constants.inc:6-36`, `shared/transformer.asm:21-29`

---

## 2.5 BPE Tokenizer

Text processing relies on a pure assembly Byte-Pair Encoding (BPE) tokenizer implemented in `shared/tokenizer.asm`. It maps raw character streams to token IDs via `byte_to_tok`, utilizing a custom Fibonacci-hashed merge table (`HT_KEY`, `HT_RANK`, `FIB_MULT_64`) for $O(1)$-like collision-resistant hash lookups. It also handles chat template formatting for special tokens like `<|im_start|>` and `<|im_end|>`.

For details on vocabulary lookup tables, merge table sizing, and chat template encoding, see [BPE Tokenizer](#2.5).

Sources: `shared/constants.inc:72-96`

---

```mermaid
graph TD
    subgraph "Execution Context & Lifecycle"
        T["transformer_forward"] --> M["model_init"]
        M --> C["g_ctx Struct"]
        C --> B1["CTX_MMAP_BASE"]
        C --> B2["CTX_BUF_K_CACHE"]
    end
    subgraph "Sub-Component Integration"
        T --> Math["rmsnorm_avx2 / silu_mul_avx2"]
        T --> Mat["tp_matmul_q8_0"]
        T --> Attn["tp_gqa_attn"]
        T --> Tok["Tokenizer Lookups"]
    end
```
Sources: `shared/constants.inc:103-157`, `shared/transformer.asm:51-56`

---

