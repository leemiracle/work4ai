<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 5 Model Support and Registration · fetched 2026-11-22 -->

# Model Support and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/supported_models.md](docs/models/supported_models.md)
- [tests/compile/test_config.py](tests/compile/test_config.py)
- [tests/config/test_config_utils.py](tests/config/test_config_utils.py)
- [tests/config/test_model_arch_config.py](tests/config/test_model_arch_config.py)
- [tests/config/test_speculative_draft_hf_overrides.py](tests/config/test_speculative_draft_hf_overrides.py)
- [tests/config/test_speculative_draft_limits_max_model_len.py](tests/config/test_speculative_draft_limits_max_model_len.py)
- [tests/config/test_speculative_draft_max_position_embeddings.py](tests/config/test_speculative_draft_max_position_embeddings.py)
- [tests/engine/test_arg_utils.py](tests/engine/test_arg_utils.py)
- [tests/models/multimodal/pooling/test_embedding_gemma2.py](tests/models/multimodal/pooling/test_embedding_gemma2.py)
- [tests/models/registry.py](tests/models/registry.py)
- [tests/test_config.py](tests/test_config.py)
- [vllm/config/attention.py](vllm/config/attention.py)
- [vllm/config/cache.py](vllm/config/cache.py)
- [vllm/config/compilation.py](vllm/config/compilation.py)
- [vllm/config/model.py](vllm/config/model.py)
- [vllm/config/model_arch.py](vllm/config/model_arch.py)
- [vllm/config/speculative.py](vllm/config/speculative.py)
- [vllm/config/utils.py](vllm/config/utils.py)
- [vllm/config/vllm.py](vllm/config/vllm.py)
- [vllm/engine/arg_utils.py](vllm/engine/arg_utils.py)
- [vllm/model_executor/models/config.py](vllm/model_executor/models/config.py)
- [vllm/model_executor/models/registry.py](vllm/model_executor/models/registry.py)
- [vllm/models/inkling/common/mm_preprocess.py](vllm/models/inkling/common/mm_preprocess.py)
- [vllm/transformers_utils/config.py](vllm/transformers_utils/config.py)
- [vllm/transformers_utils/configs/__init__.py](vllm/transformers_utils/configs/__init__.py)
- [vllm/transformers_utils/model_arch_config_convertor.py](vllm/transformers_utils/model_arch_config_convertor.py)
- [vllm/transformers_utils/processors/__init__.py](vllm/transformers_utils/processors/__init__.py)
- [vllm/v1/worker/gpu/spec_decode/speculator_config.py](vllm/v1/worker/gpu/spec_decode/speculator_config.py)

</details>



## Purpose and Scope

This page gives a high-level view of how vLLM connects a model identifier and its Hugging Face configuration to a model implementation, runtime configuration, and supported task. It also introduces the main model-support areas without detailing their internal mechanisms. For details, see the child pages listed below. [vllm/config/model.py:150-168]() [vllm/model_executor/models/registry.py:46-69]()

Sources: [vllm/config/model.py:150-168]() [vllm/model_executor/models/registry.py:46-69]()

## Model Registry Architecture

The model registry maps Hugging Face architecture names to implementation modules and classes. The registry also imports capability queries for tasks and properties such as pooling, multimodal support, pipeline parallelism, and LoRA support [vllm/model_executor/models/registry.py:46-69]() [vllm/model_executor/models/registry.py:73-100]().

`ModelConfig` holds the model identifier, runner and conversion choices, tokenizer settings, and the `model_impl` selection (`auto`, `vllm`, `transformers`, or `terratorch`). Together, model configuration and registry lookup connect the requested model to the appropriate implementation path [vllm/config/model.py:89-109]() [vllm/config/model.py:150-179]().

