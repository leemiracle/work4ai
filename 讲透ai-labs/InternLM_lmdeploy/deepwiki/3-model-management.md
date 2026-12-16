<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 3 Model Management · fetched 2026-11-19 -->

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
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/tokenizer.py](lmdeploy/tokenizer.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)
- [tests/test_lmdeploy/test_tokenizer.py](tests/test_lmdeploy/test_tokenizer.py)
- [tests/test_lmdeploy/test_vl/test_hf_chat_template.py](tests/test_lmdeploy/test_vl/test_hf_chat_template.py)
- [tests/test_lmdeploy/test_vl/test_nonhf_chat_template.py](tests/test_lmdeploy/test_vl/test_nonhf_chat_template.py)

</details>



## Overview

Model Management in LMDeploy refers to the comprehensive system responsible for discovering, loading, configuring, and preparing models for efficient inference. It supports a variety of Large Language Models (LLMs) and Vision-Language Models (VLMs) from diverse sources, including local directories and popular hubs like HuggingFace.

Core responsibilities of this system include:
- Model architecture detection
- Backend engine selection (TurboMind or PyTorch)
- Chat prompt template application
- Tokenization and detokenization
- Model loading and format conversion
- Optimization tasks such as quantization and tensor parallelism

This page provides a high-level overview of how LMDeploy manages these aspects. For detailed technical information, please refer to the respective child pages:
- Chat Templates and Tokenization: [Chat Templates and Tokenization](#3.1)
- Model Loading and Conversion: [Model Loading and Conversion](#3.2)
- Quantization Techniques: [Quantization Techniques](#3.3)

---

## Model Sources and Discovery

LMDeploy supports models located in:
- Local directories (e.g., converted TurboMind format or local checkpoints)
- Remote HuggingFace or ModelScope repositories

If a model path is non-existent locally, LMDeploy automatically fetches it from the specified hub using utility functions like `get_model()` [lmdeploy/vl/model/builder.py:51-54]().

For tokenizer initialization, LMDeploy relies on HuggingFace’s `AutoTokenizer` for consistent handling, including support for `trust_remote_code` modes that enable custom tokenizer classes [lmdeploy/tokenizer.py:46-50]().

The `get_model_arch()` function serves as the entry point to load the model configuration from the local path or remote hub, returning both the architecture string identifier and pretrained config object that downstream components rely on [lmdeploy/archs.py:135-155]().

**Sources:**  
[lmdeploy/archs.py:135-155](), [lmdeploy/tokenizer.py:46-50](), [lmdeploy/vl/model/builder.py:51-54]()

---

## Architecture Detection System

Identifying the architecture of a model is fundamental to selecting appropriate model handlers, backends, and loading logic. The `get_model_arch()` function implements a tiered strategy:

```mermaid
%% Architecture Detection Flow
graph TB
  MP["model_path (str)"] --> CFG_LOAD["config_from_pretrained(model_path)"]
  CFG_LOAD --> CFG_DICT["cfg.to_dict()"]

  CFG_DICT --> ARCH1["cfg['architectures'][0]"]
  CFG_DICT --> ARCH2["cfg['auto_map']"]
  CFG_DICT --> ARCH3["cfg['language_config']['auto_map']"]

  subgraph ArchExtraction
    ARCH1
    ARCH2
    ARCH3
  end

  ArchExtraction --> ARCH["arch (str), e.g. 'LlamaForCausalLM'"]
  CFG_LOAD --> CFG["cfg (PretrainedConfig)"]

  return_values["Return (arch, cfg)"] --> ARCH
  return_values --> CFG
```

Key notes:
- The function tries to extract the primary model class name from the config's `architectures` field first.
- If not found, it probes `auto_map` and nested `language_config` for autoregressive causal LM classes.
- Results guide later processes in model registry lookup and engine configuration.

LMDeploy also uses `check_vl_llm()` to detect if a model is a Vision-Language Model (VLM) by inspecting config fields like `vision_config` and specific architecture names [lmdeploy/archs.py:84-114]().

**Sources:**  
[lmdeploy/archs.py:135-160](), [lmdeploy/archs.py:84-114]()

---

## Backend Compatibility and Selection

Depending on model architecture and supported features, LMDeploy routes inference to either the **TurboMind** engine (highly optimized C++/CUDA) or the **PyTorch** engine (pure Python with CUDA support). Backend selection is performed by `autoget_backend()`:

```mermaid
%% Backend Selection Logic
graph TB
  MP["model_path"] --> ARCH_GET["get_model_arch(model_path)"]
  MP --> TRITON_CHECK["Check triton_models directory"]

  ARCH_GET --> SUPPORTED["Is arch in TurboMind SUPPORTED_ARCHS?"]
  SUPPORTED -->|Yes| QUANT_CHECK["Check quant_method (e.g. smooth_quant)"]
  QUANT_CHECK -->|smooth_quant| PYTORCH_BACKEND["Use PyTorch Engine"]
  QUANT_CHECK -->|else| WINDOW_ATTN_CHECK["Does model use window attention?"]
  WINDOW_ATTN_CHECK -->|True| PYTORCH_BACKEND
  WINDOW_ATTN_CHECK -->|False| TURBOMIND_BACKEND["Use TurboMind Engine"]

  TRITON_CHECK -->|Exists| TURBOMIND_BACKEND
  TURBOMIND_BACKEND --> AUTOGET["autoget_backend() returns 'turbomind'"]
  PYTORCH_BACKEND --> AUTOGET2["autoget_backend() returns 'pytorch'"]
```

Summary:
- TurboMind supports a wide set of models including Llama (up to 3.2), InternLM, Qwen (up to 3.5), InternVL, and other advanced architectures [lmdeploy/turbomind/supported_models.py:7-76]() and [docs/en/supported_models/supported_models.md:5-53]() .
- If model uses window attention (e.g., Mistral, Qwen1.5 with `use_sliding_window`), TurboMind does not support it, and system falls back to PyTorch.
- Models with quantization methods incompatible with TurboMind (e.g., SmoothQuant) also fall back to PyTorch.
- The presence of a local `triton_models` directory is a direct signal to use TurboMind’s engine.

**Sources:**  
[lmdeploy/archs.py:10-51](), [lmdeploy/turbomind/supported_models.py:7-76](), [docs/en/supported_models/supported_models.md:5-53]()

---

## Model Registry and Mapping

LMDeploy maintains two core registries to map user-facing model identifiers to implementation classes and logic:

### Chat Template Registry (`MODELS`)

The chat template abstraction governs how user inputs are formatted into prompts sent to models.

- `MODELS` is a registry of chat template handlers keyed by model name [lmdeploy/model.py:14]()  
- Templates are defined as dataclasses `ChatTemplateConfig` holding parameters like system prompts, user/assistant prompt delimiters, and model capability (`'chat'`, `'completion'`, etc.) [lmdeploy/model.py:36-70]()  
- `BaseChatTemplate` provides generic prompt concatenation logic [lmdeploy/model.py:114-142]()  
- Many supported models provide specialized templates registered in `MODELS`, including `hf` which wraps HuggingFace's own chat template methods [tests/test_lmdeploy/test_model.py:5-55]()  
- The config supports serializing from and to JSON for ease of editing and reuse [lmdeploy/model.py:83-111]()

This abstraction enables consistent chat interactions tailored individually per model architecture or brand.

### PyTorch Model Module Mapping

For the PyTorch engine, LMDeploy maps HuggingFace architecture class names to internal optimized implementations via the `MODULE_MAP`:

| HuggingFace Architecture                        | LMDeploy PyTorch Implementation Path                                |
| ---------------------------------------------- | ------------------------------------------------------------------ |
| `LlamaForCausalLM`                             | `lmdeploy.pytorch.models.llama.LlamaForCausalLM`                  |
| `InternLM2ForCausalLM`                         | `lmdeploy.pytorch.models.internlm2.InternLM2ForCausalLM`          |
| `Qwen3ForCausalLM`                             | `lmdeploy.pytorch.models.qwen3.Qwen3ForCausalLM`                  |
| `DeepseekV3ForCausalLM`                        | `lmdeploy.pytorch.models.deepseek_v2.DeepseekV2ForCausalLM`       |
| `InternVLChatModel`                            | `lmdeploy.pytorch.models.internvl.InternVLChatModel`              |

This modular design allows extending support for new models by registering new classes within `MODULE_MAP` [lmdeploy/pytorch/models/module_map.py:1-273]().

**Sources:**  
[lmdeploy/model.py:14-110](), [tests/test_lmdeploy/test_model.py:5-55](), [lmdeploy/pytorch/models/module_map.py:1-273]()

---

## Model Configuration Hierarchy

LMDeploy uses layered configuration classes to parameterize model behavior and the inference environment:

| Configuration Class         | Purpose                                   | Key Attributes                                                                                       |
|----------------------------|-------------------------------------------|----------------------------------------------------------------------------------------------------|
| `ChatTemplateConfig`       | Parameters for chat prompt formatting     | `model_name`, `system`, `user`, `assistant`, `stop_words` [lmdeploy/model.py:57-70]()              |
| `PytorchEngineConfig`      | PyTorch backend engine settings           | `tp` (tensor parallelism), `session_len`, `block_size`, etc. [lmdeploy/archs.py:4]()               |
| `TurbomindEngineConfig`    | TurboMind backend engine settings         | `tp`, `model_format`, `cache_block_seq_len`, and other tuning parameters [lmdeploy/archs.py:4]()   |

These configs can be auto-generated or customized and passed through in the loading pipeline to finely control model deployment aspects such as parallelism and memory options.

**Sources:**  
[lmdeploy/model.py:57-70](), [lmdeploy/archs.py:4-90]()

---

## Integration with Vision-Language Models (VLMs)

LMDeploy also handles multi-modal models with vision encoders via specialized builders:

- The VL builder function `load_vl_model()` supports loading vision models along with optional LLM backbones, conditional on the backend and configuration [lmdeploy/vl/model/builder.py:37-86]()  
- The system matches HuggingFace configs with registered VLM classes in `VISION_MODELS` and builds preprocessors accordingly  
- TurboMind may run vision encoders natively in C++, while PyTorch runs the full model including vision and language components.

This separation allows efficient multi-modal inference leveraging LMDeploy’s flexible backend framework.

---

## Summary: Model Management Workflow

```mermaid
%% High-Level Model Management Workflow
graph TD
  UserInput["User provides model path or ID"] --> SourceCheck["Check Local Path / Download (get_model)"]

  SourceCheck --> LoadConfig["Load Config & Detect Architecture (get_model_arch)"]

  LoadConfig --> BackendSelect["Select Backend (autoget_backend)"]

  BackendSelect --> |TurboMind| TurboMindLoad["TurboMind Model Loader"]
  BackendSelect --> |PyTorch| PyTorchLoad["PyTorch Model Loader"]

  TurboMindLoad --> ChatTemplateCreate["Instantiate Chat Template (ChatTemplateConfig + MODELS)"]
  PyTorchLoad --> ChatTemplateCreate

  ChatTemplateCreate --> TokenizerInit["Initialize Tokenizer (HuggingFaceTokenizer)"]

  TokenizerInit --> Quantization["Apply Quantization (if enabled)"]

  Quantization --> ReadyForServing["Model ready for inference serving"]
```

This schematic maps the user-facing natural language elements such as "model path" and "chat template" to explicit code entities like `get_model_arch()`, `autoget_backend()`, `ChatTemplateConfig`, and `HuggingFaceTokenizer`.

---

# Child Pages for Details

- **[Chat Templates and Tokenization](#3.1)**  
  Covers chat template system, registry, HuggingFace fallback, tokenization, and detokenization layers in detail.

- **[Model Loading and Conversion](#3.2)**  
  Explains model loading mechanics, weight loaders, TurboMind conversion, tensor parallelism, and export options.

- **[Quantization Techniques](#3.3)**  
  Describes the supported quantization algorithms (AWQ, SmoothQuant, GPTQ, INT4/8, FP8), calibration pipelines, and tradeoffs.

---

# References

- lmdeploy/model.py:1-181  
- lmdeploy/archs.py:1-160  
- lmdeploy/turbomind/supported_models.py:1-77  
- lmdeploy/pytorch/models/module_map.py:1-273  
- lmdeploy/tokenizer.py:1-171  
- lmdeploy/vl/model/builder.py:1-87  
- docs/en/supported_models/supported_models.md:1-54  
- tests/test_lmdeploy/test_model.py:1-55

---

