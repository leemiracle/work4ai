<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · extra page Model Implementations and Layer Modules · fetched 2026-11-19 -->

# Model Implementations and Layer Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/backends/cuda/attention/__init__.py](lmdeploy/pytorch/backends/cuda/attention/__init__.py)
- [lmdeploy/pytorch/backends/cuda/attention/mla.py](lmdeploy/pytorch/backends/cuda/attention/mla.py)
- [lmdeploy/pytorch/backends/cuda/attention/sparse_mla.py](lmdeploy/pytorch/backends/cuda/attention/sparse_mla.py)
- [lmdeploy/pytorch/backends/cuda/comm/symm_mem_allgather.py](lmdeploy/pytorch/backends/cuda/comm/symm_mem_allgather.py)
- [lmdeploy/pytorch/backends/cuda/moe/blocked_fp8.py](lmdeploy/pytorch/backends/cuda/moe/blocked_fp8.py)
- [lmdeploy/pytorch/backends/cuda/moe/default.py](lmdeploy/pytorch/backends/cuda/moe/default.py)
- [lmdeploy/pytorch/backends/cuda/nsa.py](lmdeploy/pytorch/backends/cuda/nsa.py)
- [lmdeploy/pytorch/backends/cuda/token_dispatcher.py](lmdeploy/pytorch/backends/cuda/token_dispatcher.py)
- [lmdeploy/pytorch/backends/default/embedding.py](lmdeploy/pytorch/backends/default/embedding.py)
- [lmdeploy/pytorch/backends/default/token_dispatcher.py](lmdeploy/pytorch/backends/default/token_dispatcher.py)
- [lmdeploy/pytorch/backends/dlinfer/moe.py](lmdeploy/pytorch/backends/dlinfer/moe.py)
- [lmdeploy/pytorch/backends/embedding.py](lmdeploy/pytorch/backends/embedding.py)
- [lmdeploy/pytorch/backends/moe.py](lmdeploy/pytorch/backends/moe.py)
- [lmdeploy/pytorch/backends/nsa.py](lmdeploy/pytorch/backends/nsa.py)
- [lmdeploy/pytorch/backends/token_dispatcher.py](lmdeploy/pytorch/backends/token_dispatcher.py)
- [lmdeploy/pytorch/configurations/deepseek_v2.py](lmdeploy/pytorch/configurations/deepseek_v2.py)
- [lmdeploy/pytorch/configurations/deepseek_v32.py](lmdeploy/pytorch/configurations/deepseek_v32.py)
- [lmdeploy/pytorch/configurations/glm4.py](lmdeploy/pytorch/configurations/glm4.py)
- [lmdeploy/pytorch/configurations/glm4_1v.py](lmdeploy/pytorch/configurations/glm4_1v.py)
- [lmdeploy/pytorch/configurations/glm_moe_dsa.py](lmdeploy/pytorch/configurations/glm_moe_dsa.py)
- [lmdeploy/pytorch/configurations/internvl3_hf.py](lmdeploy/pytorch/configurations/internvl3_hf.py)
- [lmdeploy/pytorch/kernels/cuda/activation.py](lmdeploy/pytorch/kernels/cuda/activation.py)
- [lmdeploy/pytorch/kernels/cuda/symm_mem_allgather.py](lmdeploy/pytorch/kernels/cuda/symm_mem_allgather.py)
- [lmdeploy/pytorch/kernels/cuda/tilelang_sparse_mla.py](lmdeploy/pytorch/kernels/cuda/tilelang_sparse_mla.py)
- [lmdeploy/pytorch/kernels/dlinfer/fused_moe.py](lmdeploy/pytorch/kernels/dlinfer/fused_moe.py)
- [lmdeploy/pytorch/models/chatglm2.py](lmdeploy/pytorch/models/chatglm2.py)
- [lmdeploy/pytorch/models/deepseek.py](lmdeploy/pytorch/models/deepseek.py)
- [lmdeploy/pytorch/models/deepseek_mtp.py](lmdeploy/pytorch/models/deepseek_mtp.py)
- [lmdeploy/pytorch/models/deepseek_v2.py](lmdeploy/pytorch/models/deepseek_v2.py)
- [lmdeploy/pytorch/models/deepseek_v32.py](lmdeploy/pytorch/models/deepseek_v32.py)
- [lmdeploy/pytorch/models/deepseek_v32_mtp.py](lmdeploy/pytorch/models/deepseek_v32_mtp.py)
- [lmdeploy/pytorch/models/glm4_moe.py](lmdeploy/pytorch/models/glm4_moe.py)
- [lmdeploy/pytorch/models/glm4_moe_mtp.py](lmdeploy/pytorch/models/glm4_moe_mtp.py)
- [lmdeploy/pytorch/models/glm_moe_dsa.py](lmdeploy/pytorch/models/glm_moe_dsa.py)
- [lmdeploy/pytorch/models/glm_moe_dsa_mtp.py](lmdeploy/pytorch/models/glm_moe_dsa_mtp.py)
- [lmdeploy/pytorch/models/internlm2.py](lmdeploy/pytorch/models/internlm2.py)
- [lmdeploy/pytorch/models/internvl.py](lmdeploy/pytorch/models/internvl.py)
- [lmdeploy/pytorch/models/internvl3_hf.py](lmdeploy/pytorch/models/internvl3_hf.py)
- [lmdeploy/pytorch/models/llama.py](lmdeploy/pytorch/models/llama.py)
- [lmdeploy/pytorch/models/mistral.py](lmdeploy/pytorch/models/mistral.py)
- [lmdeploy/pytorch/models/mixtral.py](lmdeploy/pytorch/models/mixtral.py)
- [lmdeploy/pytorch/models/patch.py](lmdeploy/pytorch/models/patch.py)
- [lmdeploy/pytorch/models/phi3.py](lmdeploy/pytorch/models/phi3.py)
- [lmdeploy/pytorch/models/qwen2.py](lmdeploy/pytorch/models/qwen2.py)
- [lmdeploy/pytorch/models/qwen2_moe.py](lmdeploy/pytorch/models/qwen2_moe.py)
- [lmdeploy/pytorch/models/qwen3.py](lmdeploy/pytorch/models/qwen3.py)
- [lmdeploy/pytorch/models/qwen3_moe.py](lmdeploy/pytorch/models/qwen3_moe.py)
- [lmdeploy/pytorch/models/utils/model.py](lmdeploy/pytorch/models/utils/model.py)
- [lmdeploy/pytorch/nn/embedding.py](lmdeploy/pytorch/nn/embedding.py)
- [lmdeploy/pytorch/nn/linear/__init__.py](lmdeploy/pytorch/nn/linear/__init__.py)
- [lmdeploy/pytorch/nn/moe/__init__.py](lmdeploy/pytorch/nn/moe/__init__.py)
- [lmdeploy/pytorch/nn/moe/blocked_fp8.py](lmdeploy/pytorch/nn/moe/blocked_fp8.py)
- [lmdeploy/pytorch/nn/moe/default.py](lmdeploy/pytorch/nn/moe/default.py)
- [lmdeploy/pytorch/nn/norm.py](lmdeploy/pytorch/nn/norm.py)
- [lmdeploy/pytorch/nn/nsa.py](lmdeploy/pytorch/nn/nsa.py)
- [lmdeploy/pytorch/nn/utils.py](lmdeploy/pytorch/nn/utils.py)
- [lmdeploy/vl/model/internvl3_hf.py](lmdeploy/vl/model/internvl3_hf.py)
- [tests/pytorch/config/test_fp8_quant_scope.py](tests/pytorch/config/test_fp8_quant_scope.py)
- [tests/pytorch/config/test_hf_overrides.py](tests/pytorch/config/test_hf_overrides.py)
- [tests/pytorch/kernel/test_mla_attention.py](tests/pytorch/kernel/test_mla_attention.py)
- [tests/pytorch/nn/test_embedding.py](tests/pytorch/nn/test_embedding.py)
- [tests/pytorch/nn/test_moe_deepep.py](tests/pytorch/nn/test_moe_deepep.py)
- [tests/pytorch/nn/test_nsa.py](tests/pytorch/nn/test_nsa.py)
- [tests/pytorch/test_internvl_lora.py](tests/pytorch/test_internvl_lora.py)

