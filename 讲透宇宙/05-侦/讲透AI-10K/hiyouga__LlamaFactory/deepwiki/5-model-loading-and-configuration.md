<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 5 Model Loading and Configuration · fetched 2026-11-19 -->

# Model Loading and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



This document describes the model loading and configuration system in LlamaFactory. It covers the complete pipeline from loading pretrained models from various hubs through configuration patching, adapter initialization, quantization setup, and attention mechanism configuration. The system is designed to support 100+ model architectures with flexible adapter methods, quantization options, and optimization techniques.

For information about training-specific configurations, see [Training System](#6). For inference engine backends, see [Inference Engines](#7.1). For dataset and data processing configuration, see [Data Pipeline](#4).

---

## System Architecture

The model loading system follows a sequential pipeline that transforms a model from its pretrained state into a training- or inference-ready state. The following diagram shows the high-level flow:

```mermaid
flowchart TD
    Start["User Specifies<br/>ModelArguments"]
    
    Start --> GetKwargs["_get_init_kwargs()<br/>loader.py:56-68"]
    GetKwargs --> LoadTokenizer["load_tokenizer()<br/>loader.py:71-122"]
    GetKwargs --> LoadConfig["load_config()<br/>loader.py:125-128"]
    
    LoadTokenizer --> PatchTokenizer["patch_tokenizer()<br/>patcher.py:39"]
    LoadTokenizer --> LoadProcessor["AutoProcessor.from_pretrained<br/>loader.py:98-111"]
    LoadProcessor --> PatchProcessor["patch_processor()<br/>patcher.py:39"]
    
    LoadConfig --> PatchConfig["patch_config()<br/>patcher.py:39"]
    
    PatchConfig --> ConfigureAttn["configure_attn_implementation()<br/>attention.py:31"]
    PatchConfig --> ConfigureQuant["configure_quantization()<br/>quantization.py:82"]
    PatchConfig --> ConfigureMoe["configure_moe()<br/>moe.py:160"]
    PatchConfig --> ApplyLiger["apply_liger_kernel()<br/>liger_kernel.py:31"]
    
    PatchConfig --> LoadModel["load_model()<br/>loader.py:131-188"]
    
    LoadModel --> CheckUnsloth{use_unsloth?}
    CheckUnsloth -->|Yes| UnslothLoad["load_unsloth_pretrained_model()<br/>unsloth.py:51"]
    CheckUnsloth -->|No| CheckMoD{mixture_of_depths?}
    CheckMoD -->|load| MoDLoad["load_mod_pretrained_model()<br/>mod.py"]
    CheckMoD -->|No| AutoLoad["AutoModelForCausalLM<br/>.from_pretrained()"]
    
    UnslothLoad --> PatchModel
    MoDLoad --> PatchModel
    AutoLoad --> PatchModel["patch_model()<br/>patcher.py:39"]
    
    PatchModel --> InitAdapter["init_adapter()<br/>adapter.py:214"]
    
    InitAdapter --> CheckFinetuning{finetuning_type?}
    CheckFinetuning -->|full| SetupFull["_setup_full_tuning()"]
    CheckFinetuning -->|freeze| SetupFreeze["_setup_freeze_tuning()"]
    CheckFinetuning -->|lora/oft| SetupLora["_setup_lora_tuning()"]
    
    SetupLora --> CheckAdapterPath{adapter_name_or_path?}
    CheckAdapterPath -->|Yes| LoadAdapter["PeftModel.from_pretrained()"]
    CheckAdapterPath -->|No| CreateAdapter["get_peft_model()"]
    
    LoadAdapter --> FinalModel["PreTrainedModel<br/>(ready for training/inference)"]
    CreateAdapter --> FinalModel
    SetupFull --> FinalModel
    SetupFreeze --> FinalModel
```

**Sources:** [src/llamafactory/model/loader.py:131-188](), [src/llamafactory/model/patcher.py:1-40](), [src/llamafactory/model/adapter.py:214-239]()

---

## Core Components

### ModelArguments and Configuration

The system uses a centralized `ModelArguments` class that aggregates all model-related configuration. It inherits from `BaseModelArguments` and incorporates parameters for quantization, attention, and specialized kernels.

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
        +adapter_name_or_path: str
        +quantization_bit: int
        +flash_attn: AttentionFunction
        +rope_scaling: RopeScaling
        +use_unsloth: bool
        +enable_liger_kernel: bool
        +mixture_of_depths: str
        +moe_aux_loss_coef: float
    }
    
    class BaseModelArguments {
        +cache_dir: str
        +use_fast_tokenizer: bool
        +resize_vocab: bool
        +add_tokens: str
        +add_special_tokens: str
        +new_special_tokens_config: str
        +init_special_tokens: str
        +model_revision: str
        +low_cpu_mem_usage: bool
        +trust_remote_code: bool
    }
    
    ModelArguments --|> BaseModelArguments
