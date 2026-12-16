<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 8 Python API Reference · fetched 2026-11-17 -->

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_mm_bf16_fp8.py](benchmarks/bench_mm_bf16_fp8.py)
- [docs/api/gemm.rst](docs/api/gemm.rst)
- [flashinfer/__init__.py](flashinfer/__init__.py)
- [flashinfer/aot.py](flashinfer/aot.py)
- [flashinfer/comm/nvshmem.py](flashinfer/comm/nvshmem.py)
- [flashinfer/comm/nvshmem_allreduce.py](flashinfer/comm/nvshmem_allreduce.py)
- [flashinfer/gemm/__init__.py](flashinfer/gemm/__init__.py)
- [flashinfer/gemm/gemm_bf16_fp8.py](flashinfer/gemm/gemm_bf16_fp8.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100_utils.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100_utils.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm90.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm90.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_splitk_reduce.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_splitk_reduce.py)
- [flashinfer/gemm/w8a16_fp8_dispatch.py](flashinfer/gemm/w8a16_fp8_dispatch.py)
- [flashinfer/jit/__init__.py](flashinfer/jit/__init__.py)
- [flashinfer/jit/attention/__init__.py](flashinfer/jit/attention/__init__.py)
- [flashinfer/jit/core.py](flashinfer/jit/core.py)
- [flashinfer/jit/cpp_ext.py](flashinfer/jit/cpp_ext.py)
- [flashinfer/jit/env.py](flashinfer/jit/env.py)
- [flashinfer/jit/fused_moe.py](flashinfer/jit/fused_moe.py)
- [flashinfer/jit/gemm/__init__.py](flashinfer/jit/gemm/__init__.py)
- [flashinfer/jit/gemm/core.py](flashinfer/jit/gemm/core.py)
- [flashinfer/jit/moe_utils.py](flashinfer/jit/moe_utils.py)
- [flashinfer/trace/templates/gemm.py](flashinfer/trace/templates/gemm.py)
- [tests/trace/example.py](tests/trace/example.py)

</details>



FlashInfer provides a comprehensive Python API designed for high-performance large language model (LLM) inference. This page offers a high-level overview of FlashInfer's Python APIs, outlining the major functional areas and linking to more detailed child pages specific to each domain.

---

## Package Structure and Organization

FlashInfer's Python package is modularized to reflect the core operational domains for LLM inference kernels and utilities. High-level PyTorch bindings interface with highly optimized CUDA kernels, orchestrated through JIT compilation or prebuilt artifacts.

```mermaid
graph TB
    subgraph "flashinfer Package"
        Decode["decode.py"]
        Prefill["prefill.py"]
        Cascade["cascade.py"]
        MLA["mla.py"]
        POD["pod.py"]
        KDA["kda_decode.py"]

        Gemm["gemm"]
        FusedMoE["fused_moe"]
        MoE_EP["moe_ep"]

        Sampling["sampling.py"]
        Rope["rope.py"]
        Norm["norm.py"]
        Quantization["quantization"]
        Page["page.py"]
        Comm["comm"]

        JIT["jit"]
    end

    subgraph "Functional Domains"
        AttentionOps["Attention APIs"]
        MatrixOps["Matrix APIs"]
        SamplingOps["Sampling APIs"]
        UtilityOps["Utility APIs"]
    end

    Decode --> AttentionOps
    Prefill --> AttentionOps
    Cascade --> AttentionOps
    MLA --> AttentionOps
    POD --> AttentionOps
    KDA --> AttentionOps

    Gemm --> MatrixOps
    FusedMoE --> MatrixOps
    MoE_EP --> MatrixOps

    Sampling --> SamplingOps

    Rope --> UtilityOps
    Norm --> UtilityOps
    Quantization --> UtilityOps
    Page --> UtilityOps
    Comm --> UtilityOps

    JIT -.-> AttentionOps
    JIT -.-> MatrixOps
    JIT -.-> SamplingOps
    JIT -.-> UtilityOps
```

*Sources: [flashinfer/__init__.py:25-150](), [flashinfer/jit/__init__.py:1-120]()*

---

## API Categories Overview

### Attention API

FlashInfer offers a rich set of attention APIs to cover various LLM attention workflows, from single-inference operations to complex batched and cascade models.