</details>



This page details the model implementations and neural network layer modules within LMDeploy's PyTorch engine, focusing on how various LLM architectures are adapted and optimized. It covers the `lmdeploy/pytorch/models` directory, the `module_map` patching mechanism, configuration builders, and the core `lmdeploy/pytorch/nn` layer modules.

## Model Implementations (`lmdeploy/pytorch/models`)

The `lmdeploy/pytorch/models` directory contains optimized implementations of various large language models (LLMs) and vision-language models (VLMs). These implementations often override or extend HuggingFace Transformers modules to integrate LMDeploy's performance optimizations, such as custom attention mechanisms, fused operations, and quantization support.

### Llama
The Llama model implementation (`lmdeploy/pytorch/models/llama.py`[]) provides optimized versions of `LlamaAttention`, `LlamaMLP`, and `LlamaDecoderLayer`.

- **`LlamaAttention`** [`lmdeploy/pytorch/models/llama.py:24-67`]()
  - Uses `build_qkv_proj` for packed QKV projections, supporting tensor parallelism and quantization.
  - Integrates `ApplyRotaryEmb` for rotary position embeddings.
  - Employs `Attention` for the core attention mechanism.
  - Uses `build_o_proj` for the output projection.
- **`LlamaMLP`** [`lmdeploy/pytorch/models/llama.py:112-140`]()
  - Implements the feed-forward network with `build_gateup_linear` for fused gate and up projections.
  - Uses `SiluAndMul` for activation.
  - Employs `build_down_linear` for the down projection.
