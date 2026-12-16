<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 7 Model Configuration and Loading · fetched 2026-11-22 -->

# Model Configuration and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/srt/configs/load_config.py](python/sglang/srt/configs/load_config.py)
- [python/sglang/srt/layers/linear.py](python/sglang/srt/layers/linear.py)
- [python/sglang/srt/layers/quantization/dequantization.py](python/sglang/srt/layers/quantization/dequantization.py)
- [python/sglang/srt/layers/quantization/nvfp4_online.py](python/sglang/srt/layers/quantization/nvfp4_online.py)
- [python/sglang/srt/layers/quantization/quark/quark.py](python/sglang/srt/layers/quantization/quark/quark.py)
- [python/sglang/srt/layers/quantization/quark/schemes/quark_w4a4_mxfp4.py](python/sglang/srt/layers/quantization/quark/schemes/quark_w4a4_mxfp4.py)
- [python/sglang/srt/layers/quantization/quark/schemes/quark_w4a4_mxfp4_moe.py](python/sglang/srt/layers/quantization/quark/schemes/quark_w4a4_mxfp4_moe.py)
- [python/sglang/srt/layers/quantization/quark/utils.py](python/sglang/srt/layers/quantization/quark/utils.py)
- [python/sglang/srt/model_loader/loader.py](python/sglang/srt/model_loader/loader.py)
- [python/sglang/srt/model_loader/weight_utils.py](python/sglang/srt/model_loader/weight_utils.py)
- [python/sglang/srt/models/glm5_next_nextn.py](python/sglang/srt/models/glm5_next_nextn.py)
- [python/sglang/srt/models/nemotron_h.py](python/sglang/srt/models/nemotron_h.py)
- [python/sglang/srt/models/nemotron_h_mtp.py](python/sglang/srt/models/nemotron_h_mtp.py)
- [python/sglang/srt/models/nemotron_h_utils.py](python/sglang/srt/models/nemotron_h_utils.py)
- [python/sglang/srt/models/roberta.py](python/sglang/srt/models/roberta.py)
- [python/sglang/srt/speculative/pp_draft_embedding.py](python/sglang/srt/speculative/pp_draft_embedding.py)
- [test/registered/unit/layers/quantization/test_nvfp4_online_weight_loader.py](test/registered/unit/layers/quantization/test_nvfp4_online_weight_loader.py)
- [test/registered/unit/layers/quantization/test_quark_config.py](test/registered/unit/layers/quantization/test_quark_config.py)
- [test/registered/unit/layers/quantization/test_quark_mxfp4_asm.py](test/registered/unit/layers/quantization/test_quark_mxfp4_asm.py)
- [test/registered/unit/layers/quantization/test_quark_utils.py](test/registered/unit/layers/quantization/test_quark_utils.py)
- [test/registered/unit/layers/quantization/test_quark_w4a4_mxfp4_moe.py](test/registered/unit/layers/quantization/test_quark_w4a4_mxfp4_moe.py)
- [test/registered/unit/layers/quantization/test_quark_w4a4_mxfp4_moe_w4a16.py](test/registered/unit/layers/quantization/test_quark_w4a4_mxfp4_moe_w4a16.py)
- [test/registered/unit/model_loader/test_prefetch_checkpoints.py](test/registered/unit/model_loader/test_prefetch_checkpoints.py)
- [test/registered/unit/model_loader/test_runai_model_streamer_loader.py](test/registered/unit/model_loader/test_runai_model_streamer_loader.py)
- [test/registered/unit/model_loader/test_weight_utils.py](test/registered/unit/model_loader/test_weight_utils.py)
- [test/registered/unit/models/test_deepseek_v4_shared_expert_fusion.py](test/registered/unit/models/test_deepseek_v4_shared_expert_fusion.py)
- [test/registered/unit/models/test_glm5_next_modelopt.py](test/registered/unit/models/test_glm5_next_modelopt.py)
- [test/registered/unit/models/test_nemotron_h_mtp.py](test/registered/unit/models/test_nemotron_h_mtp.py)
- [test/registered/unit/spec/test_pp_draft_embedding.py](test/registered/unit/spec/test_pp_draft_embedding.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how SGLang handles model configuration, prepares the weight loading pipeline, and maps checkpoint metadata to supported architecture implementations [python/sglang/srt/configs/model_config.py:25-56](). As a parent page, it delegates detailed technical descriptions of configuration derivation, loading mechanics, and supported families to its child pages:

- [ModelConfig System](#7.1) — Covers the `ModelConfig` class, configuration derivation, Hugging Face transformers integration, and validation logic.
- [Model Loading Pipeline](#7.2) — Explains the model loading flow, weight utilities, remote and object storage loading (`ObjectStorageModel`), weight checkers, and checkpoint engine integration.
- [Supported Model Architectures](#7.3) — Details supported model families (LLaMA, Qwen, Mistral, DeepSeek, GLM, Kimi, Nemotron, etc.) and the underlying model registry [python/sglang/srt/configs/model_config.py:82-192]().

Sources: [python/sglang/srt/configs/model_config.py:25-56](), [python/sglang/srt/configs/model_config.py:82-192]()

## System Overview

Model initialization starts by translating user-facing server parameters into internal configuration structures [python/sglang/srt/configs/model_config.py:25-56](). `ModelConfig` [python/sglang/srt/configs/model_config.py:58-58]() encapsulates model metadata, tokenizer paths, quantization schemes, and execution settings. Once validated, the loading pipeline uses `LoadConfig` [python/sglang/srt/configs/load_config.py:52-52]() and weight utilities [python/sglang/srt/model_loader/weight_utils.py:5-5]() to allocate memory, stream checkpoints, and instantiate layers.

### Model Loading Architecture Flow (Natural Language to Code Entities)

```mermaid
---
title: "Model Loading Architecture Flow"
---
graph LR
    ServerArgs["ServerArgs (CLI/API)"] --> ModelConfig["ModelConfig (python/sglang/srt/configs/model_config.py)"]
    ModelConfig --> get_config["get_config()"]
    ModelConfig --> _hf_arch["_hf_arch()"]
    LoadConfig["LoadConfig (python/sglang/srt/configs/load_config.py)"] --> Loader["DefaultModelLoader (python/sglang/srt/model_loader/loader.py)"]
    _hf_arch --> Loader
    Loader --> weight_utils["weight_utils.py (download_weights_from_hf)"]
    weight_utils --> Checkpoint["Safetensors & GGUF Iterators"]
```

Sources: [python/sglang/srt/configs/model_config.py:25-56](), [python/sglang/srt/configs/load_config.py:52-52](), [python/sglang/srt/model_loader/weight_utils.py:5-5](), [python/sglang/srt/model_loader/loader.py:39-43]()

## ModelConfig System

The `ModelConfig` class serves as the central repository for model configuration parameters [python/sglang/srt/configs/model_config.py:58-58](). It interacts closely with Hugging Face `PretrainedConfig` objects to parse architectures, context lengths, and rope scaling configurations [python/sglang/srt/configs/model_config.py:62-80](). It also registers custom model factories using `_MODEL_CONFIG_FACTORIES` to handle non-standard configuration formats [python/sglang/srt/configs/model_config.py:62-181]().

For details on configuration derivation, validation checks, and parser behavior, see [ModelConfig System](#7.1).

### ModelConfig Initialization and Integration

```mermaid
---
title: "ModelConfig Initialization and Integration"
---
graph LR
    ServerArgs["ServerArgs"] --> ModelConfig["ModelConfig"]
    ModelConfig --> HFHelpers["get_config / get_context_length"]
    HFHelpers --> register_model_config_factory["register_model_config_factory"]
    ModelConfig --> ModelImpl["Model Implementation Registry"]
    ModelConfig --> get_platform["current_platform / get_platform"]
```

Sources: [python/sglang/srt/configs/model_config.py:25-56](), [python/sglang/srt/configs/model_config.py:62-181]()

For details, see [ModelConfig System](#7.1).

Sources: [python/sglang/srt/configs/model_config.py:25-56]()

## Model Loading Pipeline

The loading pipeline connects `ModelConfig` and `LoadConfig` to concrete model construction [python/sglang/srt/model_loader/loader.py:39-78](). It supports standard local paths, Hugging Face Hub downloads via `download_weights_from_hf`, and distributed/object storage loaders such as `RunaiModelStreamerLoader` [python/sglang/srt/model_loader/loader.py:74-137](). Weight iteration is handled by optimized iterators for `safetensors`, PyTorch checkpoints, and GGUF files [python/sglang/srt/model_loader/weight_utils.py:116-137]().

For the full loading flow, weight verification, and checkpoint engine integration, see [Model Loading Pipeline](#7.2).

### Loading Components and Code Entities

```mermaid
---
title: "Loading Components and Code Entities"
---
graph LR
    ModelConfig["ModelConfig"] --> ModelArchitecture["_hf_arch"]
    LoadConfig["LoadConfig"] --> Loader["DefaultModelLoader (loader.py)"]
    ModelArchitecture --> Loader
    Loader --> DownloadWeights["download_weights_from_hf()"]
    Loader --> SafeTensors["safetensors_weights_iterator()"]
    Loader --> GGUF["gguf_quant_weights_iterator()"]
    Loader --> RemoteTransfer["ObjectStorageModel (runai_utils)"]
```

Sources: [python/sglang/srt/configs/model_config.py:25-56](), [python/sglang/srt/model_loader/loader.py:39-43]()

For details, see [Model Loading Pipeline](#7.2).

Sources: [python/sglang/srt/configs/model_config.py:25-56]()

## Supported Model Architectures

Model support in SGLang spans numerous families including LLaMA, Qwen, Mistral, DeepSeek, GLM, Kimi, and Nemotron [python/sglang/srt/configs/model_config.py:82-172](). Architecture lookup relies on mapping Hugging Face architecture strings to specific runner classes and model definitions via `_hf_arch` [python/sglang/srt/configs/model_config.py:181-192]().

Consult [Supported Model Architectures](#7.3) for the complete architecture registry and family-specific implementation notes.

### Model Families and Configuration Entities

```mermaid
---
title: "Model Families and Configuration Entities"
---
graph LR
    Families["Model Families"] --> ConfigRegistry["_MODEL_CONFIG_FACTORIES"]
    ConfigRegistry --> Bailing["BAILING_MULTI_GATE_MM_ARCHS"]
    ConfigRegistry --> DeepSeek["DeepSeek-V2/V4 Configs"]
    ConfigRegistry --> Kimi["KimiK3Config / KimiVLConfig"]
    ConfigRegistry --> Qwen["Qwen3_5Config / Qwen4ExpConfig"]
    ConfigRegistry --> ModelConfig["ModelConfig"]
    ModelConfig --> ArchitectureLookup["_hf_arch"]
```

Sources: [python/sglang/srt/configs/model_config.py:62-192]()

### Configuration Registry to Model Architecture Lookup

```mermaid
---
title: "Configuration Registry to Model Architecture Lookup"
---
graph LR
    ModelFiles["Model configuration files (config.json)"] --> ConfigExports["sglang/srt/configs/__init__.py"]
    ConfigExports --> HFRegistry["_MODEL_CONFIG_FACTORIES"]
    HFRegistry --> HFConfig["PretrainedConfig"]
    HFConfig --> ModelConfig["ModelConfig"]
    ModelConfig --> ArchitectureLookup["_hf_arch"]
```

Sources: [python/sglang/srt/configs/model_config.py:62-192]()

For details, see [Supported Model Architectures](#7.3).

Sources: [python/sglang/srt/configs/model_config.py:62-192]()

---

