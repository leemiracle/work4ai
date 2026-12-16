<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 2 Core Attention Mechanisms · fetched 2026-11-17 -->

# Core Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_batch_attention.py](benchmarks/bench_batch_attention.py)
- [benchmarks/bench_mixed_attention.py](benchmarks/bench_mixed_attention.py)
- [csrc/batch_attention.cu](csrc/batch_attention.cu)
- [csrc/batch_attention_customize_config.jinja](csrc/batch_attention_customize_config.jinja)
- [csrc/batch_pod.cu](csrc/batch_pod.cu)
- [csrc/fmhaReduction.cu](csrc/fmhaReduction.cu)
- [csrc/pod.cu](csrc/pod.cu)
- [csrc/pod_customize_config.jinja](csrc/pod_customize_config.jinja)
- [csrc/pod_kernel_inst.jinja](csrc/pod_kernel_inst.jinja)
- [csrc/trtllm_fmha_kernel_launcher.cu](csrc/trtllm_fmha_kernel_launcher.cu)
- [docs/api/attention.rst](docs/api/attention.rst)
- [flashinfer/artifacts.py](flashinfer/artifacts.py)
- [flashinfer/attention/__init__.py](flashinfer/attention/__init__.py)
- [flashinfer/attention/_core.py](flashinfer/attention/_core.py)
- [flashinfer/decode.py](flashinfer/decode.py)
- [flashinfer/jit/attention/modules.py](flashinfer/jit/attention/modules.py)
- [flashinfer/jit/attention/variants.py](flashinfer/jit/attention/variants.py)
- [flashinfer/mla/_core.py](flashinfer/mla/_core.py)
- [flashinfer/pod.py](flashinfer/pod.py)
- [flashinfer/prefill.py](flashinfer/prefill.py)
- [flashinfer/sparse.py](flashinfer/sparse.py)
- [flashinfer/utils.py](flashinfer/utils.py)
- [include/flashinfer/attention/cascade.cuh](include/flashinfer/attention/cascade.cuh)
- [include/flashinfer/attention/decode.cuh](include/flashinfer/attention/decode.cuh)
- [include/flashinfer/attention/persistent.cuh](include/flashinfer/attention/persistent.cuh)
- [include/flashinfer/attention/pod.cuh](include/flashinfer/attention/pod.cuh)
- [include/flashinfer/attention/prefill.cuh](include/flashinfer/attention/prefill.cuh)
- [include/flashinfer/attention/scheduler.cuh](include/flashinfer/attention/scheduler.cuh)
- [include/flashinfer/attention/state.cuh](include/flashinfer/attention/state.cuh)
- [include/flashinfer/page.cuh](include/flashinfer/page.cuh)
- [include/flashinfer/trtllm/fmha/fmhaKernels.cuh](include/flashinfer/trtllm/fmha/fmhaKernels.cuh)
- [include/flashinfer/trtllm/fmha/fmhaRunner.cuh](include/flashinfer/trtllm/fmha/fmhaRunner.cuh)
- [include/flashinfer/trtllm/fmha/fmhaRunnerParams.h](include/flashinfer/trtllm/fmha/fmhaRunnerParams.h)
- [include/flashinfer/trtllm/fmha/kernelParams.h](include/flashinfer/trtllm/fmha/kernelParams.h)
- [include/flashinfer/utils.cuh](include/flashinfer/utils.cuh)
- [tests/attention/test_batch_attention.py](tests/attention/test_batch_attention.py)
- [tests/attention/test_batch_decode_kernels.py](tests/attention/test_batch_decode_kernels.py)
- [tests/attention/test_batch_prefill_kernels.py](tests/attention/test_batch_prefill_kernels.py)
- [tests/attention/test_bidirectional_ranges_attention.py](tests/attention/test_bidirectional_ranges_attention.py)
- [tests/attention/test_trtllm_gen_attention_decode.py](tests/attention/test_trtllm_gen_attention_decode.py)
- [tests/attention/test_trtllm_gen_attention_prefill.py](tests/attention/test_trtllm_gen_attention_prefill.py)
- [tests/attention/test_trtllm_gen_mla.py](tests/attention/test_trtllm_gen_mla.py)
- [tests/attention/test_workspace_size.py](tests/attention/test_workspace_size.py)
- [tests/utils/test_decorators.py](tests/utils/test_decorators.py)