```

**Sources:** [src/llamafactory/hparams/model_args.py:35-182]()

The `load_tokenizer()` function returns a `TokenizerModule` TypedDict containing the tokenizer and an optional multimodal processor:

| Field | Type | Description |
|-------|------|-------------|
| `tokenizer` | `PreTrainedTokenizer` | Main tokenizer loaded via `AutoTokenizer` [src/llamafactory/model/loader.py:78-91]() |
| `processor` | `ProcessorMixin \| None` | Optional processor for multimodal models [src/llamafactory/model/loader.py:98-111]() |

**Sources:** [src/llamafactory/model/loader.py:51-122]()

---

## Model Loading Pipeline

### Hub Selection and Model Retrieval

LlamaFactory supports loading models from multiple hubs. The `try_download_model_from_other_hub()` function is called within `_get_init_kwargs()` to handle hub-specific logic.

| Hub | Configuration | Behavior |
|-----|---------------|----------|
| Hugging Face | Default | Standard `huggingface.co` access |
| ModelScope | `USE_MODELSCOPE_HUB=1` | Downloads from `modelscope.cn` |
| OpenMind | `USE_OPENMIND_HUB=1` | Downloads from `openmind.cn` |

**Sources:** [src/llamafactory/model/loader.py:56-68](), [src/llamafactory/extras/misc.py:31]()

### Tokenizer and Processor Patching

After loading, the system applies patches to ensure compatibility:
1. **Tokenizer Patching**: `patch_tokenizer()` adjusts padding sides and handles special token initialization [src/llamafactory/model/loader.py:95]().
2. **Processor Patching**: `patch_processor()` configures multimodal settings for models like LLaVA or Qwen-VL [src/llamafactory/model/loader.py:120]().

**Sources:** [src/llamafactory/model/loader.py:71-122](), [src/llamafactory/model/patcher.py:39]()

### Model Loading Pipeline Details
For details, see [Model Loading Pipeline](#5.1).

---

## Specialized Configuration Systems

### Attention Mechanisms
The `configure_attn_implementation()` function maps the user's `flash_attn` argument to the underlying `transformers` implementation. It handles special cases like `gpt_oss` which uses FlashAttention-3.

| `flash_attn` Value | Internal Implementation |
|-------------------|-------------------------|
| `DISABLED` | `eager` |
| `SDPA` | `sdpa` |
| `FA2` | `flash_attention_2` |
| `FA3` | `vllm-flash-attn3` (gpt-oss) |

For details, see [Attention Mechanisms and Optimizations](#5.4).

**Sources:** [src/llamafactory/model/model_utils/attention.py:31-101]()

### Quantization and Precision
The system supports on-the-fly quantization (BitsAndBytes) and loading pre-quantized models (GPTQ, AWQ, AQLM). The `configure_quantization()` function handles the configuration setup before the model is instantiated.

For details, see [Quantization and Precision](#5.3).

**Sources:** [src/llamafactory/model/model_utils/quantization.py:82-164]()

### Adapter System (LoRA/QLoRA/OFT)
Adapters are initialized via `init_adapter()`. This system handles the logic for creating new adapters, resuming from existing ones, or merging adapters for inference.

For details, see [Adapter System (LoRA/QLoRA/OFT)](#5.2).

**Sources:** [src/llamafactory/model/adapter.py:214-239]()

---

## Model Patching and Special Configurations

LlamaFactory applies extensive monkey-patching to support advanced features and fix model-specific issues:
- **MoE Configuration**: `configure_moe()` sets auxiliary loss coefficients and router outputs [src/llamafactory/model/model_utils/moe.py:160]().
- **DeepSpeed ZeRO-3**: `add_z3_leaf_module()` marks MoE blocks as leaf modules to optimize partitioning [src/llamafactory/model/model_utils/moe.py:43]().
- **Liger Kernel**: `apply_liger_kernel()` replaces standard layers with high-performance kernels for supported architectures [src/llamafactory/model/model_utils/liger_kernel.py:31]().
- **Qwen3/Qwen3.5 Patches**: Specific patches for NPU compatibility and packing-sequence forwarding [src/llamafactory/model/patcher.py:53-166]().

For details, see [Model Patching and Special Configurations](#5.5).

**Sources:** [src/llamafactory/model/patcher.py:1-214](), [src/llamafactory/model/model_utils/moe.py:43-158](), [src/llamafactory/model/model_utils/liger_kernel.py:31-110]()

---

