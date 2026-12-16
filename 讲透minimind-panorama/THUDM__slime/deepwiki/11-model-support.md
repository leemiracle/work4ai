<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 11 Model Support · fetched 2026-11-26 -->

# Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py](slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py)
- [slime/utils/reloadable_process_group.py](slime/utils/reloadable_process_group.py)
- [slime_plugins/models/glm5/glm5.py](slime_plugins/models/glm5/glm5.py)
- [slime_plugins/models/glm5/ops/indexer.py](slime_plugins/models/glm5/ops/indexer.py)
- [slime_plugins/models/hf_attention.py](slime_plugins/models/hf_attention.py)
- [slime_plugins/models/qwen3_5.py](slime_plugins/models/qwen3_5.py)
- [slime_plugins/models/qwen3_next.py](slime_plugins/models/qwen3_next.py)
- [tests/test_qwen3_linear_attention_cu_seqlens.py](tests/test_qwen3_linear_attention_cu_seqlens.py)
- [tests/test_reloadable_process_group_megatron_bindings.py](tests/test_reloadable_process_group_megatron_bindings.py)
- [tests/test_reloadable_process_group_world.py](tests/test_reloadable_process_group_world.py)

</details>



This wiki page serves as a high-level guide to supported model architectures, weight conversion bridges, and training examples within the `slime` framework. `slime` supports a wide range of state-of-the-art dense and Mixture of Experts (MoE) model families, providing robust integration with the Megatron training backend and SGLang rollout engines.

As a parent page, this section provides an architectural overview of model support. For detailed technical specifications, refer to the following child pages:
- **[Supported Model Architectures](#11.1)** — List supported model families and architecture features including GLM5 sparse MLA attention, Qwen3Next HF-wrapped hybrid attention, Qwen3.5 VLM, and the HF-wrapping approach for novel architectures
- **[Model Bridges (mbridge)](#11.2)** — Explain mbridge plugin system, AutoBridge, and model-specific bridge implementations; also covers the hf_to_megatron direct weight loading system
- **[Dense Model Examples](#11.3)** — Training examples for dense models with configuration scripts; also covers SFT cold-start training with base models and multi-node setups
- **[MoE Model Examples](#11.4)** — Training examples for Mixture of Experts models with EP configuration, including GLM-4.5/4.7/5 ultra-large models, Kimi-K2 and MiniMax-M2

---

## 11.1 Supported Model Architectures

The framework provides native and wrapped support for major open-source and specialized model families. Advanced architectural components such as Multi-Latent Attention (MLA), hybrid attention, and custom routing configurations are handled via custom Megatron specifications and HuggingFace wrapping techniques. For instance, hybrid attention specifications and state-space layers like `Qwen3NextGatedDeltaNet` [slime_plugins/models/qwen3_next.py:27-30]() and `Qwen3_5GatedDeltaNet` [slime_plugins/models/qwen3_5.py:31-36]() integrate linear attention backends with variable-length sequence support. Furthermore, custom attention modules inherit from `HuggingfaceAttention` to interface cleanly with Megatron's context parallelism and tensor parallelism frameworks [slime_plugins/models/hf_attention.py:40-45]().

For detailed architecture breakdowns, custom attention specifications, and novel model integration guides, see [Supported Model Architectures](#11.1).

Sources: [slime_plugins/models/qwen3_next.py:27-30](), [slime_plugins/models/qwen3_5.py:31-36](), [slime_plugins/models/hf_attention.py:40-45]()

---

## 11.2 Model Bridges (mbridge)

To bridge the gap between HuggingFace models used in rollout/inference and Megatron tensors used in training, `slime` implements a flexible model bridge (`mbridge`) plugin system. This system handles parameter remapping, custom specifications, and direct weight loading pipelines, such as converting `Qwen3.5` parameter blocks (including linear attention projections like `in_proj_qkv` and `in_proj_z`) between Megatron and HuggingFace formats [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34-39]().

For complete details on `AutoBridge`, model-specific bridge implementations, and bidirectional weight conversion pipelines, see [Model Bridges (mbridge)](#11.2).

Sources: [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34-39]()

---

## 11.3 Dense Model Examples

`slime` provides pre-configured training scripts and setup guides for various dense model scales. These scripts configure parallel strategies, sequence length, and optimization hyperparameters for standard transformer architectures, while leveraging robust distributed process management utilities like `register_default_process_group` [slime/utils/reloadable_process_group.py:34-41]() and `init_gloo_group` [slime/utils/distributed_utils.py:14-14]() to handle re-loadable actor world topologies.

For specific configuration scripts, SFT cold-start workflows, and multi-node dense training examples, see [Dense Model Examples](#11.3).

Sources: [slime/utils/reloadable_process_group.py:34-41](), [slime/utils/distributed_utils.py:14-14]()

---

## 11.4 MoE Model Examples

Mixture of Experts (MoE) models require specialized configuration parameters such as expert parallelism (EP), routed token dispatcher types, and layer-wise mixture frequencies. Advanced MoE and sparse architectures (such as `GLM5` sparse MLA with indexer functions [slime_plugins/models/glm5/glm5.py:39-50](), [slime_plugins/models/glm5/ops/indexer.py:127-138]()) rely on dedicated custom CUDA/Triton integration kernels to manage sparse activation, routing weights, and block-wise FP8 scaling.

For comprehensive MoE training examples, expert parallelism tuning, and ultra-large scale deployments (such as GLM-5 and Kimi-K2), see [MoE Model Examples](#11.4).

Sources: [slime_plugins/models/glm5/glm5.py:39-50](), [slime_plugins/models/glm5/ops/indexer.py:127-138]()

---

## Architecture and Code Mappings

The diagrams below bridge natural language architecture concepts to specific code entities across the model support subsystem.

Title: Model Architecture to Code Entity Space
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_MLA["Sparse Multi-Latent Attention"]
        NL_HYBRID["Hybrid Gated Delta Net"]
        NL_INDEXER["Indexer Top-K Function"]
        NL_RELOAD["Process Group Re-init"]
    end

    subgraph "Code_Entity_Space"
        CE_MLA_CLS["SparseMLA"]
        CE_GDN_CLS["Qwen3NextGatedDeltaNet"]
        CE_INDEXER_FN["IndexerFunction"]
        CE_RELOAD_REG["register_default_process_group"]
    end

    NL_MLA --> CE_MLA_CLS
    NL_HYBRID --> CE_GDN_CLS
    NL_INDEXER --> CE_INDEXER_FN
    NL_RELOAD --> CE_RELOAD_REG
```
Sources: [slime_plugins/models/glm5/glm5.py:31](), [slime_plugins/models/qwen3_next.py:27](), [slime_plugins/models/glm5/ops/indexer.py:127](), [slime/utils/reloadable_process_group.py:34]()

Title: Configuration and Specification to Code Entities
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_ATTN["HuggingFace Attention Base"]
        NL_CONV["Qwen3.5 HF Conversion"]
        NL_DIST["Gloo Group Initialization"]
    end

    subgraph "Code_Entity_Space"
        CE_ATTN_CLS["HuggingfaceAttention"]
        CE_CONV_FN["convert_qwen3_5_to_hf"]
        CE_GLOO_FN["init_gloo_group"]
    end

    NL_ATTN --> CE_ATTN_CLS
    NL_CONV --> CE_CONV_FN
    NL_DIST --> CE_GLOO_FN
```
Sources: [slime_plugins/models/hf_attention.py:40](), [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34](), [slime/utils/distributed_utils.py:14]()

---

