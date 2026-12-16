<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 8 Model Architecture and Components · fetched 2026-11-19 -->

# Model Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/models/supported-models.md](docs/source/models/supported-models.md)
- [docs/source/models/visual-generation.md](docs/source/models/visual-generation.md)
- [tensorrt_llm/_torch/autotuner.py](tensorrt_llm/_torch/autotuner.py)
- [tensorrt_llm/_torch/configs/__init__.py](tensorrt_llm/_torch/configs/__init__.py)
- [tensorrt_llm/_torch/configs/cosmos3.py](tensorrt_llm/_torch/configs/cosmos3.py)
- [tensorrt_llm/_torch/configs/cosmos3_edge.py](tensorrt_llm/_torch/configs/cosmos3_edge.py)
- [tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py](tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py)
- [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py](tensorrt_llm/_torch/custom_ops/torch_custom_ops.py)
- [tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py](tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py)
- [tensorrt_llm/_torch/models/__init__.py](tensorrt_llm/_torch/models/__init__.py)
- [tensorrt_llm/_torch/models/_arch_index.py](tensorrt_llm/_torch/models/_arch_index.py)
- [tensorrt_llm/_torch/models/checkpoints/__init__.py](tensorrt_llm/_torch/models/checkpoints/__init__.py)
- [tensorrt_llm/_torch/models/checkpoints/hf/cosmos3_edge_weight_mapper.py](tensorrt_llm/_torch/models/checkpoints/hf/cosmos3_edge_weight_mapper.py)
- [tensorrt_llm/_torch/models/checkpoints/hf/qwen3_5_weight_mapper.py](tensorrt_llm/_torch/models/checkpoints/hf/qwen3_5_weight_mapper.py)
- [tensorrt_llm/_torch/models/modeling_bert.py](tensorrt_llm/_torch/models/modeling_bert.py)
- [tensorrt_llm/_torch/models/modeling_cosmos3_edge.py](tensorrt_llm/_torch/models/modeling_cosmos3_edge.py)
- [tensorrt_llm/_torch/models/modeling_deepseekv3.py](tensorrt_llm/_torch/models/modeling_deepseekv3.py)
- [tensorrt_llm/_torch/models/modeling_llama.py](tensorrt_llm/_torch/models/modeling_llama.py)
- [tensorrt_llm/_torch/models/modeling_llama_min_latency.py](tensorrt_llm/_torch/models/modeling_llama_min_latency.py)
- [tensorrt_llm/_torch/models/modeling_mixtral.py](tensorrt_llm/_torch/models/modeling_mixtral.py)
- [tensorrt_llm/_torch/models/modeling_mllama.py](tensorrt_llm/_torch/models/modeling_mllama.py)
- [tensorrt_llm/_torch/models/modeling_nemotron.py](tensorrt_llm/_torch/models/modeling_nemotron.py)
- [tensorrt_llm/_torch/models/modeling_qwen.py](tensorrt_llm/_torch/models/modeling_qwen.py)
- [tensorrt_llm/_torch/models/modeling_qwen3.py](tensorrt_llm/_torch/models/modeling_qwen3.py)
- [tensorrt_llm/_torch/models/modeling_qwen3_5.py](tensorrt_llm/_torch/models/modeling_qwen3_5.py)
- [tensorrt_llm/_torch/models/modeling_qwen3_moe.py](tensorrt_llm/_torch/models/modeling_qwen3_moe.py)
- [tensorrt_llm/_torch/models/modeling_qwen3_next.py](tensorrt_llm/_torch/models/modeling_qwen3_next.py)
- [tensorrt_llm/_torch/models/modeling_qwen3vl.py](tensorrt_llm/_torch/models/modeling_qwen3vl.py)
- [tensorrt_llm/_torch/models/modeling_qwen_moe.py](tensorrt_llm/_torch/models/modeling_qwen_moe.py)
- [tensorrt_llm/_torch/models/modeling_utils.py](tensorrt_llm/_torch/models/modeling_utils.py)
- [tensorrt_llm/_torch/modules/attention.py](tensorrt_llm/_torch/modules/attention.py)
- [tensorrt_llm/_torch/modules/embedding.py](tensorrt_llm/_torch/modules/embedding.py)
- [tensorrt_llm/_torch/modules/linear.py](tensorrt_llm/_torch/modules/linear.py)
- [tensorrt_llm/_torch/pyexecutor/config_utils.py](tensorrt_llm/_torch/pyexecutor/config_utils.py)
- [tensorrt_llm/_torch/utils.py](tensorrt_llm/_torch/utils.py)
- [tensorrt_llm/usage/architecture_allowlist.py](tensorrt_llm/usage/architecture_allowlist.py)
- [tests/integration/defs/accuracy/references/mmmu.yaml](tests/integration/defs/accuracy/references/mmmu.yaml)
- [tests/integration/defs/accuracy/test_llm_api_pytorch_multimodal.py](tests/integration/defs/accuracy/test_llm_api_pytorch_multimodal.py)
- [tests/integration/test_lists/test-db/l0_a30.yml](tests/integration/test_lists/test-db/l0_a30.yml)
- [tests/integration/test_lists/test-db/l0_l40s.yml](tests/integration/test_lists/test-db/l0_l40s.yml)
- [tests/unittest/_torch/attention/test_flashinfer_decode_tensor_cores.py](tests/unittest/_torch/attention/test_flashinfer_decode_tensor_cores.py)
- [tests/unittest/_torch/misc/test_autotuner.py](tests/unittest/_torch/misc/test_autotuner.py)
- [tests/unittest/_torch/modeling/test_modeling_qwen2vl.py](tests/unittest/_torch/modeling/test_modeling_qwen2vl.py)
- [tests/unittest/_torch/modeling/test_modeling_qwen3_5_vl.py](tests/unittest/_torch/modeling/test_modeling_qwen3_5_vl.py)
- [tests/unittest/_torch/modeling/test_modeling_qwen3_5_vl_moe.py](tests/unittest/_torch/modeling/test_modeling_qwen3_5_vl_moe.py)
- [tests/unittest/_torch/modeling/test_modeling_qwen3vl.py](tests/unittest/_torch/modeling/test_modeling_qwen3vl.py)
- [tests/unittest/_torch/modeling/test_modeling_qwen3vl_moe.py](tests/unittest/_torch/modeling/test_modeling_qwen3vl_moe.py)
- [tests/unittest/_torch/models/checkpoints/hf/test_qwen3_5_weight_mapper.py](tests/unittest/_torch/models/checkpoints/hf/test_qwen3_5_weight_mapper.py)
- [tests/unittest/_torch/test_custom_config_registration.py](tests/unittest/_torch/test_custom_config_registration.py)
- [tests/unittest/usage/test_collectors.py](tests/unittest/usage/test_collectors.py)

