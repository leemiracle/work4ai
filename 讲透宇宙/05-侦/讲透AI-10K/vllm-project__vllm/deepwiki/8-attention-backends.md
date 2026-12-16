<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 8 Attention Backends · fetched 2026-11-19 -->

# Attention Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/external_projects/vllm_flash_attn.cmake](cmake/external_projects/vllm_flash_attn.cmake)
- [docs/design/attention_backends.md](docs/design/attention_backends.md)
- [tests/compile/fullgraph/test_full_cudagraph.py](tests/compile/fullgraph/test_full_cudagraph.py)
- [tests/entrypoints/pooling/embed/test_online_long_text.py](tests/entrypoints/pooling/embed/test_online_long_text.py)
- [tests/kernels/attention/test_attention_selector.py](tests/kernels/attention/test_attention_selector.py)
- [tests/kernels/attention/test_flash_attn.py](tests/kernels/attention/test_flash_attn.py)
- [tests/kernels/attention/test_flash_attn_interface.py](tests/kernels/attention/test_flash_attn_interface.py)
- [tests/kernels/attention/test_triton_unified_attention.py](tests/kernels/attention/test_triton_unified_attention.py)
- [tests/kernels/conftest.py](tests/kernels/conftest.py)
- [tests/kernels/test_flex_attention.py](tests/kernels/test_flex_attention.py)
- [tests/models/multimodal/generation/test_mm_prefix_lm.py](tests/models/multimodal/generation/test_mm_prefix_lm.py)
- [tests/models/quantization/test_fp8.py](tests/models/quantization/test_fp8.py)
- [tests/models/quantization/test_per_token_kv_cache.py](tests/models/quantization/test_per_token_kv_cache.py)
- [tests/models/test_deepseek_v41_replay_start.py](tests/models/test_deepseek_v41_replay_start.py)
- [tests/quantization/test_per_token_kv_cache.py](tests/quantization/test_per_token_kv_cache.py)
- [tests/v1/attention/test_attention_backends.py](tests/v1/attention/test_attention_backends.py)
- [tests/v1/attention/test_mm_prefix.py](tests/v1/attention/test_mm_prefix.py)
- [tests/v1/attention/utils.py](tests/v1/attention/utils.py)
- [tests/v1/worker/test_attn_utils.py](tests/v1/worker/test_attn_utils.py)
- [tests/v1/worker/test_gpu_model_runner.py](tests/v1/worker/test_gpu_model_runner.py)
- [tests/v1/worker/test_kv_block_zeroer.py](tests/v1/worker/test_kv_block_zeroer.py)
- [tests/v1/worker/test_mrope_prompt_embeds.py](tests/v1/worker/test_mrope_prompt_embeds.py)
- [vllm/model_executor/layers/quantization/kv_cache.py](vllm/model_executor/layers/quantization/kv_cache.py)
- [vllm/v1/attention/backend.py](vllm/v1/attention/backend.py)
- [vllm/v1/attention/backends/fa_utils.py](vllm/v1/attention/backends/fa_utils.py)
- [vllm/v1/attention/backends/flash_attn.py](vllm/v1/attention/backends/flash_attn.py)
- [vllm/v1/attention/backends/flash_attn_diffkv.py](vllm/v1/attention/backends/flash_attn_diffkv.py)
- [vllm/v1/attention/backends/flashinfer.py](vllm/v1/attention/backends/flashinfer.py)
- [vllm/v1/attention/backends/flex_attention.py](vllm/v1/attention/backends/flex_attention.py)
- [vllm/v1/attention/backends/registry.py](vllm/v1/attention/backends/registry.py)
- [vllm/v1/attention/backends/triton_attn.py](vllm/v1/attention/backends/triton_attn.py)
- [vllm/v1/attention/backends/triton_flash_attn.py](vllm/v1/attention/backends/triton_flash_attn.py)
- [vllm/v1/attention/backends/utils.py](vllm/v1/attention/backends/utils.py)
- [vllm/v1/attention/ops/triton_attention_helpers.py](vllm/v1/attention/ops/triton_attention_helpers.py)
- [vllm/v1/attention/ops/triton_reshape_and_cache_flash.py](vllm/v1/attention/ops/triton_reshape_and_cache_flash.py)
- [vllm/v1/attention/ops/triton_unified_attention.py](vllm/v1/attention/ops/triton_unified_attention.py)
- [vllm/v1/attention/selector.py](vllm/v1/attention/selector.py)
- [vllm/v1/worker/gpu/attn_utils.py](vllm/v1/worker/gpu/attn_utils.py)
- [vllm/v1/worker/utils.py](vllm/v1/worker/utils.py)
- [vllm/vllm_flash_attn/flash_attn_interface.py](vllm/vllm_flash_attn/flash_attn_interface.py)

</details>



