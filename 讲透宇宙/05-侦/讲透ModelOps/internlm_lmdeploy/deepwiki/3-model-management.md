<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 3 Model Management · fetched 2026-11-28 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/lite/quantization/weight/quant_utils.py](lmdeploy/lite/quantization/weight/quant_utils.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/configurations/builder.py](lmdeploy/pytorch/configurations/builder.py)
- [lmdeploy/pytorch/configurations/default.py](lmdeploy/pytorch/configurations/default.py)
- [lmdeploy/pytorch/configurations/internvl.py](lmdeploy/pytorch/configurations/internvl.py)
- [lmdeploy/pytorch/configurations/llava_hf.py](lmdeploy/pytorch/configurations/llava_hf.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/pytorch/models/patch.py](lmdeploy/pytorch/models/patch.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)

</details>



## Overview

Model Management encompasses the systems responsible for discovering, loading, configuring, and preparing models for inference within LMDeploy. This includes determining model architectures, selecting appropriate backends, applying chat templates, and handling both text-only Large Language Models (LLMs) and Vision-Language Models (VLMs).

This page provides an overview of the model management infrastructure. For detailed information on specific subsystems:
- Chat template configuration and prompt formatting: see [Chat Templates and Model Configuration](#3.1)
- Model loading from various sources and format conversion: see [Model Loading and Conversion](#3.2)
- Weight and KV cache quantization methods: see [Quantization Techniques](#3.3)

The model management system addresses several key challenges:
1. **Multi-source compatibility**: Loading models from HuggingFace Hub or local directories, with support for Qwen, Llama, InternLM, DeepSeek, and InternVL families [tests/test_lmdeploy/test_model.py:5-55]().
2. **Architecture detection**: Automatically identifying model types and tasks (LLM vs. VLM) from configuration files [lmdeploy/archs.py:151-171]().
3. **Backend routing**: Determining whether a model should use TurboMind (optimized C++/CUDA) or the PyTorch engine based on feature support like window attention or specific head dimensions [lmdeploy/archs.py:12-54]().
4. **Format standardization**: Mapping diverse HuggingFace architectures to optimized internal implementations [lmdeploy/pytorch/models/module_map.py:6-273]().
5. **VLM handling**: Managing multi-modal models with specialized vision encoders and preprocessors [lmdeploy/vl/model/builder.py:40-89]().

## Model Sources and Discovery

LMDeploy supports loading models from multiple sources. When a model path does not exist locally, the system automatically attempts to download it from the configured hub (e.g., HuggingFace or ModelScope).

| Source | Primary Configuration Mechanism |
|--------|------------------|
| HuggingFace Hub | `transformers.AutoConfig.from_pretrained()` [lmdeploy/archs.py:158-159]() |
| Local Path | Direct file system access [lmdeploy/turbomind/supported_models.py:58-61]() |

The `get_model_arch` function handles the initial configuration loading and architecture identification by wrapping `AutoConfig` from the `transformers` library [lmdeploy/archs.py:151-163]().

**Sources:** [lmdeploy/archs.py:151-171](), [lmdeploy/vl/model/builder.py:54-57]()

## Architecture Detection System

Architecture detection is the first step in the model management pipeline, mapping a model path to a specific code entity and configuration object.

Title: Architecture Detection Flow
```mermaid
graph TB
    subgraph "Model_Path_Input"
        MODEL_PATH["model_path<br/>(str)"]
    end
    
    subgraph "Configuration_Loading"
        AUTO_CONFIG["AutoConfig.from_pretrained()"]
        PRETRAINED_CONFIG["PretrainedConfig.from_pretrained()"]
        CONFIG_DICT["config.to_dict()"]
    end
    
    subgraph "Architecture_Extraction"
        ARCH_CHECK1["Check_config['architectures'][0]"]
        ARCH_CHECK2["Check_config['auto_map']"]
        ARCH_CHECK3["Check_config['language_config']"]
    end
    
    subgraph "Return_Values"
        ARCH["arch (str)<br/>e.g., 'LlamaForCausalLM'"]
        CFG["cfg (AutoConfig)"]
    end
    
    MODEL_PATH --> AUTO_CONFIG
    AUTO_CONFIG --> |"Success"| CONFIG_DICT
    AUTO_CONFIG --> |"Exception"| PRETRAINED_CONFIG
    PRETRAINED_CONFIG --> CONFIG_DICT
    
    CONFIG_DICT --> ARCH_CHECK1
    CONFIG_DICT --> ARCH_CHECK2
    CONFIG_DICT --> ARCH_CHECK3
    
    ARCH_CHECK1 --> ARCH
    ARCH_CHECK2 --> ARCH
    ARCH_CHECK3 --> ARCH
    
    CONFIG_DICT --> CFG
    
    ARCH --> GET_MODEL_ARCH["get_model_arch()<br/>returns (arch, cfg)"]
    CFG --> GET_MODEL_ARCH
```

The `get_model_arch()` function follows a hierarchical search strategy to identify the model type [lmdeploy/archs.py:151-171](). For multi-modal models, `check_vl_llm()` determines if the model is a Vision-Language Model by inspecting keys like `language_config`, `vision_config`, or specific architecture strings such as `LlavaForConditionalGeneration`, `Qwen2VLForConditionalGeneration`, or `InternVLChatModel` [lmdeploy/archs.py:96-130]().

**Sources:** [lmdeploy/archs.py:96-171]()

## Backend Compatibility and Selection

LMDeploy selects between the **TurboMind** engine (high-performance C++/CUDA) and the **PyTorch** engine based on architecture support and hardware constraints.

Title: Backend Selection Logic
```mermaid
graph TB
    subgraph "Input"
        MODEL_PATH["model_path"]
    end
    
    subgraph "Architecture_Analysis"
        GET_ARCH["get_model_arch(model_path)"]
        TRITON_CHECK["Check_triton_models_workspace"]
    end
    
    subgraph "Compatibility_Logic"
        SUPPORTED_ARCHS["SUPPORTED_ARCHS_Dict"]
        HEAD_DIM_CHECK["head_dim_==_128?"]
        WINDOW_ATTN_CHECK["use_sliding_window?"]
    end
    
    subgraph "Backend_Selection"
        AUTOGET["autoget_backend()"]
    end
    
    MODEL_PATH --> GET_ARCH
    MODEL_PATH --> TRITON_CHECK
    
    GET_ARCH --> SUPPORTED_ARCHS
    SUPPORTED_ARCHS --> HEAD_DIM_CHECK
    SUPPORTED_ARCHS --> WINDOW_ATTN_CHECK
    
    HEAD_DIM_CHECK --> AUTOGET
    WINDOW_ATTN_CHECK --> |"True"| PYTORCH["PyTorch_Engine"]
    TRITON_CHECK --> |"Exists"| TURBOMIND["TurboMind_Engine"]
    
    AUTOGET --> TURBOMIND
    AUTOGET --> PYTORCH
```

The TurboMind engine supports a wide range of models including Llama (up to 3.2), InternLM (up to 3), Qwen (up to 3.5), and InternVL [lmdeploy/turbomind/supported_models.py:7-32](). However, if a model uses window attention (e.g., Mistral or Qwen1.5 with `use_sliding_window` enabled), the system falls back to the PyTorch engine [docs/en/supported_models/supported_models.md:57-60](). Similarly, TurboMind requires `head_dim` to be 128 for KV cache quantization and inference on certain architectures like Llama 3.2 1B or Qwen2 0.5B [docs/en/supported_models/supported_models.md:58-60]().

**Sources:** [lmdeploy/archs.py:12-54](), [lmdeploy/turbomind/supported_models.py:7-73](), [docs/en/supported_models/supported_models.md:5-60]()

## Model Registry and Mapping

LMDeploy utilizes registries and mapping dictionaries to decouple model definitions from the inference logic.

### Chat Template Registry (`MODELS`)
The `MODELS` registry [lmdeploy/model.py:13]() manages how conversations are formatted into model-specific prompts. It includes templates for models like `internlm`, `llama2`, `qwen`, `baichuan2`, and `deepseek` [tests/test_lmdeploy/test_model.py:5-55]().

- **`ChatTemplateConfig`**: A dataclass for template parameters [lmdeploy/model.py:35-70]().
- **`BaseChatTemplate`**: The base implementation for prompt concatenation [lmdeploy/model.py:113-141]().
- **`HFChatTemplate`**: A wrapper that leverages HuggingFace's `apply_chat_template` via the `hf` registry name [tests/test_lmdeploy/test_model.py:60-67]().

**Sources:** [lmdeploy/model.py:13-109](), [tests/test_lmdeploy/test_model.py:5-55]()

### PyTorch Model Mapping
The PyTorch engine uses a `MODULE_MAP` to associate HuggingFace architecture names with LMDeploy-optimized implementations [lmdeploy/pytorch/models/module_map.py:6-273]().

| HF Architecture | LMDeploy PyTorch Implementation |
|-----------------|---------------------------------|
| `LlamaForCausalLM` | `lmdeploy.pytorch.models.llama.LlamaForCausalLM` [lmdeploy/pytorch/models/module_map.py:15]() |
| `InternLM2ForCausalLM` | `lmdeploy.pytorch.models.internlm2.InternLM2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:70]() |
| `Qwen2ForCausalLM` | `lmdeploy.pytorch.models.qwen2.Qwen2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:135]() |
| `DeepseekV2ForCausalLM` | `lmdeploy.pytorch.models.deepseek_v2.DeepseekV2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:110]() |
| `InternVLChatModel` | `lmdeploy.pytorch.models.internvl.InternVLChatModel` [lmdeploy/pytorch/models/module_map.py:226]() |

**Sources:** [lmdeploy/pytorch/models/module_map.py:1-273]()

## Model Configuration Hierarchy

| Configuration Class | Purpose | Key Attributes |
|---------------------|---------|----------------|
| `ChatTemplateConfig` | Chat template parameters | `model_name`, `system`, `user`, `assistant`, `stop_words` [lmdeploy/model.py:56-69]() |
| `PytorchEngineConfig` | PyTorch backend settings | `tp`, `session_len`, `block_size` [lmdeploy/archs.py:6]() |
| `TurbomindEngineConfig` | TurboMind backend settings | `tp`, `model_format`, `cache_block_seq_len` [lmdeploy/archs.py:6]() |

**Sources:** [lmdeploy/model.py:56-69](), [lmdeploy/archs.py:6-93]()

---