- **`LlamaDecoderLayer`** [`lmdeploy/pytorch/models/llama.py:149-180`]()
  - Combines `LlamaAttention` and `LlamaMLP`.
  - Includes `RMSNorm` for pre- and post-attention normalization.

Sources:
- `lmdeploy/pytorch/models/llama.py`

### Qwen3 and Qwen3-MoE
The Qwen3 and Qwen3-MoE models are implemented with specialized attention and MLP modules to leverage LMDeploy's optimizations.

- **`Qwen3Attention`** [`lmdeploy/pytorch/models/qwen3.py:20-76`]()
  - Similar to Llama, uses `build_qkv_proj` for packed QKV.
  - Applies `ApplyRotaryEmb` and `Attention`.
  - Features `RMSNorm` for query and key normalization, which is specific to Qwen3.
  - Uses `build_o_proj` for the output.
- **`Qwen3MLP`** [`lmdeploy/pytorch/models/qwen3.py:125-160`]()
  - Implements the MLP with `build_gateup_linear` and `build_down_linear`.
  - Uses `SiluAndMul` activation.
- **`Qwen3MoeAttention`** [`lmdeploy/pytorch/models/qwen3_moe.py:23-93`]()
  - Extends `Qwen3Attention` with specific handling for MoE models, including `q_norm` and `k_norm` for query and key normalization.
- **`Qwen3MoeMLP`** [`lmdeploy/pytorch/models/qwen3_moe.py:142-183`]()
  - Similar to `Qwen3MLP` but designed for MoE layers.
- **`Qwen3MoeSparseMoeBlock`** [`lmdeploy/pytorch/models/qwen3_moe.py:192-199`]()
  - The core MoE block, which routes tokens to experts. It uses `build_fused_moe` for efficient expert execution and `SoftmaxTopK` for routing.