</details>



## Purpose and Scope

This page gives a high-level map of TensorRT-LLM’s PyTorch model implementations and how they relate to shared model configuration, decoder components, quantization, and checkpoint weights. The supported-models documentation lists architectures spanning causal language models, encoder-decoder models, multimodal models, and other model types [docs/source/models/supported-models.md:4-58](). For runtime execution, see [PyExecutor Runtime System](#7); for attention backends and system-wide quantization, see [Attention Backends](#9) and [Quantization System](#12).

Sources: [docs/source/models/supported-models.md:4-58]()

---

## 1. Model Class Hierarchy and Configuration

The PyTorch model implementations use `ModelConfig` and shared building blocks such as `DecoderLayer`, `Embedding`, `Linear`, and normalization modules. For example, the Llama and DeepSeek-V3 implementations import `ModelConfig` and several of these shared components [tensorrt_llm/_torch/models/modeling_llama.py:46-65](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:54-83](). The supported-models list names architectures including Llama, Qwen, Gemma, Nemotron, DeepSeek, Mistral, Kimi, MiniMax, and GPT-OSS [docs/source/models/supported-models.md:13-55]().

For model base classes, configuration, registration, and registry details, see [Model Class Hierarchy and Configuration](#8.1).

**From architecture names to model-zoo entities**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        LlamaConcept["Llama model"]
        QwenConcept["Qwen3 MoE model"]
        DeepSeekConcept["DeepSeek-V3 model"]
    end

    subgraph CodeEntities["Code Entity Space"]
        LlamaFile["modeling_llama.py"]
        LlamaClass["LlamaForCausalLM"]
        QwenFile["modeling_qwen3_moe.py"]
        QwenClass["Qwen3MoE"]
        DeepSeekFile["modeling_deepseekv3.py"]
        DeepSeekClass["DeepseekV3ForCausalLM"]
        Zoo["MODEL_CLASS_TO_MODULE"]
        Resolver["get_registered_model_class"]
    end

    LlamaConcept --> LlamaClass
    QwenConcept --> QwenClass
    DeepSeekConcept --> DeepSeekClass
    LlamaClass --> LlamaFile
    QwenClass --> QwenFile
    DeepSeekClass --> DeepSeekFile
    Zoo --> LlamaFile
    Zoo --> QwenFile
    Zoo --> DeepSeekFile
    Resolver --> Zoo
```

Sources: [tensorrt_llm/_torch/models/__init__.py:24-26](), [tensorrt_llm/_torch/models/__init__.py:107-123](), [tensorrt_llm/_torch/models/modeling_llama.py:63-65](), [tensorrt_llm/_torch/models/modeling_qwen3_moe.py:98-103](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:81-83](), [docs/source/models/supported-models.md:13-55]()

---

## 2. Decoder Layers and Normalization

Model implementations combine shared decoder and normalization components with architecture-specific attention and feed-forward modules. Llama imports `DecoderLayer` and `RMSNorm`; DeepSeek-V3 also imports `GatedMLP` [tensorrt_llm/_torch/models/modeling_llama.py:46-56](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:59-77](). Model-specific attention behavior can be expressed in specialized classes: `Llama4Attention`, for example, configures positional embeddings and optional QK normalization [tensorrt_llm/_torch/models/modeling_llama.py:90-147]().

For decoder-layer implementations, normalization, and family-specific variations, see [Decoder Layers and Normalization](#8.2).

**From model behavior to layer implementations**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        AttentionConcept["Attention and positional encoding"]
        NormConcept["Normalization"]
        FeedForwardConcept["Feed-forward and expert components"]
    end

    subgraph CodeEntities["Code Entity Space"]
        Llama4Attention["Llama4Attention"]
        Attention["Attention"]
        RopeParams["RopeParams"]
        RMSNorm["RMSNorm"]
        DecoderLayer["DecoderLayer"]
        GatedMLP["GatedMLP"]
        MoEFactory["create_moe"]
    end

    AttentionConcept --> Llama4Attention
    Llama4Attention --> Attention
    Llama4Attention --> RopeParams
    NormConcept --> RMSNorm
    FeedForwardConcept --> DecoderLayer
    FeedForwardConcept --> GatedMLP
    FeedForwardConcept --> MoEFactory
```

Sources: [tensorrt_llm/_torch/models/modeling_llama.py:90-147](), [tensorrt_llm/_torch/models/modeling_llama.py:46-56](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:59-77]()

---

## 3. Linear Layers and Quantization Methods

Model implementations use shared `Linear` and `TensorParallelMode` components [tensorrt_llm/_torch/models/modeling_llama.py:51-56](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:72-77](). The linear module defines weight layouts for vanilla, fused QKV, and fused gate-up layers, as well as column and row tensor-parallel modes [tensorrt_llm/_torch/modules/linear.py:56-117](). Model code also connects quantization configuration and MoE construction to model-specific implementations [tensorrt_llm/_torch/models/modeling_deepseekv3.py:51-77]().

For linear layer implementations, tensor-parallel modes, fused weight layouts, LoRA integration, and quantization, see [Linear Layers and Quantization Methods](#8.3). For quantization configuration and system-level workflows, see [Quantization System](#12).

Sources: [tensorrt_llm/_torch/models/modeling_llama.py:51-56](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:51-77](), [tensorrt_llm/_torch/modules/linear.py:56-117]()

---

## 4. Weight Loading Pipeline

Model construction connects to checkpoint weights through shared and model-specific loading components. The Llama implementation imports `BaseWeightMapper` and Hugging Face checkpoint utilities [tensorrt_llm/_torch/models/modeling_llama.py:25-32](). The DeepSeek-V3 implementation includes `weight_dequant_kernel` and the `weight_dequant` helper for dequantizing weights [tensorrt_llm/_torch/models/modeling_deepseekv3.py:86-140](). Model-specific weight mappers are another part of this boundary; the Qwen3-VL implementation imports `Qwen3VLHfWeightMapper` [tensorrt_llm/_torch/models/modeling_qwen3vl.py:50-52]().

For checkpoint loaders, Hugging Face mappers, load plans, and model-specific mapping behavior, see [Weight Loading Pipeline](#8.4).

**From checkpoint format to model parameters**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        Checkpoint["Model checkpoint"]
        Conversion["Architecture-specific weight conversion"]
        Parameters["Model parameters"]
    end

    subgraph CodeEntities["Code Entity Space"]
        BaseMapper["BaseWeightMapper"]
        QwenMapper["Qwen3VLHfWeightMapper"]
        LoadShards["load_sharded_checkpoint"]
        Dequant["weight_dequant"]
    end

    Checkpoint --> LoadShards
    Checkpoint --> BaseMapper
    Conversion --> QwenMapper
    Conversion --> Dequant
    BaseMapper --> Parameters
    QwenMapper --> Parameters
    LoadShards --> Parameters
    Dequant --> Parameters
```

Sources: [tensorrt_llm/_torch/models/modeling_llama.py:25-32](), [tensorrt_llm/_torch/models/modeling_llama.py:69-88](), [tensorrt_llm/_torch/models/modeling_qwen3vl.py:50-52](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:86-140]()

---

## 5. Hybrid SSM, Linear Attention, and Advanced Residual Models

The supported-models list includes Nemotron-H, Qwen3Next, Kimi, and DeepSeek-V4, representing model families covered by specialized implementations in the model zoo [docs/source/models/supported-models.md:13-17](), [docs/source/models/supported-models.md:29-31](), [docs/source/models/supported-models.md:42-43](), [docs/source/models/supported-models.md:49-53](). This parent page treats those architecture-specific paths as part of the wider model landscape rather than detailing their internals.

For hybrid SSM, linear-attention, and advanced-residual architecture details, see [Hybrid SSM, Linear Attention, and Advanced Residual Models](#8.5).

Sources: [docs/source/models/supported-models.md:13-17](), [docs/source/models/supported-models.md:29-31](), [docs/source/models/supported-models.md:42-43](), [docs/source/models/supported-models.md:49-53]()

---

## 6. ModelingV2 Experimental Stack

The model utilities import architecture-index structures for model and speculative-mode module resolution [tensorrt_llm/_torch/models/modeling_utils.py:29-38](). The model zoo package describes architecture-based model resolution as an on-demand import path [tensorrt_llm/_torch/models/__init__.py:3-14](). ModelingV2 is a separate experimental path, so this page does not describe its routing or execution internals.

For the `modeling_v2` stack, its routing, catalog, environment switch, and explain tooling, see [ModelingV2 Experimental Stack](#8.6). For the related routing and catalog deep dive, see [ModelingV2 Routing and Catalog](#16.2).

Sources: [tensorrt_llm/_torch/models/modeling_utils.py:29-38](), [tensorrt_llm/_torch/models/__init__.py:3-14]()

---

## Summary

TensorRT-LLM’s model zoo combines shared configuration and module components with model-family implementations and checkpoint-specific mapping. The supported-models documentation is an entry point for identifying architectures; the child pages cover the model hierarchy, decoder layers, linear and quantized layers, weight loading, hybrid architectures, and ModelingV2 [docs/source/models/supported-models.md:4-58](), [tensorrt_llm/_torch/models/modeling_llama.py:46-65](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:54-83]().

- [Model Class Hierarchy and Configuration](#8.1)
- [Decoder Layers and Normalization](#8.2)
- [Linear Layers and Quantization Methods](#8.3)
- [Weight Loading Pipeline](#8.4)
- [Hybrid SSM, Linear Attention, and Advanced Residual Models](#8.5)
- [ModelingV2 Experimental Stack](#8.6)

Sources: [docs/source/models/supported-models.md:4-58](), [tensorrt_llm/_torch/models/modeling_llama.py:46-65](), [tensorrt_llm/_torch/models/modeling_deepseekv3.py:54-83]()

---