- **Single-Request APIs:** Lightweight entry points for single sequence or token evaluations, e.g., `single_prefill_with_kv_cache()` and `single_decode_with_kv_cache()` which handle masked attention with KV caching [flashinfer/__init__.py:71-89]().
- **Batch Wrappers:** Classes encapsulating batch prefill and decode with paged KV cache, workload balancing, and resource planning such as `BatchPrefillWithPagedKVCacheWrapper` and `BatchDecodeWithPagedKVCacheWrapper` [flashinfer/__init__.py:32-73]().
- **Cascade Attention:** Support for multi-level KV state sharing with shared-prefix merges via `MultiLevelCascadeAttentionWrapper` [flashinfer/__init__.py:43-54]().
- **Model-Specific Attention:** Includes Multi-Head Latent Attention (MLA), Prefill-Optimized Decode (POD) for mixed workloads, and Key-Driven Attention (KDA) for SM100/SM120 hardware [flashinfer/__init__.py:55-93]().
- **Integration with cuDNN SDPA and XQA kernels:** These backends are supported transparently, allowing users to select or auto-select based on hardware capabilities [flashinfer/__init__.py:87]().

For detailed API references and usage guidance, see the child page: [Attention API](#8.1).

*Sources: [flashinfer/__init__.py:32-90](), [flashinfer/jit/attention/__init__.py:1-53]() *

### GEMM and Mixture-of-Experts (MoE) API

FlashInfer provides a broad suite of matrix operations, from classical GEMM variants to fused MoE kernels with advanced routing logic:

- **GEMM operations:** Support for bf16, fp8, fp4 data types with special backends including CUTLASS, cuDNN, TensorRT-LLM, and CuTe DSL [flashinfer/gemm/__init__.py:1-112]().
- **Fused MoE:** Unified APIs for fused routing and expert execution, including CUTLASS-fused MoE, TRT-LLM MoE variants, and B12x wrappers [flashinfer/__init__.py:135-149]().
- **Grouped GEMM:** APIs like `SegmentGEMMWrapper` manage GEMM computations over variable-length segment batches [flashinfer/gemm/__init__.py:1]().
- **MoE Expert-Parallelism:** The `flashinfer.moe_ep` module offers NCCL-EP and NIXL-EP backend dispatch and expert combination for multi-GPU execution [flashinfer/__init__.py:110-140]().

For full details on APIs, methods, and runtime options, refer to: [GEMM and MoE API](#8.2) and [MoE Expert Parallelism API](#8.5).

*Sources: [flashinfer/gemm/__init__.py:1-158](), [flashinfer/__init__.py:135-149]() *

### Sampling API

The sampling module covers probabilistic token selection paradigms crucial for LLM generation pipelines:

- **Top-K, Top-P, Min-P Sampling:** Functions implementing common sampling heuristics [flashinfer/__init__.py:62-64]().
- **Softmax and Sampling from Probability Distributions:** Core numerical operations for stochastic token selection [flashinfer/cake_sampling.py:1-30]().
- **Speculative Sampling:** Chain speculation API supporting accelerated multi-round decoding.
- **LogitsPipe:** A kernel pipeline abstraction for decomposition and manipulation of logits streams.

For details on sampling algorithms and functions, see the child page: [Sampling API](#8.3).

*Sources: [flashinfer/__init__.py:62-64](), [flashinfer/cake_sampling.py:1-50]() *

### Utility API

Utility functions wrap support operations needed for efficient and correct LLM inference:

- **Rotary Position Embeddings (RoPE)**: APIs for applying and customizing RoPE transformations [flashinfer/quantization/fp4_quantization.py:105-115]().
- **Normalization:** RMSNorm, LayerNorm, fused quantized normalization kernels [flashinfer/__init__.py:26-31]().
- **Quantization Utilities:** Conversion between FP8, FP4, and other numeric formats with block scaling [flashinfer/__init__.py:94-125]().
- **KV Cache Management:** Page and ragged KV cache management utilities [flashinfer/__init__.py:94-113]().
- **Communication Primitives:** Multi-GPU communication via AllReduce, AllToAll abstractions, and NCCL/NVSHMEM backends [flashinfer/jit/__init__.py:81-92]().
- **Green Context and Parallel Attention:** Utilities for SM partitioning and ring/ulysses context parallelism.
- **API Logging and Env Collection:** Diagnostic tools for environment introspection and API usage logging [flashinfer/jit/core.py:56-78]().

Refer to the detailed: [Utility API](#8.4) page for more information.

*Sources: [flashinfer/__init__.py:94-149](), [flashinfer/jit/__init__.py:81-92]() *

### Experimental APIs and Training Backends

FlashInfer also provides experimental namespaces (`flashinfer.experimental`) for cutting-edge models and hardware features (such as Blackwell/Rubin features, b12x, sm110 GQA decode, and deepseek variants) [flashinfer/jit/core.py:100-180](), as well as training-oriented deterministic and non-deterministic backends (`flashinfer/experimental/cake/*_det_train` and `*_nondet_train`) supporting GQA, GDN, KDA KCP, and dense GEMM optimizations [flashinfer/aot.py:70-150]().

Refer to the detailed child pages:
- [Experimental APIs](#8.6)
- [Training Backends (det/nondet)](#8.7)

---

## Common API Patterns and Best Practices

### Single-Function vs. Batch Wrapper APIs

FlashInfer often offers both single-invocation functions and batch wrappers:

- **Single-invocation Functions** operate on a single request with fixed inputs. They are simpler but less efficient for throughput.
- **Batch Wrappers** manage more complex workflows allowing plans for work scheduling, temporary buffer allocation, and efficient batched kernel execution.

Typically batch wrappers separate:
- `plan(...)`: Establishes resource requirements and kernel dispatch planning.
- `run(...)`: Actual kernel execution using pre-planned resources.

Examples include:
- `single_prefill_with_kv_cache()` and `single_decode_with_kv_cache()` vs.
- `BatchPrefillWithPagedKVCacheWrapper` and `BatchDecodeWithPagedKVCacheWrapper` [flashinfer/__init__.py:32-73]().

*Sources: [flashinfer/__init__.py:32-89]() *

### Workspace Buffer Management

Batch wrappers commonly require a workspace buffer (e.g. for split-K reduction in matrix multiply). This buffer is passed explicitly, allowing user control of memory [flashinfer/gemm/gemm_bf16_fp8.py:35-41]().

FlashInfer defines workspace requirement queries for operations to manage allocation safely.

*Sources: [flashinfer/gemm/gemm_bf16_fp8.py:35-41]() *

---

## Backend Selection Overview

FlashInfer supports multiple kernel backends automatically selectable according to hardware, data types, and operational scenarios [flashinfer/jit/core.py:140-197]().

```mermaid
flowchart TD
    API_Call["API Call"] --> BackendParam{"Backend Param"}
    BackendParam -->|Auto| AutoSelect["determine_backend"]
    BackendParam -->|Explicit| BackendChoice["Use Specified Backend"]

    AutoSelect --> SM100_Check{"GPU SM100+?"}
    SM100_Check -->|Yes| TRTLLM["TensorRT-LLM backend"]
    SM100_Check -->|No| SM90_Check{"GPU SM90+?"}
    SM90_Check -->|Yes| FP8_Check{"FP8 dtype?"}
    FP8_Check -->|Yes| XQA["XQA / CUTLASS backend"]
    FP8_Check -->|No| FA3["FlashAttention-3 backend"]
    SM90_Check -->|No| FA2["FlashAttention-2 backend"]

    BackendChoice --> TRTLLM
    BackendChoice --> FA3
    BackendChoice --> FA2
    BackendChoice --> CUDNN["cuDNN SDPA backend"]
```

**Details:**

- **TensorRT-LLM** is preferred on Blackwell and SM120 GPUs, leveraging pre-compiled or JIT-loaded cubins for maximum throughput [flashinfer/jit/fused_moe.py:40-45]().
- **FlashAttention-3** targets Hopper GPUs with efficient FP16/FP32 attention [flashinfer/jit/fused_moe.py:165-175]().
- **FlashAttention-2** supports broader architectures starting from SM75 [flashinfer/jit/core.py:155-175]().
- **XQA/CUTLASS** is used when FP8 datatypes are involved, especially on SM90+ GPUs [flashinfer/jit/fused_moe.py:165-175]().
- **cuDNN SDPA** backend offers a stable, vendor-accelerated alternative usable on many devices [flashinfer/__init__.py:87]().

*Sources: [flashinfer/jit/core.py:155-197](), [flashinfer/jit/fused_moe.py:40-175]() *

---

## JIT Compilation and Artifact Loading

FlashInfer’s Python API integrates tightly with a Just-In-Time (JIT) compilation system:

- **JIT Specs:** Kernel configurations are encoded as `JitSpec` objects which define source files, nvcc flags, and build configurations [flashinfer/jit/core.py:45-69]().
- **Ninja Build:** `JitSpec` triggers a Ninja build that compiles CUDA kernels specialized for runtime parameters [flashinfer/jit/cpp_ext.py:1-35]().
- **Dynamic Loading:** Compiled libraries are dynamically loaded via `ctypes` or TVM FFI. This allows kernel specialization on-the-fly [flashinfer/jit/core.py:25-30]().
- **Prebuilt Cubins:** For some backends (TRT-LLM, cuDNN), precompiled cubins can be downloaded automatically from repositories configured by environment variables [flashinfer/jit/env.py:93-135]().
- **Version and Compatibility Checks:** The system verifies CUDA version compatibility and package version alignment to ensure correctness [flashinfer/jit/env.py:79-91]().

End-users typically interact only with the exposed high-level API, while the JIT backend handles compilation and dispatch transparently [flashinfer/jit/core.py:2-100]().

*Sources: [flashinfer/jit/core.py:2-100](), [flashinfer/jit/env.py:79-135]() *

---

## Summary

This page offers a high-level overview of the major Python APIs exposed by FlashInfer. Detailed subpages cover:

- **[Attention API](#8.1)**
- **[GEMM and MoE API](#8.2)**
- **[Sampling API](#8.3)**
- **[Utility API](#8.4)**
- **[MoE Expert Parallelism API](#8.5)**
- **[Experimental APIs](#8.6)**
- **[Training Backends (det/nondet)](#8.7)**

Together, these provide comprehensive functionality for high-throughput LLM inference with optimal GPU utilization and flexible hardware support.

---

# Diagrams Bridging Natural Language Space to Code Entity Space

## Diagram 1: Attention System APIs to Code Entities

```mermaid
flowchart TB
    NL_Attention["Natural Language: Attention System"]
    Prefill["flashinfer.prefill.single_prefill_with_kv_cache"]
    Decode["flashinfer.decode.single_decode_with_kv_cache"]
    BatchPrefill["flashinfer.prefill.BatchPrefillWithPagedKVCacheWrapper"]
    BatchDecode["flashinfer.decode.BatchDecodeWithPagedKVCacheWrapper"]
    Cascade["flashinfer.cascade.MultiLevelCascadeAttentionWrapper"]
    MLA["flashinfer.mla.BatchMLAPagedAttentionWrapper"]
    POD["flashinfer.pod.PODWithPagedKVCacheWrapper"]
    KDA["flashinfer.kda_decode.recurrent_kda"]

    NL_Attention -->|Prefill| Prefill
    NL_Attention -->|Decode| Decode
    NL_Attention -->|Batch Prefill| BatchPrefill
    NL_Attention -->|Batch Decode| BatchDecode
    NL_Attention -->|Cascade| Cascade
    NL_Attention -->|MLA| MLA
    NL_Attention -->|POD| POD
    NL_Attention -->|KDA| KDA
```

*Sources: [flashinfer/__init__.py:32-90](), [flashinfer/prefill.py:1-20]() *

## Diagram 2: GEMM/MoE Operations and JIT Compilation Components

```mermaid
flowchart TB
    NL_GEMM["Natural Language: GEMM and MoE Operations"]
    GemmAPI["flashinfer.gemm"]
    FusedMoEAPI["flashinfer.fused_moe"]
    MoEEPAPI["flashinfer.moe_ep"]
    JITHelper["flashinfer.jit.core.JitSpec"]
    JITBuild["flashinfer.jit.cpp_ext.generate_ninja_build_for_op"]
    CubinRepo["flashinfer.jit.env.FLASHINFER_CUBIN_DIR"]
    LoadLib["flashinfer.jit.cubin_loader"]

    NL_GEMM --> GemmAPI
    NL_GEMM --> FusedMoEAPI
    NL_GEMM --> MoEEPAPI
    GemmAPI --> JITHelper
    FusedMoEAPI --> JITHelper
    MoEEPAPI --> JITHelper
    JITHelper --> JITBuild
    JITBuild --> LoadLib
    CubinRepo --> LoadLib
```

*Sources: [flashinfer/gemm/__init__.py:1-20](), [flashinfer/jit/core.py:25-35](), [flashinfer/jit/env.py:100-136]() *

---