Sources:
- `lmdeploy/pytorch/models/qwen3.py`
- `lmdeploy/pytorch/models/qwen3_moe.py`

### DeepSeek V2/V3.2/V4
DeepSeek models, especially those with MoE and DSA (Dynamic Sparse Attention) mechanisms, have highly specialized implementations.

- **`DeepseekV2Attention`**, **`DeepseekV2MLP`**, **`DeepseekV2MoE`**, **`DeepseekV2DecoderLayer`**, **`DeepseekV2Model`**, **`DeepseekV2ForCausalLM`** [`lmdeploy/pytorch/models/deepseek_v2.py:31-38`]()
  - These classes provide the foundational structure for DeepSeek V2, including attention, MLP, and MoE layers.
  - The `execute_batch` function [`lmdeploy/pytorch/models/deepseek_v2.py:78-189`]() handles micro-batch execution for efficiency.
- **`DeepseekV32Attention`**, **`DeepseekV32DecoderLayer`**, **`DeepseekV32ForCausalLM`**, **`DeepseekV32Model`** [`lmdeploy/pytorch/models/deepseek_v32.py:31-38`]()
  - DeepSeek V3.2 introduces `Indexer` [`lmdeploy/pytorch/models/deepseek_v32.py:146-172`]() for dynamic sparse attention, which uses `IndexerTopKFP8` for efficient top-k selection.
  - It also includes custom weight loading functions like `_load_fused_indexer_weight` [`lmdeploy/pytorch/models/deepseek_v32.py:62-97`]() and `_load_fused_qkv_a_weight` [`lmdeploy/pytorch/models/deepseek_v32.py:100-127`]() to handle fused and quantized weights.
  - `rotate_activation` [`lmdeploy/pytorch/models/deepseek_v32.py:44-48`]() is a specific activation function used in DeepSeek V3.2.
- **`GlmMoeDsaIndexer`** [`lmdeploy/pytorch/models/glm_moe_dsa.py:45-104`]()
  - Used in GLM-MoE-DSA models, this indexer is similar to DeepSeek's, handling dynamic sparse attention with `IndexerTopKFP8`.

Sources:
- `lmdeploy/pytorch/models/deepseek_v2.py`
- `lmdeploy/pytorch/models/deepseek_v32.py`
- `lmdeploy/pytorch/models/glm_moe_dsa.py`

### GLM
GLM models, particularly those with MoE and DSA, are supported with specialized modules.

- **`GlmMoeDsaIndexer`** [`lmdeploy/pytorch/models/glm_moe_dsa.py:45-104`]()
  - As mentioned above, this handles the dynamic sparse attention for GLM-MoE-DSA.
- **`DeepseekV2MoE`** [`lmdeploy/pytorch/models/glm_moe_dsa.py:14`]()
  - GLM-MoE models leverage the `DeepseekV2MoE` implementation for their Mixture-of-Experts layers.

Sources:
- `lmdeploy/pytorch/models/glm_moe_dsa.py`

### InternVL and Multimodal Models
LMDeploy supports various Vision-Language Models (VLMs), with `InternVL` being a prominent example.

- **`InternVisionEmbeddings`** [`lmdeploy/pytorch/models/internvl.py:137-161`]()
  - Handles the vision embedding for InternVL, including class and patch embeddings.
- **`CrossAttentionPooling`** [`lmdeploy/pytorch/models/internvl.py:64-97`]()
  - A key component for multimodal fusion, pooling visual features using cross-attention.
- **`Gating`** [`lmdeploy/pytorch/models/internvl.py:26-52`]()
  - A gating mechanism for routing or combining features in multimodal contexts.
- **`vlm_model` decorator** [`lmdeploy/pytorch/models/utils/model.py`]()
  - Used to register VLM models and integrate them into the LMDeploy framework.
- **`BaseModelInputProcessor`** [`lmdeploy/pytorch/engine/input_process.py`]()
  - Handles preprocessing of multimodal inputs.
