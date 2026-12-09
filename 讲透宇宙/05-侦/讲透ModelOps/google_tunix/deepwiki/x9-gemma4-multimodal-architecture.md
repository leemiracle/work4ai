<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Gemma4 Multimodal Architecture · fetched 2026-11-28 -->

# Gemma4 Multimodal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/models/cache_utils_test.py](tests/models/cache_utils_test.py)
- [tests/models/flash_attention_cache_test.py](tests/models/flash_attention_cache_test.py)
- [tests/models/gemma4/attention_test.py](tests/models/gemma4/attention_test.py)
- [tests/models/gemma4/gemma4_params_test.py](tests/models/gemma4/gemma4_params_test.py)
- [tests/models/gemma4/model_test.py](tests/models/gemma4/model_test.py)
- [tests/processors/audio_processor_test.py](tests/processors/audio_processor_test.py)
- [tests/processors/image_processor_test.py](tests/processors/image_processor_test.py)
- [tunix/models/cache_utils.py](tunix/models/cache_utils.py)
- [tunix/models/gemma4/attention.py](tunix/models/gemma4/attention.py)
- [tunix/models/gemma4/audio.py](tunix/models/gemma4/audio.py)
- [tunix/models/gemma4/config.py](tunix/models/gemma4/config.py)
- [tunix/models/gemma4/layers.py](tunix/models/gemma4/layers.py)
- [tunix/models/gemma4/model.py](tunix/models/gemma4/model.py)
- [tunix/models/gemma4/moe.py](tunix/models/gemma4/moe.py)
- [tunix/models/gemma4/params.py](tunix/models/gemma4/params.py)
- [tunix/models/gemma4/params_safetensors.py](tunix/models/gemma4/params_safetensors.py)
- [tunix/models/gemma4/sampling_example.ipynb](tunix/models/gemma4/sampling_example.ipynb)
- [tunix/models/gemma4/vision.py](tunix/models/gemma4/vision.py)
- [tunix/processors/audio_processor.py](tunix/processors/audio_processor.py)
- [tunix/processors/image_processor.py](tunix/processors/image_processor.py)
- [tunix/utils/sharding_utils.py](tunix/utils/sharding_utils.py)

</details>



## Purpose and Scope
This document details the technical implementation of the Gemma 4 multimodal architecture within the `tunix` framework (`tunix/models/gemma4/`). It covers model configuration, attention mechanisms, Mixture of Experts (MoE) layers, vision and audio encoders, and parameter loading utilities utilizing Flax NNX and JAX.

---

## 1. Configuration and Sharding Framework
The Gemma 4 architecture is governed by declarative dataclasses defined in `tunix/models/gemma4/config.py`. The `ModelConfig` class controls architectural hyperparameters, attention patterns, sequence chunking, and kv cache sharing ratios [tunix/models/gemma4/config.py:148-198]().

Key configuration options include:
- `num_layers`: Total depth of the transformer stack.
- `embed_dim`: Hidden embedding size of the model.
- `hidden_dim`: Feed-forward intermediate dimension.
- `attention_pattern`: A tuple of `AttentionType` elements (e.g., `AttentionType.LOCAL_SLIDING`, `AttentionType.GLOBAL`) dictating the attention type per layer [tunix/models/gemma4/config.py:164]().
- `frac_shared_layers`: Fraction of KV caches shared across layers to optimize memory consumption.

The `ShardingConfig` class specifies JAX `PartitionSpec` rules for tensor parallelism (`tp`) and Fully Sharded Data Parallel (`fsdp`) across model parameters and intermediate activations [tunix/models/gemma4/config.py:86-145]().

```mermaid
graph TD
    A["ModelConfig"] --> B["ShardingConfig"]
    A --> C["AttentionType Pattern"]
    B --> D["VisionShardingConfig"]
    B --> E["MoE Weight Partitions"]
```
*Sources: `tunix/models/gemma4/config.py:86-198`*

---

## 2. Model Topology, Attention, and Layers
The core transformer execution graph is implemented in `tunix/models/gemma4/model.py`. The top-level model is structured around `DecoderLayer`, which coordinates normalization, attention, dense feed-forward networks, and optional MoE layers [tunix/models/gemma4/model.py:138-231]().

### Decoder Layers and Feed-Forward Blocks
Each `DecoderLayer` applies pre-attention normalization (`RMSNorm`), multi-head or grouped-query attention (`Attention`), post-attention normalization, and feed-forward transformation (`FeedForward` or `MoERagged`) [tunix/models/gemma4/model.py:151-212](). 

The `FeedForward` module computes standard gated linear units (GELU) with optional checkpointing policies defined via `RematConfig` [tunix/models/gemma4/model.py:67-136]().

