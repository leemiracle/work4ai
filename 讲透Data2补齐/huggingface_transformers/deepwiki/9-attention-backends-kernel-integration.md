<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 9 Attention Backends & Kernel Integration · fetched 2026-11-22 -->

# Attention Backends & Kernel Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page introduces two related extension points: model-level attention backend dispatch and optional kernel substitutions for model operations. The attention interface selects an implementation for an attention layer; hub kernels can replace selected module forwards or functions with implementations loaded through the kernels integration.
Sources: [src/transformers/integrations/hub_kernels.py:107-125]()

For details, see the child pages:
- [Flash Attention, SDPA & FlexAttention](#9.1) — attention implementations, the `ALL_ATTENTION_FUNCTIONS` registry, and paged variants.
- [Hub Kernels & Custom Kernel Loading](#9.2) — `hub_kernels.py`, `@use_kernel_forward_from_hub`, kernel configuration, and hardware integrations.

---

## Pluggable Attention Architecture

The `transformers` library provides a pluggable attention system that allows models to select from various optimized attention implementations. Model code can import `ALL_ATTENTION_FUNCTIONS` alongside its own attention implementation, separating model-specific projections and inputs from the selected attention backend. For example, the GPT-NeoX model utilizes this registry.
Sources: [src/transformers/models/gpt_neox/modeling_gpt_neox.py:25-26]()

The `sdpa_attention_forward` function, part of the SDPA integration, handles concerns such as grouped-query attention, causal behavior, and paged-cache updates before calling into the specific attention implementation.
Sources: [src/transformers/integrations/sdpa_attention.py:84-128]()

Flash Attention support includes compatibility metadata for multiple versions, devices, and kernel fallback repositories, managed by `modeling_flash_attention_utils.py`. For implementation selection and backend-specific behavior, see [Flash Attention, SDPA & FlexAttention](#9.1).
Sources: [src/transformers/modeling_flash_attention_utils.py:64-94]()

### Attention Dispatch: Concepts to Code Entities

```mermaid
flowchart LR
    Model["Model attention layer"]
    Registry["ALL_ATTENTION_FUNCTIONS"]
    SDPA["sdpa_attention_forward"]
    Flash["flash_attention_forward"]
    Compatibility["FLASH_ATTENTION_COMPATIBILITY_MATRIX"]
    Model --> Registry
    Registry --> SDPA
    Registry --> Flash
    Flash --> Compatibility
```
Sources: [src/transformers/models/gpt_neox/modeling_gpt_neox.py:25-26]()[src/transformers/integrations/sdpa_attention.py:84-96]()[src/transformers/integrations/hub_kernels.py:40-40]()[src/transformers/modeling_flash_attention_utils.py:64-100]()

---

## Hub-Loaded Custom Kernels

The hub-kernel integration provides mechanisms to dynamically load and use optimized kernels from the Hugging Face Hub. This is exposed through wrappers like `use_kernel_forward_from_hub` and `use_kernelized_func`. If hub kernels are disabled via the `USE_HUB_KERNELS` environment variable, these wrappers will issue a warning and return a no-op decorator, effectively bypassing the kernel integration.
Sources: [src/transformers/integrations/hub_kernels.py:62-63]()[src/transformers/integrations/hub_kernels.py:107-125]()

The default kernel mapping is built lazily, meaning that importing the `transformers` library does not immediately construct kernel repositories. Instead, repository setup is deferred until kernel usage is explicitly requested.
Sources: [src/transformers/integrations/hub_kernels.py:139-145]()

Models can apply this extension point to selected modules. For instance, the GPT-OSS model decorates its `GptOssRMSNorm` with `@use_kernel_forward_from_hub("RMSNorm")` and `GptOssMLP` with `@use_kernel_forward_from_hub("MegaBlocksMoeMLP")` to leverage optimized kernel implementations for these components.
Sources: [src/transformers/models/gpt_oss/modeling_gpt_oss.py:46-47]()[src/transformers/models/gpt_oss/modeling_gpt_oss.py:132-139]() For details on configuration, kernel loading, and hardware-specific integrations, see [Hub Kernels & Custom Kernel Loading](#9.2).

### Hub Kernel Integration: Concepts to Code Entities

```mermaid
flowchart LR
    Model["GPT-OSS model code"]
    RMS["GptOssRMSNorm"]
    MLP["GptOssMLP"]
    Decorator["@use_kernel_forward_from_hub"]
    Wrapper["use_kernel_forward_from_hub"]
    Env["USE_HUB_KERNELS"]
    Mapping["_build_kernel_mapping"]
    Repository["LayerRepository"]
    Model --> RMS
    Model --> MLP
    RMS --> Decorator
    MLP --> Decorator
    Decorator --> Wrapper
    Env --> Wrapper
    Wrapper --> Mapping
    Mapping --> Repository
```
Sources: [src/transformers/models/gpt_oss/modeling_gpt_oss.py:46-47]()[src/transformers/models/gpt_oss/modeling_gpt_oss.py:132-139]()[src/transformers/integrations/hub_kernels.py:62-63]()[src/transformers/integrations/hub_kernels.py:83-95]()[src/transformers/integrations/hub_kernels.py:107-115]()[src/transformers/integrations/hub_kernels.py:139-153]()

---

## Further Reading

- [Flash Attention, SDPA & FlexAttention](#9.1)
- [Hub Kernels & Custom Kernel Loading](#9.2)

---

