<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 8 Attention Backends · fetched 2026-11-22 -->

# Attention Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/attention_backends.md](docs/design/attention_backends.md)
- [tests/test_attention_backend_registry.py](tests/test_attention_backend_registry.py)
- [tests/v1/attention/test_cpu_mla_backend.py](tests/v1/attention/test_cpu_mla_backend.py)
- [tests/v1/attention/test_mla_prefill_registry.py](tests/v1/attention/test_mla_prefill_registry.py)
- [tests/v1/attention/test_mla_prefill_selector.py](tests/v1/attention/test_mla_prefill_selector.py)
- [vllm/v1/attention/backends/mla/prefill/__init__.py](vllm/v1/attention/backends/mla/prefill/__init__.py)
- [vllm/v1/attention/backends/mla/prefill/aiter_flash_attn.py](vllm/v1/attention/backends/mla/prefill/aiter_flash_attn.py)
- [vllm/v1/attention/backends/mla/prefill/base.py](vllm/v1/attention/backends/mla/prefill/base.py)
- [vllm/v1/attention/backends/mla/prefill/cpu_sdpa.py](vllm/v1/attention/backends/mla/prefill/cpu_sdpa.py)
- [vllm/v1/attention/backends/mla/prefill/flash_attn.py](vllm/v1/attention/backends/mla/prefill/flash_attn.py)
- [vllm/v1/attention/backends/mla/prefill/flashinfer.py](vllm/v1/attention/backends/mla/prefill/flashinfer.py)
- [vllm/v1/attention/backends/mla/prefill/registry.py](vllm/v1/attention/backends/mla/prefill/registry.py)
- [vllm/v1/attention/backends/mla/prefill/selector.py](vllm/v1/attention/backends/mla/prefill/selector.py)
- [vllm/v1/attention/backends/mla/prefill/tokenspeed_mla.py](vllm/v1/attention/backends/mla/prefill/tokenspeed_mla.py)
- [vllm/v1/attention/backends/mla/prefill/trtllm_ragged.py](vllm/v1/attention/backends/mla/prefill/trtllm_ragged.py)
- [vllm/v1/attention/backends/mla/prefill/zen_cpu_sdpa.py](vllm/v1/attention/backends/mla/prefill/zen_cpu_sdpa.py)
- [vllm/v1/attention/backends/registry.py](vllm/v1/attention/backends/registry.py)
- [vllm/v1/attention/ops/merge_attn_states.py](vllm/v1/attention/ops/merge_attn_states.py)

</details>



## Purpose and Scope

Attention backends provide alternative implementations of attention for different hardware platforms, attention patterns, and model configurations. vLLM exposes backend names through `AttentionBackendEnum`; the registry maps many of those names to implementation classes, including standard attention, Multi-head Latent Attention (MLA), sparse attention, and platform-specific backends [vllm/v1/attention/backends/registry.py:34-165]().