- **`MultiModalData`** [`lmdeploy/pytorch/multimodal/data_type.py`]()
  - Defines the data structure for multimodal inputs.

Sources:
- `lmdeploy/pytorch/models/internvl.py`
- `lmdeploy/pytorch/models/utils/model.py`
- `lmdeploy/pytorch/engine/input_process.py`
- `lmdeploy/pytorch/multimodal/data_type.py`

## Module Map Patching Mechanism

LMDeploy uses a `module_map` patching mechanism to replace standard HuggingFace Transformers modules with optimized LMDeploy implementations. This allows for seamless integration of performance enhancements without modifying the original model code.

The core logic resides in `lmdeploy/pytorch/models/patch.py`[].

- **`MODULE_MAP`**, **`DEVICE_SPECIAL_MODULE_MAP`**, **`CUSTOM_MODULE_MAP`** [`lmdeploy/pytorch/models/patch.py:19`]()
  - These dictionaries define the mapping from original HuggingFace module qualified names to LMDeploy's optimized module qualified names.
  - `MODULE_MAP` contains general mappings.
  - `DEVICE_SPECIAL_MODULE_MAP` allows for device-specific overrides (e.g., for Ascend NPUs).
  - `CUSTOM_MODULE_MAP` enables users to provide their own custom mappings.
- **`_get_rewrite_qualname`** [`lmdeploy/pytorch/models/patch.py:24-38`]()
  - This function searches the module maps for a matching rewrite qualified name based on the original module's qualified name.
- **`_class_from_qualname`** [`lmdeploy/pytorch/models/patch.py:41-58`]()
  - Dynamically imports a class given its qualified name.
- **`get_rewrite_cls`** [`lmdeploy/pytorch/models/patch.py:96-104`]()
  - The main function to retrieve the LMDeploy-optimized class for a given HuggingFace module.
- **`update_custom_module_map`** [`lmdeploy/pytorch/models/patch.py:118-154`]()
  - Allows loading custom module mappings from a Python file, extending LMDeploy's patching capabilities.
- **`_get_model_class`** [`lmdeploy/pytorch/models/patch.py:165-195`]()
  - Determines the appropriate LMDeploy model class to use based on the HuggingFace model's configuration (`architectures` or `auto_map`).

### Diagram: Module Patching Flow

```mermaid
graph TD
    A[HuggingFace Model Configuration] --> B{Has 'architectures' or 'auto_map'?};
    B -- Yes --> C[Extract Architecture Name];
    C --> D{Check REMOVED_MODEL_MAP};
    D -- Removed --> E[Raise Error];
    D -- Not Removed --> F[Search MODULE_MAP];
    F -- Found --> G[Get LMDeploy Rewrite Qualname];
    F -- Not Found --> H[Search DEVICE_SPECIAL_MODULE_MAP];
    H -- Found --> G;
    H -- Not Found --> I[Search CUSTOM_MODULE_MAP];
    I -- Found --> G;
    I -- Not Found --> J[Use Original HF Class];
    G --> K[Dynamically Import LMDeploy Class];
    K --> L[Instantiate LMDeploy Model];
    J --> L;
```

Sources:
- `lmdeploy/pytorch/models/patch.py`

## Configuration Builders

LMDeploy uses configuration builders to construct various components of the model and inference engine. These builders abstract away the details of creating specific implementations based on the chosen backend and quantization settings.

- **`build_rotary_embedding`**, **`build_rotary_params`**, **`build_rotary_embedding_from_config`** [`lmdeploy/pytorch/nn/rotary_embedding.py`]()
  - Functions to construct rotary position embeddings based on model configuration.
- **`build_colwise_linear`**, **`build_down_linear`**, **`build_gateup_linear`**, **`build_o_proj`**, **`build_qkv_proj`**, **`build_rowwise_linear`**, **`build_merged_colwise_linear`** [`lmdeploy/pytorch/nn/linear/__init__.py`]()
  - These functions create optimized linear layers, often supporting tensor parallelism, quantization, and fused operations (e.g., `gate_up_proj` combines two linear layers).
