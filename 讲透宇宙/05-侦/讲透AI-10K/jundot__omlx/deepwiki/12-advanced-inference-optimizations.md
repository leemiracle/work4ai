<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 12 Advanced Inference Optimizations · fetched 2026-11-19 -->

# Advanced Inference Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/type_registry.py](omlx/cache/type_registry.py)
- [omlx/patches/specprefill.py](omlx/patches/specprefill.py)
- [omlx/patches/turboquant_attention.py](omlx/patches/turboquant_attention.py)
- [omlx/specprefill/draft.py](omlx/specprefill/draft.py)
- [omlx/specprefill/target.py](omlx/specprefill/target.py)
- [omlx/turboquant_kv.py](omlx/turboquant_kv.py)
- [tests/test_prefix_cache_dedup_backfill.py](tests/test_prefix_cache_dedup_backfill.py)
- [tests/test_prefix_cache_rotating_tip_strip.py](tests/test_prefix_cache_rotating_tip_strip.py)
- [tests/test_specprefill.py](tests/test_specprefill.py)
- [tests/test_specprefill_draft.py](tests/test_specprefill_draft.py)
- [tests/test_specprefill_target.py](tests/test_specprefill_target.py)
- [tests/test_turboquant.py](tests/test_turboquant.py)

</details>



The `oMLX` inference server implements advanced optimization techniques specifically engineered for Apple Silicon architecture. These optimizations target major performance bottlenecks: KV cache memory growth, redundant compute in sparse attention layers, high Time-To-First-Token (TTFT) on long contexts, sequential generation limits, and mixture-of-experts (MoE) bandwidth/compute constraints.

### Optimization Overview

| Optimization | Target Area | Primary Benefit | Child Page Reference |
| :--- | :--- | :--- | :--- |
| **TurboQuant KV Cache** | Memory & Quantization | 60–75% KV cache memory reduction via codebook quantization | See [TurboQuant KV Cache](#12.1) |
| **IndexCache & SpecPrefill** | Attention & Prefill | 20–40% throughput increase and reduced TTFT for long prompts | See [IndexCache and SpecPrefill](#12.2) |
| **DFlash Speculative Decoding** | Generation Speed | Block-diffusion speculative decoding engine | See [DFlash Speculative Decoding](#12.3) |
| **Multi-Token Prediction (MTP)** | Token Throughput | Native and VLM MTP head execution with fused kernels | See [MTP (Multi-Token Prediction)](#12.4) |
| **MoE Expert Offload & ANE Prefill** | Offload & Acceleration | Disk/CPU expert weight offloading and Apple Neural Engine prefill | See [MoE Expert Offload and ANE Prefill](#12.5) |

---

### 12.1 TurboQuant KV Cache

TurboQuant provides codebook-based vector quantization of KV cache entries in 3-bit and 4-bit modes using a specialized MSE codec with rotation [tests/test_turboquant.py:44-54](), [omlx/turboquant_kv.py:2-8](). It integrates into oMLX's continuous-batching scheduler via `BatchTurboQuantKVCache` [omlx/turboquant_kv.py:4-8]() and accelerates serving with fused SDPA kernels [omlx/patches/turboquant_attention.py:2-18]().

For details, see [TurboQuant KV Cache](#12.1).

Sources: [tests/test_turboquant.py:44-54](), [omlx/turboquant_kv.py:2-8](), [omlx/patches/turboquant_attention.py:2-18]()

---

### 12.2 IndexCache and SpecPrefill

To eliminate redundant work in sparse attention architectures, `IndexCache` skips redundant indexer computation in DeepSeek Sparse Attention (DSA) layers [omlx/patches/index_cache.py:2-11](). `SpecPrefill` provides attention-based sparse prefill using a draft model to score and select token chunks before target prefilling [omlx/patches/specprefill.py:2-22]().

For details, see [IndexCache and SpecPrefill](#12.2).

Sources: [omlx/patches/index_cache.py:2-11](), [omlx/patches/specprefill.py:2-22]()

---

### 12.3 DFlash Speculative Decoding

DFlash implements a block-diffusion speculative decoding engine that combines draft/verify loops, cache rollbacks, context-length fallback routing, and per-model configuration to accelerate token generation without sacrificing output quality.

For details, see [DFlash Speculative Decoding](#12.3).

Sources: [omlx/turboquant_kv.py:163-172]()

---

### 12.4 MTP (Multi-Token Prediction)

Multi-Token Prediction supports Native and Lightning MTP for Qwen3.5 and DeepSeek-V4 models, as well as VLM MTP for vision models [omlx/patches/turboquant_attention.py:28-42](). It coordinates the draft+verify cycle, batch generator patches, and prompt priming to drive token generation speedups.

For details, see [MTP (Multi-Token Prediction)](#12.4).

Sources: [omlx/patches/turboquant_attention.py:28-42]()

---

### 12.5 MoE Expert Offload and ANE Prefill

For memory-constrained environments, oMLX supports MoE expert weight offloading to disk or CPU, gate-up fusion, and Apple Neural Engine (ANE) prefill acceleration backed by a dedicated tuning subsystem.

For details, see [MoE Expert Offload and ANE Prefill](#12.5).

Sources: [omlx/turboquant_kv.py:2-8]()

---

### System Architecture Integration

The following diagram bridges natural language feature descriptions to concrete code entities within the oMLX codebase.

**Optimization to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        TQ["TurboQuant KV Cache"]
        IC["IndexCache (DSA)"]
        SP["SpecPrefill"]
        SD["DFlash Speculative Decoding"]
        MTP["Multi-Token Prediction"]
    end

    subgraph "Code Entity Space"
        TQ_CLASS["BatchTurboQuantKVCache"]
        TQ_KERNEL["_fused_mse_multirow_2pass1_kernel"]
        IC_PATCH["apply_index_cache"]
        SP_FUNC["select_chunks"]
        SP_ROPE["manual_rope"]
        DFLASH_ENGINE["DFlash Engine"]
        MTP_ATTN["scaled_dot_product_attention"]
    end

    TQ --> TQ_CLASS
    TQ_CLASS --> TQ_KERNEL
    IC --> IC_PATCH
    SP --> SP_FUNC
    SP_FUNC --> SP_ROPE
    SD --> DFLASH_ENGINE
    MTP --> MTP_ATTN
```
Sources: [omlx/turboquant_kv.py:163-172](), [omlx/patches/turboquant_attention.py:46-55](), [omlx/patches/index_cache.py:129-138](), [omlx/patches/specprefill.py:220-230](), [omlx/patches/specprefill.py:255-265]()

---

### Hardware Optimization Status

The engine detects hardware capabilities and model configurations to conditionally enable optimizations.

**Hardware and Feature Detection Flow**

```mermaid
graph LR
    subgraph "Hardware Detection"
        HW_DET["detect_hardware()"]
        SYSCTL["sysctl machdep.cpu.brand_string"]
    end

    subgraph "Optimization Status"
        MONITOR["MemoryMonitor"]
        VLM_WALK["_set_model_info_for_monitor"]
        TQ_AVAIL["turboquant_enabled()"]
    end
    
    HW_DET --> MONITOR
    MONITOR --> VLM_WALK
    VLM_WALK --> TQ_AVAIL
```
Sources: [tests/test_memory_monitor_vlm_config.py:110-120](), [omlx/turboquant_kv.py:42-43]()

---