## Purpose and Scope

Attention backends provide alternative implementations of attention for different hardware platforms, attention patterns, and model configurations. vLLM exposes backend names through `AttentionBackendEnum`; the registry maps many of those names to implementation classes, including standard attention, MLA, sparse attention, and platform-specific backends [vllm/v1/attention/backends/registry.py:34-162]().

This parent page connects backend selection, general-purpose implementations, specialized attention, and platform-specific optimizations. For details, see [Attention Backend Selection](#8.1), [FlashAttention, FlashInfer and FlexAttention](#8.2), [MLA and Specialized Attention](#8.3), and [ROCm and Platform-Specific Attention](#8.4).

Sources: [vllm/v1/attention/backends/registry.py:34-162]()

---

## Architecture Overview

The registry associates backend identifiers such as `FLASH_ATTN`, `FLASHINFER`, `FLEX_ATTENTION`, `ROCM_ATTN`, and `CPU_ATTN` with implementation paths [vllm/v1/attention/backends/registry.py:34-162](). It also includes entries for specialized MLA and model-specific sparse backends.

At a high level, backend selection connects user configuration and model or platform needs to a backend implementation. Backend-specific metadata and execution details vary; for example, ROCm backends define metadata builders alongside their backend classes [vllm/v1/attention/backends/rocm_attn.py:48-73](). For the selection process and `Attention` layer abstraction, see [Attention Backend Selection](#8.1).

**Diagram: Attention subsystem concepts mapped to registry and implementation entities**

```mermaid
graph LR
    subgraph RegistrySpace
        A["AttentionBackendEnum"] --> B["FLASH_ATTN"]
        A --> C["FLASHINFER"]
        A --> D["FLEX_ATTENTION"]
        A --> E["ROCM_ATTN"]
    end
    subgraph ImplementationSpace
        B --> F["FlashAttentionBackend"]
        C --> G["FlashInferBackend"]
        D --> H["FlexAttentionBackend"]
        E --> I["RocmAttentionBackend"]
    end
```

Sources: [vllm/v1/attention/backends/registry.py:34-75](), [vllm/v1/attention/backends/rocm_attn.py:48-73]()

---

## Attention Backend Selection

The backend registry defines the available backend names and their default class paths; the enum documentation notes that runtime registration can override a path [vllm/v1/attention/backends/registry.py:34-42](). Users can set a backend with `--attention-backend` or through `--attention-config.backend`; the two command-line forms are mutually exclusive [docs/design/attention_backends.md:8-33]().

When a backend is specified explicitly, it is validated against the configuration, and an incompatibility raises an error. When no backend is specified, vLLM tries backends in priority order and selects the first compatible one [docs/design/attention_backends.md:108-152](). For details, see [Attention Backend Selection](#8.1).

Sources: [vllm/v1/attention/backends/registry.py:34-42](), [docs/design/attention_backends.md:8-33](), [docs/design/attention_backends.md:108-152]()

---

## FlashAttention, FlashInfer and FlexAttention

The registry includes backend entries for FlashAttention, FlashInfer, Triton, FlexAttention, and composite Triton-based backends [vllm/v1/attention/backends/registry.py:44-53](), [vllm/v1/attention/backends/registry.py:71-74](). Composite routing for compatible multimodal-prefix configurations is supported on Hopper (`TRITON_FLASH_ATTN`) and Blackwell (`TRITON_FLASHINFER`) [docs/design/attention_backends.md:59-89]().

Backend compatibility and configuration options—including attention version selection and supported features—are handled in backend validation and configuration [docs/design/attention_backends.md:110-123](). For implementation and configuration details, see [FlashAttention, FlashInfer and FlexAttention](#8.2).

Sources: [vllm/v1/attention/backends/registry.py:44-53](), [vllm/v1/attention/backends/registry.py:71-74](), [docs/design/attention_backends.md:59-89](), [docs/design/attention_backends.md:110-123]()

---

## MLA and Specialized Attention

The registry includes MLA backends such as `FLASHMLA`, `FLASHINFER_MLA`, `TRITON_MLA`, and `CUTLASS_MLA`, as well as sparse MLA entries and model-specific DeepSeek backends [vllm/v1/attention/backends/registry.py:75-134](). The design documentation describes separate priority selection for standard attention and MLA, with additional preference rules for sparse MLA [docs/design/attention_backends.md:135-152]().

This family also includes specialized sparse-attention entries for models such as MiniMax M3 and Step5 [vllm/v1/attention/backends/registry.py:135-146](). The `KIMI_K3_KV_BALANCED_MLA` backend is a specific MLA decode backend for the Kimi K3 model, designed for FP8 KV cache and uniform decode query lengths [vllm/models/kimi_k3/nvidia/kv_balanced_mla/backend.py:3-11](). For MLA, sparse attention, indexers, and hybrid metadata builders, see [MLA and Specialized Attention](#8.3).

Sources: [vllm/v1/attention/backends/registry.py:75-146](), [docs/design/attention_backends.md:135-152](), [vllm/models/kimi_k3/nvidia/kv_balanced_mla/backend.py:3-11]()

---

## ROCm and Platform-Specific Attention

The registry lists ROCm backends including `ROCM_ATTN`, `ROCM_AITER_FA`, `ROCM_AITER_UNIFIED_ATTN`, and ROCm MLA variants [vllm/v1/attention/backends/registry.py:55-68](). The ROCm attention implementation documents native paged-attention kernel constraints and a Triton path for supported block-size multiples [vllm/v1/attention/backends/rocm_attn.py:137-172](). The AITER unified backend provides its own metadata builder and declares supported cache, attention-type, and feature constraints [vllm/v1/attention/backends/rocm_aiter_unified_attn.py:50-150]().

The registry also includes CPU attention and CPU/AMX MLA backend identifiers [vllm/v1/attention/backends/registry.py:159-162](). For AITER, ROCm selection and optimizations, and CPU/XPU/TPU backends, see [ROCm and Platform-Specific Attention](#8.4).

Sources: [vllm/v1/attention/backends/registry.py:55-68](), [vllm/v1/attention/backends/registry.py:159-162](), [vllm/v1/attention/backends/rocm_attn.py:137-172](), [vllm/v1/attention/backends/rocm_aiter_unified_attn.py:50-150]()

---

## Backend Families at a Glance

| Concern | Registry examples | Details |
|---|---|---|
| Standard attention | `FLASH_ATTN`, `FLASHINFER`, `TRITON_ATTN`, `FLEX_ATTENTION` | See [FlashAttention, FlashInfer and FlexAttention](#8.2). [vllm/v1/attention/backends/registry.py:44-53](), [vllm/v1/attention/backends/registry.py:71-74]() |
| MLA and sparse attention | `FLASHMLA`, `FLASHINFER_MLA`, `TRITON_MLA`, `FLASHMLA_SPARSE_DSV4`, `KIMI_K3_KV_BALANCED_MLA` | See [MLA and Specialized Attention](#8.3). [vllm/v1/attention/backends/registry.py:75-134]() |
| ROCm | `ROCM_ATTN`, `ROCM_AITER_FA`, `ROCM_AITER_UNIFIED_ATTN` | See [ROCm and Platform-Specific Attention](#8.4). [vllm/v1/attention/backends/registry.py:55-68]() |
| CPU | `CPU_ATTN`, `CPU_MLA`, `AMX_MLA` | See [ROCm and Platform-Specific Attention](#8.4). [vllm/v1/attention/backends/registry.py:159-162]() |

Sources: [vllm/v1/attention/backends/registry.py:34-162]()

---

## Natural-Language Topics Mapped to Code Entities

**Diagram: Selection and configuration concepts mapped to code entities**

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        NL1["Choose_attention_backend"]
        NL2["Validate_explicit_backend"]
    end
    subgraph CodeEntitySpace
        NL1 --> CE1["AttentionBackendEnum"]
        NL2 --> CE2["AttentionBackend.validate_configuration"]
        CE1 --> CE3["FlashAttentionBackend"]
    end
```

Sources: [vllm/v1/attention/backends/registry.py:34-54](), [docs/design/attention_backends.md:110-152]()

**Diagram: Platform and specialized attention concepts mapped to code entities**

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        NL1["ROCm_paged_attention"]
        NL2["AITER_unified_attention"]
        NL3["Kimi_K3_KV_Balanced_MLA"]
    end
    subgraph CodeEntitySpace
        NL1 --> CE1["ROCM_ATTN"]
        CE1 --> CE2["RocmAttentionBackend"]
        CE2 --> CE3["RocmAttentionMetadataBuilder"]
        NL2 --> CE4["ROCM_AITER_UNIFIED_ATTN"]
        CE4 --> CE5["RocmAiterUnifiedAttentionBackend"]
        NL3 --> CE6["KIMI_K3_KV_BALANCED_MLA"]
        CE6 --> CE7["KimiK3KvBalancedMLABackend"]
    end
```

Sources: [vllm/v1/attention/backends/registry.py:55-68](), [vllm/v1/attention/backends/rocm_attn.py:73-73](), [vllm/v1/attention/backends/rocm_aiter_unified_attn.py:50-61](), [vllm/models/kimi_k3/nvidia/kv_balanced_mla/backend.py:85-87]()

---

This page is an overview of attention backend families and their relationships. For selection behavior, backend implementation details, and platform-specific support, follow the child pages linked above.

Sources: [vllm/v1/attention/backends/registry.py:34-162](), [docs/design/attention_backends.md:8-152]()

---

