<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 4 Model Implementations · fetched 2026-11-19 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layers/__init__.py](deepinfer/model_executor/layers/__init__.py)
- [deepinfer/model_executor/layers/linear.py](deepinfer/model_executor/layers/linear.py)

</details>



## Purpose and Scope

This section provides a high-level overview of the model architecture implementations within DeepInfer, focusing on the DeepSeek V4 family of models. DeepInfer organizes model code around a clean separation between parameter containers (which mirror HuggingFace weight layouts) and runtime adapters (which execute optimized operators and fused kernels, such as BF16 and FP8 GEMMs defined in `deepinfer/model_executor/layers/linear.py`) [deepinfer/model_executor/layers/linear.py:36-178]. 

For detailed technical breakdowns, see the following child pages:
- [DeepSeek Model and Decoder Layers](#4.1) — `deepseek.py`, `decoder_layer.py`, model loader, weight loading from HuggingFace, config parsing, parameter containers.
- [Attention: MLA, Sparse Indexing and SWA](#4.2) — `v4_modules/attn.py`, `mla_attn`, `index_attn` MQA candidate-block selection, attention_backend, rotary embeddings, compress.
- [MoE, MLP and Cross-Layer Modules](#4.3) — `moe.py`, `mlp.py`, `hc/mhc` modules, `cross_layer`, linear/layernorm/vocab embedding layers.
- [Engram Memory Subsystem](#4.4) — `engram.py`, builder, `engram_metadata`/parameters, engram token gathering kernels (ZOS).
- [Speculative Decoding: MTP and DFlash](#4.5) — `mtp`/`dflash` draft model, dflash kernels and copy, mtp varlen scheduling, `mtp_info_pool`, confidence rates.
- [Vision-Language Support](#4.6) — `deepseek_vl`, `vision_encoder` (`vit`, `mlp_projector`, `vl_aligner`), `deepinfer/ve` processors, multimodal tokens and VL input prep.

Sources:
- `deepinfer/model_executor/models/deepseek.py:59-149`
- `deepinfer/model_executor/models/decoder_layer.py:38-144`
- `deepinfer/model_executor/models/v4_modules/__init__.py:1-42`
- `deepinfer/model_executor/layers/linear.py:36-178`

---

## Model Architecture Overview

The core execution graph of DeepSeek models is anchored by `DeepseekModel`, which initializes the token embeddings, stacks multiple `DeepseekDecoderLayer` instances, manages hybrid chunking (`hc_enabled`), integrates Engram memory (`EngramRuntime`), and coordinates multi-token prediction via `DFlash` [deepinfer/model_executor/models/deepseek.py:59-116]. 

```mermaid
graph TD
    sub-title["Model Architecture and Code Entities"]
    Input[""Input Tokens / Multimodal Tensor""] --> Embed["VocabParallelEmbedding\ndeepinfer/model_executor/models/deepseek.py"]
    Embed --> Layers["ModuleList[DeepseekDecoderLayer]\ndeepinfer/model_executor/models/decoder_layer.py"]
    Layers --> EngramBlock["EngramRuntime / Engram\ndeepinfer/model_executor/models/v4_modules/engram.py"]
    Layers --> AttnBlock["V4Attention / DFlashAttention\ndeepinfer/model_executor/models/v4_modules/attn.py"]
    Layers --> MoeBlock["DeepseekMoE\ndeepinfer/model_executor/models/v4_modules/mlp.py"]
    Layers --> Head["MainPredictHeadHC / HCHead\ndeepinfer/model_executor/models/v4_modules/heads.py"]
    Head --> Output[""CausalLMForwardOutput""]
```
Sources:
- `deepinfer/model_executor/models/deepseek.py:59-149`
- `deepinfer/model_executor/models/decoder_layer.py:48-106`

---

## V4 Modules and Parameter-Runtime Separation

DeepSeek V4 modules are systematically partitioned into four distinct roles to maintain a clear boundary between parameter storage and kernel execution [deepinfer/model_executor/models/v4_modules/__init__.py:1-21]:
1. **Parameter containers**: Allocate parameters with names, shapes, and dtypes matching HuggingFace mapping targets without defining a `forward` method (`containers.py`, `mla_attn.py`, `moe.py`, `hc_blocks.py`, `engram_parameters.py`) [deepinfer/model_executor/models/v4_modules/__init__.py:6-9].
2. **Runtime adapters**: Wrap parameter containers and execute model computation (`attn.py`, `compress.py`, `mlp.py`, `hc.py`, `engram.py`) [deepinfer/model_executor/models/v4_modules/__init__.py:10-15].
3. **Tensor operators**: Stateless operations operating exclusively on tensors (`mhc_ops.py`, `yoco.py`, `hc_lazy.py`) [deepinfer/model_executor/models/v4_modules/__init__.py:16-17].
4. **Config-derived topology and metadata**: Validate structures and derive operational metadata (`cross_layer.py`, `engram_metadata.py`, `builder.py`) [deepinfer/model_executor/models/v4_modules/__init__.py:18-20].

```mermaid
graph LR
    sub-title["V4 Module Pairing Space"]
    Param["MLA Container\nmla_attn.py"] -->|Runtime Wrap| Runtime["V4Attention / DFlashAttention\nattn.py"]
    ParamMoE["MoE Container\nmoe.py"] -->|Runtime Wrap| RuntimeMoE["DeepseekMoE\nmlp.py"]
    ParamEngram["Engram Container\nengram_parameters.py"] -->|Runtime Wrap| RuntimeEngram["EngramRuntime\nengram.py"]
```
Sources:
- `deepinfer/model_executor/models/v4_modules/__init__.py:1-42`

---

## Decoder Layer Execution and Hybrid Chunking

Each `DeepseekDecoderLayer` coordinates attention and feed-forward operations while integrating hybrid chunking (`HCLayerMixin`), timers, and `CrossLayerRuntime` state propagation [deepinfer/model_executor/models/decoder_layer.py:48-106]. During decoding or prefill, layers interact with KV caches (`KVCache`) and input metadata (`InputMetadata`) to support features such as YOCO boundary compaction and DFlash intermediate feature storage [deepinfer/model_executor/models/decoder_layer.py:92-144].

For detailed information on decoder layers, see [DeepSeek Model and Decoder Layers](#4.1). For details on MoE and multi-layer shared topologies, see [MoE, MLP and Cross-Layer Modules](#4.3).

Sources:
- `deepinfer/model_executor/models/decoder_layer.py:48-144`

---