- **`build_fused_moe`** [`lmdeploy/pytorch/nn/moe/__init__.py`]()
  - Constructs a fused Mixture-of-Experts (MoE) layer, which can have different implementations depending on the backend (e.g., CUDA, dlinfer).
  - The `FusedMoEBuildSpec` [`lmdeploy/pytorch/backends/moe.py:64-78`]() and `FusedMoEW8A8BuildSpec` [`lmdeploy/pytorch/backends/moe.py:108-117`]() dataclasses define the requirements for building fused MoE operators.
  - `DlinferFusedMoEImpl` [`lmdeploy/pytorch/backends/dlinfer/moe.py:39-60`]() and `DlinferFusedMoEW8A8Impl` [`lmdeploy/pytorch/backends/dlinfer/moe.py:132-149`]() are specific implementations for the dlinfer backend.
- **`build_embedding`** [`lmdeploy/pytorch/models/utils/model.py`]()
  - Creates embedding layers, potentially with tensor parallelism (`ParallelEmbedding`).

Sources:
- `lmdeploy/pytorch/nn/rotary_embedding.py`
- `lmdeploy/pytorch/nn/linear/__init__.py`
- `lmdeploy/pytorch/nn/moe/__init__.py`
- `lmdeploy/pytorch/backends/moe.py`
- `lmdeploy/pytorch/backends/dlinfer/moe.py`
- `lmdeploy/pytorch/models/utils/model.py`

## Neural Network Layer Modules (`lmdeploy/pytorch/nn`)

The `lmdeploy/pytorch/nn` directory contains highly optimized implementations of common neural network layers, designed for efficient LLM inference.

### Linear Layers (`lmdeploy/pytorch/nn/linear`)
These modules provide optimized linear transformations, often with support for tensor parallelism and various quantization schemes.

- **`build_colwise_linear`**: Creates a linear layer where the output features are sharded across devices (column-wise parallelism).
- **`build_rowwise_linear`**: Creates a linear layer where the input features are sharded across devices (row-wise parallelism).
- **`build_qkv_proj`**: Builds a fused QKV projection layer, common in attention mechanisms, often combining multiple linear layers into one for efficiency.
- **`build_o_proj`**: Builds the output projection layer for attention.
- **`build_gateup_linear`**: Creates a fused gate and up projection, common in MLP blocks of models like Llama.
- **`build_down_linear`**: Creates the down projection layer in MLP blocks.
- **`build_merged_colwise_linear`**: A specialized column-wise linear layer that merges multiple projections.

Sources:
- `lmdeploy/pytorch/nn/linear/__init__.py`

### MoE Layers (`lmdeploy/pytorch/nn/moe`)
LMDeploy provides robust support for Mixture-of-Experts (MoE) models, with optimized routing and expert execution.

- **`SoftmaxTopK`** [`lmdeploy/pytorch/nn/moe/__init__.py`]()
  - Implements the top-k gating mechanism for MoE, selecting the most relevant experts for each token.
  - `DlinferSoftmaxTopKImpl` [`lmdeploy/pytorch/backends/dlinfer/moe.py:24-38`]() is the dlinfer backend implementation.
- **`MoeType`** [`lmdeploy/pytorch/nn/moe/__init__.py`]()
  - An Enum defining different MoE implementation types.
- **`build_fused_moe`** [`lmdeploy/pytorch/nn/moe/__init__.py`]()
  - A builder function that selects the appropriate fused MoE implementation based on the backend and quantization settings.
- **`RouterGemm`** [`lmdeploy/pytorch/nn/moe/route.py`]()
  - Handles the GEMM operations for the router in MoE layers.
- **`EPLBDispatchInfo`**, **`EPLBManager`** [`lmdeploy/pytorch/nn/eplb.py`]()
  - Components for Expert Parallelism Load Balancing, managing the dispatch of tokens to experts across devices.