This parent page connects backend selection, general-purpose implementations, specialized attention, and platform-specific optimizations. For details, see child pages:
- [Attention Backend Selection](#8.1)
- [FlashAttention, FlashInfer and FlexAttention](#8.2)
- [MLA and Specialized Attention](#8.3)
- [ROCm and Platform-Specific Attention](#8.4)

Sources: [vllm/v1/attention/backends/registry.py:34-165]()

---

## Architecture Overview

The registry associates backend identifiers such as `FLASH_ATTN`, `FLASHINFER`, `FLEX_ATTENTION`, `ROCM_ATTN`, and `HPC_ATTN` with implementation paths [vllm/v1/attention/backends/registry.py:34-165](). It also includes entries for specialized MLA and model-specific sparse backends.

At a high level, backend selection connects user configuration and model or platform needs to a backend implementation. Backend-specific metadata and execution details vary across hardware and attention types. For the selection process and `Attention` layer abstraction, see [Attention Backend Selection](#8.1).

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

The backend registry defines the available backend names and their default class paths; runtime registration can override a path [vllm/v1/attention/backends/registry.py:34-42](). Users can set a backend with `--attention-backend` or through `--attention-config.backend`; the two command-line forms are mutually exclusive [docs/design/attention_backends.md:8-33]().

When a backend is specified explicitly, it is validated against the configuration, and an incompatibility raises an error. When no backend is specified, vLLM tries backends in priority order and selects the first compatible one [docs/design/attention_backends.md:108-152](). For details, see [Attention Backend Selection](#8.1).

Sources: [vllm/v1/attention/backends/registry.py:34-42](), [docs/design/attention_backends.md:8-33](), [docs/design/attention_backends.md:108-152]()

---

## FlashAttention, FlashInfer and FlexAttention

The registry includes backend entries for FlashAttention, FlashInfer, Triton, FlexAttention, and composite Triton-based backends [vllm/v1/attention/backends/registry.py:44-53](), [vllm/v1/attention/backends/registry.py:71-78](). Composite routing for compatible multimodal-prefix configurations is supported on Hopper (`TRITON_FLASH_ATTN`) and Blackwell (`TRITON_FLASHINFER`) [docs/design/attention_backends.md:59-89]().

Backend compatibility and configuration options—including attention version selection and supported features—are handled in backend validation and configuration [docs/design/attention_backends.md:110-123](). For implementation and configuration details, see [FlashAttention, FlashInfer and FlexAttention](#8.2).

Sources: [vllm/v1/attention/backends/registry.py:44-53](), [vllm/v1/attention/backends/registry.py:71-78](), [docs/design/attention_backends.md:59-89](), [docs/design/attention_backends.md:110-123]()

---

## MLA and Specialized Attention

The registry includes MLA backends such as `FLASHMLA`, `FLASHINFER_MLA`, `TRITON_MLA`, and `CUTLASS_MLA`, as well as sparse MLA entries and model-specific DeepSeek backends [vllm/v1/attention/backends/registry.py:75-138](). The design documentation describes separate priority selection for standard attention and MLA, with additional preference rules for sparse MLA [docs/design/attention_backends.md:135-152]().

This family also includes specialized sparse-attention entries for models such as MiniMax M3 and Step5 [vllm/v1/attention/backends/registry.py:139-150](). The `KIMI_K3_KV_BALANCED_MLA` backend is a specific MLA decode backend for the Kimi K3 model [vllm/v1/attention/backends/registry.py:151-153](). For MLA, sparse attention, indexers, and hybrid metadata builders, see [MLA and Specialized Attention](#8.3).

Sources: [vllm/v1/attention/backends/registry.py:75-153](), [docs/design/attention_backends.md:135-152]()

---

## ROCm and Platform-Specific Attention

The registry lists ROCm backends including `ROCM_ATTN`, `ROCM_AITER_FA`, `ROCM_AITER_UNIFIED_ATTN`, and ROCm MLA variants [vllm/v1/attention/backends/registry.py:55-68](), [vllm/v1/attention/backends/registry.py:162-165](). The AITER unified backend provides its own metadata builder and declares supported cache, attention-type, and feature constraints [vllm/v1/attention/backends/rocm_aiter_unified_attn.py:50-150]().

The registry also includes CPU attention and CPU MLA backend identifiers [vllm/v1/attention/backends/registry.py:72-73](). For AITER, ROCm selection and optimizations, and CPU/XPU/TPU backends, see [ROCm and Platform-Specific Attention](#8.4).

Sources: [vllm/v1/attention/backends/registry.py:55-68](), [vllm/v1/attention/backends/registry.py:72-73](), [vllm/v1/attention/backends/registry.py:162-165](), [vllm/v1/attention/backends/rocm_aiter_unified_attn.py:50-150]()

---

## Backend Families at a Glance

| Concern | Registry examples | Details |
|---|---|---|
| Standard attention | `FLASH_ATTN`, `FLASHINFER`, `TRITON_ATTN`, `FLEX_ATTENTION` | See [FlashAttention, FlashInfer and FlexAttention](#8.2). [vllm/v1/attention/backends/registry.py:44-53](), [vllm/v1/attention/backends/registry.py:74-78]() |
| MLA and sparse attention | `FLASHMLA`, `FLASHINFER_MLA`, `TRITON_MLA`, `FLASHMLA_SPARSE_DSV4`, `KIMI_K3_KV_BALANCED_MLA` | See [MLA and Specialized Attention](#8.3). [vllm/v1/attention/backends/registry.py:79-153]() |
| ROCm | `ROCM_ATTN`, `ROCM_AITER_FA`, `ROCM_AITER_UNIFIED_ATTN` | See [ROCm and Platform-Specific Attention](#8.4). [vllm/v1/attention/backends/registry.py:55-68](), [vllm/v1/attention/backends/registry.py:162-165]() |
| CPU | `CPU`, `ZEN_CPU` (MLA prefill) | See [ROCm and Platform-Specific Attention](#8.4). [vllm/v1/attention/backends/mla/prefill/registry.py:62-66]() |

Sources: [vllm/v1/attention/backends/registry.py:34-165](), [vllm/v1/attention/backends/mla/prefill/registry.py:62-66]()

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

Sources: [vllm/v1/attention/backends/registry.py:55-68](), [vllm/v1/attention/backends/registry.py:162-165](), [vllm/v1/attention/backends/rocm_aiter_unified_attn.py:50-61]()

---

This page is an overview of attention backend families and their relationships. For selection behavior, backend implementation details, and platform-specific support, follow the child pages linked above.

Sources: [vllm/v1/attention/backends/registry.py:34-165](), [docs/design/attention_backends.md:8-152]()

---

