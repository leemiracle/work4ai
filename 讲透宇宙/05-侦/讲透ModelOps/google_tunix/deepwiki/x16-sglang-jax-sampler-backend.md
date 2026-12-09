<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page SGLang-JAX Sampler Backend · fetched 2026-11-28 -->

# SGLang-JAX Sampler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/generate/sglang_jax_lora_test.py](tests/generate/sglang_jax_lora_test.py)
- [tests/generate/sglang_jax_sampler_test.py](tests/generate/sglang_jax_sampler_test.py)
- [tunix/generate/sglang_jax_sampler.py](tunix/generate/sglang_jax_sampler.py)
- [tunix/models/llama3/mapping_sglang_jax.py](tunix/models/llama3/mapping_sglang_jax.py)
- [tunix/models/qwen2/mapping_sglang_jax.py](tunix/models/qwen2/mapping_sglang_jax.py)
- [tunix/rl/rollout/sglang_jax_rollout.py](tunix/rl/rollout/sglang_jax_rollout.py)

</details>



## Purpose and Scope
This page documents the `sglang_jax` sampler and rollout backend in Tunix. The `SglangJaxSampler` and `SglangJaxRollout` classes integrate the high-performance `sgl_jax` engine (`sgl_jax.srt.entrypoints.engine.Engine`) into JAX-native NNX model training and reinforcement learning workflows. This backend provides optimized KV cache allocation, chunked prefill, paged attention, and static LoRA support for distributed TPU execution.

Sources: `tunix/generate/sglang_jax_sampler.py:15-122()`, `tunix/rl/rollout/sglang_jax_rollout.py:28-72()`

---

## Core Components and Architecture

The SGLang-JAX integration consists of several core classes bridging Tunix RL loops with the `sgl_jax` engine:

*   `SglangJaxConfig`: A dataclass containing configuration options such as mesh topology, mapping configurations, memory fraction (`mem_fraction_static`), LoRA settings, and padding specifications [tunix/generate/sglang_jax_sampler.py:59-92()].
*   `SglangJaxSampler`: Subclass of `base_sampler.BaseSampler` that wraps an NNX transformer model and tokenizer, initializing the `Engine` and handling in-memory weight synchronization via `update_params()` [tunix/generate/sglang_jax_sampler.py:93-176()].
*   `SglangJaxRollout`: Subclass of `base_rollout.BaseRollout` used in RL pipelines to run prompt generation and compute token log-probabilities [tunix/rl/rollout/sglang_jax_rollout.py:28-133()].

```mermaid
graph TD
    SR["SglangJaxRollout"] --> SS["SglangJaxSampler"]
    SS --> ENG["Engine"]
    SS --> MC["MappingConfig"]
    SS --> TA["TokenizerAdapter"]
    SS --> MR["_model_runner"]
```
*Figure 1: Component hierarchy bridging high-level rollout abstractions to underlying `sgl_jax` engine primitives.*

Sources: `tunix/generate/sglang_jax_sampler.py:59-176()`, `tunix/rl/rollout/sglang_jax_rollout.py:28-133()`

---

## Model Key Mappings and Tensor Transpositions

To synchronize weights between the Tunix trainer model and the SGLang-JAX execution runtime, tensor name mappings and transposition rules are defined per model architecture (e.g., Llama3 and Qwen2). These mappings translate Tunix internal parameter paths to HuggingFace / SGLang-JAX paths along with tensor sharding specifications over the JAX mesh (`SGLANG_JAX_TP_AXIS_NAME`).

### Key Mapping Example (Llama3 & Qwen2)
| Tunix Source Path | SGLang-JAX Target Path | Sharding Spec |
| :--- | :--- | :--- |
| `lm_head.w` | `lm_head.embedding` | `(None, SGLANG_JAX_TP_AXIS_NAME)` |
| `embedder.input_embedding` | `model.embed_tokens.embedding` | `(SGLANG_JAX_TP_AXIS_NAME, None)` |
| `layers.*.attn.q_proj.w` | `model.layers.*.self_attn.q_proj.weight` | `(None, SGLANG_JAX_TP_AXIS_NAME, None)` |
| `layers.*.mlp.gate_proj.kernel` | `model.layers.*.mlp.gate_proj.weight` | `(None, SGLANG_JAX_TP_AXIS_NAME)` |

Sources: `tunix/models/llama3/mapping_sglang_jax.py:14-58()`, `tunix/models/qwen2/mapping_sglang_jax.py:14-70()`

---

## LoRA Support and Dynamic Weight Updates

SGLang-JAX supports static LoRA adapters via `update_hf_key_mappings_with_lora` and specialized buffer mappings (`A_buffer`, `B_buffer`). When `enable_static_lora` is enabled, target module paths are dynamically rewritten to insert `.base_layer.` where applicable, and LoRA rank/scaling buffers are synchronized.

```python
# Example of key transformation when static LoRA is enabled
# 'model.layers.*.mlp.gate_proj.weight' -> 'model.layers.*.mlp.gate_proj.base_layer.weight'
```

### LoRA Key Mappings
*   `layers.*.mlp.gate_proj.kernel_lora_a` $\rightarrow$ `model.layers.*.mlp.gate_proj.A_buffer` [tunix/models/llama3/mapping_sglang_jax.py:64-67()]
*   `layers.*.mlp.gate_proj.kernel_lora_b` $\rightarrow$ `model.layers.*.mlp.gate_proj.B_buffer` [tunix/models/llama3/mapping_sglang_jax.py:68-71()]
*   `layers.*.attn.q_proj.w_lora_a` $\rightarrow$ `model.layers.*.self_attn.q_proj.A_buffer` [tunix/models/llama3/mapping_sglang_jax.py:88-91()]
*   `layers.*.attn.q_proj.w_lora_b` $\rightarrow$ `model.layers.*.self_attn.q_proj.B_buffer` [tunix/models/llama3/mapping_sglang_jax.py:92-95()]

Sources: `tunix/generate/sglang_jax_sampler.py:37-56()`, `tunix/models/llama3/mapping_sglang_jax.py:61-120()`

---

## Weight Synchronization Dataflow

Weight synchronization from the training loop to the SGLang-JAX inference sampler occurs in-memory via `SglangJaxSampler.update_params()`.

```mermaid
graph TD
    TS["updated_weights"] --> US["SglangJaxSampler.update_params"]
    US --> TSM["utils.transfer_state_with_mappings"]
    TSM --> RSP["reshard.reshard_pytree"]
    RSP --> MRL["_model_runner.model_state_leaves"]
```
*Figure 2: Dataflow diagram for in-memory weight synchronization between trainer weights and SGLang-JAX sampler states.*

Sources: `tunix/generate/sglang_jax_sampler.py:143-169()`, `tunix/rl/rollout/sglang_jax_rollout.py:115-121()`

---

## Testing and Verification

The SGLang-JAX backend is validated through dedicated test suites covering generation fidelity, parameter mapping correctness, and dynamic LoRA weight transfer:

*   `tests/generate/sglang_jax_sampler_test.py`: Validates model loading, sampling outputs against vanilla samplers, and embedding weight equality [tests/generate/sglang_jax_sampler_test.py:35-176()].
*   `tests/generate/sglang_jax_lora_test.py`: Verifies `update_params()` for LoRA buffers, confirming correct transposition and tensor value propagation into `sampler.transformer_state` [tests/generate/sglang_jax_lora_test.py:40-201()].

Sources: `tests/generate/sglang_jax_sampler_test.py:35-176()`, `tests/generate/sglang_jax_lora_test.py:40-201()`

---