</details>



## Purpose and Scope

This page provides a high-level overview of FlashInfer’s attention subsystem, the core component responsible for efficient transformer attention computation during LLM inference. It introduces the primary execution modes, memory management strategies, backend dispatch mechanisms, and advanced attention variants. 

As a parent page, this document outlines the architecture and delegates deep technical details, kernel optimizations, and specialized implementations to the following dedicated child pages:
- For KV-cache page structures, memory layouts (NHD/HND), and addressing schemes, see [Paged KV-Cache System](#2.1).
- For prefill and decode kernel execution patterns and optimizations, see [Prefill and Decode Operations](#2.2).
- To understand batch processing, sequence partitioning, and split-K algorithms, see [Batch Attention and Scheduling](#2.3).
- For recursive attention formulations and state merging, see [Cascade and Recursive Attention](#2.4).
- For compressed KV formats and Hopper/Blackwell/DeepSeek MLA kernels, see [Multi-Head Latent Attention (MLA)](#2.5).
- For block-sparse patterns, BSR implementations, and token-sparse utilities, see [Sparse and Block-Sparse Attention](#2.6).
- For mixed prefill-and-decode batching in a single kernel launch, see [POD Attention](#2.7).
- For recurrent Key-Driven Attention decode/prefill kernels on SM100/SM120, see [Key-Driven Attention (KDA)](#2.8).
- For the Python-authored task-scheduling framework and resource management, see [Prims-TS Attention Framework](#2.9).
- For the CAKE FMHA family, registry program selection, and fused QK-RoPE append backends, see [CAKE FMHA and DCP Attention Kernels](#2.10).

Sources: `[flashinfer/prefill.py:1-70]()`, `[flashinfer/decode.py:35-50]()`

---

## Execution Modes Overview

FlashInfer structures attention computation around the two primary phases of LLM inference: **Prefill** (processing prompt or context tokens in parallel) and **Decode** (generating tokens autoregressively one by one).

```mermaid
graph TB
    subgraph "Prefill Mode"
        PrefillInput["Query: [qo_len, num_qo_heads, head_dim]<br/>KV: Variable length sequences"]
        PrefillAPI["single_prefill_with_kv_cache() / BatchPrefillWithPagedKVCacheWrapper"]
        PrefillKernel["Prefill Kernels<br/>SinglePrefillWithKVCache<br/>BatchPrefill"]
        PrefillOutput["Output: [qo_len, num_qo_heads, head_dim]<br/>LSE log-sum-exp optional"]
        
        PrefillInput --> PrefillAPI
        PrefillAPI --> PrefillKernel
        PrefillKernel --> PrefillOutput
    end
    
    subgraph "Decode Mode"
        DecodeInput["Query: [num_qo_heads, head_dim]<br/>KV-Cache: Paged or Ragged"]
        DecodeAPI["single_decode_with_kv_cache() / BatchDecodeWithPagedKVCacheWrapper"]
        DecodeKernel["Decode Kernels<br/>SingleDecodeWithKVCache<br/>BatchDecode"]
        DecodeOutput["Output: [num_qo_heads, head_dim]<br/>LSE log-sum-exp optional"]
        
        DecodeInput --> DecodeAPI
        DecodeAPI --> DecodeKernel
        DecodeKernel --> DecodeOutput
    end
    
    Usage["LLM Inference Pipeline"]
    Usage --> PrefillInput
    Usage --> DecodeInput
    
    PrefillOutput -.->|"Append to KV-Cache"| DecodeInput
```

| Mode     | Query Shape                   | Use Case            | Performance Profile            |
|----------|------------------------------|---------------------|-------------------------------|
| Prefill  | `[qo_len, num_qo_heads, head_dim]` | Prompt/context processing | Compute-bound, full attention over context tokens |
| Decode   | `[num_qo_heads, head_dim]`   | Token generation     | Memory bandwidth-heavy, attends cached KV only   |

For details on the execution flow and kernel designs, see [Prefill and Decode Operations](#2.2).

Sources: `[flashinfer/prefill.py:1095-1293]`, `[flashinfer/decode.py:361-590]()`

---

## KV-Cache Memory Layouts

FlashInfer supports flexible memory layouts for KV caches to optimize bandwidth and alignment across hardware architectures and batching patterns.

```mermaid
graph TB
    subgraph "Paged KV-Cache"
        PagedStruct["paged_kv_t<DType, IdType><br/>(Defined in page.cuh)"]
        PageTable["Page Indices: indptr [batch_size+1], indices [num_pages]"]
        PageMemory["Physical Pages:<br/>[num_pages, page_size, num_heads, head_dim] - NHD layout<br/>or [num_pages, num_heads, page_size, head_dim] - HND layout"]
        PagedAPI["BatchPrefillWithPagedKVCacheWrapper / BatchDecodeWithPagedKVCacheWrapper"]
        
        PagedAPI --> PagedStruct
        PagedStruct --> PageTable
        PagedStruct --> PageMemory
    end
    
    subgraph "Ragged KV-Cache"
        RaggedStruct["Ragged Tensor Format"]
        RaggedIndptr["indptr: [batch_size+1], variable-length sequences"]
        RaggedMemory["Contiguous memory:<br/>[total_len, num_heads, head_dim]"]
        RaggedAPI["BatchPrefillWithRaggedKVCacheWrapper"]
        
        RaggedAPI --> RaggedStruct
        RaggedStruct --> RaggedIndptr
        RaggedStruct --> RaggedMemory
    end
    
    TensorLayout["QKVLayout Enum: kHND ↔ kNHD"]
    TensorLayout -.->|"controls strides"| PageMemory
    TensorLayout -.->|"controls strides"| RaggedMemory
```

- **Paged KV-Cache**: Uses the `paged_kv_t` data structure to manage non-contiguous virtual memory blocks (`pages`), mapping them via `indptr` and `indices` arrays `[include/flashinfer/page.cuh:37-60]()`.
- **Ragged KV-Cache**: Represents variable-length sequences stored in contiguous memory allocations bounded by segment index pointers (`indptr`) `[flashinfer/utils.py:206-210]()`.

For a comprehensive analysis of memory layouts, page indexing, and MLA cache variants, see [Paged KV-Cache System](#2.1).

Sources: `[include/flashinfer/page.cuh:37-120]`, `[flashinfer/utils.py:206-210]()`

---

## Backend Selection and Kernel Dispatch

FlashInfer integrates multiple high-performance backend engines—such as FlashAttention-2, FlashAttention-3, cuDNN, and TensorRT-LLM Gen—automatically dispatching the optimal implementation based on GPU compute capability, data type, and sequence characteristics.

```mermaid
graph TD
    UserAPI["User API call:<br/>single_prefill_with_kv_cache(), BatchDecodeWrapper.run()"]
    
    DetermineBackend["determine_attention_backend() (utils.py)"]
    
    BackendAuto{{"backend == 'auto'?"}}
    BackendSpecified["Use specified backend:<br/>fa2 / fa3 / cudnn / trtllm-gen"]
    
    CheckSM{{"GPU Architecture"}}
    CheckDtypes{{"Datatype & Head Dim Checks"}}
    
    FA3["FlashAttention-3<br/>SM90+ (Hopper)<br/>CUDA 12.4+"]
    FA2["FlashAttention-2<br/>SM75+ (Turing/Ampere/Ada)"]
    CUDNN["cuDNN SDPA<br/>SM80+ (Ampere+)<br/>CUDA 12.2+"]
    TRTLLM["TensorRT-LLM Gen<br/>SM100+ (Blackwell)<br/>CUDA 12.8+"]
    
    LoadModule["Load or build JIT module:<br/>gen_batch_prefill_module(), gen_batch_decode_module()"]
    
    KernelExec["Execute kernel:<br/>paged_run()/ragged_run()"]
    
    UserAPI --> DetermineBackend
    DetermineBackend --> BackendAuto
    BackendAuto -->|Yes| CheckSM
    BackendAuto -->|No| BackendSpecified
    
    CheckSM --> CheckDtypes
    CheckDtypes --> FA3
    CheckDtypes --> FA2
    CheckDtypes --> CUDNN
    CheckDtypes --> TRTLLM
    
    BackendSpecified --> LoadModule
    FA3 --> LoadModule
    FA2 --> LoadModule
    CUDNN --> LoadModule
    TRTLLM --> LoadModule
    
    LoadModule --> KernelExec
```

The automatic backend selection logic is centralized in `determine_attention_backend` `[flashinfer/utils.py:117-117]()`, supporting JIT compilation modules (`gen_batch_prefill_module`, `gen_batch_decode_module`) `[flashinfer/prefill.py:58-69]()`, `[flashinfer/decode.py:49-59]()` as well as precompiled cubin artifacts (`TllmGenFmhaKernel`) `[include/flashinfer/trtllm/fmha/fmhaKernels.cuh:80-143]()`.

Sources: `[flashinfer/prefill.py:58-69]`, `[flashinfer/decode.py:49-59]`, `[include/flashinfer/trtllm/fmha/fmhaKernels.cuh:80-143]()`

---

## Attention Variants and Features

Kernels in FlashInfer accept compile-time and runtime configurations via template parameters to support diverse model architectures and positional embeddings.

```mermaid
graph TB
    subgraph "Position Encoding Modes"
        PosEnum["PosEncodingMode Enum (utils.py)"]
        RoPE["kRoPELlama<br/>Rotary Positional Embeddings"]
        ALiBi["kALiBi<br/>Attention with Linear Biases"]
        NonePE["kNone<br/>No position encoding"]
        
        PosEnum --> RoPE
        PosEnum --> ALiBi
        PosEnum --> NonePE
    end
    
    subgraph "Mask Modes"
        MaskEnum["MaskMode Enum (utils.py)"]
        Causal["kCausal<br/>Causal triangular mask"]
        NonCausal["kNone<br/>No masking"]
        Custom["kCustom<br/>User-provided mask"]
        MultiItem["kMultiItemScoring<br/>Multi-item scoring mask"]
        
        MaskEnum --> Causal
        MaskEnum --> NonCausal
        MaskEnum --> Custom
        MaskEnum --> MultiItem
    end
    
    subgraph "Advanced Features"
        SlidingWindow["Sliding Window local attention<br/>controlled by window_left"]
        LogitsCap["Logits Soft Cap (tanh capping) for Gemini/Grok/Gemma-2"]
        CustomScale["Per-head scale factors<br/>default 1/sqrt(d_k) or custom"]
    end
    
    KernelTraits["Kernel Traits & AttentionVariant Template System"]
    
    PosEnum -.-> KernelTraits
    MaskEnum -.-> KernelTraits
    SlidingWindow -.-> KernelTraits
    LogitsCap -.-> KernelTraits
```

- **Positional Encodings**: `PosEncodingMode::ROPE_LLAMA` and `PosEncodingMode::ALIBI` `[flashinfer/utils.py:43-47]()`.
- **Masking Options**: Causal, non-causal, custom boolean masks, and multi-item scoring `[flashinfer/utils.py:49-54]()`.
- **Advanced Transformations**: Logits soft-capping and sliding window local attention `[include/flashinfer/attention/decode.cuh:62-101]()`.

For details on specialized subsystems such as Multi-Head Latent Attention (MLA), Block-Sparse attention, POD, and KDA, refer to sections [Multi-Head Latent Attention (MLA)](#2.5), [Sparse and Block-Sparse Attention](#2.6), [POD Attention](#2.7), and [Key-Driven Attention (KDA)](#2.8).

Sources: `[flashinfer/utils.py:43-60]`, `[include/flashinfer/attention/decode.cuh:62-101]()`

---

## Summary

FlashInfer provides a modular, high-performance attention system combining flexible memory layouts, automated multi-backend dispatch, and specialized attention variants. 

For complete technical specifications, consult the child pages:
- Paged KV-Cache: [Paged KV-Cache System](#2.1)
- Prefill & Decode: [Prefill and Decode Operations](#2.2)
- Batch & Scheduling: [Batch Attention and Scheduling](#2.3)
- Cascade Attention: [Cascade and Recursive Attention](#2.4)
- MLA: [Multi-Head Latent Attention (MLA)](#2.5)
- Sparse Attention: [Sparse and Block-Sparse Attention](#2.6)
- POD Attention: [POD Attention](#2.7)
- KDA: [Key-Driven Attention (KDA)](#2.8)
- Prims-TS Framework: [Prims-TS Attention Framework](#2.9)
- CAKE FMHA & DCP: [CAKE FMHA and DCP Attention Kernels](#2.10)

Sources: `[flashinfer/prefill.py:1-70]`, `[flashinfer/decode.py:35-59]()`

---