For details, see [Model Registry and Architecture Detection](#5.1).

Title: "Architecture Resolution Flow"
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        HFArch[""HuggingFaceArchitectureString""]
    end
    subgraph "Code Entity Space"
        Registry[""vllm/model_executor/models/registry.py:_TEXT_GENERATION_MODELS""]
        ModelConfig[""vllm/config/model.py:ModelConfig""]
        ImplClass[""ImplementationModuleAndClass""]
    end
    HFArch --> Registry --> ImplClass
    ModelConfig --> Registry
```

Sources: [vllm/model_executor/models/registry.py:46-100]() [vllm/config/model.py:89-109]() [vllm/config/model.py:150-179]()

## Configuration Loading and Weight Loading

Configuration loading bridges model repository data and vLLM’s internal model settings. `vllm/transformers_utils/config.py` uses Hugging Face configuration utilities and maintains a model-type-to-config-class registry (`_CONFIG_REGISTRY`); it also defines aliases for Hugging Face fields that use different names across architectures [vllm/transformers_utils/config.py:13-50]() [vllm/transformers_utils/config.py:56-90]() [vllm/transformers_utils/config.py:112-167]().

`ModelConfig` incorporates the loaded Hugging Face configuration and related model properties. Architecture-specific conversion and validation connect those properties to the runtime configuration [vllm/config/model.py:31-53]() [vllm/config/model.py:150-168]() [vllm/model_executor/models/config.py:18-25]().

For details, see [Configuration Loading and Weight Loading](#5.2).

Title: "Model Configuration and Transformers Backend Resolution"
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ModelRepo[""HuggingFaceModelHubOrLocalPath""]
        HfConfigJson[""ConfigJsonModelSettings""]
    end
    subgraph "Code Entity Space"
        GetConfig[""vllm/transformers_utils/config.py:get_config()""]
        ConfigRegistry[""vllm/transformers_utils/config.py:_CONFIG_REGISTRY""]
        ModelCfgClass[""vllm/config/model.py:ModelConfig""]
        TransformersBackend[""TransformersModelingBackendFusers""]
    end
    ModelRepo --> GetConfig
    GetConfig --> ConfigRegistry --> HfConfigJson
    ModelRepo --> ModelCfgClass
    ModelCfgClass --> TransformersBackend
```

Sources: [vllm/transformers_utils/config.py:13-50]() [vllm/transformers_utils/config.py:112-167]() [vllm/config/model.py:150-168]()

## Model Implementation Backends

vLLM supports native implementations and a Transformers modeling backend. The supported-models documentation describes native implementations under `vllm/model_executor/models/` and the Transformers backend as an option for model implementations available through Transformers [docs/models/supported_models.md:8-24]().

The registry supplies architecture-to-implementation mappings, while `ModelConfig.model_impl` represents the implementation choice [vllm/model_executor/models/registry.py:73-100]() [vllm/config/model.py:107-109]() [docs/models/supported_models.md:16-26]().

For details, see [Transformers Modeling Backend](#5.3).

Title: "Model Implementation Choices in Code"
```mermaid
flowchart TD
    Request["ModelRequest"]
    Config["ModelConfig.model_impl"]
    Registry["_TEXT_GENERATION_MODELS"]
    Native["NativeModelClass"]
    Transformers["TransformersModelingBackend"]
    Request --> Config
    Config --> Registry
    Registry --> Native
    Config --> Transformers
```

Sources: [vllm/config/model.py:107-109]() [vllm/model_executor/models/registry.py:73-100]() [docs/models/supported_models.md:8-24]()

## Multimodal Model Support and Data Processing

The model registry exposes multimodal capability queries alongside other model interfaces. Model configuration also includes multimodal configuration types, and the supported-models documentation identifies vision-language and audio-language models as supported categories for the Transformers backend [vllm/model_executor/models/registry.py:46-69]() [vllm/config/model.py:16-23]() [docs/models/supported_models.md:20-24]().

For details, see [Multimodal Model Support](#5.4) and [Multimodal Data Processing](#5.5).

Title: "Multimodal Capability Lookup to Processing"
```mermaid
flowchart LR
    Architecture["HFArchitectureString"]
    Registry["_TEXT_GENERATION_MODELS"]
    Capability["supports_multimodal"]
    Model["ModelImplementation"]
    Processing["MultimodalProcessors"]
    Architecture --> Registry --> Capability
    Registry --> Model
    Capability --> Processing
```

Sources: [vllm/model_executor/models/registry.py:46-69]() [vllm/model_executor/models/registry.py:73-100]()

## Vendor Model Implementations, Hybrid Models, and Pooling

The registry includes mappings to model implementations in both the general model tree and `vllm/models/`. The configuration layer also defines pooling-related configuration types, while the registry exposes pooling and hybrid capability queries [vllm/model_executor/models/registry.py:46-69]() [vllm/model_executor/models/registry.py:73-100]() [vllm/config/model.py:24-26]().

For details, see [Vendor Model Implementations (vllm/models)](#5.6), [Hybrid and Linear-Attention Models](#5.7), and [Pooling, Embedding and Classification Models](#5.8).

Sources: [vllm/model_executor/models/registry.py:46-69]() [vllm/model_executor/models/registry.py:73-100]() [vllm/config/model.py:24-26]()

## Child Pages

- [Model Registry and Architecture Detection](#5.1) — Explain the model registry, mapping HF architectures to vLLM implementations, and model capability queries.
- [Configuration Loading and Weight Loading](#5.2) — Document HFConfigParser, MistralConfigParser, model architecture config conversion, model loaders, weight_utils, layerwise reload, weight cache daemon, and quantized checkpoint handling.
- [Transformers Modeling Backend](#5.3) — Explain the Transformers backend for models without native vLLM implementations, including causal, pooling, MoE, and multimodal sub-backends and the fusers system.
- [Multimodal Model Support](#5.4) — Document multimodal model interfaces and supported model families: vision-language (Qwen-VL, LLaVA, Pixtral, GLM4, MiniCPM-V, Gemma4, Kimi-VL, Nemotron-VL), audio (Whisper, Voxtral, Ultravox), and omni models.
- [Multimodal Data Processing](#5.5) — Explain MultiModalDataDict, registry and processors, image/audio/video decoding and caching, encoder runner, and chat message multimodal integration.
- [Vendor Model Implementations (vllm/models)](#5.6) — Document the vllm/models/ tree of vendor/hardware-specialized model families (deepseek_v32, deepseek_v4/v41, kimi_k3, minimax_m3, qwen4_exp, glm5next, inkling, hy_v4, dots3_note, step5) with nvidia/amd/xpu sub-backends, sparse MLA, MTP heads, and custom ops.
- [Hybrid and Linear-Attention Models](#5.7) — Document Mamba/Mamba2, GDN, short-conv and other hybrid SSM model families, their layer implementations, mamba cache utilities, and hybrid attention backends.
- [Pooling, Embedding and Classification Models](#5.8) — Document pooling model support: Pooler layers, PoolerConfig, PoolingParams, pooling runner, reward/classify/token-classification models and IO processors.

Sources: [vllm/model_executor/models/registry.py:46-69]() [vllm/config/model.py:150-179]() [docs/models/supported_models.md:8-24]()

---