```mermaid
graph TD
    Input["Input Tensor (BTD)"] --> PreNorm["RMSNorm (pre_attention_norm)"]
    PreNorm --> Attn["Attention (Attention)"]
    Attn --> PostNorm["RMSNorm (post_attention_norm)"]
    PostNorm --> Residual["Residual Add"]
    Residual --> PreFfNorm["RMSNorm (pre_ffw_norm)"]
    PreFfNorm --> MLP["FeedForward / MoERagged"]
    MLP --> FinalNorm["RMSNorm (post_ffw_norm)"]
    FinalNorm --> Output["Decoder Layer Output"]
```
*Natural Language to Code Entity Space Mapping for Decoder Layer execution.*

*Sources: `tunix/models/gemma4/model.py:67-231`*

### Attention Mechanism and Pallas Splash Kernels
The `Attention` module in `tunix/models/gemma4/attention.py` handles multi-head attention, local sliding-window attention, and global attention variants with variable key sizes and KV head counts [tunix/models/gemma4/attention.py:133-194](). 

It integrates with TPU Pallas Splash Attention kernels (`splash_attention_kernel`) and memoized mask generators (`_get_local_mask`, `_get_causal_mask`) to optimize high-performance prefill and decode phases [tunix/models/gemma4/attention.py:55-72]().

```mermaid
graph TD
    Q["Query Tensor (BTNH)"] --> AttnOp["Attention Module (tunix/models/gemma4/attention.py)"]
    K["Key Tensor (BSKH)"] --> AttnOp
    V["Value Tensor (BSKH)"] --> AttnOp
    Mask["Memoized Mask (_get_local_mask / _get_causal_mask)"] --> AttnOp
    AttnOp --> Splash["Pallas Splash Kernel / Eager Attention"]
    Splash --> Output["Attention Output (BTD)"]
```
*Natural Language to Code Entity Space Mapping for Attention execution.*

*Sources: `tunix/models/gemma4/attention.py:55-194`*

### Mixture of Experts (MoE) Layers
When `enable_moe` is active, layers incorporate `MoERagged` from `tunix/models/gemma4/moe.py` [tunix/models/gemma4/model.py:180-198](). 
- `_expert_dispatch`: Groups and sorts tokens across experts based on routing choices [tunix/models/gemma4/moe.py:32-65]().
- `_expert_collect`: Recombines expert outputs back to original token ordering [tunix/models/gemma4/moe.py:68-78]().
- `MoERagged.block`: Executes ragged dot products over sparse expert weights using `jax.lax.ragged_dot` [tunix/models/gemma4/moe.py:80-206]().

*Sources: `tunix/models/gemma4/moe.py:32-206`, `tunix/models/gemma4/model.py:180-198`*

---

## 3. Vision and Audio Encoders and Processors
Multimodal inputs are processed via specialized encoders and processors:
- **Vision Encoder**: Configured via `VisionEncoderConfig` in `tunix/models/gemma4/vision.py` [tunix/models/gemma4/vision.py:75-110](). It handles patch embedding, multi-dimensional RoPE (`apply_multidimensional_rope`), factorized positional embeddings (`factorized_posemb`), and average pooling by positions (`avg_pool_by_positions`) [tunix/models/gemma4/vision.py:151-213]().
- **Vision Sharding**: Managed by `VisionShardingConfig`, defining sharding specs for patch kernels, attention projections, and feed-forward activations [tunix/models/gemma4/vision.py:27-66]().
- **Audio Encoder**: Located in `tunix/models/gemma4/audio.py`, integrated into multimodal instruction-tuned model configurations via `PreprocessedAudioInput` containers [tunix/models/gemma4/config.py:48-61]().

*Sources: `tunix/models/gemma4/vision.py:27-213`, `tunix/models/gemma4/config.py:33-61`*

---

## 4. Safetensors and Checkpoint Parameter Loading
Parameter loading is split between `params_safetensors.py` (for Hugging Face safetensors parsing) and `params.py` (for Orbax checkpoint restoration).

- `_get_key_and_transform_mapping`: Maps upstream torch parameter names and structures to Tunix NNX parameter paths, applying required transposition or reshaping rules for attention and feed-forward weights [tunix/models/gemma4/params_safetensors.py:27-160]().
- `create_model_from_checkpoint`: Restores raw Orbax/safetensors parameters, prunes multimodal parameters for text-only configurations (`_prune_to_model_keys`), validates expected shapes (`_validate_param_shapes`), and updates model state under an optional JAX mesh [tunix/models/gemma4/params.py:49-96]().

*Sources: `tunix/models/gemma4/params_safetensors.py:27-160`, `tunix/models/gemma4/params.py:49-189`*

---

