<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 6 Model Management · fetched 2026-11-26 -->

# Model Management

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



This page provides an overview of the model management layer in LLaMA Factory: how models are loaded from disk or hub, patched for compatibility, quantized, and adapted for fine-tuning or inference. It covers the code paths in `src/llamafactory/model/` and the shared constants in `src/llamafactory/extras/constants.py`.

Related pages:
- For argument fields that drive model loading, see [Argument Classes](#4.1).
- For data template and tokenizer behaviour, see [Template System](#5.3).
- For inference engine selection, see [Inference Engines](#8.1).
- For model export and quantization post-training, see [Model Export and Quantization](#10.3).

---

## High-Level Component Map

The model layer is organized into four concerns:

| Concern | Primary file | Key symbols |
|---|---|---|
| Loading | `src/llamafactory/model/loader.py` | `load_tokenizer`, `load_model`, `load_config` |
| Patching | `src/llamafactory/model/patcher.py` | `patch_config`, `patch_model`, `patch_tokenizer`, `patch_processor` |
| Adapters | `src/llamafactory/model/adapter.py` | `init_adapter`, `_setup_lora_tuning`, `_setup_freeze_tuning` |
| Registry / constants | `src/llamafactory/extras/constants.py` | `SUPPORTED_MODELS`, `EngineName`, `QuantizationMethod`, `LAYERNORM_NAMES` |

Multimodal composite model definitions live in `src/llamafactory/model/model_utils/visual.py` [src/llamafactory/model/model_utils/visual.py:55-419]().

**Model Loading Flow**

```mermaid
flowchart TD
    A["load_tokenizer(model_args)"] --> B["_get_init_kwargs(model_args)"]
    B --> C["try_download_model_from_other_hub(model_args)"]
    C --> D["AutoTokenizer.from_pretrained(...)"]
    D --> E["patch_tokenizer(tokenizer, model_args)"]
    D --> F["AutoProcessor.from_pretrained(...)"]
    F --> G["patch_processor(processor, tokenizer, model_args)"]
    A --> H["returns TokenizerModule"]

    I["load_model(tokenizer, model_args, finetuning_args, is_trainable, add_valuehead)"] --> J["_get_init_kwargs(model_args)"]
    J --> K["load_config(model_args)"]
    K --> L["patch_config(config, tokenizer, model_args, init_kwargs, is_trainable)"]
    L --> M["apply_liger_kernel(...)"]
    M --> N{"special loader?"}
    N -- "use_unsloth" --> P["load_unsloth_pretrained_model(...)"]
    N -- "mixture_of_depths" --> MOD["load_mod_pretrained_model(...)"]
    N -- "default" --> Q["AutoModelForCausalLM / AutoModelForImageTextToText / etc."]
    P & MOD & Q --> R["patch_model(model, tokenizer, model_args, is_trainable, add_valuehead)"]
    R --> S["init_adapter(config, model, model_args, finetuning_args, is_trainable)"]
    S --> T["AutoModelForCausalLMWithValueHead (optional)"]
    T --> U["returns PreTrainedModel"]
```

Sources: [src/llamafactory/model/loader.py:57-247](), [src/llamafactory/model/loader.py:145-177]()

---

## Model Loading

The two primary entry points are `load_tokenizer` and `load_model` in `src/llamafactory/model/loader.py`.

### `load_tokenizer`
[src/llamafactory/model/loader.py:71-123]()

1. Calls `_get_init_kwargs` to resolve `trust_remote_code`, `cache_dir`, `revision`, and `token`. This also calls `try_download_model_from_other_hub`, which resolves the hub source (HuggingFace, ModelScope, OpenMind) from `model_args.model_name_or_path` [src/llamafactory/model/loader.py:56-68]().
2. Loads the tokenizer via `AutoTokenizer.from_pretrained`. If the first attempt fails (e.g., fast tokenizer not available), it retries with `use_fast` inverted [src/llamafactory/model/loader.py:78-93]().
3. Calls `patch_tokenizer` to apply any token additions, vocab resize flags, or max-length extensions [src/llamafactory/model/loader.py:95-95]().
4. Attempts `AutoProcessor.from_pretrained` for multimodal models. If the result is not a `Processor` subclass, it is discarded [src/llamafactory/model/loader.py:98-117]().
5. Calls `patch_processor` to stamp vision-related settings (`image_max_pixels`, `video_fps`, etc.) onto the processor [src/llamafactory/model/loader.py:120-120]().
6. Returns a `TokenizerModule` typed dict with keys `tokenizer` and `processor`.

### `load_model`
[src/llamafactory/model/loader.py:131-247]()

1. Resolves init kwargs, then calls `load_config` → `AutoConfig.from_pretrained` [src/llamafactory/model/loader.py:139-140]().
2. Passes the config to `patch_config`, which configures attention implementation, RoPE scaling, quantization, MoE settings, and visual model quirks [src/llamafactory/model/loader.py:141-141]().
3. Applies Liger kernel fusions if `enable_liger_kernel` is set [src/llamafactory/model/loader.py:142-142]().
4. Selects the model loading class based on config type [src/llamafactory/model/loader.py:159-166]():

| Config type match | Load class used |
|---|---|
| In `AutoModelForImageTextToText._model_mapping` | `AutoModelForImageTextToText` |
| In `AutoModelForSeq2SeqLM._model_mapping` | `AutoModelForSeq2SeqLM` |
| In `AutoModelForTextToWaveform._model_mapping` | `AutoModelForTextToWaveform` |
| Otherwise | `AutoModelForCausalLM` |

5. For Qwen2.5-Omni and Qwen3-Omni models, extracts the `.thinker` sub-model after loading [src/llamafactory/model/loader.py:172-173]().
6. Calls `patch_model` to fix generation config, resize embeddings, and prepare gradient checkpointing [src/llamafactory/model/loader.py:178-178]().
7. Calls `init_adapter` to attach or create adapters [src/llamafactory/model/loader.py:181-181]().
8. Optionally wraps the model with `AutoModelForCausalLMWithValueHead` for reward modelling or PPO [src/llamafactory/model/loader.py:183-193]().

Sources: [src/llamafactory/model/loader.py:56-247]()

---

## Model Patching and Configuration

`src/llamafactory/model/patcher.py` provides functions that modify objects before and after model instantiation.

### `patch_config`
[src/llamafactory/model/patcher.py:126-193]()

Applied to the `PretrainedConfig` object before weights are loaded:

| Sub-function called | Purpose |
|---|---|
| `configure_attn_implementation` | Selects FlashAttention-2, FA3, SDPA, or eager [src/llamafactory/model/model_utils/attention.py:31-102]() |
| `configure_rope` | Sets RoPE scaling (linear / dynamic / yarn / llama3) [src/llamafactory/model/model_utils/rope.py:22-105]() |
| `configure_quantization` | Prepares BnB, GPTQ, AWQ, EETQ, HQQ, or FP8 [src/llamafactory/model/model_utils/quantization.py:82-205]() |
| `configure_moe` | Sets `output_router_logits=True` and `aux_loss_coef` [src/llamafactory/model/model_utils/moe.py:160-205]() |
| `configure_visual_model` | Mirrors `hidden_size` for composite models [src/llamafactory/model/model_utils/visual.py:129-199]() |

### `patch_model`
[src/llamafactory/model/patcher.py:195-243]()

Applied after the model is instantiated:
- Fixes `generation_config.do_sample` logic [src/llamafactory/model/patcher.py:205-212]().
- Calls `resize_embedding_layer` if `resize_vocab=True` [src/llamafactory/model/patcher.py:219-219]().
- Calls `prepare_model_for_training` (gradient checkpointing) and `add_z3_leaf_module` (DeepSpeed ZeRO-3 optimization) [src/llamafactory/model/patcher.py:222-225]().

Sources: [src/llamafactory/model/patcher.py:1-243](), [src/llamafactory/model/model_utils/moe.py:43-158]()

---

## Adapter System

`init_adapter` in `src/llamafactory/model/adapter.py` dispatches to tuning methods based on `finetuning_args.finetuning_type` [src/llamafactory/model/adapter.py:330-367]().

**Adapter Dispatch Flow**

```mermaid
flowchart TD
    A["init_adapter(config, model, model_args, finetuning_args, is_trainable)"] --> B{"finetuning_type?"}
    B -- "full" --> C["_setup_full_tuning(...)"]
    B -- "freeze" --> D["_setup_freeze_tuning(...)"]
    B -- "lora / oft" --> E["_setup_lora_tuning(...)"]

    C --> C1["Freeze vision/LM via get_forbidden_modules"]
    D --> D1["Freeze all but last N layers or specific modules"]
    E --> E1{"adapter_name_or_path?"}
    E1 -- "yes" --> E2["PeftModel.from_pretrained"]
    E1 -- "no" --> E3["get_peft_model with LoraConfig/OFTConfig"]
```

Sources: [src/llamafactory/model/adapter.py:38-367]()

### LoRA / OFT Tuning
[src/llamafactory/model/adapter.py:141-318]()

Target modules are resolved by `find_all_linear_modules` [src/llamafactory/model/model_utils/misc.py:28-52]() if not specified. Supported features include:
- **DoRA**: Enabled via `use_dora` in `LoraConfig` [src/llamafactory/model/adapter.py:252-252]().
- **PiSSA**: Initialized via `pissa_init` flags [src/llamafactory/model/adapter.py:260-264]().
- **Unsloth**: Specialized loading for LoRA training [src/llamafactory/model/model_utils/unsloth.py:68-79]().

---

## Model Registry and Constants

`src/llamafactory/extras/constants.py` defines supported models and enums [src/llamafactory/extras/constants.py:114-168]().

| Constant | Purpose |
|---|---|
| `IGNORE_INDEX` | Value used to mask labels in loss calculation (-100) [src/llamafactory/extras/constants.py:26-26]() |
| `LAYERNORM_NAMES` | Module names to identify normalization layers for upcasting [src/llamafactory/extras/constants.py:30-30]() |
| `QuantizationMethod` | Enum for supported backends (BNB, GPTQ, AWQ, EETQ, etc.) [src/llamafactory/extras/constants.py:46-56]() |
| `AttentionFunction` | Enum for `fa2`, `fa3`, `sdpa`, `eager` [src/llamafactory/extras/constants.py:73-79]() |

---

## Sub-Pages

Detailed documentation for each concern is available in the child pages:

| Sub-page | Topic |
|---|---|
| [Model Loading](#6.1) | `load_tokenizer`, `load_model`, hub selection, processor loading |
| [Model Patching and Configuration](#6.2) | `patch_config`, `patch_model`, attention, MoE, RoPE, DeepSpeed Zero-3 |
| [Adapter System](#6.3) | LoRA, QLoRA, DoRA, PiSSA, OFT, PEFT integration, adapter merging |
| [Model Registry and Constants](#6.4) | `SUPPORTED_MODELS`, `LAYERNORM_NAMES`, `IGNORE_INDEX`, enums |

---