- **`DeepEPBuffer`** [`lmdeploy/pytorch/backends/cuda/token_dispatcher.py:86-99`]()
  - A facade for the `deep_ep` library, used for efficient token dispatch and communication in expert parallelism. It manages different communication modes (`NORMAL`, `LOW_LATENCY`, `AUTO`) and buffer allocation.

### Diagram: MoE Execution Flow
```mermaid
graph TD
    A[Input Hidden States] --> B[SoftmaxTopK (Router)];
    B -- Top-K Weights & IDs --> C[FusedMoE (Expert Execution)];
    C -- Dispatched Tokens --> D[Expert Parallelism Load Balancing (EPLBManager)];
    D -- Distributed Communication --> E[DeepEPBuffer];
    E --> F[Individual Experts (MLP)];
    F --> G[Gather Expert Outputs];
    G --> H[Output Hidden States];
```

Sources:
- `lmdeploy/pytorch/nn/moe/__init__.py`
- `lmdeploy/pytorch/nn/moe/route.py`
- `lmdeploy/pytorch/nn/eplb.py`
- `lmdeploy/pytorch/backends/dlinfer/moe.py`
- `lmdeploy/pytorch/backends/cuda/token_dispatcher.py`

### Normalization Layers (`lmdeploy/pytorch/nn/norm`)
Optimized normalization layers are crucial for model stability and performance.

- **`RMSNorm`** [`lmdeploy/pytorch/nn/norm.py`]()
  - Root Mean Square Normalization, commonly used in Llama-like architectures.
- **`LayerNorm`** [`lmdeploy/pytorch/nn/norm.py`]()
  - Standard Layer Normalization.

Sources:
- `lmdeploy/pytorch/nn/norm.py`

### Embedding Layers (`lmdeploy/pytorch/nn/embedding`)
Embedding layers are optimized for efficient token representation.

- **`ParallelEmbedding`** [`lmdeploy/pytorch/nn/embedding.py`]()
  - An embedding layer that supports tensor parallelism, sharding the embedding table across multiple devices.

Sources:
- `lmdeploy/pytorch/nn/embedding.py`

### Attention Layers (`lmdeploy/pytorch/nn/attention`)
The attention mechanism is a performance-critical component, and LMDeploy provides highly optimized implementations.

- **`Attention`** [`lmdeploy/pytorch/nn/attention.py`]()
  - The core attention module, which can leverage various backend implementations.
- **`ApplyRotaryEmb`** [`lmdeploy/pytorch/nn/rotary_embedding.py`]()
  - Applies rotary position embeddings to query and key tensors.
- **`FlashMLAAttentionMetadata`**, **`FlashMLAAttentionMetaBuilder`** [`lmdeploy/pytorch/backends/cuda/attention/mla.py:23-32`]()
  - Metadata and builder for FlashMLA (Multi-Head Attention with Linear Attention), an optimized attention kernel.
  - `needs_flash_mla_scheduler` [`lmdeploy/pytorch/backends/cuda/attention/mla.py:35-38`]() determines if the FlashMLA scheduler is required based on KV cache type and sparse attention.
- **`IndexerTopKFP8`** [`lmdeploy/pytorch/nn/nsa.py`]()
  - Used in Dynamic Sparse Attention (DSA) for efficiently selecting top-k indices, often with FP8 quantization.
- **`TritonAttentionImpl`**, **`TritonAttentionMetadata`** [`lmdeploy/pytorch/backends/cuda/attention/default.py`]()
  - Default Triton-based attention implementation and its associated metadata.

Sources:
- `lmdeploy/pytorch/nn/attention.py`
- `lmdeploy/pytorch/nn/rotary_embedding.py`
- `lmdeploy/pytorch/backends/cuda/attention/mla.py`
- `lmdeploy/pytorch/nn/nsa.py`
- `lmdeploy/pytorch/backends/cuda/attention/default.py`

---

