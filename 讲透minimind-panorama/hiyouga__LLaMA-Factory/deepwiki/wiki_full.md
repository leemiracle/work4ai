# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



LLaMA Factory is a unified fine-tuning framework for 100+ large language models. It provides a complete platform for training, evaluating, and deploying LLMs through a CLI, a Gradio-based web UI (LlamaBoard), and an OpenAI-compatible HTTP API. The framework is designed to handle the full lifecycle of model development, from data preparation to production deployment.

## Key Features

| Feature Area | Details |
|---|---|
| **Model support** | 100+ models: LLaMA, Qwen, DeepSeek, Mistral, Gemma, GLM, Phi, and multimodal variants |
| **Training stages** | Pre-training, SFT, reward modeling, PPO, DPO, KTO, ORPO, SimPO |
| **Fine-tuning methods** | Full-tuning, freeze-tuning, LoRA, OFT; QLoRA/QOFT at 2/3/4/5/6/8-bit |
| **Quantization backends** | AQLM, AWQ, GPTQ, LLM.int8 (bitsandbytes), HQQ, EETQ |
| **Advanced optimizers** | GaLore, BAdam, APOLLO, Adam-mini, Muon, LoRA+, DoRA, PiSSA, LongLoRA |
| **Speed / memory** | FlashAttention-2, Unsloth, Liger Kernel, RoPE scaling, NEFTune, gradient checkpointing |
| **Multimodal tasks** | Image understanding, video recognition, audio understanding, tool calling |
| **Inference backends** | HuggingFace, vLLM, SGLang, KTransformers |
| **Hardware platforms** | NVIDIA CUDA, Ascend NPU, AMD ROCm |
| **Experiment tracking** | TensorBoard, W&B, MLflow, SwanLab |

Sources: [README.md:103-112](), [src/llamafactory/extras/constants.py:125-132](), [src/llamafactory/extras/constants.py:168-180]()

## Core Architecture

LLaMA Factory is organized into distinct functional layers. The entry point is `llamafactory-cli` (defined in [src/llamafactory/cli.py:16-24]()) which delegates to `launcher.launch()` in [src/llamafactory/launcher.py](). For a deep dive into subsystems, see [System Architecture](#1.1).

### Entry Point and Routing

**Diagram: CLI Entry Point to Subsystems**

```mermaid
graph TD
    CLI["llamafactory-cli\nsrc/llamafactory/cli.py :: main()"]
    Launcher["launcher.launch()\nsrc/llamafactory/launcher.py"]

    CLI --> Launcher

    Launcher --> |"train (torchrun or direct)"| RunExp["run_exp()\nsrc/llamafactory/train/tuner.py"]
    Launcher --> |"chat"| RunChat["run_chat()\nsrc/llamafactory/chat/chat_model.py"]
    Launcher --> |"api"| RunAPI["run_api()\nsrc/llamafactory/api/app.py"]
    Launcher --> |"export"| ExportModel["export_model()\nsrc/llamafactory/train/tuner.py"]
    Launcher --> |"webui"| RunWebUI["run_web_ui()\nsrc/llamafactory/webui/interface.py"]
    Launcher --> |"webchat"| RunWebDemo["run_web_ui()\nsrc/llamafactory/webui/interface.py"]
    Launcher --> |"env"| PrintEnv["print_env()\nsrc/llamafactory/extras/env.py"]
```

Sources: [src/llamafactory/cli.py:16-24](), [src/llamafactory/launcher.py:44-118]()

### Full System Data Flow

**Diagram: Core Subsystem Relationships and Code Entities**

```mermaid
graph TB
    subgraph "Entry / Config"
        ArgParser["get_train_args() / get_infer_args()\nsrc/llamafactory/hparams/parser.py"]
        DatasetInfo["data/dataset_info.json"]
        YAML["YAML / JSON config file"]
    end

    subgraph "Model Layer"
        LoadTok["load_tokenizer()\nsrc/llamafactory/model/loader.py"]
        LoadModel["load_model()\nsrc/llamafactory/model/loader.py"]
        PatchModel["patch_config() / patch_model()\nsrc/llamafactory/model/patcher.py"]
        InitAdapter["init_adapter()\nsrc/llamafactory/model/adapter.py"]
    end

    subgraph "Data Layer"
        GetDataset["get_dataset()\nsrc/llamafactory/data/loader.py"]
        GetTemplate["get_template_and_fix_tokenizer()\nsrc/llamafactory/data/template.py"]
        Collators["SFTDataCollatorWith4DAttentionMask\nPairwiseDataCollatorWithPadding\nsrc/llamafactory/data/collator.py"]
    end

    subgraph "Training"
        Tuner["run_exp()\nsrc/llamafactory/train/tuner.py"]
        Trainers["CustomSeq2SeqTrainer\nCustomDPOTrainer / PairwiseTrainer\nCustomPPOTrainer / CustomKTOTrainer"]
        Callbacks["src/llamafactory/train/callbacks.py"]
    end

    subgraph "Inference"
        ChatModel["ChatModel\nsrc/llamafactory/chat/chat_model.py"]
        BaseEngine["BaseEngine (abstract)\nsrc/llamafactory/chat/base_engine.py"]
        HFEng["HuggingfaceEngine"]
        VLLMEng["VllmEngine"]
        SGLEng["SGLangEngine"]
    end

    YAML --> ArgParser
    ArgParser --> LoadTok
    ArgParser --> LoadModel
    DatasetInfo --> GetDataset
    ArgParser --> GetDataset
    GetTemplate --> GetDataset
    LoadTok --> GetTemplate

    LoadModel --> PatchModel
    PatchModel --> InitAdapter

    GetDataset --> Collators
    Collators --> Trainers
    InitAdapter --> Trainers
    Callbacks --> Trainers
    Tuner --> Trainers

    InitAdapter --> ChatModel
    ChatModel --> BaseEngine
    BaseEngine --> HFEng
    BaseEngine --> VLLMEng
    BaseEngine --> SGLEng

    ChatModel --> API["run_api()\nsrc/llamafactory/api/app.py"]
    ChatModel --> WebUI["Engine / Runner\nsrc/llamafactory/webui/engine.py"]
```

Sources: [src/llamafactory/chat/chat_model.py:47-75](), [src/llamafactory/chat/base_engine.py:18-20](), [src/llamafactory/data/template.py:41-59](), [src/llamafactory/launcher.py:44-118]()

### CLI Commands

The `llamafactory-cli` console script is the primary interface for users.

| Command | Handler | Description |
|---------|---------|-------------|
| `train` | `run_exp()` | Train a model; uses `torchrun` automatically for distributed tasks [src/llamafactory/launcher.py:60-95]() |
| `chat` | `run_chat()` | Interactive CLI chat [src/llamafactory/chat/chat_model.py:163-170]() |
| `api` | `run_api()` | OpenAI-compatible HTTP API server |
| `export` | `export_model()` | Merge LoRA adapters, quantize, push to Hub |
| `webui` | `run_web_ui()` | Full LlamaBoard Gradio UI |
| `env` | `print_env()` | Print dependency versions and hardware info |

Sources: [src/llamafactory/launcher.py:44-118](), [examples/README.md:18-34]()

## Supported Models

Models are registered in [src/llamafactory/extras/constants.py](). Each model family has an associated chat template registered in [src/llamafactory/data/template.py]().

### Model Families (Selected)

| Model Family | Template name(s) | Notes |
|---|---|---|
| Llama 3 / 4 | `llama3`, `llama4` | Supports Llama 3.3 [src/llamafactory/extras/constants.py:108-109]() |
| Qwen2 / Qwen3 | `qwen`, `qwen3` | Includes thinking variants [src/llamafactory/extras/constants.py:67-73]() |
| DeepSeek V3 / R1 | `deepseek3`, `deepseekr1` | MoE and reasoning support [src/llamafactory/extras/constants.py:79-81]() |
| Gemma 2 / 3 | `gemma`, `gemma3` | [src/llamafactory/extras/constants.py:95]() |
| Multimodal | `llava`, `qwen2_vl` | Image, Video, and Audio support [src/llamafactory/extras/constants.py:111-112]() |

Sources: [src/llamafactory/extras/constants.py:58-109](), [README.md:105-110]()

## Training Approaches

### Training Stages

Selected via the `stage` field in `FinetuningArguments`.

| `stage` value | Workflow function | Description |
|---|---|---|
| `pt` | `run_pt()` | Continuous pre-training on raw text |
| `sft` | `run_sft()` | Supervised fine-tuning on instruction pairs |
| `rm` | `run_rm()` | Reward model training (Pairwise) |
| `dpo` | `run_dpo()` | DPO, ORPO, SimPO preference learning |
| `kto` | `run_kto()` | Kahneman-Tversky optimization |

Sources: [src/llamafactory/extras/constants.py:125-132](), [examples/README.md:40-81]()

### Fine-Tuning Methods

Controlled by `finetuning_type` in `FinetuningArguments`.

| Method | `finetuning_type` | Description |
|---|---|---|
| Full-tuning | `full` | All parameters trained [src/llamafactory/extras/constants.py:93]() |
| Freeze-tuning | `freeze` | Selected layers frozen |
| LoRA | `lora` | Parameter-efficient adapter training [src/llamafactory/extras/constants.py:113]() |
| OFT | `oft` | Orthogonal fine-tuning [src/llamafactory/extras/constants.py:113]() |

Sources: [src/llamafactory/extras/constants.py:93-113](), [examples/README.md:221-293]()

## Advanced Features

### Speed and Memory Optimization

LLaMA Factory integrates several techniques to optimize throughput and VRAM usage:
- **FlashAttention-2**: `flash_attn: fa2` [src/llamafactory/extras/constants.py:151]()
- **Liger Kernel**: Fused kernels for faster training [README.md:109]()
- **Sequence Packing**: Efficient batching for varying sequence lengths [src/llamafactory/model/model_utils/packing.py:50-73]()
- **LongLoRA**: Shifted sparse attention for context extension [src/llamafactory/model/model_utils/longlora.py:91-104]()

### Multimodal and Tool Use
- **Multimodal**: The `mm_plugin` system handles image, video, and audio inputs [src/llamafactory/data/template.py:25]().
- **Tool Calling**: Supports function calling via `ToolUtils` and specialized formatters [src/llamafactory/data/template.py:24]().

Sources: [src/llamafactory/model/model_utils/packing.py:50-73](), [src/llamafactory/model/model_utils/longlora.py:91-104](), [README.md:109-110]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)
- [src/llamafactory/v1/config/training_args.py](src/llamafactory/v1/config/training_args.py)
- [src/llamafactory/v1/core/base_trainer.py](src/llamafactory/v1/core/base_trainer.py)
- [src/llamafactory/v1/core/model_engine.py](src/llamafactory/v1/core/model_engine.py)
- [src/llamafactory/v1/core/utils/batching.py](src/llamafactory/v1/core/utils/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py)

</details>



This page describes the major subsystems of LLaMA Factory and how they interconnect. The framework is organized into distinct layers: a CLI entry point, an argument parsing layer, model loading and patching, a data pipeline, training workflows, and inference/serving interfaces.

For the CLI command reference, see page 3. For argument class details, see page 4. For data pipeline specifics, see page 5. For model loading, see page 6. For training details, see page 7. For inference, see page 8.

## System Overview

LLaMA Factory is organized into six major subsystems that connect the user-facing interfaces to the underlying model and data infrastructure.

**Top-Level Component Diagram**

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["llamafactory-cli\ncli.py + launcher.py"]
        YAML["YAML / JSON Config Files"]
        Docker["Docker Images\ncuda / npu / rocm"]
    end

    subgraph "Argument Parsing (hparams/)"
        ArgParser["get_train_args / get_infer_args / get_eval_args\nhparams/parser.py"]
        ModelArgs["ModelArguments"]
        DataArgs["DataArguments"]
        TrainArgs["TrainingArguments"]
        FTArgs["FinetuningArguments"]
        GenArgs["GeneratingArguments"]
    end

    subgraph "Training Pipeline (train/)"
        Tuner["run_exp()\ntrain/tuner.py"]
        SFT["run_sft()"]
        DPO["run_dpo()"]
        PPO["run_ppo()"]
        PT["run_pt()"]
        RM["run_rm()"]
        KTO["run_kto()"]
    end

    subgraph "Data Pipeline (data/)"
        GetDataset["get_dataset()"]
        Template["Template\ntemplate.py"]
        MMPlugin["BasePlugin\nmm_plugin.py"]
        Collator["SFTDataCollatorWith4DAttentionMask\ncollator.py"]
    end

    subgraph "Model Layer (model/)"
        LoadModel["load_model()\nloader.py"]
        LoadTokenizer["load_tokenizer()\nloader.py"]
        PatchConfig["patch_config()\npatcher.py"]
        PatchModel["patch_model()\npatcher.py"]
        Adapter["init_adapter()\nadapter.py"]
    end

    subgraph "Inference (chat/)"
        ChatModel["ChatModel\nchat_model.py"]
        HFEngine["HuggingfaceEngine\nhf_engine.py"]
        VllmEngine["VllmEngine\nvllm_engine.py"]
        SGLangEngine["SGLangEngine\nsglang_engine.py"]
    end

    subgraph "Serving Interfaces"
        APIServer["FastAPI app\napi/app.py"]
        WebUI["Engine / Runner\nwebui/engine.py"]
    end

    CLI --> ArgParser
    YAML --> ArgParser
    ArgParser --> ModelArgs & DataArgs & TrainArgs & FTArgs & GenArgs
    ArgParser --> Tuner
    ArgParser --> ChatModel

    Tuner --> SFT & DPO & PPO & PT & RM & KTO
    SFT --> GetDataset
    GetDataset --> Template --> MMPlugin --> Collator

    SFT --> LoadModel
    LoadModel --> LoadTokenizer
    LoadModel --> PatchConfig --> PatchModel --> Adapter

    ChatModel --> HFEngine & VllmEngine & SGLangEngine
    APIServer --> ChatModel
    WebUI --> ChatModel
    WebUI -.->|"subprocess: llamafactory-cli train"| Tuner
```

Sources: [src/llamafactory/cli.py:16-31](), [src/llamafactory/launcher.py:1-50](), [src/llamafactory/hparams/parser.py:51-62](), [src/llamafactory/chat/chat_model.py:1-50]()

## CLI and Entry Points

The `llamafactory-cli` command is the primary user-facing entry point. Its routing logic lives in two files:

| File | Role |
|---|---|
| `src/llamafactory/cli.py` | Calls `launcher.launch()`. Optionally routes to `v1/launcher` if `USE_V1` env var is set [src/llamafactory/cli.py:19-24](). |
| `src/llamafactory/launcher.py` | Parses the sub-command, decides between direct execution and `torchrun` (multi-GPU), then dispatches. |

The available sub-commands and their dispatch targets are:

| Sub-command | Dispatches to |
|---|---|
| `train` | `run_exp()` in `train/tuner.py` |
| `chat` | `run_chat()` via `ChatModel` in `chat/chat_model.py` |
| `api` | `run_api()` in `api/app.py` |
| `webui` | `run_web_ui()` in `webui/engine.py` |
| `export` | `export_model()` in `train/tuner.py` |
| `env` | `print_env()` in `extras/env.py` |

Sources: [src/llamafactory/cli.py:16-24](), [src/llamafactory/launcher.py:1-50]()

## Argument Parsing

All configuration — whether supplied via CLI flags, YAML files, or Python dicts — passes through `hparams/parser.py`. The three public entry points are:

- `get_train_args()` — returns `(ModelArguments, DataArguments, TrainingArguments, FinetuningArguments, GeneratingArguments)` [src/llamafactory/hparams/parser.py:51-58]()
- `get_infer_args()` — returns `(ModelArguments, DataArguments, FinetuningArguments, GeneratingArguments)` [src/llamafactory/hparams/parser.py:59-60]()
- `get_eval_args()` — returns `(ModelArguments, DataArguments, EvaluationArguments, FinetuningArguments)` [src/llamafactory/hparams/parser.py:61-62]()

**Argument Dataclasses**

| Class | File | Controls |
|---|---|---|
| `ModelArguments` | `hparams/model_args.py` | Model path, adapter, quantization, attention, RoPE [src/llamafactory/hparams/model_args.py:35-182]() |
| `DataArguments` | `hparams/data_args.py` | Dataset names, template, cutoff length, packing |
| `TrainingArguments` | `hparams/training_args.py` | HF `Seq2SeqTrainingArguments` extension |
| `FinetuningArguments` | `hparams/finetuning_args.py` | Stage, LoRA rank/alpha, optimizer choices |
| `GeneratingArguments` | `hparams/generating_args.py` | Decoding parameters |
| `EvaluationArguments` | `hparams/evaluation_args.py` | Benchmark settings |

YAML and JSON config files are loaded via `OmegaConf` inside `read_args()` [src/llamafactory/hparams/parser.py:103-117](). CLI key=value overrides are merged on top of the file config.

Sources: [src/llamafactory/hparams/parser.py:51-134](), [src/llamafactory/hparams/model_args.py:35-182]()

## Template System

The `Template` class in `data/template.py` is the central message-formatting engine shared by all training and inference code paths.

**Template Class Structure**

```mermaid
graph LR
    subgraph "Template dataclass (template.py:41-57)"
        T["Template"]
        fu["format_user: Formatter"]
        fa["format_assistant: Formatter"]
        fs["format_system: Formatter"]
        ff["format_function: Formatter"]
        fo["format_observation: Formatter"]
        ft["format_tools: Formatter"]
        fp["format_prefix: Formatter"]
        mm["mm_plugin: BasePlugin"]
    end

    subgraph "Encoding methods"
        eo["encode_oneturn()"]
        em["encode_multiturn()"]
        enc["_encode()"]
    end

    subgraph "Formatter types (formatter.py)"
        EF["EmptyFormatter"]
        SF["StringFormatter"]
        FF["FunctionFormatter"]
        TF["ToolFormatter"]
    end

    T --> fu & fa & fs & ff & fo & ft & fp & mm
    T --> eo & em
    eo --> enc
    em --> enc
    fu & fa & fs --> SF
    ff --> FF
    ft --> TF
    fp --> EF
```

`_encode()` iterates over conversation messages and applies the appropriate formatter per role (`user`, `assistant`, `observation`, `function`) [src/llamafactory/data/template.py:132-170](). The output is a list of token-id lists, one per message.

### Model and Template Registry

`extras/constants.py` maintains registries populated by `register_model_group()` [src/llamafactory/extras/constants.py:189-204]():

```mermaid
graph TD
    RMG["register_model_group()\nextras/constants.py:189"]
    SM["SUPPORTED_MODELS\nOrderedDict"]
    DT["DEFAULT_TEMPLATE\ndefaultdict(str)"]
    MMS["MULTIMODAL_SUPPORTED_MODELS\nset"]

    RMG -->|"models dict"| SM
    RMG -->|"template str"| DT
    RMG -->|"multimodal=True"| MMS

    SM --> DS["DownloadSource.DEFAULT\nDownloadSource.MODELSCOPE\nDownloadSource.OPENMIND"]
```

Each call to `register_model_group()` adds one model family. Examples: `template="cohere"` for Aya models [src/llamafactory/extras/constants.py:205-215](), `template="chatglm3"` for ChatGLM3 models [src/llamafactory/extras/constants.py:267-278]().

Sources: [src/llamafactory/data/template.py:40-170](), [src/llamafactory/extras/constants.py:119-278]()

## Multimodal Processing Pipeline

Multimodal inputs are handled by a plugin system in `data/mm_plugin.py`. Each model family gets a concrete plugin registered via `get_mm_plugin()` [src/llamafactory/data/template.py:25]().

**Multimodal Placeholder Constants** (from `extras/constants.py`):

| Constant | Default value |
|---|---|
| `IMAGE_PLACEHOLDER` | `"<image>"` [src/llamafactory/extras/constants.py:52]() |
| `VIDEO_PLACEHOLDER` | `"<video>"` [src/llamafactory/extras/constants.py:141]() |
| `AUDIO_PLACEHOLDER` | `"<audio>"` [src/llamafactory/extras/constants.py:24]() |

Sources: [src/llamafactory/data/template.py:25-58](), [src/llamafactory/extras/constants.py:24-141]()

## Model Layer

**Model loading and patching sequence:**

```mermaid
flowchart TD
    ModelArgs["ModelArguments"] --> LT["load_tokenizer()\nmodel/loader.py:71"]
    ModelArgs --> LM["load_model()\nmodel/loader.py:131"]

    LT --> AT["AutoTokenizer.from_pretrained()"]
    LT --> AP["AutoProcessor.from_pretrained()"]
    AT --> pt["patch_tokenizer()\npatcher.py"]
    AP --> pp["patch_processor()\npatcher.py"]

    LM --> LC["load_config()"]
    LC --> pc["patch_config()\npatcher.py"]
    pc --> attn["configure_attn_implementation()"]
    pc --> rope["configure_rope()"]
    pc --> quant["configure_quantization()"]
    pc --> moe["configure_moe()"]
    pc --> visual["configure_visual_model()"]

    LM --> AutoModel["AutoModelForCausalLM\nAutoModelForImageTextToText\nAutoModelForSeq2SeqLM"]
    AutoModel --> pm["patch_model()\npatcher.py"]
    pm --> ia["init_adapter()\nadapter.py"]
    ia --> LC2["LoraConfig / OFTConfig"]
    ia --> PM["PeftModel"]
```

The `load_model()` function selects the appropriate `Auto*` class based on the config type [src/llamafactory/model/loader.py:159-166](). For multimodal models, it uses `AutoModelForImageTextToText`; for audio-text, `AutoModelForSeq2SeqLM`.

**Supported quantization methods** (`QuantizationMethod` enum in `constants.py` [src/llamafactory/extras/constants.py:168-180]()):
`bnb`, `gptq`, `awq`, `aqlm`, `quanto`, `eetq`, `hqq`, `mxfp4`, `fp8`.

Sources: [src/llamafactory/model/loader.py:71-183](), [src/llamafactory/model/patcher.py:1-40](), [src/llamafactory/extras/constants.py:168-180]()

## Training Pipeline

**Training stages and data requirements:**

| Stage | Data format | Loss |
|---|---|---|
| `pt` | Plain text | LM |
| `sft` | Instruction-response | LM (masked) |
| `rm` | Chosen/rejected pairs | Bradley-Terry |
| `ppo` | Prompts | PPO |
| `dpo` | Chosen/rejected pairs | DPO/ORPO/SimPO |
| `kto` | Prompt + label | KTO |

Stages that require paired data (`rm`, `dpo`) are listed in `STAGES_USE_PAIR_DATA` [src/llamafactory/extras/constants.py:134]().

Sources: [src/llamafactory/extras/constants.py:125-135]()

## v1 Training Engine (Experimental)

The v1 engine provides a performance-oriented alternative to the HuggingFace-based trainers.

**v1 Engine Component Diagram**

```mermaid
graph TD
    BT["BaseTrainer\nv1/core/base_trainer.py"]
    DI["DistributedInterface\nv1/accelerator/interface.py"]
    RE["Renderer\nv1/core/rendering.py"]
    BG["BatchGenerator\nv1/core/utils/batching.py"]
    MP["ModelPlugin\nv1/plugins/model_plugins"]
    TP["TrainerPlugin\nv1/plugins/trainer_plugins"]

    BT --> DI
    BT --> RE
    BT --> BG
    BT --> TP
    BT --> MP
```

`BaseTrainer` coordinates the training loop, utilizing `DistributedInterface` for hardware-agnostic parallelism [src/llamafactory/v1/core/base_trainer.py:57-117](). It supports `fsdp2` and `deepspeed` distributed backends [src/llamafactory/v1/core/base_trainer.py:98-118]().

Sources: [src/llamafactory/v1/core/base_trainer.py:1-170](), [src/llamafactory/v1/core/base_trainer.py:57-117]()

## Key Constants and Enums

Several module-level constants in `extras/constants.py` control framework behavior:

| Constant / Enum | Value / Members | Used for |
|---|---|---|
| `IGNORE_INDEX` | `-100` | Label masking [src/llamafactory/extras/constants.py:50]() |
| `LAYERNORM_NAMES` | `{"norm", "ln"}` | Layer identification [src/llamafactory/extras/constants.py:54]() |
| `TRAINING_STAGES` | `sft, rm, ppo, dpo, kto, pt` | Stage mapping [src/llamafactory/extras/constants.py:125-132]() |
| `EngineName` | `huggingface, vllm, sglang` | Backend selection [src/llamafactory/extras/constants.py:155-159]() |

Sources: [src/llamafactory/extras/constants.py:1-188]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)

</details>



This page is a landing page for new users of LLaMA Factory. It covers the minimum you need to know to install the framework, run your first fine-tuning job, and understand how configuration flows through the system. Detailed treatment of each topic is in the child pages: installation options are in [Installation](#2.1), a full walkthrough with annotated YAML is in [Quick Start Guide](#2.2), and the argument system is documented in [Configuration Overview](#2.3). For a conceptual map of the subsystems, see [System Architecture](#1.1).

---

## What You Can Do with LLaMA Factory

LLaMA Factory provides a single CLI tool — `llamafactory-cli` — that drives every major workflow:

| Workflow | Command | Entry Point |
|---|---|---|
| Fine-tuning (SFT, DPO, PPO, KTO, RM, PT) | `llamafactory-cli train` | `src/llamafactory/train/tuner.py` |
| Interactive chat with a model | `llamafactory-cli chat` | `src/llamafactory/chat/chat_model.py` |
| OpenAI-compatible HTTP API | `llamafactory-cli api` | `src/llamafactory/api/app.py` |
| Merge / export adapters | `llamafactory-cli export` | `src/llamafactory/train/tuner.py` |
| Gradio Web UI (LlamaBoard) | `llamafactory-cli webui` | `src/llamafactory/webui/engine.py` |
| Print environment info | `llamafactory-cli env` | `src/llamafactory/extras/env.py` |

All commands accept configuration through YAML files, JSON files, or CLI flags. The `src/llamafactory/hparams/parser.py` module is responsible for reading and validating all arguments before any command runs.

Sources: [pyproject.toml:78-80](), [src/llamafactory/extras/env.py:25-103]()

---

## Prerequisites

### Software

| Package | Minimum | Recommended |
|---|---|---|
| Python | 3.11 | 3.12 |
| PyTorch | 2.4.0 | 2.6.0 |
| torchvision | 0.19.0 | 0.21.0 |
| transformers | 4.45.0 | 4.49.0 |
| datasets | 2.16.0 | 3.2.0 |
| accelerate | 1.3.0 | 1.11.0 |
| peft | 0.14.0 | 0.18.1 |
| trl | 0.18.0 | 0.24.0 |

Optional packages unlock specific features:

| Package | Feature |
|---|---|
| `flash-attn >= 2.5.6` | FlashAttention-2 (`AttentionFunction.FA2`) |
| `bitsandbytes >= 0.39.0` | QLoRA quantization |
| `deepspeed >= 0.10.0` | Multi-GPU DeepSpeed training |
| `vllm >= 0.4.3` | Fast inference (`EngineName.VLLM`) |
| `sglang >= 0.4.5` | Fast inference (`EngineName.SGLANG`) |

Sources: [pyproject.toml:38-76](), [src/llamafactory/extras/constants.py:147-159]()

### Hardware

Estimated GPU memory requirements (values are approximate):

| Method | Precision | 7B | 14B | 70B |
|---|---|---|---|---|
| Full (`bf16`/`fp16`) | 32-bit | 120 GB | 240 GB | 1200 GB |
| Full (`pure_bf16`) | 16-bit | 60 GB | 120 GB | 600 GB |
| LoRA / Freeze / GaLore | 16-bit | 16 GB | 32 GB | 160 GB |
| QLoRA | 8-bit | 10 GB | 20 GB | 80 GB |
| QLoRA | 4-bit | 6 GB | 12 GB | 48 GB |

Sources: [README.md:107-109]()

---

## Installation

There are three standard installation paths.

**From source (recommended for development):**
```bash
git clone --depth 1 https://github.com/hiyouga/LLaMA-Factory.git
cd LLaMA-Factory
pip install -e .[metrics]
```

**Using the pre-built Docker image (CUDA):**
```bash
docker run -it --rm --gpus=all --ipc=host hiyouga/llamafactory:latest
```

**Using Docker Compose (CUDA):**
```bash
cd docker/docker-cuda/
docker compose up -d
docker compose exec llamafactory bash
```

NPU and ROCm variants are also available. See [Installation](#2.1) for the full set of options, platform-specific instructions (Windows, Ascend NPU, AMD ROCm), and optional dependency groups.

Sources: [README.md:88-92](), [.github/workflows/tests.yml:67-72]()

---

## Three-Command Quick Start

The following three commands fine-tune, run inference on, and export a model using LoRA:

```bash
# 1. Fine-tune with LoRA SFT
llamafactory-cli train examples/train_lora/llama3_lora_sft.yaml

# 2. Chat interactively using the adapter
llamafactory-cli chat examples/inference/llama3_lora_sft.yaml

# 3. Merge adapter into the base model and export
llamafactory-cli export examples/merge_lora/llama3_lora_sft.yaml
```

Each command takes a YAML file as its sole argument. The YAML file contains all configuration for the run. See [Quick Start Guide](#2.2) for a full walkthrough with annotated YAML examples.

Sources: [README.md:90-91]()

---

## How a Command Flows Through the Code

The diagram below maps each CLI sub-command to the code it invokes.

**Diagram: CLI Command → Code Path**

```mermaid
flowchart TD
    CLI["llamafactory-cli\n(src/llamafactory/cli.py)"]

    CLI --> train["train"]
    CLI --> chat["chat"]
    CLI --> api["api"]
    CLI --> export["export"]
    CLI --> webui["webui"]
    CLI --> env["env"]

    train --> parser1["get_train_args()\nsrc/llamafactory/hparams/parser.py"]
    chat --> parser2["get_infer_args()\nsrc/llamafactory/hparams/parser.py"]
    api --> parser3["get_infer_args()\nsrc/llamafactory/hparams/parser.py"]
    export --> parser4["get_infer_args()\nsrc/llamafactory/hparams/parser.py"]

    parser1 --> tuner["run_exp()\nsrc/llamafactory/train/tuner.py"]
    parser2 --> chatmodel["ChatModel\nsrc/llamafactory/chat/chat_model.py"]
    parser3 --> apiapp["create_app()\nsrc/llamafactory/api/app.py"]
    parser4 --> exportfn["export_model()\nsrc/llamafactory/train/tuner.py"]

    webui --> engine["Engine\nsrc/llamafactory/webui/engine.py"]
    env --> printenv["print_env()\nsrc/llamafactory/extras/env.py"]
```

Sources: [src/llamafactory/extras/env.py:25-103](), [pyproject.toml:78-80]()

---

## Argument Parsing and Configuration

All configuration — whether read from a YAML file, JSON file, or CLI flags — is parsed in `src/llamafactory/hparams/parser.py`. The parsing logic handles the distribution of arguments into typed dataclasses.

**Diagram: Parser Functions → Argument Dataclasses**

```mermaid
flowchart LR
    get_train_args["get_train_args()"] --> MA["ModelArguments"]
    get_train_args --> DA["DataArguments"]
    get_train_args --> TA["TrainingArguments"]
    get_train_args --> FA["FinetuningArguments"]
    get_train_args --> GA["GeneratingArguments"]

    get_infer_args["get_infer_args()"] --> MA2["ModelArguments"]
    get_infer_args --> DA2["DataArguments"]
    get_infer_args --> FA2["FinetuningArguments"]
    get_infer_args --> GA2["GeneratingArguments"]

    get_eval_args["get_eval_args()"] --> MA3["ModelArguments"]
    get_eval_args --> DA3["DataArguments"]
    get_eval_args --> EA["EvaluationArguments"]
    get_eval_args --> FA3["FinetuningArguments"]
```

Sources: [tests/data/test_collator.py:37-38](), [src/llamafactory/data/processor/supervised.py:66-67]()

The main argument groups and what they control:

| Dataclass | Controls |
|---|---|
| `ModelArguments` | Model path, quantization, adapter paths, attention implementation |
| `DataArguments` | Dataset names, cutoff length, packing, template |
| `TrainingArguments` | Output dir, batch size, learning rate, DeepSpeed config |
| `FinetuningArguments` | Training stage (`sft`/`dpo`/`ppo`/etc.), LoRA rank/alpha, optimizer choice |
| `GeneratingArguments` | Inference generation parameters (temperature, top-p, max new tokens) |

For a full field-by-field reference, see [Argument Classes](#4.1). For how to write YAML configs, see [YAML Configuration Files](#4.2).

---

## Minimal YAML Configuration Example

A working LoRA SFT YAML looks like:

```yaml
model_name_or_path: meta-llama/Llama-3-8B-Instruct
template: llama3

dataset: identity,alpaca_en_demo
finetuning_type: lora
lora_target: all

output_dir: saves/llama3-8b/lora/sft
logging_steps: 10
save_steps: 500
num_train_epochs: 3.0
per_device_train_batch_size: 2
gradient_accumulation_steps: 4
learning_rate: 1.0e-4
bf16: true
```

Key fields:
- `model_name_or_path` — Model ID or local path.
- `template` — Chat template name (e.g., `llama3`, `qwen`). See [Template System](#5.3).
- `dataset` — Names registered in `data/dataset_info.json`. See [Dataset Configuration](#5.1).
- `finetuning_type` — One of `full`, `freeze`, `lora`, `oft`.
- `output_dir` — Where checkpoints and the final model are written.

Sources: [src/llamafactory/extras/constants.py:93-132](), [src/llamafactory/data/template.py:41-58]()

---

## Alternative Interfaces

Beyond the CLI, LLaMA Factory supports two additional interaction modes:

**Web UI (LlamaBoard):**
```bash
llamafactory-cli webui
```
This launches a Gradio interface. It drives training by constructing a YAML and calling the training logic. See [Web UI (LlamaBoard)](#9) for details.

**OpenAI-style HTTP API with vLLM:**
```bash
llamafactory-cli api examples/inference/llama3.yaml infer_backend=vllm
```
The API server is documented in [OpenAI-style API](#8.3).

**Model Hub Alternatives:**

If Hugging Face is inaccessible, you can redirect downloads to ModelScope or OpenMind:

```bash
export USE_MODELSCOPE_HUB=1   # use ModelScope
export USE_OPENMIND_HUB=1     # use OpenMind
```

Sources: [README.md:93-97](), [src/llamafactory/extras/constants.py:161-165]()

---

## Next Steps

| Goal | Page |
|---|---|
| Full installation options, Docker, NPU/ROCm | [Installation](#2.1) |
| End-to-end walkthrough with annotated YAML | [Quick Start Guide](#2.2) |
| All argument fields and precedence rules | [Configuration Overview](#2.3) |
| Dataset formats and `dataset_info.json` | [Dataset Configuration](#5.1) |
| LoRA, QLoRA, and adapter configuration | [Adapter System](#6.3) |
| SFT, DPO, PPO, KTO training stages | [Training Methods and Stages](#7.1) |
| Deploying with Docker | [Docker Deployment](#10.1) |

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [docker/docker-cuda/Dockerfile](docker/docker-cuda/Dockerfile)
- [docker/docker-cuda/Dockerfile.base](docker/docker-cuda/Dockerfile.base)
- [docker/docker-cuda/docker-compose.yml](docker/docker-cuda/docker-compose.yml)
- [docker/docker-npu/Dockerfile](docker/docker-npu/Dockerfile)
- [docker/docker-npu/docker-compose.yml](docker/docker-npu/docker-compose.yml)
- [docker/docker-rocm/Dockerfile](docker/docker-rocm/Dockerfile)
- [docker/docker-rocm/docker-compose.yml](docker/docker-rocm/docker-compose.yml)
- [pyproject.toml](pyproject.toml)
- [requirements/liger-kernel.txt](requirements/liger-kernel.txt)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)

</details>



This page provides detailed instructions for installing LLaMA Factory across different platforms and hardware configurations. It covers standard Python package installation, Docker deployment, platform-specific configurations (CUDA, NPU, ROCm), and optional dependency installation.

For configuration after installation, see [Configuration Overview](#2.3). For getting started with your first training run, see [Quick Start Guide](#2.2).

## Requirements

### Software Requirements

LLaMA Factory requires Python 3.11 or higher as specified in the project metadata. The framework maintains a strict dependency range to ensure compatibility across its unified interface.

| Package | Minimum Version | Maximum Version | Notes |
|---------|----------------|-----------------|-------|
| python | 3.11.0 | - | |
| torch | 2.4.0 | - | Core compute engine [pyproject.toml:40]() |
| torchvision | 0.19.0 | - | Multimodal support [pyproject.toml:41]() |
| transformers | 4.55.0 | 5.8.0 | Version 4.57.0 and 5.6.0 excluded [pyproject.toml:43]() |
| datasets | 2.16.0 | 4.0.0 | Data loading [pyproject.toml:44]() |
| accelerate | 1.3.0 | 1.11.0 | Distributed training [pyproject.toml:45]() |
| peft | 0.18.0 | 0.18.1 | Parameter-efficient fine-tuning [pyproject.toml:46]() |
| trl | 0.18.0 | 0.24.0 | RLHF and alignment [pyproject.toml:47]() |

**Sources:** [pyproject.toml:11-76](), [.github/workflows/tests.yml:27-43]()

### Hardware Requirements

LLaMA Factory supports a wide range of hardware through its abstraction layers. Supported compute platforms include:
- **CUDA**: NVIDIA GPUs (Standard for most LLM tasks).
- **NPU**: Huawei Ascend 910B devices (via `torch-npu`).
- **ROCm**: AMD GPUs (via ROCm PyTorch releases).

The system uses `is_torch_cuda_available` and `is_torch_npu_available` from `transformers.utils` to detect hardware capabilities during environment initialization.

**Sources:** [src/llamafactory/extras/env.py:34-59](), [docker/docker-cuda/Dockerfile:1-3]()

## Installation Methods

```mermaid
graph TB
    subgraph "Installation Entry Points"
        User["User"]
    end
    
    subgraph "Installation Methods"
        PyPI["pip install llamafactory"]
        Source["pip install -e ."]
        UV["uv pip install -e ."]
        Docker["docker build"]
    end
    
    subgraph "Entry Points Created"
        CLI["llamafactory-cli<br/>llamafactory.cli:main"]
        LMF["lmf<br/>llamafactory.cli:main"]
    end
    
    subgraph "Core Configuration"
        PyProj["pyproject.toml<br/>project.scripts<br/>dependencies"]
        EnvPy["src/llamafactory/extras/env.py<br/>VERSION"]
        Hatch["hatchling<br/>Build Backend"]
    end
    
    User --> PyPI
    User --> Source
    User --> UV
    User --> Docker
    
    PyPI --> PyProj
    Source --> PyProj
    UV --> PyProj
    Docker --> PyProj
    
    PyProj --> CLI
    PyProj --> LMF
    PyProj --> EnvPy
    
    CLI --> EnvPy
    LMF --> EnvPy
```

**Installation Methods and Entry Points**

**Sources:** [pyproject.toml:1-80](), [src/llamafactory/extras/env.py:22-47]()

### Standard Installation

#### Using pip (Recommended)

Install the latest stable version from PyPI:

```bash
pip install llamafactory
```

#### From Source (Editable)

For development or using the latest features from the `main` branch:

```bash
git clone https://github.com/hiyouga/LLaMA-Factory.git
cd LLaMA-Factory
pip install -e .
```

The `-e` flag performs an editable install, mapping the package to `src/llamafactory` as defined in the build configuration.

**Sources:** [pyproject.toml:86-87](), [.github/workflows/tests.yml:71]()

#### Using uv (High Speed)

The project uses `uv` for CI workflows due to its performance:

```bash
uv pip install -e .
uv pip install -r requirements/dev.txt
```

**Sources:** [.github/workflows/tests.yml:60-72]()

### Verification

After installation, verify the environment and versions of core components:

```bash
llamafactory-cli env
```

This command calls `print_env()` which gathers information about `torch`, `transformers`, `accelerate`, and hardware-specific versions (CUDA/CANN).

**Sources:** [src/llamafactory/extras/env.py:25-103](), [pyproject.toml:78-80]()

## Platform-Specific Installation

```mermaid
graph LR
    subgraph "Environment Inspection"
        EnvPy["src/llamafactory/extras/env.py"]
        PrintEnv["print_env()"]
    end
    
    subgraph "CUDA (NVIDIA)"
        CUDADocker["docker/docker-cuda/Dockerfile"]
        CUDABase["hiyouga/pytorch:th2.6.0-cu124"]
        CUDADeps["flash-attn, deepspeed"]
    end
    
    subgraph "NPU (Ascend)"
        NPUDocker["docker/docker-npu/Dockerfile"]
        NPUBase["ascend/cann:9.0.0-910b"]
        NPUDeps["requirements/npu.txt<br/>triton_ascend.txt"]
    end
    
    subgraph "ROCm (AMD)"
        ROCmDocker["docker/docker-rocm/Dockerfile"]
        ROCmBase["rocm/pytorch:rocm7.2"]
        ROCmDeps["requirements/rocm.txt"]
    end
    
    PrintEnv -- "detects" --> CUDABase
    PrintEnv -- "detects" --> NPUBase
    PrintEnv -- "detects" --> ROCmBase
```

**Platform-Specific Components**

**Sources:** [src/llamafactory/extras/env.py:49-59](), [docker/docker-cuda/Dockerfile:2](), [docker/docker-npu/Dockerfile:3](), [docker/docker-rocm/Dockerfile:3]()

### CUDA (NVIDIA GPU)

The standard installation supports CUDA. For optimal performance, use the provided Docker configuration which utilizes a pre-configured PyTorch image with FlashAttention-2.

**Environment variables for build:**
- `MAX_JOBS`: Set to `16` to speed up compilation of extensions like `flash-attn`.
- `FLASH_ATTENTION_FORCE_BUILD`: Set to `TRUE` to ensure local architecture optimization.

**Sources:** [docker/docker-cuda/Dockerfile:11-13]()

### NPU (Ascend)

NPU support requires the Huawei CANN toolkit and specific `torch-npu` versions.

```bash
pip install -r requirements/npu.txt
pip install -r requirements/triton_ascend.txt
```

The NPU Dockerfile ensures the environment is sourced correctly: `source /usr/local/Ascend/ascend-toolkit/set_env.sh`.

**Sources:** [docker/docker-npu/Dockerfile:35-40]()

### ROCm (AMD GPU)

For AMD hardware, use the ROCm-specific base image which includes a tuned version of PyTorch.

```bash
pip install -r requirements/rocm.txt
```

**Sources:** [docker/docker-rocm/Dockerfile:1-38]()

## Docker Installation

LLaMA Factory provides comprehensive Docker support for various hardware backends, exposing port `7860` for the Web UI and `8000` for the API.

### Docker Build Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `BASE_IMAGE` | Platform Dependent | The base PyTorch/CANN image |
| `PIP_INDEX` | `https://pypi.org/simple` | Mirror for python packages |
| `INSTALL_FLASHATTN` | `false` | Whether to compile Flash Attention |

**Sources:** [docker/docker-cuda/Dockerfile:6-8](), [docker/docker-npu/Dockerfile:7-9]()

### Docker Compose Deployment

#### CUDA Deployment
```bash
docker-compose -f docker/docker-cuda/docker-compose.yml up -d
```
The configuration reserves all available NVIDIA GPUs and sets `ipc: host` for efficient data loading.

**Sources:** [docker/docker-cuda/docker-compose.yml:12-23]()

#### NPU Deployment
```bash
docker-compose -f docker/docker-npu/docker-compose.yml up -d
```
Requires mapping NPU devices like `/dev/davinci0` and `/dev/davinci_manager` into the container.

**Sources:** [docker/docker-npu/docker-compose.yml:19-23]()

## Dependency Groups

The framework defines several optional dependency groups in `pyproject.toml` and `requirements/` files to keep the core installation lightweight.

| Group | Key Dependencies | Purpose |
|-------|------------------|---------|
| **Dev** | `pytest`, `ruff`, `pre-commit` | Development and testing [requirements/dev.txt]() |
| **Metrics** | `nltk`, `jieba`, `rouge-chinese` | Evaluation metrics [requirements/metrics.txt]() |
| **Ops** | `deepspeed`, `liger-kernel` | Training optimizations [requirements/deepspeed.txt]() |
| **Quantization** | `bitsandbytes` | Low-bit training/inference [requirements/bitsandbytes.txt]() |

**Sources:** [pyproject.toml:38-76](), [docker/docker-cuda/Dockerfile:35-36]()

## Environment Configuration

LLaMA Factory uses environment variables to control hub behavior and hardware initialization.

| Variable | Description |
|----------|-------------|
| `USE_MODELSCOPE_HUB` | Use ModelScope instead of Hugging Face |
| `USE_OPENMIND_HUB` | Use OpenMind Hub |
| `HF_TOKEN` | Hugging Face authentication token |
| `VLLM_WORKER_MULTIPROC_METHOD` | Set to `spawn` for compatibility with NPU/ROCm [docker/docker-npu/Dockerfile:14]() |

**Sources:** [src/llamafactory/extras/env.py:97-101](), [docker/docker-rocm/Dockerfile:62]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



This guide provides step-by-step instructions for common LLaMA Factory workflows. After completing [Installation](#2.1), this guide will walk you through training your first model with LoRA, running inference, and using the Web UI.

For detailed configuration options, see [Configuration Overview](#2.3). For comprehensive training examples, refer to [Training Methods and Stages](#7.1).

---

## Entry Points and Command Structure

LLaMA Factory provides a unified CLI interface through `llamafactory-cli` with several primary commands. The entry point `main()` in [src/llamafactory/cli.py:16-24]() dispatches to the `launcher.launch()` function.

| Command | Purpose | Example Configuration |
|---------|---------|----------------------|
| `train` | Train or fine-tune models | `examples/train_lora/qwen3_lora_sft.yaml` |
| `chat` | Interactive CLI chat interface | `examples/inference/qwen3_lora_sft.yaml` |
| `webchat` | Web-based chat interface | `examples/inference/qwen3_lora_sft.yaml` |
| `api` | Launch OpenAI-style API server | `examples/inference/qwen3_lora_sft.yaml` |
| `export` | Merge adapters or quantize models | `examples/merge_lora/qwen3_lora_sft.yaml` |
| `webui` | Launch the Gradio-based LlamaBoard | N/A |

**Basic Command Structure:**
```bash
llamafactory-cli <command> <config_file.yaml> [overrides]
```

**Sources:** [src/llamafactory/cli.py:16-31](), [src/llamafactory/launcher.py:21-35](), [examples/README.md:18-34]()

---

## CLI Command Flow

The following diagram bridges the user's natural language command to the specific code entities that handle the request.

```mermaid
graph TD
    User["User executes:<br/>llamafactory-cli train config.yaml"]
    CLI["llamafactory-cli<br/>(src/llamafactory/cli.py)"]
    Launcher["launcher.launch()<br/>(src/llamafactory/launcher.py)"]
    
    subgraph "Execution Dispatcher"
        TrainCmd["run_exp()<br/>(src/llamafactory/train/tuner.py)"]
        ChatCmd["run_chat()<br/>(src/llamafactory/chat/chat_model.py)"]
        APICmd["run_api()<br/>(src/llamafactory/api/app.py)"]
        ExportCmd["export_model()<br/>(src/llamafactory/train/tuner.py)"]
    end

    User --> CLI
    CLI --> Launcher
    Launcher -->|"command == 'train'"| TrainCmd
    Launcher -->|"command == 'chat'"| ChatCmd
    Launcher -->|"command == 'api'"| APICmd
    Launcher -->|"command == 'export'"| ExportCmd
```

**Sources:** [src/llamafactory/cli.py:16-31](), [src/llamafactory/launcher.py:136-167](), [src/llamafactory/launcher.py:182-185]()

---

## Your First Training: LoRA Supervised Fine-Tuning

### Step 1: Prepare Your Configuration
LLaMA Factory uses YAML files to populate argument dataclasses. A minimal LoRA SFT configuration includes model paths, template selection, and LoRA parameters.

```yaml
# Minimal example based on examples/train_lora/qwen3_lora_sft.yaml
model_name_or_path: Qwen/Qwen3-4B-Instruct
template: qwen
dataset: alpaca_en_demo
finetuning_type: lora
lora_target: all
output_dir: saves/qwen3-4b-lora
overwrite_output_dir: true
per_device_train_batch_size: 2
gradient_accumulation_steps: 4
learning_rate: 1.0e-4
num_train_epochs: 3.0
lr_scheduler_type: cosine
logging_steps: 10
save_steps: 100
fp16: true
```

**Sources:** [examples/README.md:46-50](), [src/llamafactory/extras/constants.py:125-132]()

---

### Step 2: Launch Training
The `launcher.launch()` function detects the hardware environment. If `get_device_count() > 1` and no other distributed framework is specified, it automatically wraps the execution in `torchrun` [src/llamafactory/launcher.py:60-62]().

**Single GPU:**
```bash
llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml
```

**Multi-GPU (Distributed Data Parallel):**
```bash
# LLaMA Factory automatically uses all visible devices
CUDA_VISIBLE_DEVICES=0,1 llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml
```

**Sources:** [src/llamafactory/launcher.py:60-72](), [examples/README.md:18-34]()

---

### Training Execution Pipeline

```mermaid
graph LR
    subgraph "Initialization"
        Launcher["launcher.launch()"]
        RunExp["run_exp()"]
        GetTrainArgs["get_train_args()"]
    end
    
    subgraph "Data & Model"
        GetDataset["get_dataset()"]
        LoadModel["load_model()"]
        LoadTokenizer["load_tokenizer()"]
    end
    
    subgraph "Training Engine"
        SFTWorkflow["run_sft()"]
        Trainer["CustomSeq2SeqTrainer"]
    end
    
    Launcher --> RunExp
    RunExp --> GetTrainArgs
    GetTrainArgs --> GetDataset
    GetTrainArgs --> LoadTokenizer
    GetTrainArgs --> LoadModel
    LoadModel --> SFTWorkflow
    GetDataset --> SFTWorkflow
    SFTWorkflow --> Trainer
    Trainer -->|"trainer.train()"| Output["Checkpoints & Logs"]
```

**Sources:** [src/llamafactory/launcher.py:154-157](), [src/llamafactory/train/tuner.py:28-36](), [src/llamafactory/chat/chat_model.py:47-49]()

---

## Running Inference

LLaMA Factory provides a `ChatModel` class that abstracts different inference backends.

### CLI Chat Interface
The interactive CLI is launched via `run_chat()` in [src/llamafactory/chat/chat_model.py:163](). It supports history clearing and multi-turn dialogue.

```bash
llamafactory-cli chat examples/inference/qwen3_lora_sft.yaml
```

**Interactive Commands:**
- `clear`: Removes conversation history [src/llamafactory/chat/chat_model.py:186-187]().
- `exit`: Terminates the application [src/llamafactory/chat/chat_model.py:183-184]().

**Sources:** [src/llamafactory/chat/chat_model.py:163-201](), [examples/README.md:201-205]()

---

### Inference Engine Architecture
The `ChatModel` acts as a wrapper for `BaseEngine` implementations [src/llamafactory/chat/chat_model.py:39-45]().

```mermaid
graph TD
    ChatModel["ChatModel<br/>(src/llamafactory/chat/chat_model.py)"]
    EngineName["EngineName Enum<br/>(src/llamafactory/extras/constants.py)"]
    
    subgraph "Engine Implementations"
        HF["HuggingfaceEngine"]
        VLLM["VllmEngine"]
        SGL["SGLangEngine"]
    end
    
    ChatModel -->|"Switch by model_args.infer_backend"| EngineName
    EngineName -->|"huggingface"| HF
    EngineName -->|"vllm"| VLLM
    EngineName -->|"sglang"| SGL
```

**Sources:** [src/llamafactory/chat/chat_model.py:47-75](), [src/llamafactory/extras/constants.py:155-159](), [src/llamafactory/chat/base_engine.py:39-43]()

---

## Export and Merging

To use the trained LoRA adapter in other environments or for optimized inference, you must merge it into the base model using the `export` command.

### Exporting the Merged Model
The `export_model()` function in [src/llamafactory/train/tuner.py]() handles the merging of `adapter_name_or_path` into the base `model_name_or_path`.

```bash
llamafactory-cli export examples/merge_lora/qwen3_lora_sft.yaml
```

**Example Export Configuration:**
```yaml
model_name_or_path: Qwen/Qwen3-4B-Instruct
adapter_name_or_path: saves/qwen3-4b-lora
template: qwen
finetuning_type: lora
export_dir: models/qwen3_merged
export_size: 2
export_device: cpu
export_legacy_format: false
```

**Sources:** [src/llamafactory/launcher.py:149-152](), [examples/README.md:170-179]()

---

## Quick Reference: Training Stages
LLaMA Factory supports multiple training stages defined in [src/llamafactory/extras/constants.py:125-132]().

| Stage Name | Key | Description |
|------------|-----|-------------|
| Pre-Training | `pt` | Self-supervised learning on raw text. |
| Supervised Fine-Tuning | `sft` | Instruction following training. |
| Reward Modeling | `rm` | Training a scalar reward model for preference. |
| DPO | `dpo` | Direct Preference Optimization. |
| PPO | `ppo` | Proximal Policy Optimization (RLHF). |
| KTO | `kto` | Kahneman-Tversky Optimization. |

**Sources:** [src/llamafactory/extras/constants.py:125-132](), [examples/README.md:40-80]()

---

# Page: Configuration Overview

# Configuration Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/extras/adam_mini/qwen2_full_sft.yaml](examples/extras/adam_mini/qwen2_full_sft.yaml)
- [examples/extras/badam/llama3_full_sft.yaml](examples/extras/badam/llama3_full_sft.yaml)
- [examples/extras/fsdp_qlora/llama3_lora_sft.yaml](examples/extras/fsdp_qlora/llama3_lora_sft.yaml)
- [examples/extras/galore/llama3_full_sft.yaml](examples/extras/galore/llama3_full_sft.yaml)
- [examples/extras/llama_pro/llama3_freeze_sft.yaml](examples/extras/llama_pro/llama3_freeze_sft.yaml)
- [examples/extras/loraplus/llama3_lora_sft.yaml](examples/extras/loraplus/llama3_lora_sft.yaml)
- [examples/extras/mod/llama3_full_sft.yaml](examples/extras/mod/llama3_full_sft.yaml)
- [examples/extras/pissa/llama3_lora_sft.yaml](examples/extras/pissa/llama3_lora_sft.yaml)
- [src/llamafactory/hparams/generating_args.py](src/llamafactory/hparams/generating_args.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



## Purpose and Scope

This page introduces LLaMA Factory's configuration system, which unifies multiple input sources (YAML files, JSON files, command-line arguments, and environment variables) into a type-safe, validated set of parameters. The configuration system serves as the central hub for all operations, utilizing specialized dataclasses to manage the vast array of hyperparameters required for modern LLM training and inference.

---

## Configuration Input Sources

LLaMA Factory accepts configuration from four sources, which are merged with specific precedence rules:

| Source | Format | Priority | Typical Use Case |
|--------|--------|----------|------------------|
| YAML files | `.yaml` or `.yml` | Base configuration | Reusable training recipes |
| JSON files | `.json` | Base configuration | Programmatic configuration |
| Command-line arguments | CLI flags | Override | Quick parameter adjustments |
| Environment variables | `ENV_VAR=value` | System-level | Platform-specific settings (NPU, Hub selection) |

The `read_args` function in `parser.py` handles the initial loading and merging of these sources, using `OmegaConf` to manage file-based configurations and CLI overrides [src/llamafactory/hparams/parser.py:103-118]().

**Sources:** [src/llamafactory/hparams/parser.py:103-118]()

---

## Configuration Flow

The following diagram illustrates how configuration flows from input sources through parsing to final argument objects:

### Data Flow: From CLI/YAML to Dataclasses
```mermaid
graph TB
    subgraph "Input Sources"
        YAML["YAML/JSON Files<br/>(examples/*.yaml)"]
        CLI["Command-Line Args<br/>(sys.argv)"]
        ENV["Environment Variables<br/>(os.environ)"]
    end
    
    subgraph "Parsing Layer"
        ReadArgs["read_args()<br/>parser.py:103-118"]
        OmegaConf["OmegaConf.merge()"]
        HfParser["HfArgumentParser<br/>parser.py:120-134"]
    end
    
    subgraph "Dataclass Layer"
        MA["ModelArguments<br/>model_args.py"]
        DA["DataArguments<br/>data_args.py"]
        TA["TrainingArguments<br/>training_args.py"]
        FA["FinetuningArguments<br/>finetuning_args.py"]
        GA["GeneratingArguments<br/>generating_args.py"]
    end
    
    subgraph "Validation & Processing"
        Verify["_verify_model_args()<br/>parser.py:196-235"]
        EnvSet["_set_env_vars()<br/>parser.py:190-194"]
        PostProcess["Post-processing<br/>parser.py:446-513"]
    end
    
    subgraph "Output Interfaces"
        TrainArgs["get_train_args()<br/>parser.py:304-515"]
        InferArgs["get_infer_args()<br/>parser.py:518-550"]
    end
    
    YAML --> ReadArgs
    CLI --> ReadArgs
    ReadArgs --> OmegaConf
    OmegaConf --> HfParser
    
    HfParser --> MA
    HfParser --> DA
    HfParser --> TA
    HfParser --> FA
    HfParser --> GA
    
    MA --> Verify
    DA --> Verify
    
    Verify --> PostProcess
    ENV --> EnvSet
    EnvSet --> PostProcess
    
    PostProcess --> TrainArgs
    PostProcess --> InferArgs
```

**Sources:** [src/llamafactory/hparams/parser.py:103-134](), [src/llamafactory/hparams/parser.py:304-550]()

---

## High-Level Argument Groups

LLaMA Factory organizes parameters into several logical groups, each represented by a Python dataclass. This modularity allows different subsystems (like the trainer or the inference engine) to receive only the parameters they require.

### Core Dataclasses

| Class Name | Role | Key Parameters |
|------------|------|----------------|
| `ModelArguments` | Model identity and loading | `model_name_or_path`, `adapter_name_or_path`, `flash_attn`, `quantization_bit` |
| `DataArguments` | Dataset selection and processing | `dataset`, `template`, `cutoff_len`, `preprocessing_num_workers` |
| `TrainingArguments` | Optimization and hardware orchestration | `learning_rate`, `num_train_epochs`, `per_device_train_batch_size`, `bf16` |
| `FinetuningArguments` | Training method specifics | `stage` (SFT/DPO/etc), `finetuning_type` (LoRA/Full), `lora_rank` |
| `GeneratingArguments` | Inference and decoding control | `do_sample`, `temperature`, `top_p`, `max_new_tokens` |

### Inheritance and Composition
`ModelArguments` is a composite class that inherits from several specialized argument groups to provide a unified interface for model-related settings [src/llamafactory/hparams/model_args.py:479-535]().

```mermaid
graph BT
    MA["ModelArguments<br/>model_args.py:479"] --> BMA["BaseModelArguments<br/>model_args.py:35"]
    MA --> QA["QuantizationArguments<br/>model_args.py:275"]
    MA --> PA["ProcessorArguments<br/>model_args.py:318"]
    MA --> EA["ExportArguments<br/>model_args.py:371"]
    MA --> VA["VllmArguments<br/>model_args.py:417"]
    MA --> SA["SGLangArguments<br/>model_args.py:447"]
```

**Sources:** [src/llamafactory/hparams/model_args.py:35-535](), [src/llamafactory/hparams/parser.py:51-62]()

---

## Configuration Entry Points

The framework provides specific entry points to parse and validate arguments based on the intended task.

### 1. Training (`get_train_args`)
Used for all training stages (PT, SFT, RM, PPO, DPO, KTO). It returns a 5-tuple of argument objects [src/llamafactory/hparams/parser.py:304-515]().
- **Classes used**: `ModelArguments`, `DataArguments`, `TrainingArguments`, `FinetuningArguments`, `GeneratingArguments`.
- **Precedence**: Validates that `stage` is provided and compatible with the training configuration [src/llamafactory/hparams/parser.py:312-340]().

### 2. Inference (`get_infer_args`)
Used for `llamafactory-cli chat` and `api`. It returns a 4-tuple [src/llamafactory/hparams/parser.py:518-550]().
- **Classes used**: `ModelArguments`, `DataArguments`, `FinetuningArguments`, `GeneratingArguments`.
- **Note**: `TrainingArguments` is omitted as optimization parameters are not needed for inference.

### 3. Evaluation (`get_eval_args`)
Used for automated evaluation tasks. It returns a 4-tuple [src/llamafactory/hparams/parser.py:553-571]().
- **Classes used**: `ModelArguments`, `DataArguments`, `EvaluationArguments`, `FinetuningArguments`.

**Sources:** [src/llamafactory/hparams/parser.py:304-571]()

---

## Precedence and Validation Rules

LLaMA Factory implements strict validation to prevent invalid training configurations.

### Key Precedence Rules
1. **CLI > YAML/JSON**: Arguments passed via command line (e.g., `lora_rank=16`) will always override values found in the configuration file [src/llamafactory/hparams/parser.py:109-115]().
2. **Computed Defaults**: Many parameters are automatically derived if not specified. For example, `compute_dtype` is inferred from `fp16` or `bf16` flags [src/llamafactory/hparams/parser.py:502-505]().

### Validation Logic
The `_verify_model_args` function ensures hardware and software compatibility:
- **Quantization**: If `quantization_bit` is set, `finetuning_type` must be `lora`, `oft`, or `freeze` [src/llamafactory/hparams/parser.py:204-206]().
- **Checkpointing**: Ensures that if multiple adapters are used, they are compatible with the base model [src/llamafactory/hparams/parser.py:217-223]().
- **Precision**: Checks if the hardware supports requested types like `bf16` [src/llamafactory/hparams/parser.py:225-230]().

**Sources:** [src/llamafactory/hparams/parser.py:103-115](), [src/llamafactory/hparams/parser.py:196-235](), [src/llamafactory/hparams/parser.py:502-505]()

---

## Example Configurations

### LoRA SFT (YAML)
Typical supervised fine-tuning configuration combining model, method, and dataset parameters.
```yaml
### model
model_name_or_path: meta-llama/Meta-Llama-3-8B-Instruct

### method
stage: sft
do_train: true
finetuning_type: lora
lora_rank: 8
lora_target: all

### dataset
dataset: alpaca_en_demo
template: llama3
cutoff_len: 2048
```
**Sources:** [examples/extras/pissa/llama3_lora_sft.yaml:1-23]()

### Inference (Python Dict)
Passing configuration directly to `get_infer_args` for programmatic use.
```python
from llamafactory.hparams import get_infer_args

args = {
    "model_name_or_path": "meta-llama/Meta-Llama-3-8B-Instruct",
    "template": "llama3",
    "infer_backend": "vllm",
    "vllm_enforce_eager": True
}
model_args, data_args, finetuning_args, generating_args = get_infer_args(args)
```
**Sources:** [src/llamafactory/hparams/parser.py:518-550]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



This page describes the `llamafactory-cli` command-line tool: its sub-commands, argument-passing conventions, and the dispatch logic in `launcher.py`. For configuration system details (argument classes, YAML schema, precedence rules) see [Configuration System](#4). For sub-command internals, see:

- [Train Command](#3.1)
- [Chat and API Commands](#3.2)
- [Export and Utility Commands](#3.3)

---

## Entry Point

The `llamafactory-cli` console script is the primary interface for the framework. An alias `lmf` is also registered and is interchangeable with `llamafactory-cli` [src/llamafactory/launcher.py:33]().

The entry point in `src/llamafactory/cli.py` checks the `USE_V1` environment variable. When unset (the default), it calls `llamafactory.launcher.launch()`. When `USE_V1=1`, it delegates to the experimental v1 launcher [src/llamafactory/cli.py:16-24]().

**Command dispatch diagram:**

```mermaid
flowchart TD
    entry["llamafactory-cli / lmf"]
    cli["cli.py :: main()"]
    chk{"USE_V1 set?"}
    v1["v1/launcher.py :: launch()"]
    launcher["launcher.py :: launch()"]

    entry --> cli
    cli --> chk
    chk -- "yes" --> v1
    chk -- "no (default)" --> launcher
```

Sources: [src/llamafactory/cli.py:16-31]()

---

## Sub-Commands

All sub-commands are dispatched inside `launch()` in `src/llamafactory/launcher.py`.

| Sub-command | Function called | Detail page |
|---|---|---|
| `train` | `run_exp()` (or `torchrun`) | [Train Command](#3.1) |
| `chat` | `run_chat()` | [Chat and API Commands](#3.2) |
| `api` | `run_api()` | [Chat and API Commands](#3.2) |
| `webchat` | `run_web_demo()` | [Export and Utility Commands](#3.3) |
| `webui` | `run_web_ui()` | [Export and Utility Commands](#3.3) |
| `export` | `export_model()` | [Export and Utility Commands](#3.3) |
| `env` | `print_env()` | [Export and Utility Commands](#3.3) |
| `version` | prints `WELCOME` string | [Export and Utility Commands](#3.3) |
| `help` | prints `USAGE` string | — |

[src/llamafactory/launcher.py:136-177]()

**Sub-command to code entity mapping:**

```mermaid
flowchart LR
    launch["launcher.py :: launch()"]

    train_cmd["train"]
    chat_cmd["chat"]
    api_cmd["api"]
    export_cmd["export"]
    webchat_cmd["webchat"]
    webui_cmd["webui"]
    env_cmd["env"]
    ver_cmd["version"]

    run_exp["train/tuner.py :: run_exp()"]
    torchrun["subprocess: torchrun"]
    run_chat["chat/chat_model.py :: run_chat()"]
    run_api["api/app.py :: run_api()"]
    export_model["train/tuner.py :: export_model()"]
    run_web_demo["webui/interface.py :: run_web_demo()"]
    run_web_ui["webui/interface.py :: run_web_ui()"]
    print_env["extras/env.py :: print_env()"]

    launch --> train_cmd
    launch --> chat_cmd
    launch --> api_cmd
    launch --> export_cmd
    launch --> webchat_cmd
    launch --> webui_cmd
    launch --> env_cmd
    launch --> ver_cmd

    train_cmd -->|"multi-GPU or FORCE_TORCHRUN"| torchrun
    train_cmd -->|"single-GPU, no FORCE_TORCHRUN"| run_exp
    chat_cmd --> run_chat
    api_cmd --> run_api
    export_cmd --> export_model
    webchat_cmd --> run_web_demo
    webui_cmd --> run_web_ui
    env_cmd --> print_env
```

Sources: [src/llamafactory/launcher.py:56-179]()

---

## Passing Configuration

Arguments can be passed to any command in several ways, primarily via YAML files or CLI overrides [examples/README.md:18-30]().

| Method | Syntax | Notes |
|---|---|---|
| YAML file | `llamafactory-cli train config.yaml` | Recommended for reproducibility |
| CLI flags | `llamafactory-cli train --model_name_or_path path` | Standard `--key value` pairs |
| Inline overrides | `llamafactory-cli train config.yaml learning_rate=1e-5` | Overrides appended after YAML path |

For a full description of argument groups and YAML schema, see [Configuration System](#4) and [YAML Configuration Files](#4.2).

Sources: [examples/README.md:18-34](), [src/llamafactory/launcher.py:107]()

---

## Distributed Training Dispatch (train)

The `train` command has special dispatch logic to decide between direct execution and `torchrun`. `launch()` triggers distributed mode if multiple devices are detected and specialized backends like Ray or KTransformers are not in use [src/llamafactory/launcher.py:60-62]().

**Environment variables controlling distributed topology:**

| Variable | Default | Description |
|---|---|---|
| `FORCE_TORCHRUN` | unset | Force torchrun even on a single GPU [src/llamafactory/launcher.py:61]() |
| `NNODES` | `1` | Total number of nodes [src/llamafactory/launcher.py:64]() |
| `NODE_RANK` | `0` | Rank of the current node [src/llamafactory/launcher.py:65]() |
| `NPROC_PER_NODE` | device count | Processes per node [src/llamafactory/launcher.py:66]() |
| `MASTER_ADDR` | `127.0.0.1` | Address of the master node [src/llamafactory/launcher.py:67]() |
| `MASTER_PORT` | auto-detected | Port for rendezvous [src/llamafactory/launcher.py:68]() |
| `RDZV_ID` | unset | Enables elastic/fault-tolerant mode [src/llamafactory/launcher.py:75]() |
| `MIN_NNODES` | unset | Minimum nodes for elastic launch [src/llamafactory/launcher.py:76]() |
| `MAX_NNODES` | unset | Maximum nodes for elastic launch [src/llamafactory/launcher.py:77]() |
| `MAX_RESTARTS` | `0` | Maximum fault-tolerant restarts [src/llamafactory/launcher.py:74]() |

**Torchrun dispatch decision:**

```mermaid
flowchart TD
    A["llamafactory-cli train ..."]
    B{"FORCE_TORCHRUN=1\nOR\ndevice_count > 1\nAND not USE_RAY\nAND not use_kt"}
    C{"RDZV_ID set?"}
    D["torchrun elastic mode\n(--rdzv-backend c10d)"]
    E["torchrun standard mode\n(--nnodes --node_rank)"]
    F["Direct: train/tuner.py :: run_exp()"]

    A --> B
    B -- "yes" --> C
    C -- "yes" --> D
    C -- "no" --> E
    B -- "no" --> F
```

Sources: [src/llamafactory/launcher.py:60-134]()

---

## Other Runtime Environment Variables

Beyond distribution topology, several other environment variables affect CLI behavior:

| Variable | Effect |
|---|---|
| `USE_V1` | Route `main()` to the v1 launcher [src/llamafactory/cli.py:19]() |
| `DISABLE_VERSION_CHECK` | Skip dependency version validation [src/llamafactory/extras/misc.py:78]() |
| `USE_MODELSCOPE_HUB` | Use ModelScope as the model hub [src/llamafactory/__init__.py:24]() |
| `USE_OPENMIND_HUB` | Use OpenMind as the model hub [src/llamafactory/__init__.py:25]() |
| `RECORD_VRAM` | Enable VRAM usage recording [src/llamafactory/__init__.py:21]() |
| `OPTIM_TORCH` | Optimize DDP memory and NCCL streams [src/llamafactory/launcher.py:80-83]() |

Sources: [src/llamafactory/__init__.py:20-26](), [src/llamafactory/launcher.py:80-83](), [src/llamafactory/extras/misc.py:78-80]()

---

## Inference Backend Selection

For `chat` and `api` commands, the backend is selected via the `infer_backend` flag (defaulting to Hugging Face). The `ChatModel` class dispatches to the appropriate engine [src/llamafactory/chat/chat_model.py:50-75]().

| Backend | Engine Class | Requirements |
|---|---|---|
| `huggingface` | `HuggingfaceEngine` | Standard installation |
| `vllm` | `VllmEngine` | `pip install vllm` |
| `sglang` | `SGLangEngine` | `pip install sglang[all]` |

Sources: [src/llamafactory/chat/chat_model.py:50-75](), [src/llamafactory/extras/constants.py:24]()

---

# Page: Train Command

# Train Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/train.py](src/train.py)

</details>



The `train` subcommand fine-tunes large language models. Its central responsibility beyond launching training is deciding *how* to launch it: directly (single-process or via KTransformers), via `torchrun` (for distributed/multi-GPU or multi-node runs), or via Ray.

For inference and model serving, see page [3.2](). For model export and merging, see page [3.3](). For the full argument reference, see page [4.1]().

---

## Command Syntax

```bash
llamafactory-cli train <config_file> [key=value overrides...]
```

```bash
# YAML configuration
llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml

# JSON configuration
llamafactory-cli train config.json

# With CLI key=value overrides (merged on top of the config file)
llamafactory-cli train config.yaml learning_rate=1e-5 logging_steps=1

# Restrict to specific devices
CUDA_VISIBLE_DEVICES=0,1 llamafactory-cli train config.yaml
```

The console script `llamafactory-cli` (also aliased as `lmf`) calls `main()` in [src/llamafactory/cli.py:16-24](), which delegates to `launcher.launch()` in [src/llamafactory/launcher.py:38-180]().

**Sources:** [src/llamafactory/cli.py:16-24](), [src/llamafactory/launcher.py:38-60](), [examples/README.md:18-30]()

---

## Launcher Decision Logic

The `launch()` function in [src/llamafactory/launcher.py:38-180]() is the central dispatcher. For the `train` subcommand, it evaluates environment variables and device counts to select an execution path.

**Launcher decision flowchart:**

```mermaid
flowchart TD
    A["llamafactory-cli train config.yaml"]
    A --> B["launch() in launcher.py"]
    B --> C{"command == 'train'?"}
    C -- No --> D["Other subcommands (api, chat, export, ...)"]
    C -- Yes --> E{"FORCE_TORCHRUN=1\nOR get_device_count() > 1\nAND NOT use_ray()\nAND NOT use_kt()"}
    E -- Yes --> F["Build torchrun command\n(subprocess.run)"]
    E -- No --> G{"use_ray()?\n(USE_RAY=1)"}
    G -- Yes --> H["run_exp() -> _ray_training_function()"]
    G -- No --> I["run_exp() -> _training_function()"]
    F --> J["torchrun ... launcher.py config.yaml"]
    J --> I
    I --> K["get_train_args() -> stage dispatch"]
    H --> K
```

**Sources:** [src/llamafactory/launcher.py:56-157](), [src/llamafactory/train/tuner.py:163-174]()

### Distributed Path (torchrun)

When the launcher decides to use `torchrun`, it constructs and executes a `subprocess.run` command targeting `launcher.py` itself. This re-enters the logic as a worker process.

| Condition | Torchrun flags used |
|---|---|
| `RDZV_ID` is set | `--nnodes`, `--nproc-per-node`, `--rdzv-id`, `--rdzv-backend c10d`, `--rdzv-endpoint`, `--max-restarts` |
| `RDZV_ID` not set | `--nnodes`, `--node_rank`, `--nproc_per_node`, `--master_addr`, `--master_port` |

The `RDZV_ID`-based path enables **elastic and fault-tolerant** training where the number of nodes can vary between `MIN_NNODES` and `MAX_NNODES`.

**Sources:** [src/llamafactory/launcher.py:63-132](), [examples/README.md:156-162]()

### Direct Path

When `FORCE_TORCHRUN` is not set and only one device is visible (or `use_kt()` is true), the launcher calls `run_exp()` directly. This is the path for single-GPU LoRA fine-tuning.

**Sources:** [src/llamafactory/launcher.py:154-157]()

### Ray Path

When `USE_RAY=1` or `use_ray()` returns true, `run_exp()` detects `ray_args.use_ray` and calls `_ray_training_function()`.

**Sources:** [src/llamafactory/train/tuner.py:170-171](), [src/llamafactory/hparams/training_args.py:61]()

---

## Training Execution Flow

The diagram below maps the CLI entry point through to the training pipeline, showing the actual function and file names at each step.

**Training pipeline — Code Entity view:**

```mermaid
graph TD
    A["llamafactory-cli train config.yaml"]
    A --> B["main() — cli.py:16"]
    B --> C["launch() — launcher.py:38"]
    C --> D{"torchrun path?\n(see Launcher section)"}
    D -- "torchrun" --> E["subprocess: torchrun ... launcher.py"]
    E --> F["run_exp() — tuner.py:163"]
    D -- "direct/ray" --> F
    F --> G{"ray_args.use_ray?"}
    G -- Yes --> H["_ray_training_function() — tuner.py:171"]
    G -- No --> I["_training_function() — tuner.py:69"]
    I --> J["get_train_args() — parser.py:240"]
    J --> K["stage dispatch\n(pt/sft/rm/ppo/dpo/kto)"]
    K --> L["run_pt / run_sft / run_dpo / ... — train/*/workflow.py"]
    L --> M["Trainer.train()"]
```

**Sources:** [src/llamafactory/cli.py:16-24](), [src/llamafactory/launcher.py:38-185](), [src/llamafactory/train/tuner.py:69-174]()

### Workflow Dispatch

Inside `_training_function()`, the engine dispatches to specific workflows based on `finetuning_args.stage` [src/llamafactory/train/tuner.py:138-151](). It also handles specialized integrations like **Hyper-Parallel**, **Megatron Bridge**, and **MCA (Multi-head Control Adapter)** if enabled.

| Stage | Workflow Function | Source |
|---|---|---|
| `pt` | `run_pt` | [src/llamafactory/train/pt.py]() |
| `sft` | `run_sft` | [src/llamafactory/train/sft.py]() |
| `rm` | `run_rm` | [src/llamafactory/train/rm.py]() |
| `ppo` | `run_ppo` | [src/llamafactory/train/ppo.py]() |
| `dpo` | `run_dpo` | [src/llamafactory/train/dpo.py]() |
| `kto` | `run_kto` | [src/llamafactory/train/kto.py]() |

**Sources:** [src/llamafactory/train/tuner.py:138-151](), [src/llamafactory/train/tuner.py:92-136]()

---

## Training Callbacks

LLaMA Factory injects several mandatory and optional callbacks into the `Trainer` to handle logging, profiling, and model conversion [src/llamafactory/train/tuner.py:74-90]().

| Callback Class | Purpose | Source |
|---|---|---|
| `LogCallback` | Core logging and loss tracking | [src/llamafactory/train/callbacks.py:236]() |
| `PissaConvertCallback` | Converts PiSSA adapter to LoRA post-train | [src/llamafactory/train/callbacks.py:132]() |
| `TorchProfilerCallback` | Records PyTorch performance traces | [src/llamafactory/train/callbacks.py:355]() |
| `ModuleProfilerCallback` | Per-module timing with CUDA events | [src/llamafactory/train/callbacks.py:421]() |
| `ReporterCallback` | Final training report and metrics | [src/llamafactory/train/callbacks.py:488]() |
| `FixValueHeadModelCallback` | Fixes checkpoint for RM/PPO models | [src/llamafactory/train/callbacks.py:100]() |

**Sources:** [src/llamafactory/train/tuner.py:74-90](), [src/llamafactory/train/callbacks.py:100-488]()

---

## Distributed Topology Variables

The launcher and argument parser utilize environment variables to define the distributed cluster topology.

| Variable | Launcher Usage (`launcher.py`) | Trainer Usage (`tuner.py`) |
|---|---|---|
| `NNODES` | Sets `--nnodes` for torchrun [64] | Used for log reporting |
| `NPROC_PER_NODE` | Sets `--nproc_per_node` [66] | Determines local rank count |
| `MASTER_ADDR` | Sets `--master_addr` [67] | Used for `init_process_group` |
| `MASTER_PORT` | Sets `--master_port` [68] | Used for `init_process_group` |
| `RDZV_ID` | Enables elastic rendezvous [75] | N/A |
| `FORCE_TORCHRUN` | Forces torchrun even on 1 GPU [58] | N/A |

**Sources:** [src/llamafactory/launcher.py:57-85](), [src/llamafactory/hparams/training_args.py:40-58]()

---

## Ray Distributed Training

Ray integration allows LLaMA Factory to scale across a Ray cluster. This is activated by setting `USE_RAY=1` or configuring `RayArguments`.

### Ray Execution Flow

1. **Initialization**: `_ray_training_function` calls `ray.init()` [src/llamafactory/train/tuner.py:251]().
2. **Resource Allocation**: It creates a `PlacementGroup` with `ray_num_workers` bundles [src/llamafactory/train/tuner.py:265]().
3. **Worker Spawning**: It spawns remote worker actors.
4. **Training**: Each worker calls `_training_function()` inside the Ray actor context.

### RayArguments Dataclass

| Field | Default | Description |
|---|---|---|
| `ray_num_workers` | `1` | Number of workers for Ray training |
| `ray_init_kwargs` | `None` | Arguments passed to `ray.init()` |
| `master_addr` | `None` | Master address for process group |
| `master_port` | `None` | Master port for process group |

**Sources:** [src/llamafactory/hparams/training_args.py:40-66](), [src/llamafactory/train/tuner.py:251-315](), [examples/README.md:103-107]()

---

## Specialized Training Methods

LLaMA Factory supports several advanced training optimizations that require specific launcher configurations:

### MCA (Multi-head Control Adapter)
Enabled via `USE_MCA=1`. This forces `FORCE_TORCHRUN=1` and utilizes `McaSeq2SeqTrainingArguments` [src/llamafactory/launcher.py:57-59](), [src/llamafactory/hparams/training_args.py:26-36]().

### Megatron Bridge
Enabled via `finetuning_args.use_megatron_bridge`. It dispatches to `run_pt_mb` or `run_sft_mb` [src/llamafactory/train/tuner.py:104-120]().

### Hyper-Parallel
Enabled via `finetuning_args.use_hyper_parallel`. Supports specialized `run_pt_hp` and `run_sft_hp` workflows [src/llamafactory/train/tuner.py:92-102]().

**Sources:** [src/llamafactory/launcher.py:57-59](), [src/llamafactory/train/tuner.py:92-136](), [src/llamafactory/hparams/training_args.py:26-36]()

---

# Page: Chat and API Commands

# Chat and API Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/api.py](src/api.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



This page documents two CLI sub-commands that expose inference capabilities: `llamafactory-cli chat` (an interactive terminal session) and `llamafactory-cli api` (an OpenAI-compatible HTTP server). Both commands share the same argument parsing pipeline and backend-selection mechanism.

For the HTTP API's endpoint protocol and request/responses schemas, see [OpenAI-style API](#8.3). For the `ChatModel` Python class used internally by both commands, see [ChatModel Interface](#8.2). For the web-based chat interface (`llamafactory-cli webchat`), see [Chat Interface](#9.3).

---

## Command Dispatch

Both commands are registered in `src/llamafactory/launcher.py` inside the `launch()` function. The launcher dispatches the command string to specific run functions.

**Command routing diagram**

```mermaid
flowchart TD
    CLI["llamafactory-cli <command>"]
    ChatCmd["chat"]
    APICmd["api"]
    WebchatCmd["webchat"]

    runChat["run_chat()\nsrc/llamafactory/chat/chat_model.py"]
    runAPI["run_api()\nsrc/llamafactory/api/app.py"]
    runWebDemo["run_web_demo()\nsrc/llamafactory/webui/interface.py"]

    getInferArgs["get_infer_args()\nsrc/llamafactory/hparams/parser.py"]

    ChatModel["ChatModel\nsrc/llamafactory/chat/chat_model.py"]

    CLI --> ChatCmd & APICmd & WebchatCmd
    ChatCmd --> runChat
    APICmd --> runAPI
    WebchatCmd --> runWebDemo
    runChat --> getInferArgs --> ChatModel
    runAPI --> getInferArgs --> ChatModel
```

Sources: [src/llamafactory/launcher.py:136-144](), [src/llamafactory/cli.py:16-24]()

---

## `llamafactory-cli chat`

### What It Does

`llamafactory-cli chat` starts an interactive read-eval-print loop (REPL) in the terminal. The entry point is `run_chat()` in [src/llamafactory/chat/chat_model.py:163-210]().

1. On non-Windows systems, it attempts to import `readline` to enable line editing and history [src/llamafactory/chat/chat_model.py:164-168]().
2. It instantiates `ChatModel()` with no explicit args, which causes `get_infer_args()` to read from `sys.argv` or a YAML/JSON config file [src/llamafactory/chat/chat_model.py:48-49]().
3. It enters an infinite loop reading from stdin and yielding model responses via `stream_chat()` [src/llamafactory/chat/chat_model.py:174-210]().

### Interactive Commands

| Input | Behaviour |
|---|---|
| Any text | Appended to conversation history; model streams a response |
| `clear` | Resets the message list; calls `torch_gc()` to free GPU memory [src/llamafactory/chat/chat_model.py:186-188]() |
| `exit` | Exits the application loop [src/llamafactory/chat/chat_model.py:183-184]() |

### Session Flow

```mermaid
sequenceDiagram
    participant U as "User (stdin)"
    participant RC as "run_chat()"
    participant CM as "ChatModel"
    participant E as "BaseEngine (selected)"

    U->>RC: "text input"
    RC->>CM: "stream_chat(messages)"
    CM->>E: "astream_chat() via background asyncio loop"
    E-->>CM: "token stream (AsyncGenerator)"
    CM-->>RC: "Generator[str]"
    RC-->>U: "prints tokens as they arrive"
```

Sources: [src/llamafactory/chat/chat_model.py:110-144](), [src/llamafactory/chat/chat_model.py:174-210]()

---

## `llamafactory-cli api`

### What It Does

`llamafactory-cli api` starts a FastAPI HTTP server exposing an OpenAI-compatible chat completions endpoint. The entry point is `run_api()` in `src/llamafactory/api/app.py`. Internally it also instantiates a `ChatModel`, so the same backend selection and argument parsing apply.

The server listens on port **8000** by default, controllable via the `API_PORT` environment variable [src/api.py:23-29]().

### Minimal Example

```bash
# Launch API server with vLLM backend
llamafactory-cli api examples/inference/qwen3_lora_sft.yaml

# Override the backend inline
llamafactory-cli api \
    --model_name_or_path Qwen/Qwen3-8B-Instruct \
    --template qwen3 \
    --infer_backend vllm \
    --vllm_gpu_util 0.8
```

Sources: [examples/README.md:213-217](), [src/llamafactory/launcher.py:136-139]()

---

## Backend Selection

Both `chat` and `api` share a single mechanism for choosing the inference engine. The `infer_backend` field in `ModelArguments` controls which `BaseEngine` subclass is instantiated inside `ChatModel.__init__`.

**Backend selection diagram**

```mermaid
flowchart TD
    CM["ChatModel.__init__()"]
    IB{"model_args.infer_backend"}

    HFE["HuggingfaceEngine\nsrc/llamafactory/chat/hf_engine.py"]
    VE["VllmEngine\nsrc/llamafactory/chat/vllm_engine.py"]
    SE["SGLangEngine\nsrc/llamafactory/chat/sglang_engine.py"]

    CM --> IB
    IB -->|"EngineName.HF"| HFE
    IB -->|"EngineName.VLLM"| VE
    IB -->|"EngineName.SGLANG"| SE
```

Sources: [src/llamafactory/chat/chat_model.py:50-75]()

### Engine Comparison

| Engine | `infer_backend` value | Package required | LoRA support | Multimodal | Notes |
|---|---|---|---|---|---|
| `HuggingfaceEngine` | `huggingface` | `transformers` | ✓ (PEFT) | ✓ | Default; concurrency limited by `MAX_CONCURRENT` [src/llamafactory/chat/hf_engine.py:44-70]() |
| `VllmEngine` | `vllm` | `vllm` | ✓ (`LoRARequest`) | ✓ | High-throughput; uses `AsyncLLMEngine` [src/llamafactory/chat/vllm_engine.py:46-105]() |
| `SGLangEngine` | `sglang` | `sglang` | ✓ | ✓ | Launches a subprocess server process [src/llamafactory/chat/sglang_engine.py:46-116]() |

Sources: [src/llamafactory/chat/chat_model.py:50-75](), [src/llamafactory/chat/hf_engine.py:70](), [src/llamafactory/chat/vllm_engine.py:105]()

### Engine-Specific Logic

- **HuggingfaceEngine**: Serializes requests using `asyncio.Semaphore` based on the `MAX_CONCURRENT` environment variable (default 1) [src/llamafactory/chat/hf_engine.py:70]().
- **VllmEngine**: Automatically sets `tensor_parallel_size` to the available device count [src/llamafactory/chat/vllm_engine.py:78](). It supports LoRA by passing a `LoRARequest` to the engine [src/llamafactory/chat/vllm_engine.py:107]().
- **SGLangEngine**: Executes `python3 -m sglang.launch_server` as a subprocess and communicates via HTTP requests [src/llamafactory/chat/sglang_engine.py:87-111]().

---

## Argument Parsing

Both commands call `get_infer_args()`, which parses the following argument dataclasses:

```python
# From src/llamafactory/hparams/parser.py (Conceptual)
model_args, data_args, finetuning_args, generating_args = get_infer_args(args)
```

Sources: [src/llamafactory/chat/chat_model.py:48-49](), [scripts/vllm_infer.py:81-100]()

---

## Key Arguments

### Inference-Specific `ModelArguments`

| Argument | Default | Description |
|---|---|---|
| `model_name_or_path` | — | HF repo ID or local path to the base model |
| `adapter_name_or_path` | `None` | Path to one or more LoRA adapters |
| `infer_backend` | `huggingface` | Engine selector: `huggingface`, `vllm`, `sglang` |
| `infer_dtype` | `auto` | Dtype for inference: `auto`, `float16`, `bfloat16`, `float32` |
| `vllm_maxlen` | — | Maximum total sequence length for vLLM [src/llamafactory/chat/vllm_engine.py:77]() |
| `vllm_gpu_util` | — | GPU memory utilization fraction for vLLM [src/llamafactory/chat/vllm_engine.py:79]() |

### `GeneratingArguments`

These control token sampling for both commands.

| Argument | Default | Description |
|---|---|---|
| `do_sample` | `True` | Use sampling; `False` for greedy decoding |
| `temperature` | `0.95` | Sampling temperature |
| `top_p` | `0.7` | Nucleus sampling probability threshold |
| `top_k` | `50` | Top-k token candidates |
| `max_new_tokens` | `1024` | Maximum tokens to generate |
| `repetition_penalty` | `1.0` | Penalty for repeated tokens |

Sources: [src/llamafactory/chat/vllm_engine.py:138-148](), [src/llamafactory/chat/hf_engine.py:121-132]()

---

## Configuration File Pattern

Both commands accept a YAML config file as the first positional argument. Additional key-value pairs can override individual fields:

```bash
llamafactory-cli chat examples/inference/qwen3_lora_sft.yaml temperature=0.5
```

Sources: [examples/README.md:204-216]()

---

## Full Request Flow (API Mode)

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant App as "FastAPI app\n(api/app.py)"
    participant CM as "ChatModel"
    participant Loop as "background asyncio loop"
    participant E as "BaseEngine"

    Client->>App: "POST /v1/chat/completions"
    App->>CM: "chat() or stream_chat()"
    CM->>Loop: "run_coroutine_threadsafe(achat(...))"
    Loop->>E: "engine.chat() or engine.stream_chat()"
    E-->>Loop: "list[Response] or AsyncGenerator[str]"
    Loop-->>CM: "result"
    CM-->>App: "responses"
    App-->>Client: "ChatCompletionResponse or SSE stream"
```

Sources: [src/llamafactory/chat/chat_model.py:81-144](), [src/llamafactory/chat/chat_model.py:34-37](), [src/llamafactory/api/app.py:19-25]()

---

# Page: Export and Utility Commands

# Export and Utility Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/llamafactory/webui/components/export.py](src/llamafactory/webui/components/export.py)

</details>



This page documents the utility-oriented subcommands of `llamafactory-cli`: `export`, `env`, `version`, `webui`, and `webchat`. These commands do not involve training or interactive inference; they are used to package trained models, inspect the runtime environment, and launch UI services.

For training commands, see page [3.1](). For chat and API serving commands, see page [3.2](). For deep detail on the Web UI internals, see page [9](). For the full model export pipeline including quantization options, see page [10.3]().

---

## Command Dispatch

All `llamafactory-cli` subcommands are resolved in `src/llamafactory/launcher.py` inside the `launch()` function. The entry point `src/llamafactory/cli.py` calls `launcher.launch()`, which pops the first argument from `sys.argv` and dispatches to the appropriate handler.

**Diagram: CLI command dispatch to code entities**

```mermaid
flowchart TD
    CLI["llamafactory-cli\ncli.py::main()"]
    LAUNCH["launcher.py::launch()"]
    
    CLI --> LAUNCH

    LAUNCH -->|"command == 'export'"| EXPORT["train/tuner.py::export_model()"]
    LAUNCH -->|"command == 'env'"| ENV["extras/env.py::print_env()"]
    LAUNCH -->|"command == 'version'"| VERSION["prints WELCOME banner\n(uses extras/env.py::VERSION)"]
    LAUNCH -->|"command == 'webui'"| WEBUI["webui/interface.py::run_web_ui()"]
    LAUNCH -->|"command == 'webchat'"| WEBCHAT["webui/interface.py::run_web_demo()"]
    LAUNCH -->|"command == 'help' or no arg"| HELP["prints USAGE string"]
```

Sources: [src/llamafactory/launcher.py:38-179](), [src/llamafactory/cli.py:16-31]()

---

## `llamafactory-cli export`

### Purpose

The `export` command merges LoRA adapters into a base model, optionally quantizes the result, saves the output to disk, and optionally pushes it to the Hugging Face Hub. It also always writes an Ollama `Modelfile` into the output directory.

The implementation is in `export_model()` in [src/llamafactory/train/tuner.py:176-231]().

### How it works

**Diagram: export_model() internal flow**

```mermaid
flowchart TD
    START["llamafactory-cli export config.yaml"]
    PARSE["get_infer_args(args)\n→ model_args, data_args, finetuning_args"]
    CHECK1{"export_dir\nis set?"}
    CHECK2{"adapter + quantize\nboth set?"}
    LOAD_TOK["load_tokenizer(model_args)"]
    FIX_TOK["get_template_and_fix_tokenizer(tokenizer, data_args)"]
    LOAD_MODEL["load_model(tokenizer, model_args, finetuning_args)\n(adapter merge happens here via PEFT)"]
    DTYPE["dtype conversion\nusing model_args.infer_dtype"]
    SAVE_MODEL["model.save_pretrained(export_dir)\nmax_shard_size = export_size GB"]
    HUB{"export_hub_model_id\nset?"}
    PUSH_HUB["model.push_to_hub(export_hub_model_id)"]
    VHEAD["copy V_HEAD weights\n(reward model only)"]
    SAVE_TOK["tokenizer.save_pretrained(export_dir)\nprocessor.save_pretrained(export_dir)"]
    OLLAMA["write Modelfile\ntemplate.get_ollama_modelfile(tokenizer)"]

    START --> PARSE --> CHECK1
    CHECK1 -->|"no → raise ValueError"| ERR1["Error"]
    CHECK1 -->|"yes"| CHECK2
    CHECK2 -->|"yes → raise ValueError"| ERR2["Error"]
    CHECK2 -->|"no"| LOAD_TOK
    LOAD_TOK --> FIX_TOK --> LOAD_MODEL --> DTYPE --> SAVE_MODEL
    SAVE_MODEL --> HUB
    HUB -->|"yes"| PUSH_HUB --> VHEAD
    HUB -->|"no"| VHEAD
    VHEAD --> SAVE_TOK --> OLLAMA
```

Sources: [src/llamafactory/train/tuner.py:176-231]()

### Constraints

| Constraint | Description |
|---|---|
| No quantized model + adapter merge | `adapter_name_or_path` and `export_quantization_bit` cannot both be set; merge adapters first in a separate step |
| No adapter merge on quantized base | If the loaded model has a `quantization_method`, adapters cannot be merged |
| `export_dir` is required | The command raises `ValueError` if `export_dir` is not provided |

Sources: [src/llamafactory/train/tuner.py:179-192]()

### Key Export Arguments

These arguments are fields of `ModelArguments` and `ExportArguments` and are read by `get_infer_args()`.

| Argument | Type | Description |
|---|---|---|
| `model_name_or_path` | `str` | Base model path or Hub ID |
| `adapter_name_or_path` | `str` | Path(s) to LoRA adapter(s) to merge |
| `export_dir` | `str` | **Required.** Output directory on disk |
| `export_hub_model_id` | `str` | Hub repo ID to push the result to (optional) |
| `export_size` | `int` | Max shard size in GB (default: `5`) |
| `export_legacy_format` | `bool` | Use `.bin` format instead of `.safetensors` |
| `export_quantization_bit` | `int` | Quantize output to N bits (4 or 8); uses bitsandbytes/GPTQ/AWQ |
| `infer_dtype` | `str` | Output dtype: `auto`, `float16`, `bfloat16`, `float32` |

Sources: [src/llamafactory/train/tuner.py:176-231](), [src/llamafactory/webui/components/export.py:88-101]()

### Usage Examples

**Merge a LoRA adapter into a base model:**
```bash
llamafactory-cli export examples/merge_lora/qwen3_lora_sft.yaml
```

**Quantize a model with AutoGPTQ:**
```bash
llamafactory-cli export examples/merge_lora/qwen3_gptq.yaml
```

**Export a full fine-tuned model (also writes Ollama Modelfile):**
```bash
llamafactory-cli export examples/merge_lora/qwen3_full_sft.yaml
```

> **Note:** Do not use a quantized model (`quantization_bit`) or a quantized base model when merging LoRA adapters. Merge first, then quantize in a separate `export` call without `adapter_name_or_path`.

Sources: [examples/README.md:170-191]()

### Ollama Modelfile

After saving the model and tokenizer, `export_model()` always writes a file named `Modelfile` into `export_dir`. The content is generated by `template.get_ollama_modelfile(tokenizer)`, which formats the model's chat template into Ollama's modelfile syntax. This file can be used directly with `ollama create`.

Sources: [src/llamafactory/train/tuner.py:228-231]()

---

## `llamafactory-cli env`

The `env` command prints a structured diagnostic report of the current Python environment. It calls `print_env()` from `src/llamafactory/extras/env.py`.

**Diagram: print_env() output fields and source**

```mermaid
flowchart LR
    FN["extras/env.py\nprint_env()"]

    FN --> CORE["Core (always printed)"]
    FN --> GPU["GPU block\n(if is_torch_cuda_available())"]
    FN --> NPU["NPU block\n(if is_torch_npu_available())"]
    FN --> OPT["Optional packages\n(try/except each)"]
    FN --> GIT["Git commit\n(subprocess git rev-parse HEAD)"]
    FN --> DATA["data/ directory\ndetection"]

    CORE --> C1["llamafactory version (VERSION)"]
    CORE --> C2["Platform (platform.platform())"]
    CORE --> C3["Python version"]
    CORE --> C4["PyTorch version"]
    CORE --> C5["Transformers version"]
    CORE --> C6["Datasets version"]
    CORE --> C7["Accelerate version"]
    CORE --> C8["PEFT version"]

    GPU --> G1["PyTorch version += ' (GPU)'"]
    GPU --> G2["GPU type (get_device_name)"]
    GPU --> G3["GPU count (device_count)"]
    GPU --> G4["GPU memory (mem_get_info)"]

    NPU --> N1["PyTorch version += ' (NPU)'"]
    NPU --> N2["NPU type"]
    NPU --> N3["CANN version (torch.version.cann)"]

    OPT --> O1["TRL version"]
    OPT --> O2["DeepSpeed version"]
    OPT --> O3["Bitsandbytes version"]
    OPT --> O4["vLLM version"]
```

Sources: [src/llamafactory/launcher.py:169-170]()

### Sample output

```
- `llamafactory` version: 0.9.5.dev0
- Platform: Linux-5.15.0-x86_64
- Python version: 3.11.9
- PyTorch version: 2.4.0 (GPU)
- Transformers version: 4.45.0
- Datasets version: 3.0.1
- Accelerate version: 0.34.2
- PEFT version: 0.12.0
- GPU type: NVIDIA A100-SXM4-80GB
- GPU number: 8
- GPU memory: 79.20GB
- TRL version: 0.11.1
- DeepSpeed version: 0.15.4
- Bitsandbytes version: 0.44.0
- vLLM version: 0.6.2
- Git commit: a3f1d2c...
- Default data directory: detected
```

The `VERSION` constant is defined in `src/llamafactory/extras/env.py` and is also the source used by the launcher to display the version.

Sources: [src/llamafactory/launcher.py:40-54]()

---

## `llamafactory-cli version`

The `version` command prints the WELCOME banner defined inline in `launch()`.

```
----------------------------------------------------------
| Welcome to LLaMA Factory, version 0.9.5.dev0           |
|                                                        |
| Project page: https://github.com/hiyouga/LLaMA-Factory |
----------------------------------------------------------
```

The version string is pulled from `extras.env.VERSION`. No other action is taken.

Sources: [src/llamafactory/launcher.py:43-54](), [src/llamafactory/launcher.py:172-173]()

---

## `llamafactory-cli webui`

Launches LlamaBoard, the full Gradio-based web interface for training, evaluation, and chat. Internally calls `run_web_ui()` from `src/llamafactory/webui/interface.py`.

```bash
llamafactory-cli webui
```

The Web UI exposes a browser interface on port `7860` by default. It lets users configure training runs, launch subprocesses, monitor loss curves, and chat with loaded models. For detailed documentation of the Web UI internals, see page [9]().

Sources: [src/llamafactory/launcher.py:164-167]()

---

## `llamafactory-cli webchat`

Launches a minimal Gradio chat demo (no training tabs). Internally calls `run_web_demo()` from `src/llamafactory/webui/interface.py`.

```bash
llamafactory-cli webchat examples/inference/qwen3_lora_sft.yaml
```

This is a lighter alternative to the full Web UI when only interactive chat is needed.

Sources: [src/llamafactory/launcher.py:159-162]()

---

## `llamafactory-cli help`

Running `llamafactory-cli` with no arguments, or with the `help` argument, prints the usage string defined at [src/llamafactory/launcher.py:21-35]():

```
----------------------------------------------------------------------
| Usage:                                                             |
|   llamafactory-cli api -h: launch an OpenAI-style API server       |
|   llamafactory-cli chat -h: launch a chat interface in CLI         |
|   llamafactory-cli export -h: merge LoRA adapters and export model |
|   llamafactory-cli train -h: train models                          |
|   llamafactory-cli webchat -h: launch a chat interface in Web UI   |
|   llamafactory-cli webui: launch LlamaBoard                        |
|   llamafactory-cli env: show environment info                      |
|   llamafactory-cli version: show version info                      |
| Hint: You can use `lmf` as a shortcut for `llamafactory-cli`.      |
----------------------------------------------------------------------
```

Sources: [src/llamafactory/launcher.py:21-35]()

---

## Command Summary

| Command | Handler function | File |
|---|---|---|
| `export` | `export_model()` | `src/llamafactory/train/tuner.py` |
| `env` | `print_env()` | `src/llamafactory/extras/env.py` |
| `version` | inline (prints `WELCOME`) | `src/llamafactory/launcher.py` |
| `webui` | `run_web_ui()` | `src/llamafactory/webui/interface.py` |
| `webchat` | `run_web_demo()` | `src/llamafactory/webui/interface.py` |
| `help` / no arg | inline (prints `USAGE`) | `src/llamafactory/launcher.py` |

Sources: [src/llamafactory/launcher.py:136-179]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



The configuration system in LLaMA Factory provides a unified interface for specifying all training, inference, and evaluation parameters. It supports multiple input formats (YAML files, JSON files, CLI arguments, Python dictionaries) and performs comprehensive validation and post-processing to ensure consistent behavior across different execution modes.

For detailed information about individual argument fields, see [Argument Classes](#4.1). For YAML configuration structure and examples, see [YAML Configuration Files](#4.2).

## Configuration Sources

LLaMA Factory accepts configuration from multiple sources, which are processed in priority order:

| Source | Format | Use Case | Example |
|--------|--------|----------|---------|
| YAML file | `.yaml` or `.yml` | Primary configuration method, supports comments | `llamafactory-cli train config.yaml` |
| JSON file | `.json` | Alternative structured format | `llamafactory-cli train config.json` |
| CLI arguments | Command-line flags | Override specific parameters | `llamafactory-cli train config.yaml --learning_rate 1e-4` |
| Python dict | Dictionary object | Programmatic API usage | `get_train_args(args={"model_name_or_path": "..."})` |

When a file path is provided as the first argument, the system automatically detects the format by file extension. CLI arguments provided after the file path override values from the file using `OmegaConf` merging [src/llamafactory/hparams/parser.py:108-117]().

**Sources:** [src/llamafactory/hparams/parser.py:103-118]()

## Parsing Flow

The configuration parsing process transforms user-provided parameters into validated dataclass instances:

```mermaid
graph TB
    Input["User Input<br/>(YAML/JSON/CLI/dict)"]
    
    ReadArgs["read_args()<br/>parser.py:103-118"]
    DetectFormat{"File Format?"}
    
    LoadYAML["OmegaConf.load()<br/>Parse YAML/JSON"]
    MergeCLI["OmegaConf.merge()<br/>Override with CLI args"]
    UseCLI["Parse CLI args directly"]
    UseDict["Use dict directly"]
    
    HfParser["HfArgumentParser<br/>transformers library"]
    ParseDict["parse_dict()<br/>from dict"]
    ParseCLI["parse_args_into_dataclasses()<br/>from CLI"]
    
    Dataclasses["Argument Dataclasses<br/>ModelArguments<br/>DataArguments<br/>TrainingArguments<br/>FinetuningArguments<br/>GeneratingArguments"]
    
    Validation["Validation & Post-Processing<br/>get_train_args(): 254-469<br/>get_infer_args(): 472-504<br/>get_eval_args(): 507-525"]
    
    Verified["Verified Configuration<br/>Ready for use"]
    
    Input --> ReadArgs
    ReadArgs --> DetectFormat
    
    DetectFormat -->|".yaml/.yml"| LoadYAML
    DetectFormat -->|".json"| LoadYAML
    DetectFormat -->|CLI args| UseCLI
    DetectFormat -->|dict| UseDict
    
    LoadYAML --> MergeCLI
    MergeCLI --> ParseDict
    UseCLI --> ParseCLI
    UseDict --> ParseDict
    
    ParseDict --> HfParser
    ParseCLI --> HfParser
    
    HfParser --> Dataclasses
    Dataclasses --> Validation
    Validation --> Verified
```

**Diagram: Configuration Parsing Flow**

The parsing process begins with `read_args()`, which detects the input format and normalizes it [src/llamafactory/hparams/parser.py:103-118](). For file-based configurations, `OmegaConf` loads the file and merges any CLI overrides [src/llamafactory/hparams/parser.py:111](). The normalized configuration is then passed to HuggingFace's `HfArgumentParser`, which deserializes values into strongly-typed dataclass fields [src/llamafactory/hparams/parser.py:120-134](). Finally, stage-specific validation functions check argument compatibility and apply post-processing.

**Sources:** [src/llamafactory/hparams/parser.py:103-134](), [src/llamafactory/hparams/parser.py:230-246]()

## Argument Class Architecture

LLaMA Factory organizes configuration into specialized dataclasses, each responsible for a distinct aspect of the system:

```mermaid
graph TB
    subgraph "Training Pipeline (_TRAIN_ARGS)"
        ModelArgs["ModelArguments<br/>model_args.py<br/>• model_name_or_path<br/>• quantization_bit<br/>• adapter_name_or_path<br/>• flash_attn"]
        DataArgs["DataArguments<br/>data_args.py<br/>• dataset<br/>• template<br/>• cutoff_len<br/>• packing"]
        TrainArgs["TrainingArguments<br/>training_args.py<br/>• learning_rate<br/>• num_train_epochs<br/>• output_dir"]
        FinetuneArgs["FinetuningArguments<br/>finetuning_args.py<br/>• stage (pt/sft/rm/ppo/dpo)<br/>• finetuning_type (lora/full)<br/>• lora_rank"]
        GenArgs["GeneratingArguments<br/>generating_args.py<br/>• temperature<br/>• top_p<br/>• max_new_tokens"]
    end
    
    subgraph "Inference Pipeline (_INFER_ARGS)"
        ModelArgs2["ModelArguments"]
        DataArgs2["DataArguments"]
        FinetuneArgs2["FinetuningArguments"]
        GenArgs2["GeneratingArguments"]
    end
    
    subgraph "Evaluation Pipeline (_EVAL_ARGS)"
        ModelArgs3["ModelArguments"]
        DataArgs3["DataArguments"]
        EvalArgs["EvaluationArguments<br/>evaluation_args.py<br/>• task<br/>• batch_size<br/>• n_shot"]
        FinetuneArgs3["FinetuningArguments"]
    end
    
    ParseTrain["_parse_train_args()<br/>parser.py:230-233"]
    ParseInfer["_parse_infer_args()<br/>parser.py:236-239"]
    ParseEval["_parse_eval_args()<br/>parser.py:242-245"]
    
    ParseTrain --> ModelArgs
    ParseTrain --> DataArgs
    ParseTrain --> TrainArgs
    ParseTrain --> FinetuneArgs
    ParseTrain --> GenArgs
    
    ParseInfer --> ModelArgs2
    ParseInfer --> DataArgs2
    ParseInfer --> FinetuneArgs2
    ParseInfer --> GenArgs2
    
    ParseEval --> ModelArgs3
    ParseEval --> DataArgs3
    ParseEval --> EvalArgs
    ParseEval --> FinetuneArgs3
```

**Diagram: Argument Class Organization by Pipeline**

The system defines three argument combinations for different use cases, specified at the module level:

| Constant | Classes | Purpose | Function |
|----------|---------|---------|----------|
| `_TRAIN_ARGS` | ModelArguments, DataArguments, TrainingArguments, FinetuningArguments, GeneratingArguments | Complete training configuration | `get_train_args()` |
| `_INFER_ARGS` | ModelArguments, DataArguments, FinetuningArguments, GeneratingArguments | Inference and API serving | `get_infer_args()` |
| `_EVAL_ARGS` | ModelArguments, DataArguments, EvaluationArguments, FinetuningArguments | Benchmark evaluation | `get_eval_args()` |

**Sources:** [src/llamafactory/hparams/parser.py:51-62](), [src/llamafactory/hparams/parser.py:254-469](), [src/llamafactory/hparams/parser.py:472-504](), [src/llamafactory/hparams/parser.py:507-525]()

### Core Argument Classes

Each dataclass is implemented as a Python `@dataclass` with `field()` descriptors providing metadata and defaults:

**ModelArguments** - Model loading and hardware configuration
- Model identifiers: `model_name_or_path`, `adapter_name_or_path` [src/llamafactory/hparams/model_args.py:38-52]()
- Quantization: `quantization_bit`, `quantization_type` [src/llamafactory/hparams/model_args.py:202-212]()
- Optimizations: `use_unsloth`, `enable_liger_kernel`, `flash_attn` [src/llamafactory/hparams/model_args.py:117-140]()
- Hardware: `compute_dtype`, `infer_backend` [src/llamafactory/hparams/model_args.py:165-181]()

**DataArguments** - Dataset selection and preprocessing
- Dataset specification: `dataset`, `eval_dataset`, `dataset_dir`
- Template: `template`, `tool_format`, `default_system`
- Tokenization: `cutoff_len`, `preprocessing_num_workers`
- Streaming: `streaming`, `buffer_size`, `packing`

**TrainingArguments** - Extends `Seq2SeqTrainingArguments` from transformers
- Optimizer: `learning_rate`, `lr_scheduler_type`, `warmup_ratio`
- Training loop: `num_train_epochs`, `max_steps`, `per_device_train_batch_size`
- Adds Ray support through `RayArguments` [src/llamafactory/hparams/training_args.py:26-78]() and Megatron Bridge support [src/llamafactory/hparams/megatron_bridge_args.py:20-80]().

**FinetuningArguments** - Training method configuration
- Stage selection: `stage` (pt, sft, rm, ppo, dpo, kto, orpo, simpo)
- Method: `finetuning_type` (lora, qlora, full, freeze, oft)
- LoRA: `lora_rank`, `lora_alpha`, `lora_target`, `lora_dropout`

**GeneratingArguments** - Inference sampling parameters
- Sampling: `temperature`, `top_p`, `top_k`, `do_sample`
- Generation: `max_new_tokens`, `num_beams`, `repetition_penalty`

**EvaluationArguments** - Benchmark evaluation settings
- Task specification: `task`, `task_dir`
- Execution: `batch_size`, `n_shot`, `save_dir`

## Validation and Post-Processing

After parsing, the configuration undergoes extensive validation and normalization through stage-specific entry points:

```mermaid
graph TB
    Parsed["Parsed Dataclasses"]
    
    GetArgs{"Entry Point?"}
    
    TrainValidation["get_train_args()<br/>parser.py:254-469"]
    InferValidation["get_infer_args()<br/>parser.py:472-504"]
    EvalValidation["get_eval_args()<br/>parser.py:507-525"]
    
    CommonChecks["Common Validation<br/>_verify_model_args(): 142-177<br/>_check_extra_dependencies(): 179-228"]
    
    VerifyModel["Model Argument Checks<br/>• Adapter compatibility<br/>• Quantization constraints<br/>• Fast tokenizer warnings"]
    
    CheckDeps["Dependency Checks<br/>• unsloth<br/>• liger-kernel<br/>• vllm/sglang<br/>• galore/apollo/badam"]
    
    StageChecks{"Stage-Specific<br/>Checks"}
    
    TrainChecks["Training Checks<br/>• predict_with_generate compatibility<br/>• RM/PPO restrictions<br/>• DeepSpeed validation<br/>• Dataset specification"]
    
    InferChecks["Inference Checks<br/>• Backend constraints<br/>• Adapter count limits"]
    
    EvalChecks["Evaluation Checks<br/>• Backend validation"]
    
    PostProcess["Post-Processing<br/>• Compute dtype assignment<br/>• Device map configuration<br/>• Resume from checkpoint"]
    
    Verified["Verified Configuration"]
    
    Parsed --> GetArgs
    
    GetArgs -->|"get_train_args()"| TrainValidation
    GetArgs -->|"get_infer_args()"| InferValidation
    GetArgs -->|"get_eval_args()"| EvalValidation
    
    TrainValidation --> CommonChecks
    InferValidation --> CommonChecks
    EvalValidation --> CommonChecks
    
    CommonChecks --> VerifyModel
    CommonChecks --> CheckDeps
    
    VerifyModel --> StageChecks
    CheckDeps --> StageChecks
    
    StageChecks -->|"Training"| TrainChecks
    StageChecks -->|"Inference"| InferChecks
    StageChecks -->|"Evaluation"| EvalChecks
    
    TrainChecks --> PostProcess
    InferChecks --> PostProcess
    EvalChecks --> PostProcess
    
    PostProcess --> Verified
```

**Diagram: Validation and Post-Processing Pipeline**

### Key Validation Rules

The validation system enforces numerous constraints to prevent incompatible configurations:

**Adapter and Quantization Constraints:**
```python
# From _verify_model_args() [src/llamafactory/hparams/parser.py:142-177]
if model_args.adapter_name_or_path is not None and finetuning_args.finetuning_type != "lora":
    raise ValueError("Adapter is only valid for the LoRA method.")

if model_args.quantization_bit is not None:
    if finetuning_args.finetuning_type not in ["lora", "oft"]:
        raise ValueError("Quantization is only compatible with the LoRA or OFT method.")
```

**Stage-Specific Restrictions:**
```python
# From get_train_args() [src/llamafactory/hparams/parser.py:254-469]
if finetuning_args.stage != "sft":
    if training_args.predict_with_generate:
        raise ValueError("`predict_with_generate` cannot be set as True except SFT.")

if finetuning_args.stage in ["rm", "ppo"] and training_args.load_best_model_at_end:
    raise ValueError("RM and PPO stages do not support `load_best_model_at_end`.")
```

**Sources:** [src/llamafactory/hparams/parser.py:142-177](), [src/llamafactory/hparams/parser.py:179-228](), [src/llamafactory/hparams/parser.py:262-448]()

### Post-Processing Operations

After validation, the system applies several automatic adjustments:

**Compute Dtype Assignment:**
```python
# Lines 450-453
if training_args.bf16 or finetuning_args.pure_bf16:
    model_args.compute_dtype = torch.bfloat16
elif training_args.fp16:
    model_args.compute_dtype = torch.float16
```

**Automatic Checkpoint Resumption:**
```python
# Lines 422-438
if (training_args.resume_from_checkpoint is None and training_args.do_train 
    and os.path.isdir(training_args.output_dir) and not training_args.overwrite_output_dir):
    last_checkpoint = get_last_checkpoint(training_args.output_dir)
    if last_checkpoint is not None:
        training_args.resume_from_checkpoint = last_checkpoint
        logger.info_rank0(f"Resuming training from {training_args.resume_from_checkpoint}.")
```

**Sources:** [src/llamafactory/hparams/parser.py:422-458]()

## Environment Variables

The configuration system respects several environment variables for behavioral control:

| Variable | Default | Purpose | Reference |
|----------|---------|---------|-----------|
| `LLAMAFACTORY_VERBOSITY` | `INFO` | Logging level (DEBUG, INFO, etc.) | [parser.py:184]() |
| `NPU_JIT_COMPILE` | `False` | Enable JIT compilation on NPU | [parser.py:193]() |
| `USE_MCA` | `False` | Enable Multi-head Control Adapter | [parser.py:64]() |
| `FORCE_TORCHRUN` | `False` | Enforce torchrun distributed launch | [parser.py:296]() |

**Sources:** [src/llamafactory/hparams/parser.py:64-104](), [src/llamafactory/hparams/parser.py:184-200]()

## Configuration Examples

### YAML File Configuration

The primary configuration method for LLaMA Factory:

```yaml
model_name_or_path: meta-llama/Meta-Llama-3-8B-Instruct
stage: sft
do_train: true
finetuning_type: lora
dataset: alpaca_en_demo
template: llama3
cutoff_len: 2048
output_dir: saves/llama3-8b/lora/sft
per_device_train_batch_size: 2
learning_rate: 5.0e-5
num_train_epochs: 3.0
bf16: true
```

### Python Dictionary Configuration

For programmatic usage:

```python
from llamafactory.hparams import get_train_args

args_dict = {
    "model_name_or_path": "meta-llama/Meta-Llama-3-8B",
    "stage": "sft",
    "do_train": True,
    "finetuning_type": "lora",
    "dataset": "alpaca_en_demo",
    "template": "llama3",
    "output_dir": "output",
    "learning_rate": 5e-5,
}

model_args, data_args, training_args, finetuning_args, generating_args = get_train_args(args_dict)
```

**Sources:** [src/llamafactory/hparams/parser.py:124-125](), [src/llamafactory/hparams/parser.py:254-256]()

---

# Page: Argument Classes

# Argument Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/evaluation_args.py](src/llamafactory/hparams/evaluation_args.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/generating_args.py](src/llamafactory/hparams/generating_args.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/llamafactory/webui/control.py](src/llamafactory/webui/control.py)

</details>



This page documents the argument dataclasses that define all configuration parameters in LLaMA Factory. These classes provide type-safe configuration for model loading, dataset processing, training, fine-tuning methods, and inference.

**Scope**: This page covers the structure and fields of each argument class. For information about YAML configuration files and examples, see [YAML Configuration Files](#4.2). For training execution using these arguments, see [Training Execution and Monitoring](#7.5).

---

## Overview

LLaMA Factory's configuration system uses Python dataclasses decorated with `@dataclass`. These classes integrate with Hugging Face's `HfArgumentParser` to support both command-line arguments and YAML/JSON configuration files.

**Five Core Argument Classes**:

| Class | Purpose | Used In |
|-------|---------|---------|
| `ModelArguments` | Model selection, quantization, adapters, inference backends | All stages |
| `DataArguments` | Dataset selection, preprocessing, packing, templates | All stages |
| `TrainingArguments` | Training hyperparameters, distributed training, logging | Training |
| `FinetuningArguments` | Fine-tuning method (LoRA/full/freeze), optimizers, RLHF | Training |
| `GeneratingArguments` | Generation parameters (temperature, top_p, max_length) | Inference & evaluation |

**Sources**: [src/llamafactory/hparams/parser.py:51-57]()

---

## Argument Class Architecture

The following diagram bridges the high-level configuration concepts to the specific code entities defined in the `hparams` module.

```mermaid
graph TB
    subgraph "Argument Parsing Flow"
        YAML["YAML/JSON Config"]
        CLI["Command Line Args"]
        Parser["HfArgumentParser<br/>parser.py"]
    end
    
    subgraph "Code Entity Space: Dataclasses"
        ModelArgs["ModelArguments<br/>model_args.py"]
        DataArgs["DataArguments<br/>data_args.py"]
        TrainingArgs["TrainingArguments<br/>training_args.py"]
        FinetuningArgs["FinetuningArguments<br/>finetuning_args.py"]
        GeneratingArgs["GeneratingArguments<br/>generating_args.py"]
        
        subgraph "ModelArguments Composition"
            BaseModel["BaseModelArguments"]
            Quant["QuantizationArguments"]
            Processor["ProcessorArguments"]
            Export["ExportArguments"]
            Vllm["VllmArguments"]
            Sglang["SGLangArguments"]
        end
        
        BaseModel --> ModelArgs
        Quant --> ModelArgs
        Processor --> ModelArgs
        Export --> ModelArgs
        Vllm --> ModelArgs
        Sglang --> ModelArgs
        
        subgraph "TrainingArguments Composition"
            RayArgs["RayArguments"]
            ProfilerArgs["ProfilerArguments"]
            Fp8Args["Fp8Arguments"]
            BaseTraining["BaseTrainingArguments<br/>(Seq2SeqTrainingArguments)"]
        end
        
        RayArgs --> TrainingArgs
        ProfilerArgs --> TrainingArgs
        Fp8Args --> TrainingArgs
        BaseTraining --> TrainingArgs
    end
    
    YAML --> Parser
    CLI --> Parser
    Parser --> ModelArgs
    Parser --> DataArgs
    Parser --> TrainingArgs
    Parser --> FinetuningArgs
    Parser --> GeneratingArgs
```

**Sources**: [src/llamafactory/hparams/parser.py:51-100](), [src/llamafactory/hparams/model_args.py:397-402](), [src/llamafactory/hparams/training_args.py:143-154]()

---

## ModelArguments

`ModelArguments` is a composite dataclass that aggregates specialized groups for comprehensive model configuration.

### BaseModelArguments
Core arguments for model and tokenizer loading:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model_name_or_path` | `str` | `None` | Path to weights or HF/ModelScope ID [src/llamafactory/hparams/model_args.py:38-43]() |
| `adapter_name_or_path` | `str` | `None` | Comma-separated adapter paths [src/llamafactory/hparams/model_args.py:44-52]() |
| `cache_dir` | `str` | `None` | Cache directory for downloads [src/llamafactory/hparams/model_args.py:57-60]() |
| `use_fast_tokenizer` | `bool` | `True` | Use fast tokenizer [src/llamafactory/hparams/model_args.py:61-64]() |
| `resize_vocab` | `bool` | `False` | Resize embeddings for new tokens [src/llamafactory/hparams/model_args.py:65-68]() |
| `flash_attn` | `AttentionFunction` | `AUTO` | Enable FlashAttention [src/llamafactory/hparams/model_args.py:117-120]() |
| `use_unsloth` | `bool` | `False` | Use Unsloth optimization [src/llamafactory/hparams/model_args.py:129-132]() |
| `enable_liger_kernel` | `bool` | `False` | Enable Liger kernels [src/llamafactory/hparams/model_args.py:137-140]() |
| `infer_backend` | `EngineName` | `HF` | Inference backend: `hf`, `vllm`, `sglang` [src/llamafactory/hparams/model_args.py:165-168]() |

### QuantizationArguments
Configuration for on-the-fly quantization:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `quantization_method` | `QuantizationMethod` | `BNB` | Method: `bitsandbytes`, `hqq`, `eetq` [src/llamafactory/hparams/model_args.py:192-195]() |
| `quantization_bit` | `int` | `None` | Bits for quantization (4, 8) [src/llamafactory/hparams/model_args.py:196-199]() |
| `double_quantization` | `bool` | `True` | Enable double quantization [src/llamafactory/hparams/model_args.py:204-207]() |

### ProcessorArguments
Multimodal processing settings:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `image_max_pixels` | `int` | `768*768` | Max image pixels [src/llamafactory/hparams/model_args.py:237-240]() |
| `video_fps` | `float` | `2.0` | Frames per second to sample [src/llamafactory/hparams/model_args.py:263-266]() |
| `audio_sampling_rate` | `int` | `16000` | Audio sampling rate [src/llamafactory/hparams/model_args.py:283-286]() |

**Sources**: [src/llamafactory/hparams/model_args.py:34-394]()

---

## DataArguments

Configuration for dataset loading and alignment.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `template` | `str` | `None` | Chat template name [src/llamafactory/hparams/data_args.py:31-34]() |
| `dataset` | `str` | `None` | Training dataset names [src/llamafactory/hparams/data_args.py:35-38]() |
| `cutoff_len` | `int` | `2048` | Max sequence length [src/llamafactory/hparams/data_args.py:72-75]() |
| `train_on_prompt` | `bool` | `False` | Include prompts in loss [src/llamafactory/hparams/data_args.py:76-79]() |
| `packing` | `bool` | `None` | Enable sequence packing [src/llamafactory/hparams/data_args.py:126-129]() |
| `neat_packing` | `bool` | `False` | Packing without cross-attention [src/llamafactory/hparams/data_args.py:130-133]() |
| `val_size` | `float` | `0.0` | Validation split size [src/llamafactory/hparams/data_args.py:143-146]() |

**Sources**: [src/llamafactory/hparams/data_args.py:22-187]()

---

## TrainingArguments

LLaMA Factory's `TrainingArguments` inherits from Hugging Face's `Seq2SeqTrainingArguments` and adds Ray, Profiler, and FP8 support.

### RayArguments
| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `ray_num_workers` | `int` | `1` | Workers for Ray training [src/llamafactory/hparams/training_args.py:43-46]() |
| `ray_init_kwargs` | `dict` | `None` | Args for `ray.init` [src/llamafactory/hparams/training_args.py:47-50]() |

### ProfilerArguments
| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enable_torch_profiler` | `bool` | `False` | Enable torch profiler [src/llamafactory/hparams/training_args.py:71-74]() |
| `profile_modules` | `str` | `None` | Module patterns to profile [src/llamafactory/hparams/training_args.py:107-116]() |

### Fp8Arguments
| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `fp8` | `bool` | `False` | Enable FP8 mixed precision [src/llamafactory/hparams/training_args.py:123-129]() |
| `fp8_backend` | `str` | `"auto"` | Backend (`torchao`, `te`, `msamp`) [src/llamafactory/hparams/training_args.py:130-135]() |

**Sources**: [src/llamafactory/hparams/training_args.py:15-154]()

---

## FinetuningArguments

Defines the fine-tuning method (LoRA, Freeze, Full) and training stage logic.

### LoraArguments
| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `lora_rank` | `int` | `8` | Intrinsic dimension [src/llamafactory/hparams/finetuning_args.py:77-80]() |
| `lora_alpha` | `int` | `None` | Scale factor (default rank*2) [src/llamafactory/hparams/finetuning_args.py:69-72]() |
| `lora_target` | `str` | `"all"` | Target modules [src/llamafactory/hparams/finetuning_args.py:81-90]() |
| `use_dora` | `bool` | `False` | Weight-decomposed LoRA [src/llamafactory/hparams/finetuning_args.py:103-106]() |

### RLHFArguments (PPO, DPO, KTO)
| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `pref_beta` | `float` | `0.1` | Beta in preference loss [src/llamafactory/hparams/finetuning_args.py:171-174]() |
| `pref_loss` | `Literal` | `"sigmoid"` | DPO loss type [src/llamafactory/hparams/finetuning_args.py:183-186]() |
| `simpo_gamma` | `float` | `0.5` | Reward margin in SimPO [src/llamafactory/hparams/finetuning_args.py:199-202]() |

**Sources**: [src/llamafactory/hparams/finetuning_args.py:19-210]()

---

## GeneratingArguments

Configuration for decoding parameters used in inference and evaluation.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `do_sample` | `bool` | `True` | Use sampling vs greedy [src/llamafactory/hparams/generating_args.py:25-28]() |
| `temperature` | `float` | `0.95` | Modulate probabilities [src/llamafactory/hparams/generating_args.py:29-32]() |
| `top_p` | `float` | `0.7` | Nucleus sampling threshold [src/llamafactory/hparams/generating_args.py:33-40]() |
| `max_new_tokens` | `int` | `1024` | Max tokens to generate [src/llamafactory/hparams/generating_args.py:53-56]() |

**Sources**: [src/llamafactory/hparams/generating_args.py:22-84]()

---

## Data Flow and Parsing

The parsing logic in `parser.py` maps raw configuration to the dataclasses above.

```mermaid
graph LR
    subgraph "Natural Language Config (YAML/CLI)"
        Input["args: dict | list[str]"]
    end

    subgraph "Code Entity: parser.py"
        ReadArgs["read_args()"]
        ParseArgs["_parse_args()"]
        GetTrain["get_train_args()"]
    end

    subgraph "Code Entity: Dataclasses"
        MA["ModelArguments"]
        DA["DataArguments"]
        TA["TrainingArguments"]
        FA["FinetuningArguments"]
        GA["GeneratingArguments"]
    end

    Input --> ReadArgs
    ReadArgs --> ParseArgs
    ParseArgs --> MA & DA & TA & FA & GA
    MA & DA & TA & FA & GA --> GetTrain
    GetTrain --> Final["Validated Argument Tuples"]
```

### Verification Logic
The system performs several verification steps:
1. **Trackio Validation**: Ensures `--project` is set if using Trackio [src/llamafactory/hparams/parser.py:137-182]().
2. **Model Compatibility**: `_verify_model_args` checks if quantization is used with LoRA and validates inference backends [src/llamafactory/hparams/parser.py:106-141]().
3. **Training Stage Validation**: `_verify_training_args` ensures stage-specific parameters (like `predict_with_generate` for SFT) are valid [src/llamafactory/hparams/parser.py:226-280]().

**Sources**: [src/llamafactory/hparams/parser.py:103-134](), [src/llamafactory/hparams/parser.py:194-224]()

---

# Page: YAML Configuration Files

# YAML Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/accelerate/fsdp_config.yaml](examples/accelerate/fsdp_config.yaml)
- [examples/accelerate/fsdp_config_offload.yaml](examples/accelerate/fsdp_config_offload.yaml)
- [examples/extras/adam_mini/qwen2_full_sft.yaml](examples/extras/adam_mini/qwen2_full_sft.yaml)
- [examples/extras/badam/llama3_full_sft.yaml](examples/extras/badam/llama3_full_sft.yaml)
- [examples/extras/fsdp_qlora/llama3_lora_sft.yaml](examples/extras/fsdp_qlora/llama3_lora_sft.yaml)
- [examples/extras/galore/llama3_full_sft.yaml](examples/extras/galore/llama3_full_sft.yaml)
- [examples/extras/llama_pro/llama3_freeze_sft.yaml](examples/extras/llama_pro/llama3_freeze_sft.yaml)
- [examples/extras/loraplus/llama3_lora_sft.yaml](examples/extras/loraplus/llama3_lora_sft.yaml)
- [examples/extras/mod/llama3_full_sft.yaml](examples/extras/mod/llama3_full_sft.yaml)
- [examples/extras/pissa/llama3_lora_sft.yaml](examples/extras/pissa/llama3_lora_sft.yaml)
- [examples/v1/train_freeze/train_freeze_sft.yaml](examples/v1/train_freeze/train_freeze_sft.yaml)
- [examples/v1/train_full/train_full_deepspeed.yaml](examples/v1/train_full/train_full_deepspeed.yaml)
- [examples/v1/train_full/train_full_fsdp2.yaml](examples/v1/train_full/train_full_fsdp2.yaml)
- [examples/v1/train_lora/train_lora_sft.yaml](examples/v1/train_lora/train_lora_sft.yaml)
- [examples/v1/train_lora/train_lora_sft_rank0.yaml](examples/v1/train_lora/train_lora_sft_rank0.yaml)
- [examples/v1/train_qlora/quantization.yaml](examples/v1/train_qlora/quantization.yaml)

</details>



YAML configuration files are the primary way to express a complete training, inference, or export job in LLaMA Factory. This page explains how YAML files are detected and loaded, how their keys map to internal argument dataclasses, how to override individual values from the command line, and provides annotated examples for SFT, DPO, and inference.

For the full specification of what each key does, see [Argument Classes](#4.1). For general configuration concepts and precedence rules, see [Configuration Overview](#2.3).

---

## How YAML Files Are Loaded

The entry point for all argument resolution is `read_args` in [src/llamafactory/hparams/parser.py:69-83](). It detects whether the first positional argument on the command line ends in `.yaml` or `.yml` (also `.json`) and branches accordingly.

**YAML loading flow:**

```mermaid
flowchart TD
    CLI["llamafactory-cli train config.yaml key=val ..."]
    readArgs["read_args()\nparser.py:69"]
    omegaLoad["OmegaConf.load(config.yaml)"]
    omegaCLI["OmegaConf.from_cli(sys.argv[2:])"]
    omegaMerge["OmegaConf.merge(dict_config, override_config)"]
    dictResult["dict[str, Any]"]
    parseArgs["_parse_args()\nparser.py:86"]
    parseDict["HfArgumentParser.parse_dict()"]
    dataclasses["Argument dataclass tuple"]

    CLI --> readArgs
    readArgs --> omegaLoad
    readArgs --> omegaCLI
    omegaLoad --> omegaMerge
    omegaCLI --> omegaMerge
    omegaMerge --> dictResult
    dictResult --> parseArgs
    parseArgs --> parseDict
    parseDict --> dataclasses
```

When the first argument is a plain flag (e.g. `--model_name_or_path`), `read_args` falls through and returns `sys.argv[1:]` as a list, which `_parse_args` sends to `parse_args_into_dataclasses` instead.

The **merge order** is: YAML file values are the base; any `key=value` tokens that follow the YAML filename on the command line are treated as OmegaConf overrides and take precedence. This means you can keep a shared YAML file and vary individual hyperparameters per run without editing the file.

Sources: [src/llamafactory/hparams/parser.py:69-100]()

---

## From YAML Dict to Argument Dataclasses

After `read_args` produces a plain Python `dict`, `_parse_args` calls `HfArgumentParser.parse_dict`. The parser dispatches each key to the dataclass that declares it as a field.

The set of dataclasses used depends on the command:

| Command | Argument classes parsed |
|---|---|
| `train` | `ModelArguments`, `DataArguments`, `TrainingArguments`, `FinetuningArguments`, `GeneratingArguments` |
| `chat` / `api` | `ModelArguments`, `DataArguments`, `FinetuningArguments`, `GeneratingArguments` |
| `export` | `ModelArguments`, `DataArguments`, `FinetuningArguments`, `GeneratingArguments` |
| `eval` | `ModelArguments`, `DataArguments`, `EvaluationArguments`, `FinetuningArguments` |

These groupings are expressed as constants at [src/llamafactory/hparams/parser.py:50-55]().

**YAML keys → dataclass dispatch:**

```mermaid
flowchart LR
    yaml["YAML / dict"]

    subgraph ModelArguments["ModelArguments"]
        ma["model_name_or_path\nadapter_name_or_path\nquantization_bit\nflash_attn\nrope_scaling\ninfer_backend\ntrust_remote_code\nuse_unsloth\nenable_liger_kernel\nimage_max_pixels\nvideo_max_pixels"]
    end

    subgraph DataArguments["DataArguments"]
        da["dataset\ntemplate\ncutoff_len\nstreaming\npacking\nneat_packing\nval_size\noverwrite_cache\npreprocessing_num_workers\ntokenized_path"]
    end

    subgraph TrainingArguments["TrainingArguments (HF)"]
        ta["output_dir\ndo_train / do_eval\nper_device_train_batch_size\ngradient_accumulation_steps\nlearning_rate\nnum_train_epochs\nmax_steps\nlr_scheduler_type\nwarmup_ratio\nbf16 / fp16\nlogging_steps\nsave_steps\ndeepspeed\nresume_from_checkpoint\nreport_to\nddp_timeout"]
    end

    subgraph FinetuningArguments["FinetuningArguments"]
        fa["stage\nfinetuning_type\nlora_rank\nlora_alpha\nlora_dropout\nlora_target\nuse_dora\nuse_rslora\npissa_init\npure_bf16\nplot_loss\nfreeze_vision_tower\npref_beta\npref_loss\nref_model\nreward_model\ndisable_gradient_checkpointing"]
    end

    subgraph GeneratingArguments["GeneratingArguments"]
        ga["temperature\ntop_p\ntop_k\nmax_new_tokens\nrepetition_penalty"]
    end

    yaml --> ModelArguments
    yaml --> DataArguments
    yaml --> TrainingArguments
    yaml --> FinetuningArguments
    yaml --> GeneratingArguments
```

Sources: [src/llamafactory/hparams/parser.py:50-55](), [src/llamafactory/hparams/parser.py:195-231]()

---

## File Structure and Conventions

The `examples/` directory uses a consistent section-comment style to group related keys. These comments are cosmetic YAML comments (`###`); the parser does not interpret them. The convention is:

```
### model        → ModelArguments fields
### method       → FinetuningArguments fields + do_train
### dataset      → DataArguments fields
### output       → TrainingArguments output fields + FinetuningArguments reporting
### train        → TrainingArguments optimizer/schedule fields
```

See [examples/extras/llama_pro/llama3_freeze_sft.yaml:1-43]() for a real example of this layout.

---

## CLI Override Syntax

Additional `key=value` tokens after the YAML path use OmegaConf dotlist syntax and override whatever is in the file:

```bash
llamafactory-cli train examples/extras/galore/llama3_full_sft.yaml \
    learning_rate=1e-5 \
    logging_steps=1
```

- Keys are the same YAML field names.
- Nested keys use dot notation: `deepspeed.zero_optimization.stage=3`.
- Values are parsed by OmegaConf type inference (booleans, ints, floats, strings, lists).

Sources: [src/llamafactory/hparams/parser.py:74-77]()

---

## Annotated Examples

### SFT with LoRA (Training)

Used with `llamafactory-cli train`:

```yaml
### model
model_name_or_path: meta-llama/Meta-Llama-3-8B-Instruct # ModelArguments.model_name_or_path
trust_remote_code: true                                # ModelArguments.trust_remote_code

### method
stage: sft                                     # FinetuningArguments.stage
do_train: true                                 # TrainingArguments.do_train
finetuning_type: lora                          # FinetuningArguments.finetuning_type
lora_rank: 8                                   # FinetuningArguments.lora_rank
lora_target: all                               # FinetuningArguments.lora_target

### dataset
dataset: identity,alpaca_en_demo               # DataArguments.dataset
template: llama3                               # DataArguments.template
cutoff_len: 2048                               # DataArguments.cutoff_len
overwrite_cache: true                          # DataArguments.overwrite_cache

### output
output_dir: saves/llama3-8b/lora/sft           # TrainingArguments.output_dir
logging_steps: 10                              # TrainingArguments.logging_steps
save_steps: 500                                # TrainingArguments.save_steps
plot_loss: true                                # FinetuningArguments.plot_loss
report_to: none                                # TrainingArguments.report_to

### train
per_device_train_batch_size: 1                 # TrainingArguments.per_device_train_batch_size
gradient_accumulation_steps: 8                 # TrainingArguments.gradient_accumulation_steps
learning_rate: 1.0e-4                          # TrainingArguments.learning_rate
num_train_epochs: 3.0                          # TrainingArguments.num_train_epochs
lr_scheduler_type: cosine                      # TrainingArguments.lr_scheduler_type
warmup_ratio: 0.1                              # TrainingArguments.warmup_ratio
bf16: true                                     # TrainingArguments.bf16
```

Sources: [examples/extras/pissa/llama3_lora_sft.yaml:1-43](), [examples/extras/loraplus/llama3_lora_sft.yaml:1-40]()

---

### v1 Training Engine Configs

LLaMA Factory v1 introduces a more structured YAML schema for advanced distributed training like FSDP2 and DeepSpeed ZeRO-3.

**FSDP2 Full Fine-Tuning Example:**
```yaml
model: Qwen/Qwen3-0.6B      # Model path
model_class: llm            # Model architecture type

kernel_config:
  name: auto                # Automatically select kernel (e.g. Liger)

dist_config:
  name: fsdp2               # Distributed engine
  dcp_path: null            # Distributed Checkpoint path

### data
train_dataset: data/v1_sft_demo.yaml

### training
output_dir: outputs/test_fsdp2
micro_batch_size: 1
cutoff_len: 2048
learning_rate: 1.0e-4
max_steps: 10
```

Sources: [examples/v1/train_full/train_full_fsdp2.yaml:1-22](), [examples/v1/train_lora/train_lora_sft.yaml:1-34]()

---

### DPO Training

```yaml
### model
model_name_or_path: meta-llama/Meta-Llama-3-8B-Instruct

### method
stage: dpo                                     # FinetuningArguments.stage
do_train: true
finetuning_type: lora
lora_rank: 8
lora_target: all
pref_beta: 0.1                                 # FinetuningArguments.pref_beta
pref_loss: sigmoid                             # FinetuningArguments.pref_loss

### dataset
dataset: dpo_en_demo                           # DataArguments.dataset
template: llama3
cutoff_len: 2048

### train
learning_rate: 5.0e-5
bf16: true
```

Key differences from SFT:
- `stage: dpo` activates `CustomDPOTrainer`.
- The dataset must be a preference-ranked dataset (chosen/rejected pairs).
- `pref_beta` controls the KL penalty strength.
- An optional `ref_model` field can point to a separate reference model path.

Sources: [src/llamafactory/hparams/parser.py:50-55]()

---

### Inference / Chat

Used with `llamafactory-cli chat` or `llamafactory-cli api`. These commands only parse `_INFER_ARGS` — `TrainingArguments` is absent.

```yaml
model_name_or_path: meta-llama/Meta-Llama-3-8B-Instruct
adapter_name_or_path: saves/llama3-8b/lora/sft
finetuning_type: lora
template: llama3
infer_backend: huggingface

# Generation defaults (GeneratingArguments)
temperature: 0.7
top_p: 0.9
max_new_tokens: 512
```

Sources: [src/llamafactory/hparams/parser.py:52-53]()

---

## Field Reference by Section

| YAML Key | Argument Class | Type | Notes |
|---|---|---|---|
| `model_name_or_path` | `ModelArguments` | `str` | HF model ID or local path |
| `adapter_name_or_path` | `ModelArguments` | `str` | LoRA checkpoint path |
| `quantization_bit` | `ModelArguments` | `int` | 4 or 8; activates bnb/GPTQ/AWQ |
| `template` | `DataArguments` | `str` | Must match model family |
| `dataset` | `DataArguments` | `str` | Comma-separated dataset names |
| `cutoff_len` | `DataArguments` | `int` | Max token length per sample |
| `stage` | `FinetuningArguments` | `str` | `pt`, `sft`, `rm`, `ppo`, `dpo`, `kto` |
| `finetuning_type` | `FinetuningArguments` | `str` | `full`, `freeze`, `lora` |
| `use_galore` | `FinetuningArguments` | `bool` | Enable GaLore optimizer |
| `pissa_init` | `FinetuningArguments` | `bool` | Enable PiSSA initialization |
| `output_dir` | `TrainingArguments` | `str` | Output directory |
| `learning_rate` | `TrainingArguments` | `float` | Peak LR |
| `bf16` / `fp16` | `TrainingArguments` | `bool` | Mixed precision |

Sources: [src/llamafactory/hparams/parser.py:50-55](), [examples/extras/galore/llama3_full_sft.yaml:1-13]()

---

## Validation After Parsing

After the YAML is parsed into dataclasses, `get_train_args`, `get_infer_args`, and `get_eval_args` run cross-field validation checks. For example:

- `quantization_bit` is validated against the hardware and `finetuning_type`.
- `pissa_init` settings are checked for compatibility with adapters.
- `use_llama_pro` requirements are verified.

Validation logic is concentrated in [src/llamafactory/hparams/parser.py:118-466](). Unknown keys raise an error unless the `ALLOW_EXTRA_ARGS` environment variable is set.

Sources: [src/llamafactory/hparams/parser.py:118-466]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)

</details>



This page describes the full data pipeline in LLaMA Factory, from raw dataset files through loading, format alignment, tokenization, and batching. It covers the entry point `get_dataset`, the configuration structures that drive it, and how different training stages select different processing strategies.

For details on specific sub-systems, see:
- [Dataset Configuration](#5.1) — full `dataset_info.json` schema
- [Data Loading Pipeline](#5.2) — internals of `get_dataset` and `_load_single_dataset`
- [Template System](#5.3) — how chat templates are applied during tokenization
- [Multimodal Data Processing](#5.4) — mm_plugin system for images, video, audio
- [Data Formatters and Converters](#5.5) — Formatter class hierarchy and converter plugins
- [Data Collators](#5.6) — padding, label masking, 4D attention masks

---

## Purpose and Scope

The data layer is responsible for:

1. Reading `dataset_info.json` to resolve dataset identifiers to load sources and column mappings.
2. Loading raw data from local files, Hugging Face Hub, ModelScope, OpenMind Hub, or cloud storage.
3. Aligning raw rows to a canonical internal format.
4. Merging multiple datasets (by concatenation or interleaving).
5. Splitting into train and evaluation sets.
6. Tokenizing and encoding samples according to the training stage and chat template.
7. Optionally caching the tokenized result to disk or streaming on the fly.

The output is a `DatasetModule` dict (keys `train_dataset` and `eval_dataset`) consumed by the training stage runners in `src/llamafactory/train/`.

Sources: [src/llamafactory/data/loader.py:1-50](), [src/llamafactory/data/data_utils.py:1-50]()

---

## Pipeline Overview

**End-to-end data flow from configuration to training-ready dataset.**

```mermaid
flowchart TD
    YAML["YAML / CLI args"]
    DA["DataArguments"]
    DI["dataset_info.json"]
    GDL["get_dataset_list()"]
    DSA["DatasetAttr"]
    LSD["_load_single_dataset()"]
    AD["align_dataset()"]
    GMD["_get_merged_dataset()"]
    MD["merge_dataset()"]
    SD["split_dataset()"]
    GDP["_get_preprocessed_dataset()"]
    GDPC["_get_dataset_processor()"]
    PROC["DatasetProcessor.preprocess_dataset()"]
    DM["DatasetModule"]
    CACHE["tokenized_path cache\n(load_from_disk / save_to_disk)"]

    YAML --> DA
    DA --> GDL
    DI --> GDL
    GDL --> DSA
    DSA --> LSD
    LSD --> AD
    AD --> GMD
    GMD --> MD
    MD --> SD
    SD --> GDP
    DA --> GDPC
    GDPC --> PROC
    GDP --> PROC
    PROC --> DM
    DA -->|"tokenized_path set"| CACHE
    CACHE -->|"cache hit"| DM
```

Sources: [src/llamafactory/data/loader.py:276-337](), [src/llamafactory/data/data_utils.py:51-155]()

---

## Configuration: DataArguments

All data pipeline behaviour is controlled by the `DataArguments` dataclass at [src/llamafactory/hparams/data_args.py:22-189]().

| Field | Type | Default | Purpose |
|---|---|---|---|
| `template` | `str \| None` | `None` | Chat template name used for encoding |
| `dataset` | `str \| None` | `None` | Comma-separated list of training dataset names |
| `eval_dataset` | `str \| None` | `None` | Comma-separated list of evaluation dataset names |
| `dataset_dir` | `str` | `"data"` | Directory containing `dataset_info.json` and data files |
| `media_dir` | `str \| None` | `None` | Override path for images/videos/audios (defaults to `dataset_dir`) |
| `cutoff_len` | `int` | `2048` | Maximum tokenized sequence length |
| `train_on_prompt` | `bool` | `False` | If `True`, prompt tokens are included in loss computation |
| `mask_history` | `bool` | `False` | If `True`, only the last turn is learned; history is masked |
| `streaming` | `bool` | `False` | Enable iterable (streaming) dataset mode |
| `buffer_size` | `int` | `16384` | Shuffle buffer size in streaming mode |
| `mix_strategy` | `Literal` | `"concat"` | How to merge multiple datasets: `concat`, `interleave_under`, `interleave_over`, `interleave_once` |
| `interleave_probs` | `str \| None` | `None` | Sampling probabilities for interleave strategies |
| `overwrite_cache` | `bool` | `False` | Re-run tokenization even if cache exists |
| `preprocessing_batch_size` | `int` | `1000` | Batch size passed to `dataset.map()` |
| `preprocessing_num_workers` | `int \| None` | `None` | Parallel workers for `dataset.map()` |
| `max_samples` | `int \| None` | `None` | Truncate each dataset to this many rows (debug) |
| `val_size` | `float` | `0.0` | Fraction or count for auto-splitting a validation set |
| `eval_on_each_dataset` | `bool` | `False` | Evaluate on each eval dataset separately |
| `packing` | `bool \| None` | `None` | Pack multiple short sequences into one (`cutoff_len` window) |
| `neat_packing` | `bool` | `False` | Packing without cross-attention between packed sequences |
| `tool_format` | `str \| None` | `None` | Format for function-calling tool descriptions |
| `default_system` | `str \| None` | `None` | Override default system message from template |
| `enable_thinking` | `bool \| None` | `True` | Enable slow-thinking mode for reasoning models (e.g., Qwen3) |
| `tokenized_path` | `str \| None` | `None` | Path to save or load a pre-tokenized dataset |
| `data_shared_file_system` | `bool` | `False` | Set `local=False` in `main_process_first` for shared NFS |

Sources: [src/llamafactory/hparams/data_args.py:22-189]()

---

## Dataset Registry: dataset_info.json

Every named dataset must have an entry in `dataset_info.json` (located in `dataset_dir`). The `get_dataset_list()` function at [src/llamafactory/data/parser.py:93-149]() reads this file and produces a list of `DatasetAttr` objects.

**How dataset_info.json entries map to DatasetAttr fields.**

```mermaid
flowchart LR
    JSON["dataset_info.json entry"]

    subgraph "load source (mutually exclusive)"
        HF["hf_hub_url"]
        MS["ms_hub_url"]
        OM["om_hub_url"]
        SC["script_url"]
        CF["cloud_file_name"]
        FI["file_name"]
    end

    subgraph "DatasetAttr"
        LA["load_from"]
        DN["dataset_name"]
        FMT["formatting"]
        RNK["ranking"]
        SUB["subset / split / folder"]
        COL["columns\n(prompt, query, response,\nhistory, messages,\nimages, videos, audios,\nchosen, rejected, kto_tag,\nsystem, tools)"]
        TAG["tags\n(role_tag, content_tag,\nuser_tag, assistant_tag,\nobservation_tag, function_tag,\nsystem_tag)"]
    end

    JSON --> HF & MS & OM & SC & CF & FI
    HF --> LA & DN
    MS --> LA & DN
    OM --> LA & DN
    SC --> LA & DN
    CF --> LA & DN
    FI --> LA & DN
    JSON --> FMT & RNK & SUB & COL & TAG
```

Sources: [src/llamafactory/data/parser.py:26-149]()

### Supported Dataset Formats

| `formatting` value | Use case | Key columns |
|---|---|---|
| `alpaca` | Instruction tuning, pre-training, preference | `prompt`, `query`, `response`, `history` |
| `sharegpt` | Multi-turn chat, tool calling | `messages` (list of role/content dicts) |
| `openai` | OpenAI-compatible messages array | `messages` with `role`/`content` keys |

For preference datasets (DPO, RM, ORPO, SimPO), set `"ranking": true` and supply `chosen` and `rejected` columns. For KTO, supply a `kto_tag` (boolean) column. Multimodal datasets add `images`, `videos`, or `audios` columns with file paths.

Sources: [data/README.md:1-475](), [src/llamafactory/data/parser.py:26-64]()

---

## Load Sources

`_load_single_dataset()` at [src/llamafactory/data/loader.py:51-161]() resolves the `load_from` field on each `DatasetAttr` to a concrete loading mechanism.

| `load_from` value | Mechanism | Library |
|---|---|---|
| `hf_hub` | `datasets.load_dataset(path=repo_id)` | Hugging Face `datasets` |
| `ms_hub` | `MsDataset.load(...)` → `.to_hf_dataset()` | ModelScope |
| `om_hub` | `OmDataset.load_dataset(...)` | OpenMind |
| `script` | `datasets.load_dataset(path=local_script_dir)` | Hugging Face `datasets` |
| `cloud_file` | `read_cloud_json(s3:// or gs://)` → `Dataset.from_list()` | fsspec + `datasets` |
| `file` | `datasets.load_dataset(path=file_type, data_files=[...])` | Hugging Face `datasets` |

Supported local file types are `json`, `jsonl`, `csv`, `parquet`, and `arrow`. File type detection is handled through `FILEEXT2TYPE` from `src/llamafactory/extras/constants.py`.

After loading, when `num_samples` is set, rows are sampled (with replacement if needed to reach the target count). When `max_samples` is set, the dataset is truncated. Finally, `align_dataset()` converts the raw rows to the canonical internal format.

Sources: [src/llamafactory/data/loader.py:51-161]()

---

## Dataset Merging

When multiple dataset names are listed in `dataset` or `eval_dataset`, `_get_merged_dataset()` loads each one individually and then calls `merge_dataset()`.

**mix_strategy options and their underlying dataset operations.**

```mermaid
flowchart TD
    MDS["merge_dataset(all_datasets, data_args, seed)"]

    MDS --> C{"mix_strategy"}
    C -->|"concat"| CON["concatenate_datasets(all_datasets)"]
    C -->|"interleave_under"| IU["interleave_datasets(...,\nstopping_strategy='first_exhausted')"]
    C -->|"interleave_over"| IO["interleave_datasets(...,\nstopping_strategy='all_exhausted')"]
    C -->|"interleave_once"| ION["interleave_datasets(...,\nstopping_strategy=\n'all_exhausted_without_replacement')"]
```

- `concat` (default): datasets are concatenated end-to-end. Simple and reliable for non-streaming mode.
- `interleave_*`: datasets are sampled alternately, optionally weighted by `interleave_probs`. Recommended for streaming mode.

Sources: [src/llamafactory/data/data_utils.py:51-83]()

---

## Train/Eval Split

`split_dataset()` at [src/llamafactory/data/data_utils.py:85-131]() handles three cases:

1. **`val_size > 0` and no `eval_dataset`**: uses `dataset.train_test_split()` (or `take`/`skip` in streaming mode).
2. **`eval_dataset` provided**: uses it directly; `val_size` must be zero.
3. **`eval_on_each_dataset=True`**: each eval dataset is kept separate under key `validation_{name}`.

The return value is a `(train_dict, eval_dict)` tuple. Keys in `train_dict` are `"train"` and keys in `eval_dict` are `"validation"` or `"validation_{name}"`.

Sources: [src/llamafactory/data/data_utils.py:85-131]()

---

## Preprocessing by Training Stage

`_get_dataset_processor()` at [src/llamafactory/data/loader.py:189-226]() selects the appropriate processor class based on the `stage` parameter.

**Mapping from training stage to processor class.**

```mermaid
flowchart LR
    STAGE["stage argument"]

    STAGE -->|"pt"| PPP["PretrainDatasetProcessor"]
    STAGE -->|"sft + packing=False"| SDP["SupervisedDatasetProcessor"]
    STAGE -->|"sft + packing=True\n+ neat_packing=False"| PSDP["PackedSupervisedDatasetProcessor"]
    STAGE -->|"sft + neat_packing=True"| NPSDP["PackedSupervisedDatasetProcessor\n(int32 attention mask hack)"]
    STAGE -->|"rm"| PDP["PairwiseDatasetProcessor"]
    STAGE -->|"kto"| FDP["FeedbackDatasetProcessor"]
    STAGE -->|"ppo / generate eval"| UDP["UnsupervisedDatasetProcessor"]
```

Each processor implements `preprocess_dataset()`, which is passed to `dataset.map()` in batched mode. The `print_data_example()` method logs a single processed example for inspection.

Sources: [src/llamafactory/data/loader.py:189-226]()

---

## Tokenized Dataset Cache

When `tokenized_path` is set in `DataArguments`:

- **Cache miss**: the full pipeline runs, and the resulting `DatasetDict` is saved with `save_to_disk(tokenized_path)`. The process then exits with a message to relaunch with the `tokenized_path` pointing to the saved data.
- **Cache hit**: `load_from_disk(tokenized_path)` is called immediately, skipping all other data arguments. In streaming mode, the loaded dataset is converted with `.to_iterable_dataset()`.

This is controlled in `get_dataset()` at [src/llamafactory/data/loader.py:276-337]().

> **Note:** `streaming=True` is incompatible with saving to `tokenized_path`.

Sources: [src/llamafactory/data/loader.py:286-336]()

---

## DatasetModule: Final Output

The output of `get_dataset()` is a `DatasetModule` TypedDict defined at [src/llamafactory/data/data_utils.py:46-48]():

```
DatasetModule = TypedDict with:
    train_dataset: Dataset | IterableDataset | None
    eval_dataset:  Dataset | IterableDataset | dict[str, Dataset] | None
```

`get_dataset_module()` at [src/llamafactory/data/data_utils.py:134-155]() constructs this from a `DatasetDict` by checking for `"train"` and `"validation"` / `"validation_*"` keys.

Sources: [src/llamafactory/data/data_utils.py:46-155]()

---

## Role Enumeration

The `Role` StrEnum at [src/llamafactory/data/data_utils.py:38-43]() defines the canonical role names used throughout the data pipeline:

| Enum Member | String Value | Meaning |
|---|---|---|
| `Role.USER` | `"user"` | Human/user turn |
| `Role.ASSISTANT` | `"assistant"` | Model response turn |
| `Role.SYSTEM` | `"system"` | System prompt |
| `Role.FUNCTION` | `"function"` | Tool/function call output |
| `Role.OBSERVATION` | `"observation"` | Tool result returned to model |

These values are used after format alignment (by `align_dataset`) to normalize the varying role names from Alpaca and ShareGPT formats into a single representation that the template and processor layers can work with.

Sources: [src/llamafactory/data/data_utils.py:38-43]()

---

## Sub-page Reference

| Sub-page | What it covers |
|---|---|
| [Dataset Configuration](#5.1) | Full `dataset_info.json` schema, all column/tag fields, KTO and multimodal conventions |
| [Data Loading Pipeline](#5.2) | Detailed internals of `get_dataset`, streaming mode, `mix_strategy`, `tokenized_path` cache |
| [Template System](#5.3) | `Template` class, `encode_oneturn`, `encode_multiturn`, Jinja templates, stop tokens |
| [Multimodal Data Processing](#5.4) | `mm_plugin` system, `BasePlugin`, per-model plugins for LLaVA, Gemma3, Qwen2-Omni, etc. |
| [Data Formatters and Converters](#5.5) | `Formatter` hierarchy, `SLOTS`, `DataConverterPlugin`, alpaca/sharegpt converters |
| [Data Collators](#5.6) | `SFTDataCollatorWith4DAttentionMask`, `PairwiseDataCollatorWithPadding`, `IGNORE_INDEX` masking |

---

# Page: Dataset Configuration

# Dataset Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [data/dataset_info.json](data/dataset_info.json)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)

</details>



The dataset configuration system in LLaMA-Factory manages dataset metadata and loading parameters through the `dataset_info.json` registry. This system acts as the central configuration layer between raw data files and the data loading pipeline, providing standardized dataset attributes for over 100 pre-configured datasets.

The configuration system integrates with the broader data processing pipeline by converting dataset names into `DatasetAttr` objects that contain all necessary metadata for dataset loading, column mapping, and format specification.

## Overview

The dataset configuration system centers around the `get_dataset_list()` function in [src/llamafactory/data/parser.py:93-147](), which parses dataset names into structured `DatasetAttr` objects. The system supports multiple data sources including Hugging Face Hub, ModelScope Hub, OpenMind Hub, local files, cloud storage (S3/GCS), and custom loading scripts.

The `DatasetAttr` class serves as the primary data structure containing configuration attributes covering basic settings, column mappings, ShareGPT tags, and multimodal specifications [src/llamafactory/data/parser.py:27-64]().

### Dataset Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        DatasetInfoJson["dataset_info.json<br/>DATA_CONFIG constant"]
        RemoteHubDownload["hf_hub_download()<br/>Remote config via HF Hub"]
        OnlineDirectAccess["ONLINE mode<br/>Direct hub access"]
    end
    
    subgraph "Data Source Resolution"
        HfHubUrl["hf_hub_url<br/>Hugging Face datasets"]
        MsHubUrl["ms_hub_url<br/>ModelScope datasets"]  
        OmHubUrl["om_hub_url<br/>OpenMind datasets"]
        ScriptUrl["script_url<br/>Custom loading scripts"]
        CloudFileName["cloud_file_name<br/>S3/GCS storage"]
        FileName["file_name<br/>Local filesystem"]
    end
    
    subgraph "Parser Implementation"
        GetDatasetListFunc["get_dataset_list()<br/>dataset_names, dataset_dir"]
        DatasetAttrClass["DatasetAttr dataclass<br/>35+ configuration fields"]
        SetAttrMethod["set_attr() method<br/>Attribute assignment"]
        JoinMethod["join() method<br/>Merge configuration dict"]
    end
    
    subgraph "DatasetAttr Fields"
        LoadFromField["load_from: Literal<br/>hf_hub|ms_hub|om_hub|script|file|cloud_file"]
        FormattingField["formatting: Literal<br/>alpaca|sharegpt"]
        ColumnsMapping["Column mappings<br/>prompt, query, response, messages"]
        SharegptTags["ShareGPT tags<br/>role_tag, content_tag, user_tag"]
        MultimodalFields["Multimodal fields<br/>images, videos, audios"]
    end
    
    DatasetInfoJson --> GetDatasetListFunc
    RemoteHubDownload --> GetDatasetListFunc
    OnlineDirectAccess --> GetDatasetListFunc
    
    GetDatasetListFunc --> DatasetAttrClass
    DatasetAttrClass --> SetAttrMethod
    DatasetAttrClass --> JoinMethod
    
    JoinMethod --> LoadFromField
    JoinMethod --> FormattingField
    JoinMethod --> ColumnsMapping
    JoinMethod --> SharegptTags
    JoinMethod --> MultimodalFields
    
    DatasetAttrClass --> HfHubUrl
    DatasetAttrClass --> MsHubUrl
    DatasetAttrClass --> OmHubUrl
    DatasetAttrClass --> ScriptUrl
    DatasetAttrClass --> CloudFileName
    DatasetAttrClass --> FileName
```

Sources: [src/llamafactory/data/parser.py:93-147](), [src/llamafactory/data/parser.py:26-91](), [src/llamafactory/extras/constants.py:22](), [data/dataset_info.json:1-83]()

## Dataset Registry Structure

The dataset configuration system centers around the `dataset_info.json` file, which serves as a centralized registry for all available datasets. Each dataset entry defines loading parameters, column mappings, and formatting specifications [data/README.md:1-44]().

### Registry File Location

The registry file location is determined by the `dataset_dir` parameter in `DataArguments` [src/llamafactory/hparams/data_args.py:38-41]():
- **Default**: `./data/dataset_info.json`
- **Custom Directory**: `{dataset_dir}/dataset_info.json`
- **Remote Configuration**: `REMOTE:repo_id` downloads the config from Hugging Face Hub [src/llamafactory/data/parser.py:103-104]().
- **Online Mode**: `ONLINE` bypasses local configuration and attempts direct hub loading [src/llamafactory/data/parser.py:100-101]().

### DatasetAttr Dataclass Implementation

The `DatasetAttr` dataclass [src/llamafactory/data/parser.py:27-64]() holds all metadata for a specific dataset.

| Category | Fields | Description |
| :--- | :--- | :--- |
| **Basic** | `load_from`, `dataset_name`, `formatting`, `ranking` | Source type, path, format (alpaca/sharegpt), and preference flag. |
| **Extra** | `subset`, `split`, `folder`, `num_samples` | HF subsets, dataset splits, repository subfolders, and sample limits. |
| **Common Columns** | `system`, `tools`, `images`, `videos`, `audios` | Mapping for system prompts, tools, and multimodal media paths. |
| **Alpaca Columns** | `prompt`, `query`, `response`, `history` | Mappings for instruction, input, output, and history turns. |
| **ShareGPT Columns**| `messages` | Mapping for the conversation list. |
| **ShareGPT Tags** | `role_tag`, `content_tag`, `user_tag`, etc. | Custom keys for roles and content within messages. |
| **DPO/KTO Columns** | `chosen`, `rejected`, `kto_tag` | Mappings for preference pairs and KTO feedback tags. |

Sources: [src/llamafactory/data/parser.py:26-64]()

## Data Source Configuration

The system supports multiple data sources with automatic fallback logic based on environment settings and availability in `dataset_info.json` [src/llamafactory/data/parser.py:125-144]().

### Source Priority Logic

The `get_dataset_list` function resolves the `load_from` attribute based on which keys are present:

1.  **Hubs**: If `hf_hub_url`, `ms_hub_url`, or `om_hub_url` are present, it selects based on environment flags `USE_MODELSCOPE_HUB` or `USE_OPENMIND_HUB` [src/llamafactory/data/parser.py:128-138]().
2.  **Scripts**: If `script_url` is present, `load_from` is set to `"script"` [src/llamafactory/data/parser.py:139-140]().
3.  **Cloud**: If `cloud_file_name` is present, `load_from` is set to `"cloud_file"` [src/llamafactory/data/parser.py:141-142]().
4.  **Local**: Otherwise, it defaults to `"file"` using `file_name` [src/llamafactory/data/parser.py:144]().

### get_dataset_list() Function Flow

```mermaid
graph TD
    FunctionEntry["get_dataset_list(dataset_names, dataset_dir)<br/>Line 93"]
    InitDatasetNames["dataset_names = dataset_names or []<br/>Lines 95-96"]
    
    CheckOnlineMode{"dataset_dir == 'ONLINE'<br/>Line 100"}
    SetDatasetInfoNone["dataset_info = None<br/>Line 101"]
    
    CheckRemoteMode{"dataset_dir.startswith('REMOTE:')<br/>Line 103"}
    CallHfHubDownload["hf_hub_download(repo_id=dataset_dir[7:],<br/>filename=DATA_CONFIG, repo_type='dataset')<br/>Line 104"]
    BuildLocalPath["config_path = os.path.join(dataset_dir, DATA_CONFIG)<br/>Line 106"]
    
    TryOpenConfig["with open(config_path) as f:<br/>dataset_info = json.load(f)<br/>Lines 108-110"]
    HandleException["except Exception as err:<br/>raise ValueError or set None<br/>Lines 111-115"]
    
    InitDatasetList["dataset_list: list[DatasetAttr] = []<br/>Line 117"]
    ForEachName["for name in dataset_names:<br/>Line 118"]
    
    CheckDatasetInfoNone{"dataset_info is None<br/>Line 119"}
    DetermineLoadFrom["load_from = 'ms_hub' if use_modelscope()<br/>else 'om_hub' if use_openmind() else 'hf_hub'<br/>Line 120"]
    CreateOnlineAttr["DatasetAttr(load_from, dataset_name=name)<br/>Line 121"]
    
    CheckNameInInfo{"name not in dataset_info<br/>Line 125"}
    RaiseValueError["raise ValueError(f'Undefined dataset {name}')<br/>Line 126"]
    
    CheckUrlTypes["has_hf_url = 'hf_hub_url' in dataset_info[name]<br/>has_ms_url = 'ms_hub_url' in dataset_info[name]<br/>has_om_url = 'om_hub_url' in dataset_info[name]<br/>Lines 128-130"]
    
    CheckHubPreference{"Priority logic for hub selection<br/>Lines 132-138"}
    CreateMsHubAttr["DatasetAttr('ms_hub', dataset_info[name]['ms_hub_url'])<br/>Line 134"]
    CreateOmHubAttr["DatasetAttr('om_hub', dataset_info[name]['om_hub_url'])<br/>Line 136"]
    CreateHfHubAttr["DatasetAttr('hf_hub', dataset_info[name]['hf_hub_url'])<br/>Line 138"]
    
    CheckScriptUrl{"'script_url' in dataset_info[name]<br/>Line 139"}
    CreateScriptAttr["DatasetAttr('script', dataset_info[name]['script_url'])<br/>Line 140"]
    
    CheckCloudFileName{"'cloud_file_name' in dataset_info[name]<br/>Line 141"}
    CreateCloudAttr["DatasetAttr('cloud_file', dataset_info[name]['cloud_file_name'])<br/>Line 142"]
    CreateFileAttr["DatasetAttr('file', dataset_info[name]['file_name'])<br/>Line 144"]
    
    CallJoinMethod["dataset_attr.join(dataset_info[name])<br/>Line 146"]
    AppendToList["dataset_list.append(dataset_attr)<br/>Line 147"]
    ReturnList["return dataset_list<br/>Line 149"]
    
    FunctionEntry --> InitDatasetNames
    InitDatasetNames --> CheckOnlineMode
    
    CheckOnlineMode -->|"Yes"| SetDatasetInfoNone
    CheckOnlineMode -->|"No"| CheckRemoteMode
    
    CheckRemoteMode -->|"Yes"| CallHfHubDownload
    CheckRemoteMode -->|"No"| BuildLocalPath
    
    CallHfHubDownload --> TryOpenConfig
    BuildLocalPath --> TryOpenConfig
    TryOpenConfig --> HandleException
    
    SetDatasetInfoNone --> InitDatasetList
    HandleException --> InitDatasetList
    InitDatasetList --> ForEachName
    
    ForEachName --> CheckDatasetInfoNone
    CheckDatasetInfoNone -->|"Yes"| DetermineLoadFrom
    DetermineLoadFrom --> CreateOnlineAttr
    CreateOnlineAttr --> AppendToList
    
    CheckDatasetInfoNone -->|"No"| CheckNameInInfo
    CheckNameInInfo -->|"Yes"| RaiseValueError
    CheckNameInInfo -->|"No"| CheckUrlTypes
    
    CheckUrlTypes --> CheckHubPreference
    CheckHubPreference --> CreateMsHubAttr
    CheckHubPreference --> CreateOmHubAttr  
    CheckHubPreference --> CreateHfHubAttr
    CheckHubPreference --> CheckScriptUrl
    
    CheckScriptUrl -->|"Yes"| CreateScriptAttr
    CheckScriptUrl -->|"No"| CheckCloudFileName
    CheckCloudFileName -->|"Yes"| CreateCloudAttr
    CheckCloudFileName -->|"No"| CreateFileAttr
    
    CreateMsHubAttr --> CallJoinMethod
    CreateOmHubAttr --> CallJoinMethod
    CreateHfHubAttr --> CallJoinMethod
    CreateScriptAttr --> CallJoinMethod
    CreateCloudAttr --> CallJoinMethod
    CreateFileAttr --> CallJoinMethod
    
    CallJoinMethod --> AppendToList
    AppendToList --> ForEachName
    ForEachName --> ReturnList
```

Sources: [src/llamafactory/data/parser.py:93-149]()

## Dataset Formats

LLaMA-Factory supports two primary formatting conventions: **Alpaca** and **ShareGPT**.

### Alpaca Format
Alpaca format is primarily used for single-turn or simple multi-turn instruction tuning. In SFT, the `instruction` and `input` columns are concatenated as the prompt, and `output` is the target [data/README.md:53]().
- **History**: Represented as a list of string tuples `[[q1, a1], [q2, a2]]` [data/README.md:59]().
- **Pre-training**: Only the `text` column is used [data/README.md:99-101]().

### ShareGPT Format
ShareGPT format supports complex multi-turn dialogues with multiple roles (human, gpt, observation, function_call, system) [data/README.md:173-175]().
- **Conversations**: A list of objects containing role and content keys.
- **Roles**: Human and observation must be at odd positions; GPT and function_call at even positions [data/README.md:175]().

### Multimodal Data
Multimodal datasets require additional columns for media paths (e.g., `images`, `videos`, `audios`). The number of media files must match the number of placeholders (e.g., `<image>`) in the text [data/README.md:315]().

### KTO (Kahneman-Tversky Optimization)
KTO datasets require a `kto_tag` column containing a boolean representing human feedback (true for desirable, false for undesirable) [data/README.md:276-291]().

Sources: [data/README.md:47-316]()

## Configuration Registry Examples

Excerpts from `dataset_info.json` illustrating different configurations:

### 1. Alpaca Hub Dataset
```json
"alpaca_en": {
  "hf_hub_url": "llamafactory/alpaca_en",
  "ms_hub_url": "llamafactory/alpaca_en",
  "om_hub_url": "HaM/alpaca_en"
}
```
Sources: [data/dataset_info.json:84-88]()

### 2. ShareGPT with Tool Calling
```json
"glaive_toolcall_zh_demo": {
  "file_name": "glaive_toolcall_zh_demo.json",
  "formatting": "sharegpt",
  "columns": {
    "messages": "conversations",
    "tools": "tools"
  }
}
```
Sources: [data/dataset_info.json:19-26]()

### 3. Multimodal with Custom Tags
```json
"mllm_demo": {
  "file_name": "mllm_demo.json",
  "formatting": "sharegpt",
  "columns": {
    "messages": "messages",
    "images": "images"
  },
  "tags": {
    "role_tag": "role",
    "content_tag": "content",
    "user_tag": "user",
    "assistant_tag": "assistant"
  }
}
```
Sources: [data/dataset_info.json:27-40]()

## Implementation Details

### Attribute Merging
The `DatasetAttr.join()` method [src/llamafactory/data/parser.py:72-91]() is responsible for populating the `DatasetAttr` instance from a dictionary extracted from `dataset_info.json`. It maps the `columns` and `tags` sub-dictionaries to the flat attribute structure of the class.

### Data Loading Integration
The resolved `DatasetAttr` is passed to `_load_single_dataset()` in [src/llamafactory/data/loader.py:51-161](). This function uses the `load_from` attribute to dispatch to the correct loading backend:
- `hf_hub`: Uses `datasets.load_dataset` [src/llamafactory/data/loader.py:131]().
- `ms_hub`: Uses `modelscope.MsDataset.load` [src/llamafactory/data/loader.py:99]().
- `om_hub`: Uses `openmind.OmDataset.load_dataset` [src/llamafactory/data/loader.py:118]().
- `file`: Resolves local file extensions to types (json, csv, etc.) via `FILEEXT2TYPE` [src/llamafactory/data/loader.py:84]().
- `cloud_file`: Uses `read_cloud_json` which leverages `fsspec` for S3/GCS access [src/llamafactory/data/loader.py:129](), [src/llamafactory/data/data_utils.py:183-200]().

Sources: [src/llamafactory/data/parser.py:72-91](), [src/llamafactory/data/loader.py:51-161](), [src/llamafactory/data/data_utils.py:183-200]()

---

# Page: Data Loading Pipeline

# Data Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)
- [tests/data/processor/test_feedback.py](tests/data/processor/test_feedback.py)
- [tests/data/processor/test_pairwise.py](tests/data/processor/test_pairwise.py)
- [tests/data/processor/test_supervised.py](tests/data/processor/test_supervised.py)
- [tests/data/processor/test_unsupervised.py](tests/data/processor/test_unsupervised.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/data/test_loader.py](tests/data/test_loader.py)
- [tests/version.txt](tests/version.txt)

</details>



This document covers the data loading pipeline system in LlamaFactory, which handles loading, merging, preprocessing, and tokenizing datasets from multiple sources for training and evaluation. The pipeline supports various data formats, multiple dataset sources, and advanced features like streaming, dataset mixing, and tokenized dataset caching.

For dataset registry and configuration management, see page 5.1. For template-based message formatting applied after loading, see page 5.3. For multimodal data processing capabilities, see page 5.4.

## Pipeline Overview

The data loading pipeline is orchestrated by the main `get_dataset` function and consists of several key stages: source loading, dataset merging, preprocessing with tokenization, and final dataset preparation for training.

**Data Loading Pipeline: `get_dataset` Entry Point and Key Functions**

```mermaid
graph TD
    subgraph "loader.py"
        get_dataset["get_dataset()"]
        _get_merged_dataset["_get_merged_dataset()"]
        _load_single_dataset["_load_single_dataset()"]
        _get_dataset_processor["_get_dataset_processor()"]
        _get_preprocessed_dataset["_get_preprocessed_dataset()"]
    end

    subgraph "Sources (load_from)"
        hf_hub["\"hf_hub\"\nHuggingFace Hub"]
        ms_hub["\"ms_hub\"\nModelScope Hub"]
        om_hub["\"om_hub\"\nOpenMind Hub"]
        file["\"file\"\nLocal files"]
        cloud_file["\"cloud_file\"\nS3/GCS files"]
        script["\"script\"\nDataset scripts"]
    end

    subgraph "processor.py"
        PretrainDatasetProcessor["PretrainDatasetProcessor\n(pt)"]
        SupervisedDatasetProcessor["SupervisedDatasetProcessor\n(sft)"]
        PackedSupervisedDatasetProcessor["PackedSupervisedDatasetProcessor\n(sft+packing)"]
        PairwiseDatasetProcessor["PairwiseDatasetProcessor\n(rm)"]
        FeedbackDatasetProcessor["FeedbackDatasetProcessor\n(kto)"]
        UnsupervisedDatasetProcessor["UnsupervisedDatasetProcessor\n(ppo)"]
    end

    subgraph "data_utils.py"
        DatasetModule["DatasetModule\ntrain_dataset + eval_dataset"]
        tokenized_path["tokenized_path cache\nsave_to_disk / load_from_disk"]
    end

    hf_hub --> _load_single_dataset
    ms_hub --> _load_single_dataset
    om_hub --> _load_single_dataset
    file --> _load_single_dataset
    cloud_file --> _load_single_dataset
    script --> _load_single_dataset

    get_dataset --> _get_merged_dataset
    _get_merged_dataset --> _load_single_dataset
    get_dataset --> _get_dataset_processor
    get_dataset --> _get_preprocessed_dataset

    _get_dataset_processor --> PretrainDatasetProcessor
    _get_dataset_processor --> SupervisedDatasetProcessor
    _get_dataset_processor --> PackedSupervisedDatasetProcessor
    _get_dataset_processor --> PairwiseDatasetProcessor
    _get_dataset_processor --> FeedbackDatasetProcessor
    _get_dataset_processor --> UnsupervisedDatasetProcessor

    _get_preprocessed_dataset --> DatasetModule
    get_dataset --> tokenized_path
```

Sources: [src/llamafactory/data/loader.py:277-336](), [src/llamafactory/data/loader.py:51-162]()

## DatasetAttr and Dataset Resolution

Before any data is loaded, `get_dataset_list` in `src/llamafactory/data/parser.py` reads `dataset_info.json` from `dataset_dir` and converts each named dataset into a `DatasetAttr` dataclass instance. `DatasetAttr` carries all the metadata that `_load_single_dataset` needs to load and align the data.

**`DatasetAttr` to Loading Function: Resolution Flow**

```mermaid
graph TD
    dataset_names["dataset names\n(DataArguments.dataset)"]
    get_dataset_list["get_dataset_list()\nparser.py:93-149"]
    dataset_info_json["dataset_info.json\n(DATA_CONFIG)"]

    subgraph "DatasetAttr fields"
        load_from["load_from\n hf_hub / ms_hub / om_hub / script / file / cloud_file"]
        dataset_name["dataset_name"]
        subset["subset"]
        split["split (default: train)"]
        folder["folder"]
        num_samples["num_samples"]
        formatting["formatting: alpaca / sharegpt"]
        ranking["ranking: bool"]
        columns["columns: prompt, query, response,\nmessages, chosen, rejected, kto_tag,\nimages, videos, audios, system, tools"]
        tags["tags: role_tag, content_tag,\nuser_tag, assistant_tag, etc."]
    end

    subgraph "Hub priority logic"
        ms_check["use_modelscope() -> ms_hub"]
        om_check["use_openmind() -> om_hub"]
        hf_fallback["else -> hf_hub"]
    end

    dataset_names --> get_dataset_list
    dataset_info_json --> get_dataset_list
    get_dataset_list --> load_from
    get_dataset_list --> dataset_name
    get_dataset_list --> subset
    get_dataset_list --> split
    get_dataset_list --> folder
    get_dataset_list --> num_samples
    get_dataset_list --> formatting
    get_dataset_list --> ranking
    get_dataset_list --> columns
    get_dataset_list --> tags

    load_from --> ms_check
    load_from --> om_check
    load_from --> hf_fallback
```

Hub selection priority (when multiple hub URLs are listed): ModelScope (`ms_hub`) if `USE_MODELSCOPE_HUB` is set and the URL is present, OpenMind (`om_hub`) if `USE_OPENMIND_HUB` is set, otherwise HuggingFace (`hf_hub`) [src/llamafactory/data/parser.py:128-138](). If `dataset_dir` is `"ONLINE"`, `get_dataset_list` skips the JSON file and loads directly from the active hub [src/llamafactory/data/parser.py:119-123]().

Sources: [src/llamafactory/data/parser.py:27-149]()

---

## Data Source Loading

The pipeline supports multiple data source types through `_load_single_dataset`, which handles different loading strategies based on `DatasetAttr.load_from`.

### Supported Data Sources

| Load From Value | Loader Used | Notes |
|-----------------|-------------|-------|
| `hf_hub` | `datasets.load_dataset()` | Uses `hf_hub_token`, `cache_dir` from `ModelArguments` [src/llamafactory/data/loader.py:131-141]() |
| `ms_hub` | `modelscope.MsDataset.load()` | Requires `modelscope>=1.14.0`; converted to HF dataset via `.to_hf_dataset()` [src/llamafactory/data/loader.py:93-111]() |
| `om_hub` | `openmind.OmDataset.load_dataset()` | Requires `openmind>=0.8.0` [src/llamafactory/data/loader.py:112-127]() |
| `script` | `datasets.load_dataset()` | `data_path` = `dataset_dir/dataset_name`; uses a custom loading script [src/llamafactory/data/loader.py:65-69]() |
| `file` | `datasets.load_dataset()` + type detection | Accepts JSON, JSONL, CSV, Parquet, Arrow via `FILEEXT2TYPE`; all files in a directory must share the same extension [src/llamafactory/data/loader.py:73-90]() |
| `cloud_file` | `read_cloud_json()` → `Dataset.from_list()` | Supports `s3://` and `gs://`/`gcs://`; anonymous access attempted first [src/llamafactory/data/loader.py:128-129](), [src/llamafactory/data/data_utils.py:183-196]() |

**`_load_single_dataset`: Post-Load Processing Steps**

```mermaid
graph TD
    raw_dataset["Raw dataset loaded\nfrom source"]

    subgraph "num_samples handling (loader.py:145-155)"
        check_num["num_samples set?"]
        permute["np.random.permutation(len)\nslice to target_num"]
        expand["np.random.choice() to\nduplicate if dataset too small"]
        select1["dataset.select(indexes)"]
    end

    subgraph "max_samples truncation (loader.py:157-159)"
        check_max["max_samples set?"]
        select2["dataset.select(range(max_samples))"]
    end

    align["align_dataset()\nconverter.py\nNormalizes to standard schema"]

    raw_dataset --> check_num
    check_num -->|"yes"| permute
    permute --> expand
    expand --> select1
    select1 --> check_max
    check_num -->|"no"| check_max
    check_max -->|"yes"| select2
    select2 --> align
    check_max -->|"no"| align
```

After loading, `align_dataset` (from `src/llamafactory/data/converter.py`) converts the raw dataset columns into the standard internal schema used by all downstream processors [src/llamafactory/data/loader.py:161](). `num_samples` supports oversampling by duplicating rows when the requested count exceeds the dataset size [src/llamafactory/data/loader.py:149-151]().

Sources: [src/llamafactory/data/loader.py:51-162](), [src/llamafactory/data/data_utils.py:183-196]()

## Dataset Merging and Mixing

Multiple datasets can be combined using the `merge_dataset` function in `data_utils.py`, which supports different mixing strategies for training data diversity.

### Mixing Strategies

The pipeline supports four mixing strategies controlled by `DataArguments.mix_strategy`:

| `mix_strategy` value | HF `stopping_strategy` | Description |
|----------------------|-------------------------|-------------|
| `concat` | N/A | `concatenate_datasets()`; datasets appear sequentially [src/llamafactory/data/data_utils.py:58-62]() |
| `interleave_under` | `first_exhausted` | `interleave_datasets()`; stops when the smallest dataset is exhausted [src/llamafactory/data/data_utils.py:69-79]() |
| `interleave_over` | `all_exhausted` | `interleave_datasets()`; cycles shorter datasets until all are exhausted [src/llamafactory/data/data_utils.py:70-79]() |
| `interleave_once` | `all_exhausted_without_replacement` | `interleave_datasets()`; samples without replacement [src/llamafactory/data/data_utils.py:71-79]() |

`interleave_probs` (comma-separated floats) controls per-dataset sampling weights for all interleave strategies [src/llamafactory/data/data_utils.py:76]().

**`_get_merged_dataset`: Flow Including Stage Validation**

```mermaid
graph TD
    dataset_names["dataset_names\nlist[str]"]
    get_dataset_list["get_dataset_list()\nparser.py"]
    _load_single_dataset["_load_single_dataset()"]

    subgraph "Stage validation (loader.py:178-179)"
        stage_check["stage == 'rm' requires\ndataset_attr.ranking == True\nOther stages require ranking == False"]
    end

    subgraph "Return mode"
        return_dict["return_dict=True\neval_on_each_dataset\nreturns dict[str, Dataset]"]
        merge_dataset["merge_dataset()\ndata_utils.py:51-82"]
    end

    subgraph "merge_dataset strategies"
        concat["concat\nconcatenate_datasets()"]
        interleave_under["interleave_under\nfirst_exhausted"]
        interleave_over["interleave_over\nall_exhausted"]
        interleave_once["interleave_once\nall_exhausted_without_replacement"]
    end

    dataset_names --> get_dataset_list
    get_dataset_list --> _load_single_dataset
    _load_single_dataset --> stage_check
    stage_check --> return_dict
    stage_check --> merge_dataset
    merge_dataset --> concat
    merge_dataset --> interleave_under
    merge_dataset --> interleave_over
    merge_dataset --> interleave_once
```

Sources: [src/llamafactory/data/loader.py:164-187](), [src/llamafactory/data/data_utils.py:51-82](), [src/llamafactory/hparams/data_args.py:66-73]()

## Dataset Processing and Tokenization

The preprocessing stage applies tokenization and formatting through stage-specific dataset processors selected by `_get_dataset_processor`.

### Processor Selection Logic

**`_get_dataset_processor`: stage + packing flags → processor class**

```mermaid
graph TD
    stage["stage\npt / sft / rm / ppo / kto"]
    do_generate["do_generate\n(predict_with_generate and is_eval)"]

    stage -->|"pt"| PretrainDatasetProcessor
    stage -->|"sft and not do_generate\nand packing=True"| neat_check

    subgraph "neat_packing path (loader.py:202-214)"
        neat_check["neat_packing=True?\nHack OptimizedTypedSequence\nto force int32 attention_mask"]
        PackedSupervisedDatasetProcessor["PackedSupervisedDatasetProcessor"]
        neat_check --> PackedSupervisedDatasetProcessor
    end

    stage -->|"sft and not do_generate\nand packing=False"| SupervisedDatasetProcessor
    stage -->|"sft and do_generate"| UnsupervisedDatasetProcessor2["UnsupervisedDatasetProcessor\n(generation eval)"]
    stage -->|"rm"| PairwiseDatasetProcessor
    stage -->|"kto"| FeedbackDatasetProcessor
    stage -->|"ppo / other"| UnsupervisedDatasetProcessor
```

| Processor Class | Stage | Notes |
|-----------------|-------|-------|
| `PretrainDatasetProcessor` | `pt` | Causal LM on raw text [src/llamafactory/data/loader.py:199]() |
| `SupervisedDatasetProcessor` | `sft` | Standard instruction tuning [src/llamafactory/data/loader.py:216]() |
| `PackedSupervisedDatasetProcessor` | `sft` + `packing=True` | Bins sequences into fixed-length chunks [src/llamafactory/data/loader.py:214]() |
| `PairwiseDatasetProcessor` | `rm` | Chosen/rejected pairs for reward models [src/llamafactory/data/loader.py:218]() |
| `FeedbackDatasetProcessor` | `kto` | Single responses with boolean feedback labels [src/llamafactory/data/loader.py:220]() |
| `UnsupervisedDatasetProcessor` | `ppo`, eval generate | No label masking [src/llamafactory/data/loader.py:222]() |

### `_get_preprocessed_dataset`: Tokenization and Caching

`_get_preprocessed_dataset` calls `dataset.map(dataset_processor.preprocess_dataset, batched=True, ...)` [src/llamafactory/data/loader.py:245-260]().

| Parameter | Source | Effect |
|-----------|--------|--------|
| `num_proc` | `DataArguments.preprocessing_num_workers` | Parallel workers for `map()` [src/llamafactory/data/loader.py:257]() |
| `batch_size` | `DataArguments.preprocessing_batch_size` | Rows per batch passed to the processor [src/llamafactory/data/loader.py:256]() |
| `load_from_cache_file` | `not overwrite_cache` | Reuses HF arrow cache [src/llamafactory/data/loader.py:258]() |
| `remove_columns` | All original column names | Removes raw columns; keeps only tokenized outputs [src/llamafactory/data/loader.py:255]() |

Sources: [src/llamafactory/data/loader.py:189-273](), [src/llamafactory/data/processor/supervised.py:51-143]()

## Configuration Arguments

The data loading pipeline is configured through the `DataArguments` dataclass in `src/llamafactory/hparams/data_args.py`.

### Dataset Selection

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `dataset` | `str` | `None` | Comma-separated training dataset names [src/llamafactory/hparams/data_args.py:30]() |
| `eval_dataset` | `str` | `None` | Comma-separated evaluation dataset names [src/llamafactory/hparams/data_args.py:34]() |
| `dataset_dir` | `str` | `"data"` | Directory containing `dataset_info.json` [src/llamafactory/hparams/data_args.py:38]() |
| `media_dir` | `str` | `None` | Directory for images/videos/audios [src/llamafactory/hparams/data_args.py:42]() |
| `template` | `str` | `None` | Chat template name [src/llamafactory/hparams/data_args.py:26]() |
| `eval_on_each_dataset` | `bool` | `False` | Evaluate on each dataset separately [src/llamafactory/hparams/data_args.py:104]() |
| `val_size` | `float` | `0.0` | Size of validation set [src/llamafactory/hparams/data_args.py:100]() |

### Tokenization and Formatting

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `cutoff_len` | `int` | `2048` | Maximum token length [src/llamafactory/hparams/data_args.py:46]() |
| `train_on_prompt` | `bool` | `False` | Whether to train on the prompt [src/llamafactory/hparams/data_args.py:50]() |
| `mask_history` | `bool` | `False` | Mask history and train on last turn only [src/llamafactory/hparams/data_args.py:54]() |
| `default_system` | `str` | `None` | Override default system message [src/llamafactory/hparams/data_args.py:120]() |
| `enable_thinking` | `bool\|None` | `True` | Enable thinking mode for reasoning models [src/llamafactory/hparams/data_args.py:124]() |
| `packing` | `bool\|None` | `None` | Enable sequence packing [src/llamafactory/hparams/data_args.py:108]() |
| `neat_packing` | `bool` | `False` | Sequence packing without cross-attention [src/llamafactory/hparams/data_args.py:112]() |

Sources: [src/llamafactory/hparams/data_args.py:22-188]()

## Tokenized Dataset Caching

The pipeline supports saving and loading preprocessed tokenized datasets for faster subsequent training runs via `tokenized_path` [src/llamafactory/hparams/data_args.py:132]().

**`get_dataset`: Full Flow Including Tokenized Cache and `split_dataset`**

```mermaid
graph TD
    start["get_dataset() called"]
    check_tokenized["tokenized_path set?\nhas_tokenized_data()"]

    subgraph "Cache hit path (loader.py:288-296)"
        load_from_disk["load_from_disk(tokenized_path)"]
        get_dataset_module_cached["get_dataset_module()"]
        to_iterable["to_iterable_dataset()\nif streaming=True"]
        return_cached["return DatasetModule"]
    end

    subgraph "Normal path"
        main_process_load["training_args.main_process_first\n'load dataset'"]
        _get_merged_dataset_train["_get_merged_dataset(data_args.dataset)"]
        _get_merged_dataset_eval["_get_merged_dataset(data_args.eval_dataset,\nreturn_dict=eval_on_each_dataset)"]

        main_process_preprocess["training_args.main_process_first\n'pre-process dataset'"]
        split_dataset["split_dataset()\ndata_utils.py:85-131\nproduces train_dict + eval_dict"]
        preprocess_train["_get_preprocessed_dataset(train, is_eval=False)"]
        preprocess_eval["_get_preprocessed_dataset(eval, is_eval=True)"]
        DatasetDict_combine["DatasetDict({**train_dict, **eval_dict})"]

        save_check["tokenized_path set\nand should_save?"]
        save_to_disk["DatasetDict.save_to_disk(tokenized_path)"]
        get_dataset_module_new["get_dataset_module()\ndata_utils.py:134-155"]
        return_new["return DatasetModule"]
    end

    start --> check_tokenized
    check_tokenized -->|"exists"| load_from_disk
    load_from_disk --> get_dataset_module_cached
    get_dataset_module_cached --> to_iterable
    to_iterable --> return_cached

    check_tokenized -->|"not exists"| main_process_load
    main_process_load --> _get_merged_dataset_train
    main_process_load --> _get_merged_dataset_eval
    _get_merged_dataset_train --> main_process_preprocess
    _get_merged_dataset_eval --> main_process_preprocess
    main_process_preprocess --> split_dataset
    split_dataset --> preprocess_train
    split_dataset --> preprocess_eval
    preprocess_train --> DatasetDict_combine
    preprocess_eval --> DatasetDict_combine
    DatasetDict_combine --> save_check
    save_check -->|"yes"| save_to_disk
    save_check -->|"no"| get_dataset_module_new
    save_to_disk --> get_dataset_module_new
    get_dataset_module_new --> return_new
```

`split_dataset` handles the train/eval split logic [src/llamafactory/data/data_utils.py:85-131](). `get_dataset_module` reads a `DatasetDict` and maps `"train"` → `train_dataset` and `"validation"` (or `"validation_*"`) → `eval_dataset` in the returned `DatasetModule` TypedDict [src/llamafactory/data/data_utils.py:134-155]().

Sources: [src/llamafactory/data/loader.py:276-336](), [src/llamafactory/data/data_utils.py:85-155]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [src/llamafactory/data/collator.py](src/llamafactory/data/collator.py)
- [src/llamafactory/data/mm_plugin.py](src/llamafactory/data/mm_plugin.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/model/model_utils/visual.py](src/llamafactory/model/model_utils/visual.py)
- [tests/data/test_mm_plugin.py](tests/data/test_mm_plugin.py)
- [tests/data/test_template.py](tests/data/test_template.py)

</details>



The Template System is the central message formatting engine in LlamaFactory that converts conversational data into model-specific prompt formats. It handles the critical task of transforming human-readable chat messages into the exact token sequences that different language models expect, while supporting advanced features like multimodal content, tool calling, and reasoning workflows.

## Core Architecture

The template system operates as a modular formatting pipeline that bridges user conversations to model-specific token sequences. The system is designed around the `Template` class and its specialized variants, working in conjunction with various formatter types and plugins.

### Template Data Flow
This diagram illustrates how raw input data is transformed into tokenized IDs through the interaction of the `Template` class and its internal formatters.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Messages["Raw Messages<br/>list[dict[str, str]]"]
        System["System Prompt<br/>Optional[str]"]
        Tools["Tool Definitions<br/>Optional[str]"]
    end
    
    subgraph "Code Entity Space: Template Core"
        Template["Template Class<br/>src/llamafactory/data/template.py:41"]
        Formatters["Formatters<br/>StringFormatter, FunctionFormatter, ToolFormatter"]
        MMPlugin["MM Plugin<br/>BasePlugin from mm_plugin"]
    end
    
    subgraph "Code Entity Space: Processing Pipeline"
        Encode["encode_oneturn()<br/>src/llamafactory/data/template.py:60"]
        Convert["_convert_elements_to_ids()<br/>src/llamafactory/data/template.py:113"]
        Apply["format_*.apply()<br/>src/llamafactory/data/formatter.py"]
    end
    
    subgraph "Output Space"
        TokenIDs["Token IDs<br/>list[int]"]
        StopTokens["Stop Token IDs<br/>list[int]"]
        JinjaTemplate["Jinja Template<br/>str"]
    end
    
    Messages --> Template
    System --> Template
    Tools --> Template
    Template --> Formatters
    Template --> MMPlugin
    Template --> Encode
    Encode --> Apply
    Apply --> Convert
    Convert --> TokenIDs
    Template --> StopTokens
    Template --> JinjaTemplate
```

**Sources:** [src/llamafactory/data/template.py:41-59](), [src/llamafactory/data/template.py:60-86](), [src/llamafactory/data/template.py:113-130](), [src/llamafactory/data/template.py:132-170]()

## Template Class Structure

The `Template` class serves as the foundation for all message formatting operations. It contains specialized formatters for different conversation roles and provides methods for encoding messages into token sequences.

### Core Template Components

```mermaid
graph LR
    subgraph "Template Dataclass [src/llamafactory/data/template.py:41]"
        Template["@dataclass Template"]
        
        subgraph "Role Formatters [src/llamafactory/data/formatter.py]"
            FormatUser["format_user: Formatter"]
            FormatAssistant["format_assistant: Formatter"]
            FormatSystem["format_system: Formatter"]
            FormatFunction["format_function: Formatter"]
            FormatObservation["format_observation: Formatter"]
            FormatTools["format_tools: Formatter"]
            FormatPrefix["format_prefix: Formatter"]
        end
        
        subgraph "Configuration"
            DefaultSystem["default_system: str"]
            StopWords["stop_words: list[str]"]
            ThoughtWords["thought_words: tuple[str, str]"]
            Flags["efficient_eos: bool<br/>replace_eos: bool<br/>replace_jinja_template: bool"]
        end
        
        subgraph "Plugins [src/llamafactory/data/mm_plugin.py]"
            MMPlugin["mm_plugin: BasePlugin"]
        end
    end
    
    Template --> FormatUser
    Template --> FormatAssistant
    Template --> FormatSystem
    Template --> FormatFunction
    Template --> FormatObservation
    Template --> FormatTools
    Template --> FormatPrefix
    Template --> DefaultSystem
    Template --> StopWords
    Template --> ThoughtWords
    Template --> Flags
    Template --> MMPlugin
```

**Sources:** [src/llamafactory/data/template.py:41-58]()

### Template Method Categories

| Method Category | Purpose | Key Methods |
|----------------|---------|-------------|
| **Encoding** | Convert messages to token IDs | `encode_oneturn()`, `encode_multiturn()` |
| **Token Management** | Handle special tokens | `get_stop_token_ids()`, `fix_special_tokens()` |
| **Tool Integration** | Extract and format tool calls | `extract_tool()` |
| **Reasoning Support** | Manage thinking/reasoning content | `add_thought()`, `remove_thought()`, `get_thought_word_ids()` |
| **Template Generation** | Generate external templates | `_get_jinja_template()`, `get_ollama_modelfile()` |

**Sources:** [src/llamafactory/data/template.py:60-326]()

## Message Processing Pipeline

The template system processes conversations through a structured pipeline that applies role-specific formatting and converts text to token IDs.

### Message Processing Flow
This flow describes the logic inside `_encode` which handles the sequence of message roles.

```mermaid
flowchart TD
    Start["Input Messages"] --> CheckFirst{"i == 0?"}
    
    CheckFirst -->|Yes| AddPrefix["Add format_prefix.apply()"]
    CheckFirst -->|No| CheckRole{"message['role']"}
    
    AddPrefix --> CheckSystem{"system or tools?"}
    CheckSystem -->|Yes| AddSystem["Add format_system.apply()<br/>with tools if present"]
    CheckSystem -->|No| CheckRole
    AddSystem --> CheckRole
    
    CheckRole -->|USER| FormatUser["format_user.apply()<br/>content, idx=str(i//2)"]
    CheckRole -->|ASSISTANT| FormatAssistant["format_assistant.apply()<br/>content"]
    CheckRole -->|OBSERVATION| FormatObservation["format_observation.apply()<br/>content"]
    CheckRole -->|FUNCTION| FormatFunction["format_function.apply()<br/>content, thought_words"]
    
    FormatUser --> ConvertToIDs["_convert_elements_to_ids()<br/>tokenizer, elements"]
    FormatAssistant --> ConvertToIDs
    FormatObservation --> ConvertToIDs
    FormatFunction --> ConvertToIDs
    
    ConvertToIDs --> AppendToEncoded["Append to encoded_messages"]
    AppendToEncoded --> MoreMessages{"More messages?"}
    MoreMessages -->|Yes| CheckFirst
    MoreMessages -->|No| ReturnEncoded["Return encoded_messages"]
```

**Sources:** [src/llamafactory/data/template.py:132-170](), [src/llamafactory/data/template.py:113-130]()

### Element to Token ID Conversion
The `_convert_elements_to_ids` method handles the conversion of formatted elements to token IDs:

| Element Type | Processing | Example |
|-------------|-----------|---------|
| **String** | `tokenizer.encode(elem, add_special_tokens=False)` | Regular text content |
| **Dict** | `tokenizer.convert_tokens_to_ids(elem.get("token"))` | Special tokens like `{"token": "special"}` |
| **Set** | Special token handling | `{"bos_token"}`, `{"eos_token"}` |

**Sources:** [src/llamafactory/data/template.py:113-130]()

## Model-Specific Templates

LlamaFactory supports numerous model families through specialized templates and a comprehensive model registry system.

### Template Registration System
Models are registered using `register_model_group`, which populates the global `SUPPORTED_MODELS` and `DEFAULT_TEMPLATE` dictionaries.

```mermaid
graph TB
    subgraph "Model Registration [src/llamafactory/extras/constants.py]"
        RegisterFunc["register_model_group()"]
        ModelsDict["models: dict[str, dict[DownloadSource, str]]"]
        TemplateParam["template: Optional[str]"]
        MultimodalFlag["multimodal: bool"]
    end
    
    subgraph "Constants Storage"
        SupportedModels["SUPPORTED_MODELS: OrderedDict"]
        DefaultTemplate["DEFAULT_TEMPLATE: defaultdict[str]"]
        MultimodalSupported["MULTIMODAL_SUPPORTED_MODELS: set"]
    end
    
    RegisterFunc --> ModelsDict
    RegisterFunc --> TemplateParam
    RegisterFunc --> MultimodalFlag
    RegisterFunc --> SupportedModels
    TemplateParam --> DefaultTemplate
    MultimodalFlag --> MultimodalSupported
```

**Sources:** [src/llamafactory/extras/constants.py:189-203](), [src/llamafactory/extras/constants.py:119](), [src/llamafactory/extras/constants.py:39](), [src/llamafactory/extras/constants.py:111]()

### Specialized Template Classes
The system includes specialized template classes for models with unique formatting requirements, such as those supporting chain-of-thought.

| Template Class | Purpose | Key Features |
|---------------|---------|--------------|
| **Template** | Base template class | Standard role formatting, tool support |
| **Llama2Template** | Llama 2 specific formatting | Custom system message handling |
| **ReasoningTemplate** | Chain-of-thought models | Thinking token management (e.g., `<think>`) |

**Sources:** [src/llamafactory/data/template.py:41](), [src/llamafactory/data/template.py:328](), [src/llamafactory/data/template.py:348]()

### Popular Model Templates
Notable built-in templates cover a wide range of model families:

*   **Llama3**: Uses the `<|start_header_id|>` and `<|eot_id|>` tags. [src/llamafactory/extras/constants.py:848]()
*   **Qwen**: Standard Qwen formatting, with **Qwen3** utilizing `ReasoningTemplate`. [src/llamafactory/extras/constants.py:1088](), [src/llamafactory/extras/constants.py:1143]()
*   **Gemma**: Support for Gemma 2 and the latest Gemma 3. [src/llamafactory/extras/constants.py:532](), [src/llamafactory/extras/constants.py:553]()
*   **Phi4**: Optimized for the Phi-4 model family. [src/llamafactory/extras/constants.py:1033]()

**Sources:** [src/llamafactory/extras/constants.py:205-1471]()

## Special Token Management

The template system provides comprehensive special token handling for model compatibility and proper tokenization.

### Token Management Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `fix_special_tokens()` | Add/replace EOS and pad tokens | [src/llamafactory/data/template.py:184-208]() |
| `get_stop_token_ids()` | Get all stop token IDs | [src/llamafactory/data/template.py:92-98]() |
| `_add_or_replace_eos_token()` | Manage EOS token updates | [src/llamafactory/data/template.py:172-182]() |

### Stop Token Processing
Stop tokens are derived from the template's `stop_words` and the tokenizer's default EOS token.

```mermaid
flowchart LR
    StopWords["self.stop_words"] --> ReplaceEOS{"self.replace_eos?"}
    ReplaceEOS -->|Yes| UseFirstStop["Use stop_words[0] as EOS"]
    ReplaceEOS -->|No| KeepEOS["Keep existing EOS"]
    
    UseFirstStop --> RemainingStops["Remaining stop_words"]
    KeepEOS --> AllStops["All stop_words"]
    
    RemainingStops --> AddSpecial["Add as additional_special_tokens"]
    AllStops --> AddSpecial
    
    AddSpecial --> TokenIDs["Convert to token IDs"]
    TokenIDs --> Return["Return stop token ID list"]
```

**Sources:** [src/llamafactory/data/template.py:184-208](), [src/llamafactory/data/template.py:92-98]()

## Template Parsing and Discovery

The system includes automatic template detection and parsing capabilities for models with existing chat templates.

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `parse_template()` | Parse existing chat templates | Automatic role detection, slot extraction [src/llamafactory/data/template.py:382]() |
| `get_template_and_fix_tokenizer()` | Get template and configure tokenizer | Selection logic and special token setup [src/llamafactory/data/template.py:441]() |

**Sources:** [src/llamafactory/data/template.py:382-439](), [src/llamafactory/data/template.py:441-477]()

---

# Page: Multimodal Data Processing

# Multimodal Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/data/collator.py](src/llamafactory/data/collator.py)
- [src/llamafactory/data/mm_plugin.py](src/llamafactory/data/mm_plugin.py)
- [src/llamafactory/model/model_utils/visual.py](src/llamafactory/model/model_utils/visual.py)
- [tests/data/test_mm_plugin.py](tests/data/test_mm_plugin.py)
- [tests/data/test_moss_vl_plugin.py](tests/data/test_moss_vl_plugin.py)
- [tests/data/test_template.py](tests/data/test_template.py)
- [tests/model/model_utils/test_visual.py](tests/model/model_utils/test_visual.py)

</details>



This document describes how LLaMA Factory processes multimodal data (images, videos, and audio) for Vision-Language Models (VLMs) and Multimodal Language Models. The multimodal processing system handles model-specific requirements through a plugin architecture that transforms raw multimodal inputs into model-compatible tensors.

For information about dataset formats and registration, see [Dataset Configuration](). For the template system that integrates with multimodal plugins, see [Template System](). For how processed data is collated into batches, see [Data Collators]().

## System Overview

The multimodal processing system consists of three main stages:

1.  **Message Processing**: Transform user messages containing multimodal placeholders into model-specific formats.
2.  **Token ID Processing**: Adjust token sequences after tokenization to accommodate multimodal tokens (e.g., inserting padding tokens or BOS/EOS markers).
3.  **Multimodal Input Preparation**: Convert raw images/videos/audio into tensors compatible with each specific VLM architecture (e.g., `pixel_values`, `image_grid_thw`).

### Data Flow Diagram

The following diagram bridges the Natural Language Space (placeholders) to the Code Entity Space (`mm_plugin` methods).

```mermaid
graph TB
    subgraph "Natural Language Space"
        Messages["Messages with<br/>Placeholders<br/>&lt;image&gt;, &lt;video&gt;, &lt;audio&gt;"]
        RawImages["Raw Image Files<br/>PIL.Image objects"]
        RawVideos["Raw Video Files<br/>Frame sequences"]
        RawAudios["Raw Audio Files<br/>NumPy arrays"]
    end
    
    subgraph "Code Entity Space: mm_plugin system"
        PluginSelect["get_mm_plugin() factory"]
        ProcessMsg["BasePlugin.process_messages()"]
        ProcessTokens["BasePlugin.process_token_ids()"]
        GetMMInputs["BasePlugin.get_mm_inputs()"]
    end
    
    subgraph "Internal Helpers"
        Regularize["_regularize_images()<br/>_regularize_videos()<br/>_regularize_audios()"]
        GetInputs["_get_mm_inputs()"]
        Validate["_validate_input()<br/>_validate_messages()"]
    end
    
    subgraph "Output Tensors"
        TokenizedMsg["Tokenized input_ids<br/>with MM tokens"]
        MMTensors["pixel_values<br/>image_grid_thw<br/>feature_attention_mask"]
        TokenMetadata["token_type_ids<br/>cross_attention_mask<br/>aspect_ratio_ids"]
    end
    
    Messages --> ProcessMsg
    RawImages --> Regularize
    RawVideos --> Regularize
    RawAudios --> Regularize
    
    PluginSelect --> ProcessMsg
    PluginSelect --> ProcessTokens
    PluginSelect --> GetMMInputs
    
    ProcessMsg --> Validate
    ProcessMsg --> TokenizedMsg
    
    ProcessTokens --> TokenizedMsg
    
    Regularize --> GetInputs
    GetInputs --> GetMMInputs
    GetMMInputs --> MMTensors
    GetMMInputs --> TokenMetadata
    
    Validate -.-> ProcessMsg
```

**Sources**: [src/llamafactory/data/mm_plugin.py:140-447](), [src/llamafactory/data/template.py:40-56]()

## Multimodal Placeholders

LLaMA Factory uses standard placeholders to indicate multimodal content positions in text:

| Placeholder | Modality | Constant Reference | Default Value |
| :--- | :--- | :--- | :--- |
| `IMAGE_PLACEHOLDER` | Images | `IMAGE_PLACEHOLDER` | `<image>` |
| `VIDEO_PLACEHOLDER` | Videos | `VIDEO_PLACEHOLDER` | `<video>` |
| `AUDIO_PLACEHOLDER` | Audio | `AUDIO_PLACEHOLDER` | `<audio>` |

**Sources**: [src/llamafactory/extras/constants.py:25-26](), [src/llamafactory/extras/constants.py:53](), [src/llamafactory/extras/constants.py:92]()

## MMPlugin Architecture

The system uses a mixin-based plugin architecture. `MMPluginMixin` provides utility methods for input regularization and validation, while `BasePlugin` defines the core interface.

### BasePlugin Interface
*   `process_messages`: Replaces generic placeholders with model-specific token strings [src/llamafactory/data/mm_plugin.py:451-488]().
*   `process_token_ids`: Modifies the token sequence after the tokenizer has run (e.g., prepending image tokens for PaliGemma) [src/llamafactory/data/mm_plugin.py:941-953]().
*   `get_mm_inputs`: Orchestrates the creation of multimodal tensors using the model's `processor` [src/llamafactory/data/mm_plugin.py:408-447]().

### Plugin Hierarchy

```mermaid
classDiagram
    class MMPluginMixin {
        +image_token: str
        +video_token: str
        +audio_token: str
        +_regularize_images()
        +_regularize_videos()
        +_regularize_audios()
        +_get_mm_inputs()
    }
    
    class BasePlugin {
        +process_messages()
        +process_token_ids()
        +get_mm_inputs()
    }
    
    class Gemma3Plugin {
        +process_messages()
        +get_mm_inputs()
    }
    
    class Qwen2OmniPlugin {
        +process_messages()
    }

    class MllamaPlugin {
        +process_messages()
        +get_mm_inputs()
    }

    class MossVLPlugin {
        +process_messages()
    }
    
    MMPluginMixin <|-- BasePlugin
    BasePlugin <|-- Gemma3Plugin
    BasePlugin <|-- Qwen2OmniPlugin
    BasePlugin <|-- MllamaPlugin
    BasePlugin <|-- MossVLPlugin
```

**Sources**: [src/llamafactory/data/mm_plugin.py:140-1177]()

## Input Regularization

Before being passed to the `transformers` processors, raw data is "regularized" to ensure consistency.

### Image Regularization
Handled by `_regularize_images`. It opens images, resizes them if they exceed `image_max_pixels` or fall below `image_min_pixels` (maintaining aspect ratio), and converts them to RGB [src/llamafactory/data/mm_plugin.py:216-233]().

### Video Regularization
Handled by `_regularize_videos`. It supports both file paths and lists of images. For video files, it uses `PyAV` to sample frames based on `video_fps` and `video_maxlen` via `_get_video_sample_indices` [src/llamafactory/data/mm_plugin.py:235-275]().

### Audio Regularization
Handled by `_regularize_audios`. It loads audio using `torchaudio` and resamples to the target `audio_sampling_rate` required by the model [src/llamafactory/data/mm_plugin.py:277-304]().

**Sources**: [src/llamafactory/data/mm_plugin.py:216-304]()

## Per-Model Implementations

### Gemma3 & Gemma3n
The `Gemma3Plugin` handles the `boi_token` (Begin-of-Image) and can optionally expand multimodal tokens into full sequences [src/llamafactory/data/mm_plugin.py:451-488](). It also computes `token_type_ids` to distinguish between image and text tokens for loss calculation [src/llamafactory/data/mm_plugin.py:107-122]().

### Qwen2-Omni
The `Qwen2OmniPlugin` supports both vision and audio modalities. It wraps the multimodal token sequences with specific BOS/EOS tokens (e.g., `<|vision_bos|>` and `<|vision_eos|>`) [src/llamafactory/data/mm_plugin.py:955-1000]().

### MOSS-VL
The `MossVLPlugin` implements a specific expansion for video frames, inserting timestamps between frames using `<|time_start|>` and `<|time_end|>` tokens [src/llamafactory/data/mm_plugin.py:1002-1053]().

### Mllama (Llama 3.2 Vision)
`MllamaPlugin` generates complex `cross_attention_mask` tensors by mapping image tokens to their corresponding tiles in the vision features [src/llamafactory/data/mm_plugin.py:857-892]().

**Sources**: [src/llamafactory/data/mm_plugin.py:449-1139]()

## MultiModalDataCollator Integration

The `MultiModalDataCollatorForSeq2Seq` is responsible for aggregating these processed inputs into batches during training.

### Position ID Handling (mRoPE)
For models like `Qwen2-VL` or `Qwen2.5-VL`, the collator calls `_compute_rope_position_ids` to generate 3D position IDs required for Multimodal Rotary Position Embeddings (mRoPE) [src/llamafactory/data/collator.py:162-183]().

### Sequence Slicing
When using sequence packing, `_slice_mm_inputs_for_sample` extracts the correct subset of multimodal tensors (like `image_grid_thw`) for each individual sequence within a packed batch [src/llamafactory/data/collator.py:43-90]().

```mermaid
graph LR
    subgraph "Collator Pipeline"
        Features["Features List"]
        SuperCall["super().__call__()<br/>(Padding/Stacking)"]
        MMPluginCall["mm_plugin.get_mm_inputs()"]
        RoPE["_compute_rope_position_ids()"]
    end
    
    Features --> SuperCall
    Features --> MMPluginCall
    SuperCall --> RoPE
    MMPluginCall --> RoPE
    RoPE --> FinalBatch["Final Batch Dict"]
```

**Sources**: [src/llamafactory/data/collator.py:43-241]()

## Composite Models and Projectors

Multimodal models are often "composite," consisting of a vision tower, a language model, and a projector. `CompositeModel` in `src/llamafactory/model/model_utils/visual.py` defines these mappings to allow LLaMA Factory to handle frozen modules or LoRA targeting correctly.

*   `get_projectors`: Dynamically retrieves the multimodal projector modules from the model [src/llamafactory/model/model_utils/visual.py:47-62]().
*   `autocast_projector_dtype`: A utility to cast projector outputs to the compute dtype, which is essential when fine-tuning quantized VLMs [src/llamafactory/model/model_utils/visual.py:139-160]().

**Sources**: [src/llamafactory/model/model_utils/visual.py:39-160]()

---

# Page: Data Formatters and Converters

# Data Formatters and Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/api/chat.py](src/llamafactory/api/chat.py)
- [src/llamafactory/api/protocol.py](src/llamafactory/api/protocol.py)
- [src/llamafactory/data/converter.py](src/llamafactory/data/converter.py)
- [src/llamafactory/data/formatter.py](src/llamafactory/data/formatter.py)
- [src/llamafactory/data/tool_utils.py](src/llamafactory/data/tool_utils.py)
- [src/llamafactory/v1/plugins/data_plugins/converter.py](src/llamafactory/v1/plugins/data_plugins/converter.py)
- [src/llamafactory/v1/plugins/trainer_plugins/batching.py](src/llamafactory/v1/plugins/trainer_plugins/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/utils/constants.py](src/llamafactory/v1/utils/constants.py)
- [src/llamafactory/v1/utils/types.py](src/llamafactory/v1/utils/types.py)
- [tests/data/test_formatter.py](tests/data/test_formatter.py)
- [tests_v1/core/utils/test_batching.py](tests_v1/core/utils/test_batching.py)
- [tests_v1/plugins/data_plugins/test_converter.py](tests_v1/plugins/data_plugins/test_converter.py)

</details>



## Purpose and Scope

The Data Formatters and Converters system provides standardization layers in the LLaMA Factory data pipeline:

1.  **Formatters**: Transform message content and tool calls into model-specific formats by manipulating template slots.
2.  **Converters (v0)**: Standardize diverse dataset formats (Alpaca, ShareGPT, OpenAI) into a unified internal representation for the legacy engine.
3.  **DataConverterPlugin (v1)**: A new plugin-based system for the v1 engine that converts raw samples into a strictly typed `Sample` hierarchy (`SFTSample`, `DPOSample`).

These components bridge the gap between raw dataset schemas and the tokenized inputs required by different training stages.

## Architecture Overview

The system consists of three primary subsystems that operate at different stages of the data pipeline:

### Overall System Architecture

```mermaid
graph TB
    subgraph "v1 Data Plugin Layer"
        RawV1["Raw Sample (dict)"]
        DCP["DataConverterPlugin (BasePlugin)"]
        AC["alpaca_converter"]
        SC["sharegpt_converter"]
        PC["pair_converter"]
        Samples["Sample Hierarchy<br/>(SFTSample, DPOSample)"]
    end

    subgraph "Message Formatting Layer"
        Template["Template"]
        Formatter["Formatter (ABC)"]
        EmptyFormatter["EmptyFormatter"]
        StringFormatter["StringFormatter"]
        FunctionFormatter["FunctionFormatter"]
        ToolFormatter["ToolFormatter"]
        SLOTS["SLOTS (template slots)"]
    end
    
    subgraph "Tool Utils Layer"
        ToolUtils["ToolUtils (ABC)"]
        DefaultToolUtils["DefaultToolUtils"]
        GLM4ToolUtils["GLM4ToolUtils"]
        Llama3ToolUtils["Llama3ToolUtils"]
        QwenToolUtils["QwenToolUtils"]
        TOOLS["TOOLS (registry)"]
    end
    
    RawV1 --> DCP
    DCP --> AC
    DCP --> SC
    DCP --> PC
    AC --> Samples
    SC --> Samples
    PC --> Samples
    
    Samples --> Template
    Template --> Formatter
    Formatter --> EmptyFormatter
    Formatter --> StringFormatter
    Formatter --> FunctionFormatter
    Formatter --> ToolFormatter
    
    FunctionFormatter --> ToolUtils
    ToolFormatter --> ToolUtils
    TOOLS --> ToolUtils
    
    style Samples fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SLOTS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Processing Flow**: In the v1 engine, raw samples are converted to the `Sample` type by `DataConverterPlugin` functions. These samples are processed by the `Template` system, which uses `Formatter` subclasses to generate `SLOTS`. Formatters that handle tool calls delegate to `ToolUtils` implementations.

Sources: [src/llamafactory/v1/plugins/data_plugins/converter.py:126-130](), [src/llamafactory/data/formatter.py:27-145](), [src/llamafactory/data/tool_utils.py:124-148]()

## v1 DataConverterPlugin System

The v1 engine introduces a plugin-based conversion system to handle the mapping from raw dataset columns to the internal `Sample` type.

### Sample Type Hierarchy

The v1 engine uses a strictly defined `TypedDict` hierarchy for internal data representation:

*   **`Message`**: Represents a single turn with `role`, `content` (list of `Content` blocks), and `loss_weight` [src/llamafactory/v1/utils/types.py:88-95]().
*   **`Content`**: A block within a message, supporting `text`, `reasoning`, `tool_call`, `image_url`, `video_url`, and `audio_url` [src/llamafactory/v1/utils/types.py:81-86]().
*   **`SFTSample`**: Standard SFT sample containing a list of `Message` objects and optional `tools` [src/llamafactory/v1/utils/types.py:97-106]().
*   **`DPOSample`**: Pairwise sample containing `chosen_messages` and `rejected_messages` [src/llamafactory/v1/utils/types.py:108-118]().
*   **`Sample`**: A Union of `SFTSample` and `DPOSample` [src/llamafactory/v1/utils/types.py:121-121]().

### Converter Implementations

#### alpaca_converter
Converts Alpaca-style samples (instruction, input, output). It reconstructs the prompt by concatenating instruction and input and handles multimodal tags via `_to_content_blocks` [src/llamafactory/v1/plugins/data_plugins/converter.py:133-169]().

#### sharegpt_converter
Converts ShareGPT-style conversational data. It maps roles (e.g., `human` -> `user`, `gpt` -> `assistant`) and handles complex structures like `function_call` and `observation` [src/llamafactory/v1/plugins/data_plugins/converter.py:172-205]().

#### pair_converter
Handles pairwise datasets for DPO/ORPO training. It processes both `chosen` and `rejected` message lists, ensuring shared media files are correctly referenced in both branches [src/llamafactory/v1/plugins/data_plugins/converter.py:240-279]().

### Multimodal Processing
The v1 converters use `_build_media_iters` to create iterators for media paths (images, videos, audios) [src/llamafactory/v1/plugins/data_plugins/converter.py:89-91](). The `_to_content_blocks` function then scans text for placeholders (e.g., `<image>`) and interleaves them with the text as `Content` blocks [src/llamafactory/v1/plugins/data_plugins/converter.py:94-115]().

Sources: [src/llamafactory/v1/plugins/data_plugins/converter.py:70-125](), [src/llamafactory/v1/utils/types.py:81-121]()

## Formatter Classes

### Base Formatter Interface

The `Formatter` abstract base class defines the interface for manipulating template slots:

```python
@dataclass
class Formatter(ABC):
    slots: SLOTS = field(default_factory=list)
    tool_format: str | None = None
    
    @abstractmethod
    def apply(self, **kwargs) -> SLOTS: ...
```

| Method | Purpose |
|--------|---------|
| `apply(**kwargs)` | Forms a list of `SLOTS` (strings, dicts, or sets) according to inputs [src/llamafactory/data/formatter.py:32-34](). |
| `extract(content)` | Extracts function calls from a response message if using tools [src/llamafactory/data/formatter.py:36-41](). |

Sources: [src/llamafactory/data/formatter.py:26-43]()

### Formatter Implementations

*   **`EmptyFormatter`**: Returns slots unchanged. Validates that no placeholders exist in the slots [src/llamafactory/data/formatter.py:45-58]().
*   **`StringFormatter`**: Performs `{{placeholder}}` replacement in slot strings using the provided `kwargs` [src/llamafactory/data/formatter.py:61-88]().
*   **`FunctionFormatter`**: Extends `StringFormatter` to handle tool calls. It parses JSON function calls and delegates to `ToolUtils.function_formatter` to generate the model-specific assistant message [src/llamafactory/data/formatter.py:91-141]().
*   **`ToolFormatter`**: Formats the system message describing available tools by delegating to `ToolUtils.tool_formatter` [src/llamafactory/data/formatter.py:144-160]().

Sources: [src/llamafactory/data/formatter.py:45-160]()

## Tool Utilities System

The `ToolUtils` system provides model-specific formatting for tool definitions and function calls.

### Tool Utils Registry

The system maintains a registry of implementations for different model families:

| Registry Key | Class | Format Style |
|--------------|-------|--------------|
| `default` | `DefaultToolUtils` | Action/Action Input blocks [src/llamafactory/data/tool_utils.py:149-177](). |
| `llama3` | `Llama3ToolUtils` | JSON objects with `name` and `parameters` [src/llamafactory/data/tool_utils.py:218-253](). |
| `qwen` | `QwenToolUtils` | XML-wrapped JSON objects [src/llamafactory/data/tool_utils.py:290-332](). |
| `glm4` | `GLM4ToolUtils` | Newline-separated name and arguments [src/llamafactory/data/tool_utils.py:180-215](). |

### Entity Mapping Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        ToolDesc["Tool Descriptions"]
        CallReq["Function Call Request"]
        ModelResp["Model Tool Response"]
    end

    subgraph "Code Entity Space"
        TU["ToolUtils (ABC)"]
        TF["tool_formatter()"]
        FF["function_formatter()"]
        TE["tool_extractor()"]
        FC["FunctionCall (NamedTuple)"]
    end

    ToolDesc -- "formatted by" --> TF
    CallReq -- "structured as" --> FC
    FC -- "formatted by" --> FF
    ModelResp -- "parsed by" --> TE
    TU -- "defines" --> TF
    TU -- "defines" --> FF
    TU -- "defines" --> TE
```

Sources: [src/llamafactory/data/tool_utils.py:26-29](), [src/llamafactory/data/tool_utils.py:124-148]()

## v1 Batching and Data Flow

In the v1 engine, the `BatchingPlugin` family manages how samples are grouped into micro-batches after conversion.

*   **`PaddingFreeBatcher`**: Packs multiple samples into a single contiguous sequence without padding [src/llamafactory/v1/plugins/trainer_plugins/batching.py:162-204]().
*   **`DynamicBatcher`**: Groups samples into micro-batches based on a token budget (`cutoff_len * micro_batch_size`), minimizing padding [src/llamafactory/v1/plugins/trainer_plugins/batching.py:207-247]().

Sources: [src/llamafactory/v1/plugins/trainer_plugins/batching.py:30-247]()

---

# Page: Data Collators

# Data Collators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/data/collator.py](src/llamafactory/data/collator.py)
- [src/llamafactory/data/mm_plugin.py](src/llamafactory/data/mm_plugin.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/model/model_utils/visual.py](src/llamafactory/model/model_utils/visual.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/data/test_mm_plugin.py](tests/data/test_mm_plugin.py)
- [tests/data/test_template.py](tests/data/test_template.py)
- [tests/version.txt](tests/version.txt)

</details>



This document describes the data collator system in LLaMA Factory, which handles batching, padding, and final preparation of training examples before they are fed to models. Data collators transform individual processed examples into batched tensors, with specialized support for multimodal inputs (images, videos, audio) and different training paradigms (SFT, RM, DPO, KTO).

For information about the preceding data processing stages, see [Data Formatters and Converters](#5.5). For information about how templates and multimodal plugins prepare individual examples, see [Template System](#5.3) and [Multimodal Data Processing](#5.4).

## Overview

Data collators serve as the final stage of the data pipeline, receiving tokenized examples with labels and producing batched PyTorch tensors ready for model consumption. They extend the base `DataCollatorForSeq2Seq` from Transformers and add support for:

- **Multimodal inputs**: Processing and batching images, videos, and audio.
- **Training stage-specific formats**: Different collators for SFT, pairwise (RM/DPO), and KTO data.
- **Model-specific features**: Position IDs for M-RoPE models, 4D attention masks for packed sequences, and cross-attention masks for decoder-only VLMs.
- **Special token handling**: Token type IDs for certain models like PaliGemma and Gemma3.

**Collator Class Hierarchy**

```mermaid
graph TB
    DataCollatorForSeq2Seq["DataCollatorForSeq2Seq<br/>(transformers.DataCollatorForSeq2Seq)"]
    MultiModal["MultiModalDataCollatorForSeq2Seq<br/>(src/llamafactory/data/collator.py:137)"]
    SFT4D["SFTDataCollatorWith4DAttentionMask<br/>(src/llamafactory/data/collator.py:244)"]
    Pairwise["PairwiseDataCollatorWithPadding<br/>(src/llamafactory/data/collator.py:264)"]
    KTO["KTODataCollatorWithPadding<br/>(src/llamafactory/data/collator.py:290)"]
    
    DataCollatorForSeq2Seq --> MultiModal
    MultiModal --> SFT4D
    MultiModal --> Pairwise
    MultiModal --> KTO
```

Sources: [src/llamafactory/data/collator.py:137-332]()

## MultiModalDataCollatorForSeq2Seq

The base multimodal collator handles standard sequence-to-sequence data with optional multimodal inputs. It processes images, videos, and audio through the multimodal plugin system and integrates model-specific tensor computations.

### Core Responsibilities

| Responsibility | Description |
|---|---|
| **Multimodal batching** | Collects images/videos/audios from features and processes them through `mm_plugin.get_mm_inputs()` [src/llamafactory/data/collator.py:168-177](). |
| **Fake input handling** | Adds dummy multimodal inputs in distributed training (Zero3/FSDP) to prevent process hanging [src/llamafactory/data/collator.py:123-166](). |
| **Token type IDs** | Generates token type IDs for PaliGemma and Gemma3 models [src/llamafactory/data/collator.py:179-183](). |
| **Position IDs** | Computes 3D position IDs for M-RoPE models (Qwen2-VL, Qwen2.5-Omni, etc.) via `get_rope_func` [src/llamafactory/data/collator.py:185-226](). |
| **Padding & tensors** | Pads sequences to max length and converts to PyTorch tensors using the superclass [src/llamafactory/data/collator.py:184](). |

**Collator Data Flow**

```mermaid
graph LR
    Features["List[dict]<br/>input_ids, labels,<br/>images, videos, audios"]
    ExtractMM["Extract Multimodal Data<br/>(src/llamafactory/data/collator.py:108)"]
    FakeInputs["Add Fake Inputs<br/>(Zero3/FSDP workaround)"]
    MMPlugin["mm_plugin.get_mm_inputs()<br/>(src/llamafactory/data/mm_plugin.py:306)"]
    TokenTypeIds["Generate token_type_ids<br/>(src/llamafactory/data/mm_plugin.py:90)"]
    SuperCall["DataCollatorForSeq2Seq.__call__()"]
    RopeIndex["Compute position_ids<br/>(src/llamafactory/data/collator.py:185)"]
    FinalBatch["Final Batch<br/>input_ids, labels,<br/>pixel_values, etc."]
    
    Features --> ExtractMM
    ExtractMM --> FakeInputs
    FakeInputs --> MMPlugin
    MMPlugin --> TokenTypeIds
    TokenTypeIds --> SuperCall
    SuperCall --> RopeIndex
    RopeIndex --> FinalBatch
```

Sources: [src/llamafactory/data/collator.py:84-242](), [src/llamafactory/data/mm_plugin.py:90-122]()

### Fake Input Handling for Distributed Training

In Zero3 or FSDP mode, if a batch has no images or audios, the collator adds dummy multimodal inputs to the first sample to prevent the process from hanging during collective communication operations. This ensures all processes have consistent tensor shapes [src/llamafactory/data/collator.py:123-166]().

The fake inputs are appended to the first feature's `input_ids`, `attention_mask`, and `labels`, with corresponding masking using `IGNORE_INDEX` to ensure they do not contribute to the loss [src/llamafactory/data/collator.py:159-166]().

Sources: [src/llamafactory/data/collator.py:123-166]()

### Model-Specific Tensor Computation

Different models require specialized tensors beyond standard `input_ids` and `attention_mask`:

| Model Type | Required Tensors | Computation |
|---|---|---|
| **Qwen2-VL / Qwen3-VL** | `position_ids` (3D), `rope_deltas` | `model.get_rope_index()` with `image_grid_thw` [src/llamafactory/data/collator.py:185-226](). |
| **Qwen2.5-Omni** | `position_ids` (3D), `audio_seqlens` | `model.get_rope_index()` with audio attention mask [src/llamafactory/data/collator.py:192-200](). |
| **PaliGemma** | `token_type_ids` | `_get_paligemma_token_type_ids` [src/llamafactory/data/mm_plugin.py:90-104](). |
| **Gemma3** | `token_type_ids` | `_get_gemma3_token_type_ids` [src/llamafactory/data/mm_plugin.py:107-122](). |
| **Mllama** | `cross_attention_mask` | `convert_sparse_cross_attention_mask_to_dense` [src/llamafactory/data/collator.py:230-234](). |

Sources: [src/llamafactory/data/collator.py:185-240](), [src/llamafactory/data/mm_plugin.py:90-122]()

## SFTDataCollatorWith4DAttentionMask

This collator extends the base multimodal collator to support 4D attention masks for packed training sequences. Packed training places multiple examples in a single sequence, and 4D attention masks ensure tokens only attend within their respective examples.

### 4D Attention Mask Generation

The `prepare_4d_attention_mask()` function converts a 2D attention mask with indices to a 4D causal attention mask [src/llamafactory/data/collator.py:93-133]().

**Input**: `[[1, 1, 2, 2, 2, 0]]` (sequence indices, 0 = padding)
**Output**: `[batch_size, 1, seq_len, seq_len]` where tokens only attend to others with the same sequence index and in a causal (lower-triangular) fashion [src/llamafactory/data/collator.py:100-118]().

```mermaid
graph TB
    Input2D["2D Attention Mask<br/>[batch_size, seq_len]"]
    NonPadMask["non_padding_mask<br/>(indices != 0)"]
    Indices["indices (4D)<br/>[bsz, 1, 1, seq_len]"]
    IndicesT["indices_t (4D)<br/>[bsz, 1, seq_len, 1]"]
    TrilMask["Lower triangular mask<br/>(torch.tril)"]
    Compare["(indices == indices_t) &<br/>non_padding_mask & tril_mask"]
    Invert["Where True: 0.0<br/>Where False: min_dtype"]
    Output4D["4D Attention Mask<br/>(src/llamafactory/data/collator.py:93)"]
    
    Input2D --> NonPadMask
    Input2D --> Indices
    Input2D --> IndicesT
    Indices --> Compare
    IndicesT --> Compare
    NonPadMask --> Compare
    TrilMask --> Compare
    Compare --> Invert
    Invert --> Output4D
```

Sources: [src/llamafactory/data/collator.py:93-133]()

## PairwiseDataCollatorWithPadding

This collator handles pairwise preference data used in Reward Modeling (RM) and preference-based algorithms like DPO, ORPO, and SimPO. Each example contains both a chosen response and a rejected response [src/llamafactory/data/collator.py:264-288]().

### Data Structure Transformation

The collator transforms features containing separate chosen/rejected sequences into a concatenated batch where the first half contains chosen examples and the second half contains rejected examples [src/llamafactory/data/collator.py:270-282]().

**Pairwise Collator Flow**

```mermaid
graph LR
    InputFeatures["Input Features<br/>(n examples)"]
    LoopChosen["Extract Chosen Data:<br/>chosen_input_ids → input_ids"]
    LoopRejected["Extract Rejected Data:<br/>rejected_input_ids → input_ids"]
    ConcatFeatures["Concatenated Features<br/>(2n examples)"]
    BaseCall["MultiModalDataCollatorForSeq2Seq.__call__()"]
    OutputBatch["Output Batch<br/>(src/llamafactory/data/collator.py:288)"]
    
    InputFeatures --> LoopChosen
    InputFeatures --> LoopRejected
    LoopChosen --> ConcatFeatures
    LoopRejected --> ConcatFeatures
    ConcatFeatures --> BaseCall
    BaseCall --> OutputBatch
```

Sources: [src/llamafactory/data/collator.py:264-288]()

## KTODataCollatorWithPadding

The KTO (Kahneman-Tversky Optimization) collator handles a different format where each example has a target response and a KL-divergence reference sequence. Examples also have binary tags indicating whether they are positive or negative examples [src/llamafactory/data/collator.py:290-332]().

### Data Structure

The collator splits features into target features and KL features, calls the base collator for both, and then merges them. It specifically handles multimodal inputs by duplicating them for both the target and KL parts of the batch [src/llamafactory/data/collator.py:302-317]().

**KTO Collator Flow**

```mermaid
graph TB
    InputFeatures["Input Features<br/>(n examples)"]
    SplitData["Split into:<br/>- target_features<br/>- kl_features"]
    
    subgraph "Target Processing"
        TargetCall["super().__call__(target_features)"]
    end
    
    subgraph "KL Processing"
        KLCall["super().__call__(kl_features)"]
    end
    
    MergeBatch["Merge Batches:<br/>kl_batch → kl_input_ids,<br/>kto_tags → kto_tags"]
    
    OutputBatch["Final KTO Batch<br/>(src/llamafactory/data/collator.py:332)"]
    
    InputFeatures --> SplitData
    SplitData --> TargetCall
    SplitData --> KLCall
    TargetCall --> MergeBatch
    KLCall --> MergeBatch
    MergeBatch --> OutputBatch
```

Sources: [src/llamafactory/data/collator.py:290-332]()

## Multimodal Plugin Integration

All collators rely on the template's multimodal plugin to process images, videos, and audios. The `mm_plugin.get_mm_inputs()` method is called with batch-level data and returns model-specific tensors such as `pixel_values`, `image_grid_thw`, and `video_grid_thw` [src/llamafactory/data/collator.py:168-177]().

**Common Multimodal Outputs**:

| Output Tensor | Models | Description |
|---|---|---|
| `pixel_values` | InternVL2, LLaVA, PaliGemma | Image pixel tensors. |
| `image_grid_thw` | Qwen2-VL, Qwen2.5-VL | Grid dimensions for vision features. |
| `video_grid_thw` | Qwen2-VL, Qwen3-VL | Grid dimensions for video features. |
| `feature_attention_mask` | Qwen2.5-Omni, Gemma3 | Attention mask for audio/vision features. |

Sources: [src/llamafactory/data/collator.py:168-177](), [src/llamafactory/data/mm_plugin.py:306-390]()

---

# Page: Model Management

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

# Page: Model Loading

# Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



## Purpose and Scope

This document describes the model loading system in LLaMA Factory, which handles loading pretrained models, tokenizers, and processors from various sources. It covers the core loading mechanisms, multi-hub support, and model initialization options driven by `ModelArguments`.

For information about model patching and configuration after loading, see [Model Patching and Configuration](#6.2). For adapter initialization (LoRA, QLoRA, etc.), see [Adapter System](#6.3). For the model registry and supported models, see [Model Registry and Constants](#6.4).

---

## Overview of Model Loading Flow

The model loading process consists of three main stages: loading the tokenizer/processor, loading the model configuration, and loading the model weights. The system supports multiple model sources and provides extensive configuration options.

### High-Level Loading Pipeline

```mermaid
graph TD
    Args["ModelArguments<br/>FinetuningArguments"] --> GetInitKwargs["_get_init_kwargs()<br/>Prepare loading parameters"]
    GetInitKwargs --> TryDownload["try_download_model_from_other_hub()<br/>Resolve model path"]
    
    TryDownload --> LoadTok["load_tokenizer()<br/>Load tokenizer + processor"]
    TryDownload --> LoadConf["load_config()<br/>Load PretrainedConfig"]
    
    LoadTok --> PatchTok["patch_tokenizer()<br/>Add tokens, fix padding"]
    LoadTok --> LoadProc["AutoProcessor.from_pretrained()<br/>Load processor"]
    LoadProc --> PatchProc["patch_processor()<br/>Set multimodal params"]
    
    LoadConf --> PatchConf["patch_config()<br/>Configure attention, RoPE, etc."]
    PatchConf --> LoadModel["load_model()<br/>Load PreTrainedModel"]
    
    LoadModel --> CheckUnsloth{use_unsloth?}
    CheckUnsloth -->|Yes| UnslothModel["load_unsloth_pretrained_model()<br/>Unsloth-optimized model"]
    CheckUnsloth -->|No| CheckMoD{mixture_of_depths?}
    
    CheckMoD -->|load| MoDLoad["load_mod_pretrained_model()"]
    CheckMoD -->|convert| MoDConvert["convert_pretrained_model_to_mod()"]
    CheckMoD -->|None| AutoLoad["AutoModelFor***.from_pretrained()<br/>Standard HF loading"]
    
    UnslothModel --> PatchModel["patch_model()<br/>Fix generation, resize vocab"]
    MoDLoad --> PatchModel
    MoDConvert --> PatchModel
    AutoLoad --> PatchModel
    
    PatchModel --> InitAdapter["init_adapter()<br/>Initialize LoRA/full tuning"]
    InitAdapter --> FinalModel["PreTrainedModel<br/>Ready for training/inference"]
```

**Sources:** [src/llamafactory/model/loader.py:131-226](), [src/llamafactory/model/loader.py:56-68]()

---

## Model Sources and Hub Support

LLaMA Factory supports loading models from three different model hubs: Hugging Face Hub (default), ModelScope, and OpenMind Hub. The hub selection is controlled by environment variables and `ModelArguments`.

### Multi-Hub Architecture

```mermaid
graph TB
    ModelArgs["ModelArguments<br/>model_name_or_path<br/>hf_hub_token"]
    EnvVars["Environment Variables<br/>USE_MODELSCOPE_HUB<br/>USE_OPENMIND_HUB"]
    
    ModelArgs --> TryDownload["try_download_model_from_other_hub()"]
    EnvVars --> TryDownload
    
    TryDownload --> CheckSource{Determine Source}
    
    CheckSource -->|"Default"| HFHub["Hugging Face Hub<br/>huggingface.co"]
    CheckSource -->|"USE_MODELSCOPE_HUB"| MSHub["ModelScope Hub<br/>modelscope.cn"]
    CheckSource -->|"USE_OPENMIND_HUB"| OMHub["OpenMind Hub<br/>modelers.cn"]
    
    HFHub --> ResolvedPath["Resolved model path"]
    MSHub --> ResolvedPath
    OMHub --> ResolvedPath
    
    ResolvedPath --> LoadTokenizer["AutoTokenizer.from_pretrained()"]
    ResolvedPath --> LoadConfig["AutoConfig.from_pretrained()"]
    ResolvedPath --> LoadModel["AutoModel.from_pretrained()"]
```

**Implementation Details:**
The function `try_download_model_from_other_hub` in `misc.py` checks for `USE_MODELSCOPE_HUB` or `USE_OPENMIND_HUB` environment variables. If enabled, it attempts to download the model using `modelscope` or `openmind_hub` libraries respectively before falling back to the local path or Hugging Face.

**Sources:** [src/llamafactory/extras/misc.py:209-232](), [src/llamafactory/model/loader.py:62-62](), [src/llamafactory/__init__.py:20-26]()

---

## Tokenizer Loading

The tokenizer loading process handles both standard text tokenizers and multimodal processors. The system attempts to load a fast tokenizer first, then falls back to a slow tokenizer if needed.

### Tokenizer Loading Implementation

```mermaid
graph TD
    LoadTokenizer["load_tokenizer(model_args)"] --> GetInitKwargs["_get_init_kwargs()<br/>trust_remote_code, cache_dir,<br/>revision, token"]
    
    GetInitKwargs --> TryFast["AutoTokenizer.from_pretrained()<br/>use_fast=model_args.use_fast_tokenizer<br/>padding_side='right'"]
    
    TryFast --> FastSuccess{Success?}
    FastSuccess -->|Yes| PatchTokenizer
    FastSuccess -->|No| TrySlow["AutoTokenizer.from_pretrained()<br/>use_fast=NOT use_fast_tokenizer"]
    
    TrySlow --> SlowSuccess{Success?}
    SlowSuccess -->|Yes| PatchTokenizer["patch_tokenizer()<br/>Fix padding, add tokens"]
    SlowSuccess -->|No| RaiseError["raise OSError<br/>'Failed to load tokenizer'"]
    
    PatchTokenizer --> TryProcessor["AutoProcessor.from_pretrained()<br/>Load multimodal processor"]
    
    TryProcessor --> ProcSuccess{Success?}
    ProcSuccess -->|Yes| CheckProcType{Is Processor?}
    ProcSuccess -->|No| LogWarning["logger.info_rank0()<br/>'Failed to load processor'"]
    
    CheckProcType -->|Yes| PatchProcessor["patch_processor()<br/>Set multimodal params"]
    CheckProcType -->|No| DropProcessor["processor = None<br/>Log: 'Not instance of Processor'"]
    
    PatchProcessor --> ReturnModule["TokenizerModule:<br/>tokenizer, processor"]
    LogWarning --> ReturnModule
    DropProcessor --> ReturnModule
```

**Key Functions:**

- **`load_tokenizer()`** [src/llamafactory/model/loader.py:71-122]() - Main entry point for loading tokenizers and processors.
- **`patch_tokenizer()`** [src/llamafactory/model/patcher.py:228-261]() - Handles vocabulary resizing, adding special tokens, and fixing padding side.
- **`patch_processor()`** [src/llamafactory/model/patcher.py:264-284]() - Configures multimodal processing parameters like `image_resolution` or `video_fps`.

**Sources:** [src/llamafactory/model/loader.py:71-122](), [src/llamafactory/model/patcher.py:228-284]()

---

## Configuration Loading

The configuration loading stage retrieves the model's `PretrainedConfig`. LLaMA Factory uses `AutoConfig` to ensure compatibility with a wide range of architectures.

### Configuration Loading Process

```mermaid
graph LR
    LoadConfig["load_config(model_args)"] --> GetInit["_get_init_kwargs()"]
    GetInit --> AutoConfig["AutoConfig.from_pretrained()<br/>model_name_or_path"]
    AutoConfig --> Config["PretrainedConfig<br/>model_type, hidden_size,<br/>num_layers, etc."]
```

**Sources:** [src/llamafactory/model/loader.py:125-129]()

---

## Model Loading

The model loading stage instantiates the actual neural network. LLaMA Factory supports specialized loaders for optimized training (Unsloth) and specialized architectures (MoD, Qwen Omni).

### Model Type Selection

The system automatically selects the appropriate `AutoModel` class based on the model configuration and `ModelArguments`:

```mermaid
graph TD
    LoadModel["load_model()"] --> CheckUnsloth{use_unsloth &&<br/>is_trainable?}
    
    CheckUnsloth -->|Yes| UnslothLoad["load_unsloth_pretrained_model() or<br/>load_unsloth_peft_model()"]
    CheckUnsloth -->|No| CheckMoD{mixture_of_depths?}
    
    CheckMoD -->|"load"| LoadMoD["load_mod_pretrained_model()"]
    CheckMoD -->|"convert"| ConvertMoD["Standard load +<br/>convert_pretrained_model_to_mod()"]
    CheckMoD -->|None| SelectAutoClass["Select AutoModel class"]
    
    SelectAutoClass --> CheckConfigType{Check config mapping}
    
    CheckConfigType -->|"ImageTextToText"| AutoImageText["AutoModelForImageTextToText"]
    CheckConfigType -->|"Seq2SeqLM"| AutoSeq2Seq["AutoModelForSeq2SeqLM"]
    CheckConfigType -->|"TextToWaveform"| AutoWaveform["AutoModelForTextToWaveform<br/>(Qwen Omni)"]
    CheckConfigType -->|"Default"| AutoCausalLM["AutoModelForCausalLM"]
    
    AutoImageText --> FromPretrained["AutoModel.from_pretrained()"]
    AutoSeq2Seq --> FromPretrained
    AutoWaveform --> FromPretrained
    AutoCausalLM --> FromPretrained
    
    FromPretrained --> CheckOmni{Is Qwen Omni?}
    CheckOmni -->|Yes| ExtractThinker["model = model.thinker"]
    CheckOmni -->|No| PatchModel["patch_model()"]
```

**Model Type Mapping:**

| Config Type | AutoModel Class | Use Case |
|-------------|----------------|----------|
| ImageTextToText | `AutoModelForImageTextToText` | Vision-language models (e.g., LLaVA, Qwen2-VL) |
| Seq2SeqLM | `AutoModelForSeq2SeqLM` | Encoder-decoder or specific audio-text models |
| TextToWaveform | `AutoModelForTextToWaveform` | Qwen Omni audio generation models |
| Default | `AutoModelForCausalLM` | Standard causal language models (Llama, Qwen, etc.) |

**Sources:** [src/llamafactory/model/loader.py:131-178](), [src/llamafactory/model/model_utils/unsloth.py:40-100](), [src/llamafactory/model/model_utils/mod.py:44-93]()

---

## Initialization Arguments

The `_get_init_kwargs()` function prepares common arguments used across tokenizer, config, and model loading.

### Initialization Argument Flow

```mermaid
graph TD
    ModelArgs["ModelArguments"] --> GetInitKwargs["_get_init_kwargs()"]
    
    GetInitKwargs --> SkipCheck["skip_check_imports()"]
    SkipCheck --> TryDownload["try_download_model_from_other_hub()"]
    
    TryDownload --> BuildDict["Build init_kwargs dict"]
    
    BuildDict --> InitKwargs["init_kwargs:<br/>- trust_remote_code<br/>- cache_dir<br/>- revision<br/>- token"]
```

**Key Parameters in `ModelArguments`:**

| Parameter | Field | Purpose |
|-----------|--------|---------|
| `trust_remote_code` | `trust_remote_code` | Allow executing custom model code from the hub |
| `cache_dir` | `cache_dir` | Directory for cached downloads |
| `revision` | `model_revision` | Specific model version (branch/tag) |
| `token` | `hf_hub_token` | Authentication token for private models |

**Sources:** [src/llamafactory/model/loader.py:56-68](), [src/llamafactory/hparams/model_args.py:35-108]()

---

## Special Loading Modes

### Unsloth Integration
Unsloth provides optimized kernels for faster LoRA training. LLaMA Factory integrates this via `load_unsloth_pretrained_model` and `load_unsloth_peft_model`.

**Sources:** [src/llamafactory/model/loader.py:145-150](), [src/llamafactory/model/model_utils/unsloth.py:40-100]()

### Mixture-of-Depths (MoD)
MoD allows for sparse computation by routing tokens. The loader supports either loading a pre-converted MoD model (`mixture_of_depths="load"`) or converting a dense model on-the-fly (`mixture_of_depths="convert"`).

**Sources:** [src/llamafactory/model/loader.py:156-176](), [src/llamafactory/model/model_utils/mod.py:44-93]()

### Liger Kernel
Liger kernels provide memory-efficient and fast implementations of RMSNorm, RoPE, and CrossEntropy. This is applied globally via `apply_liger_kernel` during model loading.

**Sources:** [src/llamafactory/model/loader.py:142-142](), [src/llamafactory/model/model_utils/liger_kernel.py:27-58]()

---

## Post-Loading Steps

After the model is loaded, several post-processing steps prepare it for training or inference:

### Post-Loading Pipeline

```mermaid
graph TD
    LoadedModel["Loaded PreTrainedModel"] --> PatchModel["patch_model()"]
    
    PatchModel --> RegisterAuto["register_autoclass()"]
    
    RegisterAuto --> InitAdapter["init_adapter()"]
    
    InitAdapter --> CheckValueHead{add_valuehead?}
    CheckValueHead -->|Yes| WrapValueHead["AutoModelForCausalLMWithValueHead"]
    CheckValueHead -->|No| CheckTrainable{is_trainable?}
    
    WrapValueHead --> PatchValueHead["patch_valuehead_model()"]
    PatchValueHead --> LoadVHeadParams["load_valuehead_params()"]
    
    CheckTrainable -->|Yes| SetTrain["model.train()"]
    CheckTrainable -->|No| FreezeParams["model.requires_grad_(False)<br/>model.eval()"]
    
    SetTrain --> CountParams["count_parameters()"]
    FreezeParams --> CountParams
```

**Key Operations:**
- **`patch_model`**: Configures attention implementation (FlashAttention-2/SDPA), MoE router settings, and RoPE scaling. [src/llamafactory/model/patcher.py:154-212]()
- **`init_adapter`**: Initializes PEFT adapters (LoRA, etc.) or handles full-parameter fine-tuning setup. [src/llamafactory/model/adapter.py:283-328]()
- **`count_parameters`**: Calculates and logs the number of trainable vs. total parameters. [src/llamafactory/extras/misc.py:117-141]()

**Sources:** [src/llamafactory/model/loader.py:178-225](), [src/llamafactory/model/patcher.py:154-212](), [src/llamafactory/model/adapter.py:283-328]()

---

# Page: Model Patching and Configuration

# Model Patching and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/accelerate/fsdp2_config_qwen35_moe.yaml](examples/accelerate/fsdp2_config_qwen35_moe.yaml)
- [examples/ascend/qwen3_5moe_lora_sft_fsdp2.yaml](examples/ascend/qwen3_5moe_lora_sft_fsdp2.yaml)
- [requirements/triton_ascend.txt](requirements/triton_ascend.txt)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/rope.py](src/llamafactory/model/model_utils/rope.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/third_party/triton/chunk_delta_h.py](src/llamafactory/third_party/triton/chunk_delta_h.py)
- [src/llamafactory/third_party/triton/chunk_gated_delta_rule.py](src/llamafactory/third_party/triton/chunk_gated_delta_rule.py)
- [src/llamafactory/third_party/triton/chunk_o.py](src/llamafactory/third_party/triton/chunk_o.py)
- [src/llamafactory/third_party/triton/chunk_scaled_dot_kkt.py](src/llamafactory/third_party/triton/chunk_scaled_dot_kkt.py)
- [src/llamafactory/third_party/triton/cumsum.py](src/llamafactory/third_party/triton/cumsum.py)

</details>



This document covers LlamaFactory's model patching system, which modifies models after loading to enable specific features, optimizations, and hardware compatibility. The patching system operates on three levels: configuration patching (before model instantiation), model patching (after instantiation), and component patching (tokenizer/processor modifications).

## Patching Pipeline Overview

The model patching system consists of four main functions in `src/llamafactory/model/patcher.py`, called in sequence during model initialization.

**Patching Pipeline Flow**

```mermaid
graph TB
    LoadTokenizer["load_tokenizer()"] --> PatchTokenizer["patch_tokenizer()"]
    LoadProcessor["load_processor()"] --> PatchProcessor["patch_processor()"]
    
    LoadConfig["Load config"] --> PatchConfig["patch_config()"]
    PatchConfig --> LoadModel["Load model from_pretrained()"]
    LoadModel --> PatchModel["patch_model()"]
    
    PatchTokenizer --> PatchConfig
    PatchProcessor --> PatchConfig
    
    PatchModel --> InitAdapter["init_adapter()"]
    
    subgraph "patch_config()"
        ConfigureAttn["configure_attn_implementation()"]
        ConfigureRope["configure_rope()"]
        ConfigureLongLora["configure_longlora()"]
        ConfigureQuant["configure_quantization()"]
        ConfigureMoE["configure_moe()"]
        ConfigureVisual["configure_visual_model()"]
        ConfigurePacking["configure_packing()"]
        ConfigureKVCache["configure_kv_cache()"]
    end
    
    subgraph "patch_model()"
        FixGenConfig["Fix generation_config"]
        PrepareValueHead["prepare_valuehead_model()"]
        ResizeEmbedding["resize_embedding_layer()"]
        PrepareTraining["prepare_model_for_training()"]
        AutocastProjector["autocast_projector_dtype()"]
        AddZ3Module["add_z3_leaf_module()"]
        ApplyLiger["apply_liger_kernel()"]
        PrintAttnImpl["print_attn_implementation()"]
    end
```

**Sources:** [src/llamafactory/model/patcher.py:50-251]()

## Tokenizer and Processor Patching

### Tokenizer Modifications

The `patch_tokenizer()` function in [src/llamafactory/model/patcher.py:50-72]() modifies the tokenizer to fix padding methods, extend max lengths, and add custom tokens. When tokens are added, the system sets `model_args.resize_vocab = True` to ensure embedding layers are resized.

### Processor Configuration

The `patch_processor()` function in [src/llamafactory/model/patcher.py:74-90]() configures multimodal processors (images, video, audio) using parameters defined in `ModelArguments` [src/llamafactory/hparams/model_args.py:236-279]().

## Configuration Patching

The `patch_config()` function modifies the model configuration before instantiation.

### Attention Implementation Configuration

The `configure_attn_implementation()` function selects the optimal attention mechanism. It supports `eager`, `sdpa`, `flash_attention_2`, and the newly added `FlashAttention-3` for specific models like `gpt_oss` [src/llamafactory/model/model_utils/attention.py:34-44]().

**Attention Selection Logic**

| Hardware/Model | Requested Type | Implementation Applied |
|:---|:---|:---|
| GPT-OSS | Any | `vllm-flash-attn3` |
| Gemma-2 | AUTO/FA2 | `flash_attention_2` (required for soft-capping) |
| NPU (Ascend) | FA2 | `flash_attention_2` (via NPU kernels) |
| General | SDPA | `sdpa` (requires torch>=2.1.1) |

**Sources:** [src/llamafactory/model/model_utils/attention.py:31-103]()

### Mixture-of-Experts (MoE) Configuration

The `configure_moe()` function manages router settings for MoE models during training.

*   **Router Logits**: For models like `mixtral`, `dbrx`, or `qwen2_moe`, `output_router_logits` is set to `True` to enable auxiliary loss calculation [src/llamafactory/model/model_utils/moe.py:167-180]().
*   **Auxiliary Loss**: The `router_aux_loss_coef` is applied from `model_args.moe_aux_loss_coef` [src/llamafactory/model/model_utils/moe.py:199-204]().

**Sources:** [src/llamafactory/model/model_utils/moe.py:160-204]()

### RoPE Scaling

`configure_rope()` handles context window extension by scaling Rotary Positional Embeddings.

*   **Scaling Types**: Supports `linear`, `dynamic`, `yarn`, and `llama3` [src/llamafactory/model/model_utils/rope.py:67-81]().
*   **Factor Calculation**: If `model_max_length` exceeds the model's native `max_position_embeddings`, a scaling factor is automatically calculated [src/llamafactory/model/model_utils/rope.py:63-72]().

**Sources:** [src/llamafactory/model/model_utils/rope.py:35-85]()

## Model Patching

The `patch_model()` function applies optimizations and structural changes to the instantiated model object.

### Liger Kernel Application

`apply_liger_kernel()` replaces standard Transformers layers with high-performance Triton kernels from the Liger-Kernel library to reduce memory usage and increase throughput.

*   **Supported Models**: Gemma, GLM, Llama, Mistral, Mixtral, Qwen2/3, and others [src/llamafactory/model/model_utils/liger_kernel.py:41-87]().
*   **Fused Layers**: Applies fused linear cross-entropy and RMSNorm kernels where supported [src/llamafactory/model/model_utils/liger_kernel.py:97-110]().

**Sources:** [src/llamafactory/model/model_utils/liger_kernel.py:31-112]()

### DeepSpeed ZeRO-3 Leaf Modules

To optimize MoE training under DeepSpeed ZeRO-3, the `add_z3_leaf_module()` function identifies MoE blocks that should not be partitioned across GPUs. This prevents excessive communication overhead for the sparse expert layers.

**MoE Leaf Module Mapping**

| Model Type | Leaf Module Class / Name |
|:---|:---|
| `mixtral` | `MixtralSparseMoeBlock` |
| `deepseek_v3` | `"DeepseekV3MoE"` |
| `qwen3_moe` | `Qwen3MoeSparseMoeBlock` |
| `jamba` | `JambaSparseMoeBlock` |

**Sources:** [src/llamafactory/model/model_utils/moe.py:43-158]()

### Quantization Configuration

The `configure_quantization()` function handles three paths:
1.  **PTQ**: Loading pre-quantized models (GPTQ, AWQ, AQLM).
2.  **AutoGPTQ Export**: Preparing a model for quantization during export using a calibration dataset [src/llamafactory/model/model_utils/quantization.py:132-165]().
3.  **On-the-fly**: Applying BitsAndBytes (4/8-bit) or EETQ during model loading [src/llamafactory/model/model_utils/quantization.py:167-185]().

**Sources:** [src/llamafactory/model/model_utils/quantization.py:82-185]()

## Code Entity Association

The following diagram bridges the configuration arguments to the specific patching logic applied in the codebase.

**Logic Association Diagram**

```mermaid
graph LR
    subgraph "ModelArguments (hparams)"
        FA["flash_attn"]
        MOE["moe_aux_loss_coef"]
        ROPE["rope_scaling"]
        LIGER["enable_liger_kernel"]
    end

    subgraph "Patcher Logic (model_utils)"
        FA --> |"calls"| conf_attn["attention.py: configure_attn_implementation"]
        MOE --> |"calls"| conf_moe["moe.py: configure_moe"]
        ROPE --> |"calls"| conf_rope["rope.py: configure_rope"]
        LIGER --> |"calls"| app_liger["liger_kernel.py: apply_liger_kernel"]
    end

    subgraph "Applied Effects"
        conf_attn --> AT["config._attn_implementation"]
        conf_moe --> RL["config.output_router_logits"]
        conf_rope --> RS["config.rope_scaling"]
        app_liger --> LK["Monkey-patch model layers"]
    end
```

**Sources:** [src/llamafactory/model/patcher.py:92-251](), [src/llamafactory/hparams/model_args.py:1-279]()

---

# Page: Adapter System

# Adapter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/llama_pro.py](scripts/llama_pro.py)
- [scripts/loftq_init.py](scripts/loftq_init.py)
- [scripts/pissa_init.py](scripts/pissa_init.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/train/test_utils.py](src/llamafactory/train/test_utils.py)
- [tests/model/model_utils/test_attention.py](tests/model/model_utils/test_attention.py)
- [tests/model/test_base.py](tests/model/test_base.py)
- [tests/model/test_freeze.py](tests/model/test_freeze.py)
- [tests/model/test_full.py](tests/model/test_full.py)
- [tests/model/test_lora.py](tests/model/test_lora.py)
- [tests/model/test_pissa.py](tests/model/test_pissa.py)

</details>



The Adapter System provides flexible parameter-efficient fine-tuning (PEFT) methods for large language models. It supports multiple training approaches including full-parameter fine-tuning, freeze-tuning (partial parameter training), LoRA/QLoRA, DoRA, PiSSA, and OFT/QOFT. The system handles adapter initialization, loading, merging, and manages compatibility with quantization methods via the PEFT library.

## Overview of Adapter Methods

LLaMA Factory supports several primary adapter methods, each with different trade-offs between training efficiency and model capacity:

| Method | Description | Trainable Parameters | Memory Efficiency | Quantization Support |
|--------|-------------|---------------------|-------------------|---------------------|
| **Full** | Fine-tune all model parameters | 100% | Low | No |
| **Freeze** | Fine-tune specific layers/modules | Configurable (5-50%) | Medium | No |
| **LoRA** | Low-rank decomposition adapters | Low (~1-5%) | High | Yes (QLoRA) |
| **OFT** | Orthogonal fine-tuning adapters | Low (~1-5%) | High | Yes (QOFT) |
| **DoRA** | Weight-decomposed LoRA | Low (~1-5%) | High | Limited (BNB only) |
| **PiSSA** | Principal singular value adaptation | Low (~1-5%) | High | No (init only) |

Sources: [src/llamafactory/model/adapter.py:1-329]()

## Adapter Initialization Architecture

The initialization process routes model arguments to specific setup functions based on the selected `finetuning_type`.

```mermaid
graph TB
    subgraph "Entry Point"
        InitAdapter["init_adapter()<br/>src/llamafactory/model/adapter.py:283-328"]
    end
    
    subgraph "Configuration Inputs"
        ModelArgs["ModelArguments<br/>adapter_name_or_path<br/>quantization_bit<br/>use_unsloth"]
        FinetuningArgs["FinetuningArguments<br/>finetuning_type<br/>lora_rank<br/>pissa_init<br/>use_dora"]
        IsTrainable["is_trainable: bool"]
    end
    
    subgraph "Routing Logic"
        CheckType{"finetuning_type"}
    end
    
    subgraph "Implementation Functions"
        FullTuning["_setup_full_tuning()<br/>adapter.py:38-55"]
        FreezeTuning["_setup_freeze_tuning()<br/>adapter.py:57-139"]
        LoraTuning["_setup_lora_tuning()<br/>adapter.py:141-281"]
    end
    
    subgraph "PEFT & Utils"
        FindLinear["find_all_linear_modules()<br/>model_utils/misc.py"]
        PatchVisual["patch_target_modules()<br/>model_utils/visual.py"]
        Unsloth["get_unsloth_peft_model()<br/>model_utils/unsloth.py"]
    end
    
    InitAdapter --> CheckType
    ModelArgs --> InitAdapter
    FinetuningArgs --> InitAdapter
    
    CheckType -->|"full"| FullTuning
    CheckType -->|"freeze"| FreezeTuning
    CheckType -->|"lora"| LoraTuning
    CheckType -->|"oft"| LoraTuning
    
    LoraTuning --> FindLinear
    LoraTuning --> PatchVisual
    LoraTuning --> Unsloth
```

**Initialization Flow**: `init_adapter()` serves as the orchestrator at [src/llamafactory/model/adapter.py:283-328](). It determines the tuning strategy and ensures that trainable parameters are cast to the correct precision (usually `float32`) for stability, unless specific optimizations like `pure_bf16` or `BAdam` are active [src/llamafactory/model/adapter.py:303-316]().

Sources: [src/llamafactory/model/adapter.py:283-328](), [src/llamafactory/model/adapter.py:303-316]()

## Freeze-Tuning Implementation

Freeze-tuning selectively trains specific layers or modules while keeping the rest of the model frozen.

```mermaid
graph TB
    subgraph "Layer Selection Logic"
        CheckPro{"use_llama_pro?"}
        LlamaPro["LLaMA-Pro Stride:<br/>stride = num_layers // trainable_layers<br/>adapter.py:87-88"]
        LastN["Last N Layers:<br/>range(num_layers - N, num_layers)<br/>adapter.py:89-90"]
        FirstN["First N Layers:<br/>range(N)<br/>adapter.py:91-92"]
    end
    
    subgraph "Module Discovery"
        ScanParams["Scan model.named_parameters()"]
        HiddenMod["Identify hidden modules<br/>(via .0. or .1. patterns)<br/>adapter.py:97-100"]
    end
    
    subgraph "Execution"
        ApplyGrad["Set requires_grad=True<br/>for matched modules<br/>adapter.py:130-136"]
    end
    
    CheckPro -->|Yes| LlamaPro
    CheckPro -->|No| LastN
    LlamaPro --> ScanParams
    LastN --> ScanParams
    ScanParams --> HiddenMod
    HiddenMod --> ApplyGrad
```

**Freeze-Tuning Details**: The system supports the **LLaMA-Pro** strategy, which selects layers based on a calculated stride to support block expansion [src/llamafactory/model/adapter.py:80-88](). It also allows targeting specific non-hidden modules (like `lm_head`) via `freeze_extra_modules` [src/llamafactory/model/adapter.py:115-123]().

Sources: [src/llamafactory/model/adapter.py:57-139]()

## LoRA and OFT Adapters

LLaMA Factory uses the PEFT library to apply Low-Rank Adaptation (LoRA) and Orthogonal Fine-Tuning (OFT).

### Target Module Selection
If `lora_target` is set to `all`, the system uses `find_all_linear_modules()` to automatically identify all applicable `nn.Linear` layers in the model, excluding heads and multimodal projectors [src/llamafactory/model/model_utils/misc.py:28-52]().

### Configuration Parameters
The system configures `LoraConfig` or `OFTConfig` based on user hparams:
- **LoRA**: Uses `lora_rank`, `lora_alpha`, `lora_dropout`, `use_rslora`, and `use_dora` [src/llamafactory/model/adapter.py:229-242]().
- **OFT**: Uses `oft_rank`, `oft_block_size`, and `module_dropout` [src/llamafactory/model/adapter.py:243-246]().

### PiSSA Initialization
PiSSA initializes LoRA weights using Singular Value Decomposition (SVD).
- **Initialization**: Set `pissa_init=True`. The system sets `init_lora_weights` to `"pissa"` or `"pissa_niter_N"` in the `LoraConfig` [src/llamafactory/model/adapter.py:254-260]().
- **Conversion**: The `PissaConvertCallback` can convert PiSSA adapters back to standard LoRA format after training by merging and re-initializing, ensuring compatibility with standard inference engines [src/llamafactory/train/callbacks.py:112-143]().

Sources: [src/llamafactory/model/adapter.py:141-281](), [src/llamafactory/model/model_utils/misc.py:28-52](), [src/llamafactory/train/callbacks.py:112-143]()

## Adapter State Management

### Loading and Merging
The system can load multiple adapters and merge them into the base model to reduce inference latency.

```mermaid
graph TB
    subgraph "Loading Flow"
        CheckMerge{"is_mergeable?"}
        
        Split["Split adapters into<br/>'to_merge' and 'to_resume'"]
        
        MergeLoop["For each in to_merge:<br/>PeftModel.from_pretrained()<br/>model.merge_and_unload()"]
        
        Resume["Load to_resume for training:<br/>PeftModel.from_pretrained(<br/>is_trainable=True)"]
    end
    
    CheckMerge -->|adapter.py:158-170| Split
    Split --> MergeLoop
    MergeLoop --> Resume
```

**Merge Constraints**: Merging is disabled for quantized models, DeepSpeed ZeRO-3, KTransformers, and Unsloth to maintain stability [src/llamafactory/model/adapter.py:158-174]().

### LoRA+ Integration
LoRA+ improves training by using different learning rates for the A and B matrices. The `_create_loraplus_optimizer` function groups parameters into `lora_a`, `lora_b`, and `lora_embedding` groups, applying the `loraplus_lr_ratio` to the B matrix groups [src/llamafactory/train/trainer_utils.py:367-404]().

Sources: [src/llamafactory/model/adapter.py:157-198](), [src/llamafactory/train/trainer_utils.py:367-404]()

## Quantization and QLoRA

The adapter system is tightly integrated with quantization backends like `bitsandbytes` (BNB), `HQQ`, and `EETQ`.

- **QLoRA**: When `quantization_bit` is set, the base model is loaded in low precision, and LoRA adapters are applied on top.
- **Constraints**: Quantized models only accept a single adapter and do not support `create_new_adapter` or `pissa_init` during the standard training flow [src/llamafactory/model/adapter.py:296-301]().
- **DoRA Compatibility**: DoRA is supported with BNB quantization but is incompatible with PTQ methods like GPTQ or AWQ [src/llamafactory/model/adapter.py:212-216]().

Sources: [src/llamafactory/model/adapter.py:296-301](), [src/llamafactory/model/model_utils/quantization.py:82-174]()

---

# Page: Model Registry and Constants

# Model Registry and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)

</details>



## Purpose and Scope

This document describes the model registry system and constants defined in [src/llamafactory/extras/constants.py](). The model registry maintains a comprehensive catalog of supported models with their download sources, default templates, and multimodal capabilities. This system enables LLaMA Factory to dynamically support diverse model architectures from different hubs (Hugging Face, ModelScope, OpenMind) without requiring hard-coded model-specific logic throughout the codebase.

For information about how templates are used during data processing, see **Section 5.3: Template System**. For model loading that uses these registries, see **Section 6.1: Model Loading**.

---

## Model Registry Architecture

### Registry Data Structures

The model registry system consists of three primary data structures that work together to catalog supported models:

```mermaid
graph TB
    subgraph "Registry_Data_Structures"
        SUPPORTED_MODELS["SUPPORTED_MODELS [OrderedDict]"]
        DEFAULT_TEMPLATE["DEFAULT_TEMPLATE [defaultdict]"]
        MULTIMODAL_SUPPORTED_MODELS["MULTIMODAL_SUPPORTED_MODELS [set]"]
    end
    
    subgraph "Model_Entry_Structure"
        ModelName["Model Name (e.g., 'Llama-3-8B-Instruct')"]
        DownloadSources["Download Sources (dict[DownloadSource, str])"]
        HF["DownloadSource.DEFAULT ('meta-llama/...')"]
        MS["DownloadSource.MODELSCOPE ('LLM-Research/...')"]
        OM["DownloadSource.OPENMIND ('meta-llama/...')"]
    end
    
    subgraph "Template_Mapping"
        TemplateName["Template Name (e.g., 'llama3')"]
        TemplateCondition["Auto-assigned if:<br/>- Name contains '-Chat'/'-Instruct'/'-Distill'/'-Thinking'<br/>- Model is multimodal"]
    end
    
    ModelName --> SUPPORTED_MODELS
    DownloadSources --> SUPPORTED_MODELS
    HF --> DownloadSources
    MS --> DownloadSources
    OM --> DownloadSources
    
    ModelName --> DEFAULT_TEMPLATE
    TemplateName --> DEFAULT_TEMPLATE
    TemplateCondition --> DEFAULT_TEMPLATE
    
    ModelName --> MULTIMODAL_SUPPORTED_MODELS
```

**Sources:** [src/llamafactory/extras/constants.py:119](), [src/llamafactory/extras/constants.py:39](), [src/llamafactory/extras/constants.py:111]()

### DownloadSource Enumeration

The `DownloadSource` enum defines the supported model hub sources:

| Enum Value | String Value | Description |
|------------|--------------|-------------|
| `DEFAULT` | `"hf"` | Hugging Face Hub (primary source) |
| `MODELSCOPE` | `"ms"` | ModelScope Hub (China-based mirror) |
| `OPENMIND` | `"om"` | OpenMind Hub (alternative source) |

**Sources:** [src/llamafactory/extras/constants.py:161-165]()

---

## Model Registration Process

### The register_model_group Function

All models are registered through the `register_model_group` function, which atomically adds a group of related models to all relevant registries:

```mermaid
graph TB
    InputModels["Input: models dict"]
    InputTemplate["Input: template (optional)"]
    InputMultimodal["Input: multimodal flag"]
    
    RegisterFunc["register_model_group()<br/>[src/llamafactory/extras/constants.py:189]"]
    
    IterateModels["For each (name, path) in models:"]
    
    AddToSupported["SUPPORTED_MODELS[name] = path"]
    
    CheckTemplate{"Should assign template?"}
    TemplateCondition["Conditions:<br/>1. template is not None<br/>2. name contains suffix OR multimodal<br/>Suffixes: '-Chat', '-Distill',<br/>'-Instruct', '-Thinking'"]
    AddToTemplate["DEFAULT_TEMPLATE[name] = template"]
    
    CheckMultimodal{"multimodal == True?"}
    AddToMultimodal["MULTIMODAL_SUPPORTED_MODELS.add(name)"]
    
    Complete["Registration Complete"]
    
    InputModels --> RegisterFunc
    InputTemplate --> RegisterFunc
    InputMultimodal --> RegisterFunc
    
    RegisterFunc --> IterateModels
    IterateModels --> AddToSupported
    AddToSupported --> CheckTemplate
    
    CheckTemplate -->|Yes| TemplateCondition
    TemplateCondition --> AddToTemplate
    AddToTemplate --> CheckMultimodal
    
    CheckTemplate -->|No| CheckMultimodal
    
    CheckMultimodal -->|Yes| AddToMultimodal
    AddToMultimodal --> Complete
    CheckMultimodal -->|No| Complete
```

**Sources:** [src/llamafactory/extras/constants.py:189-203]()

---

## System Constants

### Core Model Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `IGNORE_INDEX` | `-100` | Token index to ignore during loss calculation. |
| `LAYERNORM_NAMES` | `{"norm", "ln"}` | Modules to be cast to float32 during mixed-precision training. |
| `METHODS` | `["full", "freeze", "lora", "oft"]` | Supported fine-tuning strategies. |
| `PEFT_METHODS` | `{"lora", "oft"}` | Methods that utilize the PEFT library. |
| `CHECKPOINT_NAMES` | `set` | Recognized file names for model/adapter weights (e.g., `model.safetensors`). |

**Sources:** [src/llamafactory/extras/constants.py:50](), [src/llamafactory/extras/constants.py:54](), [src/llamafactory/extras/constants.py:93](), [src/llamafactory/extras/constants.py:113](), [src/llamafactory/extras/constants.py:26-33]()

### Specialized Model Registries

LLaMA Factory maintains specific sets to control behavioral patches for different model architectures:

| Registry Constant | Purpose |
|-------------------|---------|
| `MCA_SUPPORTED_MODELS` | Models supporting Multi-head Control Adapter training. |
| `MEGATRON_BRIDGE_SUPPORTED_MODELS` | Models compatible with the Megatron-LM bridge for distributed training. |
| `MROPE_MODELS` | Models requiring Multimodal Rotary Position Embeddings (mRoPE). |
| `MOD_SUPPORTED_MODELS` | Models compatible with Mixture-of-Depths (MoD). |
| `SUPPORTED_CLASS_FOR_S2ATTN` | Models supporting Shifted Sparse Attention (LongLoRA). |

**Sources:** [src/llamafactory/extras/constants.py:58-74](), [src/llamafactory/extras/constants.py:78-91](), [src/llamafactory/extras/constants.py:97-109](), [src/llamafactory/extras/constants.py:95](), [src/llamafactory/extras/constants.py:136]()

### Multimodal Placeholders

These constants define the strings used to represent non-text modalities in instruction data:

| Constant | Default | Env Var Override |
|----------|---------|------------------|
| `IMAGE_PLACEHOLDER` | `"<image>"` | `IMAGE_PLACEHOLDER` |
| `VIDEO_PLACEHOLDER` | `"<video>"` | `VIDEO_PLACEHOLDER` |
| `AUDIO_PLACEHOLDER` | `"<audio>"` | `AUDIO_PLACEHOLDER` |

**Sources:** [src/llamafactory/extras/constants.py:52](), [src/llamafactory/extras/constants.py:140](), [src/llamafactory/extras/constants.py:24]()

---

## Enums for Model Control

### EngineName
Defines the supported inference backends used by `ChatModel` and the API server.
- `HF`: `"huggingface"`
- `VLLM`: `"vllm"`
- `SGLANG`: `"sglang"`

**Sources:** [src/llamafactory/extras/constants.py:155-158]()

### QuantizationMethod
Standardizes quantization types across the codebase, borrowed from Transformers.
- `BNB`: `"bnb"` (BitsAndBytes)
- `GPTQ`: `"gptq"`
- `AWQ`: `"awq"`
- `AQLM`: `"aqlm"`
- `EETQ`: `"eetq"`
- `FP8`: `"fp8"`

**Sources:** [src/llamafactory/extras/constants.py:168-180]()

### AttentionFunction
Controls the attention implementation used during model loading in `configure_attn_implementation`.
- `AUTO`: `"auto"`
- `DISABLED`: `"disabled"` (Eager)
- `SDPA`: `"sdpa"` (PyTorch SDPA)
- `FA2`: `"fa2"` (FlashAttention-2)
- `FA3`: `"fa3"` (FlashAttention-3)

**Sources:** [src/llamafactory/extras/constants.py:147-152](), [src/llamafactory/model/model_utils/attention.py:31-102]()

---

## Architecture Integration

The constants in `constants.py` serve as the source of truth for the model management layer. The following diagram illustrates how these entities interact during the model loading lifecycle.

```mermaid
sequenceDiagram
    participant Arg as ModelArguments
    participant Const as constants.py
    participant Loader as loader.py
    participant Patcher as patcher.py

    Arg->>Const: Look up model path in SUPPORTED_MODELS
    Const-->>Arg: Return HF/MS/OM path
    Arg->>Loader: Request load_model()
    Loader->>Const: Check MROPE_MODELS / MULTIMODAL_SUPPORTED_MODELS
    Loader->>Patcher: apply_patch()
    Patcher->>Const: Check AttentionFunction / QuantizationMethod
    Patcher->>Patcher: configure_attn_implementation()
    Patcher->>Patcher: configure_moe()
```

**Sources:** [src/llamafactory/extras/constants.py:119](), [src/llamafactory/model/loader.py:71-122](), [src/llamafactory/model/model_utils/attention.py:31-44](), [src/llamafactory/model/model_utils/moe.py:160-202]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/dpo/workflow.py](src/llamafactory/train/dpo/workflow.py)
- [src/llamafactory/train/kto/workflow.py](src/llamafactory/train/kto/workflow.py)
- [src/llamafactory/train/ppo/workflow.py](src/llamafactory/train/ppo/workflow.py)
- [src/llamafactory/train/pt/workflow.py](src/llamafactory/train/pt/workflow.py)
- [src/llamafactory/train/rm/workflow.py](src/llamafactory/train/rm/workflow.py)
- [src/llamafactory/train/sft/workflow.py](src/llamafactory/train/sft/workflow.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



## Purpose and Scope

This document covers the training system in LLaMA Factory, which orchestrates the fine-tuning of large language models across multiple training paradigms. The system supports six training stages (Pre-Training, Supervised Fine-Tuning, Reward Modeling, PPO, DPO, and KTO), three fine-tuning methods (full, freeze, LoRA/OFT), and various advanced optimizers (GaLore, APOLLO, BAdam, Adam-mini, Muon).

For details on specific components, see the following child pages:
- [Training Methods and Stages](#7.1) — Details on PT, SFT, RM, PPO, DPO, and KTO workflows.
- [Custom Trainers](#7.2) — Documentation for `CustomSeq2SeqTrainer`, `CustomDPOTrainer`, and utilities.
- [Advanced Optimizers](#7.3) — Memory-efficient optimizers like GaLore, APOLLO, and BAdam.
- [Training Callbacks](#7.4) — Logging, saving, and progress reporting via `TrainerCallback`.
- [Training Execution and Monitoring](#7.5) — The `run_exp` entry point and experiment tracking.
- [Advanced Training Features](#7.6) — Memory optimizations (Packing, FP8, Gradient Checkpointing).
- [v1 Training Engine](#7.7) — The experimental padding-free distributed training subsystem.
- [v1 Plugin System](#7.8) — Plugin architecture for kernels, models, and trainers.
- [Hyper-Parallel and MCA Training](#7.9) — Megatron-style parallelization and Multi-head Control Adapters.

---

## Training System Architecture

The training system is organized around a central orchestration function `run_exp` [src/llamafactory/train/tuner.py:163-175]() that dispatches to stage-specific training functions. Each stage uses a custom trainer that extends HuggingFace's `Trainer` class with specialized loss functions, optimizer creation, and callbacks.

### Training Flow and Entity Mapping

The following diagram bridges the natural language training stages to their corresponding code entities and workflows.

```mermaid
graph TB
    subgraph "Entry Point & Dispatcher"
        RunExp["run_exp()<br/>[tuner.py:163]"]
        TuningFunc["_training_function()<br/>[tuner.py:69]"]
    end
    
    subgraph "Workflow Dispatches [tuner.py:138-149]"
        PT["run_pt()"]
        SFT["run_sft()"]
        RM["run_rm()"]
        PPO["run_ppo()"]
        DPO["run_dpo()"]
        KTO["run_kto()"]
    end
    
    subgraph "Custom Trainer Classes"
        CT["CustomTrainer<br/>[pt/trainer.py]"]
        CS2S["CustomSeq2SeqTrainer<br/>[sft/trainer.py]"]
        PTrainer["PairwiseTrainer<br/>[rm/trainer.py]"]
        CPPO["CustomPPOTrainer<br/>[ppo/trainer.py]"]
        CDPO["CustomDPOTrainer<br/>[dpo/trainer.py]"]
        CKTO["CustomKTOTrainer<br/>[kto/trainer.py]"]
    end

    RunExp --> TuningFunc
    TuningFunc --> PT & SFT & RM & PPO & DPO & KTO
    PT --> CT
    SFT --> CS2S
    RM --> PTrainer
    PPO --> CPPO
    DPO --> CDPO
    KTO --> CKTO
```
**Sources:** [src/llamafactory/train/tuner.py:69-151](), [src/llamafactory/train/sft/workflow.py:106-117]()

---

## Training Stages

LLaMA Factory supports six distinct training stages, each with its own data format requirements and loss functions. The stage is selected via `FinetuningArguments.stage` [src/llamafactory/hparams/finetuning_args.py:228]().

### Stage Overview Table

| Stage | Purpose | Trainer Class | Workflow Entry |
|-------|---------|---------------|---------------|
| `pt` | Pre-training on raw text | `CustomTrainer` | `run_pt` [src/llamafactory/train/pt/workflow.py:36]() |
| `sft` | Supervised fine-tuning | `CustomSeq2SeqTrainer` | `run_sft` [src/llamafactory/train/sft/workflow.py:41]() |
| `rm` | Reward model training | `PairwiseTrainer` | `run_rm` [src/llamafactory/train/rm/workflow.py:35]() |
| `ppo` | Reinforcement learning | `CustomPPOTrainer` | `run_ppo` [src/llamafactory/train/ppo/workflow.py:34]() |
| `dpo` | Preference learning | `CustomDPOTrainer` | `run_dpo` [src/llamafactory/train/dpo/workflow.py:35]() |
| `kto` | Kahneman-Tversky Optimization | `CustomKTOTrainer` | `run_kto` [src/llamafactory/train/kto/workflow.py:35]() |

For details, see [Training Methods and Stages](#7.1).

---

## Optimizer and Scheduler System

The optimizer selection happens in `create_custom_optimizer()` [src/llamafactory/train/trainer_utils.py:522](), which checks `FinetuningArguments` flags to initialize non-standard optimizers.

### Optimizer Logic Mapping

```mermaid
graph LR
    subgraph "Optimizer Factory [trainer_utils.py]"
        Factory["create_custom_optimizer()"]
        GaLore["_create_galore_optimizer()"]
        Apollo["_create_apollo_optimizer()"]
        LoraPlus["_create_loraplus_optimizer()"]
        BAdam["_create_badam_optimizer()"]
    end

    subgraph "Code Entities"
        G_Class["GaLoreAdamW"]
        A_Class["APOLLOAdamW"]
        B_Class["BAdamOptimizer"]
    end

    Factory --> GaLore --> G_Class
    Factory --> Apollo --> A_Class
    Factory --> BAdam --> B_Class
```

**Key Optimizers:**
- **GaLore**: Gradient Low-Rank Projection for full-parameter training on consumer GPUs [src/llamafactory/train/trainer_utils.py:195-280]().
- **APOLLO**: Adaptive low-rank parameter-efficient learning [src/llamafactory/train/trainer_utils.py:283-364]().
- **BAdam**: Block-wise Adam optimizer for updating specific layers [src/llamafactory/train/trainer_utils.py:407-465]().
- **LoRA+**: Differential learning rates for LoRA A and B matrices [src/llamafactory/train/trainer_utils.py:367-404]().

For details, see [Advanced Optimizers](#7.3).

---

## Callbacks and Monitoring

LLaMA Factory uses a comprehensive callback system to handle logging, checkpointing, and external integrations like Weights & Biases or SwanLab.

- **Logging**: `LogCallback` [src/llamafactory/train/callbacks.py:170]() handles progress reporting and JSON logging.
- **Checkpointing**: `FixValueHeadModelCallback` [src/llamafactory/train/callbacks.py:100]() ensures reward model value-heads are saved correctly.
- **Reporting**: `ReporterCallback` [src/llamafactory/train/callbacks.py:339]() syncs experiment metadata to tracking platforms.

For details, see [Training Callbacks](#7.4).

---

## Advanced Training Features

LLaMA Factory implements several state-of-the-art memory and throughput optimizations:

- **Sequence Packing**: `neat_packing` [src/llamafactory/train/sft/workflow.py:68]() concatenates multiple samples into a single sequence with specialized attention masks.
- **Mixed Precision**: Supports `fp16`, `bf16`, and experimental `fp8` training [src/llamafactory/hparams/training_args.py:123-129]().
- **Distributed Training**: Integrates with DeepSpeed ZeRO-3, FSDP2, and Ray [src/llamafactory/train/tuner.py:170-173]().
- **Kernel Optimizations**: Liger Kernel and Unsloth integrations for accelerated LoRA training.

For details, see [Advanced Training Features](#7.6).

---

## Training Execution

The `run_exp` function serves as the primary entry point for all training tasks. It handles:
1. Argument reading and validation via `read_args` [src/llamafactory/train/tuner.py:164]().
2. Distributed environment setup (Ray vs. standard `torchrun`).
3. Callback registration (Log, Pissa, SwanLab, EarlyStopping) [src/llamafactory/train/tuner.py:74-90]().
4. Dispatching to the appropriate stage workflow.

For details, see [Training Execution and Monitoring](#7.5).

**Sources:** [src/llamafactory/train/tuner.py:69-175](), [src/llamafactory/train/trainer_utils.py:522-544](), [src/llamafactory/train/callbacks.py:53-168](), [src/llamafactory/hparams/finetuning_args.py:168-202]()

---

# Page: Training Methods and Stages

# Training Methods and Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/train/dpo/trainer.py](src/llamafactory/train/dpo/trainer.py)
- [src/llamafactory/train/dpo/workflow.py](src/llamafactory/train/dpo/workflow.py)
- [src/llamafactory/train/kto/trainer.py](src/llamafactory/train/kto/trainer.py)
- [src/llamafactory/train/kto/workflow.py](src/llamafactory/train/kto/workflow.py)
- [src/llamafactory/train/ppo/ppo_utils.py](src/llamafactory/train/ppo/ppo_utils.py)
- [src/llamafactory/train/ppo/trainer.py](src/llamafactory/train/ppo/trainer.py)
- [src/llamafactory/train/ppo/workflow.py](src/llamafactory/train/ppo/workflow.py)
- [src/llamafactory/train/pt/trainer.py](src/llamafactory/train/pt/trainer.py)
- [src/llamafactory/train/pt/workflow.py](src/llamafactory/train/pt/workflow.py)
- [src/llamafactory/train/rm/trainer.py](src/llamafactory/train/rm/trainer.py)
- [src/llamafactory/train/rm/workflow.py](src/llamafactory/train/rm/workflow.py)
- [src/llamafactory/train/sft/trainer.py](src/llamafactory/train/sft/trainer.py)
- [src/llamafactory/train/sft/workflow.py](src/llamafactory/train/sft/workflow.py)

</details>



This page documents every training stage that LLaMA Factory supports: what each stage does, which source files implement it, what data format it expects, and the loss function it uses. It covers the six top-level stages (`pt`, `sft`, `rm`, `ppo`, `dpo`, `kto`) and the DPO-family variants (`orpo`, `simpo`, `ipo`).

For information about how training is dispatched and monitored at the top level, see [Training Execution and Monitoring](#7.5). For the custom trainer implementations and optimizer utilities that each workflow delegates to, see [Custom Trainers](#7.2).

---

## Stage Selection

Every training run selects a stage via the `stage` field of `FinetuningArguments`, declared in [src/llamafactory/hparams/finetuning_args.py]().

Valid values are: `"pt"`, `"sft"`, `"rm"`, `"ppo"`, `"dpo"`, `"kto"`.

In a YAML config file this looks like:

```yaml
stage: sft
```

The `run_exp` dispatcher (in `src/llamafactory/train/tuner.py`) reads this value and calls the corresponding workflow function. Validation rules applied to stage-specific argument combinations are enforced in `get_train_args` in [src/llamafactory/hparams/parser.py:240-467]().

---

## Stage Overview

**Workflow function dispatch diagram:**

```mermaid
flowchart TD
    A["run_exp()"] --> B{"finetuning_args.stage"}
    B -->|"pt"| C["run_pt()\nsrc/llamafactory/train/pt/workflow.py"]
    B -->|"sft"| D["run_sft()\nsrc/llamafactory/train/sft/workflow.py"]
    B -->|"rm"| E["run_rm()\nsrc/llamafactory/train/rm/workflow.py"]
    B -->|"ppo"| F["run_ppo()\nsrc/llamafactory/train/ppo/workflow.py"]
    B -->|"dpo"| G["run_dpo()\nsrc/llamafactory/train/dpo/workflow.py"]
    B -->|"kto"| H["run_kto()\nsrc/llamafactory/train/kto/workflow.py"]

    C --> CT["CustomTrainer\npt/trainer.py"]
    D --> DT["CustomSeq2SeqTrainer\nsft/trainer.py"]
    E --> ET["PairwiseTrainer\nrm/trainer.py"]
    F --> FT["CustomPPOTrainer\nppo/trainer.py"]
    G --> GT["CustomDPOTrainer\ndpo/trainer.py"]
    H --> HT["CustomKTOTrainer\nkto/trainer.py"]
```

Sources: [src/llamafactory/train/pt/workflow.py:36-42](), [src/llamafactory/train/sft/workflow.py:41-48](), [src/llamafactory/train/rm/workflow.py:35-41](), [src/llamafactory/train/ppo/workflow.py:34-41](), [src/llamafactory/train/dpo/workflow.py:35-41](), [src/llamafactory/train/kto/workflow.py:36-41]()

---

**Summary table:**

| Stage | `stage` value | Workflow function | Trainer class | Data collator | Needs ref model | Needs reward model |
|---|---|---|---|---|---|---|
| Pre-training | `pt` | `run_pt` | `CustomTrainer` | `DataCollatorForLanguageModeling` | No | No |
| Supervised Fine-Tuning | `sft` | `run_sft` | `CustomSeq2SeqTrainer` | `SFTDataCollatorWith4DAttentionMask` | No (optional for ASFT) | No |
| Reward Modeling | `rm` | `run_rm` | `PairwiseTrainer` | `PairwiseDataCollatorWithPadding` | No | No |
| PPO | `ppo` | `run_ppo` | `CustomPPOTrainer` | `MultiModalDataCollatorForSeq2Seq` | Yes | Yes |
| DPO / ORPO / SimPO | `dpo` | `run_dpo` | `CustomDPOTrainer` | `PairwiseDataCollatorWithPadding` | Conditional | No |
| KTO | `kto` | `run_kto` | `CustomKTOTrainer` | `KTODataCollatorWithPadding` | Yes | No |

---

## Pre-Training (PT)

**Workflow:** `run_pt` in [src/llamafactory/train/pt/workflow.py]()

**Trainer:** `CustomTrainer` in [src/llamafactory/train/pt/trainer.py]()

### Description

Continues training a model on raw text data using standard causal language modelling. The entire sequence is treated as prediction target (no masking of prompt tokens). This is the only stage where `packing` defaults to `True` if not explicitly set [src/llamafactory/hparams/parser.py:456]().

### Data format

Expects plain text or structured documents without instruction/response separation. Alpaca-format datasets are supported but only the `text` or `prompt` column is used. Preferred datasets: wiki text, code corpora, domain documents.

### Loss function

Standard cross-entropy over all tokens in the sequence, delegated to the base `Trainer.compute_loss` [src/llamafactory/train/pt/trainer.py:92-93]().

### Collator

`DataCollatorForLanguageModeling` from `transformers` with `mlm=False` [src/llamafactory/train/pt/workflow.py:48](). No label masking beyond standard causal LM.

### Evaluation output

Reports `eval_loss` and `eval_perplexity` (computed as `math.exp(eval_loss)`) [src/llamafactory/train/pt/workflow.py:78-98]().

---

## Supervised Fine-Tuning (SFT)

**Workflow:** `run_sft` in [src/llamafactory/train/sft/workflow.py]()

**Trainer:** `CustomSeq2SeqTrainer` in [src/llamafactory/train/sft/trainer.py]()

### Description

Trains the model to generate responses given a prompt. Prompt tokens are masked from the loss by default (labels set to `IGNORE_INDEX`). Supports multi-turn dialogue, tool-calling examples, and multimodal inputs.

### Data format

Alpaca format (single instruction + optional input + output) or ShareGPT format (multi-turn conversation list). See [Dataset Configuration](#5.1) for schema details.

### Loss function

Cross-entropy only on the response tokens. Optional alternative losses can be enabled via `FinetuningArguments`:

| Flag | Loss | Notes |
|---|---|---|
| default | Token cross-entropy | Standard SFT |
| `use_dft_loss: true` | DFT loss | `dft_loss_func` [src/llamafactory/train/sft/trainer.py:108-111]() |
| `use_eaft_loss: true` | EAFT loss (token-weighted) | `eaft_loss_func` [src/llamafactory/train/sft/trainer.py:113-118]() |
| `use_asft_loss: true` | ASFT loss (anchored) | `asft_loss_func`, requires `ref_model` [src/llamafactory/train/sft/trainer.py:119-125]() |

The ASFT variant loads a frozen reference model via `create_ref_model` [src/llamafactory/train/sft/workflow.py:56-57]().

### Collator

`SFTDataCollatorWith4DAttentionMask` — supports 4D block-diagonal attention masks for packed sequences. Configured with `block_diag_attn=model_args.block_diag_attn` [src/llamafactory/train/sft/workflow.py:62-72]().

### Evaluation output

With `predict_with_generate: true`: BLEU and ROUGE metrics via `ComputeSimilarity` [src/llamafactory/train/sft/workflow.py:83](). With `compute_accuracy: true`: token-level accuracy via `ComputeAccuracy` [src/llamafactory/train/sft/workflow.py:85]().

### Constraints (from parser)

- `predict_with_generate` and `compute_accuracy` cannot be set together.
- `predict_with_generate` is incompatible with DeepSpeed ZeRO-3.
- `neat_packing` and `train_on_prompt` are only valid in this stage [src/llamafactory/hparams/parser.py:252-263]().

---

## Reward Modeling (RM)

**Workflow:** `run_rm` in [src/llamafactory/train/rm/workflow.py]()

**Trainer:** `PairwiseTrainer` in [src/llamafactory/train/rm/trainer.py]()

### Description

Trains a scalar reward head on top of the language model to score response quality. The output is an `AutoModelForCausalLMWithValueHead` where the value head produces per-token scalars; the score for a sequence is read from the last non-padding position.

The model is loaded with `add_valuehead=True` [src/llamafactory/train/rm/workflow.py:46]().

### Data format

Pairwise preference data: each example contains a chosen response and a rejected response. Uses the same `"rm"` stage data pipeline as DPO [src/llamafactory/train/rm/workflow.py:45]().

### Loss function

Bradley-Terry pairwise ranking loss:
`loss = -logsigmoid(chosen_score - rejected_score)`
Implemented in `PairwiseTrainer.compute_loss` [src/llamafactory/train/rm/trainer.py:88-110]().

### Collator

`PairwiseDataCollatorWithPadding` — batches chosen and rejected sequences together (first N are chosen, last N are rejected) [src/llamafactory/train/rm/workflow.py:47-49]().

### Evaluation output

Reports `eval_loss` and `eval_accuracy` (fraction of pairs where chosen score > rejected score) via `ComputeAccuracy` [src/llamafactory/train/rm/workflow.py:58]().

### Constraints

- `load_best_model_at_end` is not supported [src/llamafactory/hparams/parser.py:265-266]().
- Resuming from checkpoint is not supported for `full` or `freeze` fine-tuning types [src/llamafactory/hparams/parser.py:412-415]().

---

## PPO Training

**Workflow:** `run_ppo` in [src/llamafactory/train/ppo/workflow.py]()

**Trainer:** `CustomPPOTrainer` in [src/llamafactory/train/ppo/trainer.py]()

### Description

Implements Proximal Policy Optimization (RLHF-style). The policy model generates responses online; those responses are scored by a reward model; the PPO objective maximises reward while constraining KL divergence from a reference model.

Requires a prior SFT checkpoint (the policy) and a trained RM checkpoint (or a remote reward API).

### Data format

Prompt-only sequences — no responses. The model generates responses at training time. The dataset is loaded with `stage="ppo"` [src/llamafactory/train/ppo/workflow.py:45]().

### Components created at startup

```
run_ppo
├── load_model(..., add_valuehead=True)   # policy model
├── create_ref_model(...)                 # frozen reference model
└── create_reward_model(...)              # reward scorer
```

`create_ref_model` and `create_reward_model` are used in [src/llamafactory/train/ppo/workflow.py:52-53]().

### Reward model types

Configured via `FinetuningArguments.reward_model_type`:

| Type | Behaviour |
|---|---|
| `lora` | LoRA adapter loaded into the policy model as a second adapter named `"reward"` |
| `full` | Separate full model loaded from `reward_model` path |
| `api` | Remote HTTP endpoint (`reward_model` is a URL) |

### Loss function

The standard PPO clipped surrogate objective with adaptive KL penalty. Trainer configuration is derived from `PPOConfig` [src/llamafactory/train/ppo/trainer.py:100-117]().

### Collator

`MultiModalDataCollatorForSeq2Seq` with `tokenizer.padding_side = "left"` (left-padding required for generation) [src/llamafactory/train/ppo/workflow.py:48-49]().

---

## DPO Training (and Variants)

**Workflow:** `run_dpo` in [src/llamafactory/train/dpo/workflow.py]()

**Trainer:** `CustomDPOTrainer` in [src/llamafactory/train/dpo/trainer.py]()

### Description

Directly optimises the policy to prefer chosen responses over rejected ones, without requiring an explicit reward model signal at training time.

### Loss function variants

The `CustomDPOTrainer` implements multiple preference losses based on `finetuning_args.pref_loss` [src/llamafactory/train/dpo/trainer.py:80]():

| `pref_loss` value | Algorithm | Notes |
|---|---|---|
| `sigmoid` | Standard DPO | Bradley-Terry |
| `orpo` | ORPO | `odds_ratio_loss` [src/llamafactory/train/dpo/trainer.py:150-158]() |
| `simpo` | SimPO | `simpo_loss` [src/llamafactory/train/dpo/trainer.py:160-166]() |

ORPO and SimPO are reference-free variants that do not require a reference model at training time [src/llamafactory/train/dpo/workflow.py:62-63]().

### Reference model handling

`create_ref_model` in `run_dpo` [src/llamafactory/train/dpo/workflow.py:57-61]():

- With `use_ref_model: true` and `ref_model` path provided: loads a separate model.
- With `use_ref_model: true` and no `ref_model` (eval only): reuses the policy model.
- With LoRA fine-tuning and no explicit `ref_model`: `ref_model = None` (base model acts as reference).

### Data format

Pairwise preference data with chosen and rejected responses, identical to the RM stage. Loaded with `stage="rm"` [src/llamafactory/train/dpo/workflow.py:45]().

---

## KTO Training

**Workflow:** `run_kto` in [src/llamafactory/train/kto/workflow.py]()

**Trainer:** `CustomKTOTrainer` in [src/llamafactory/train/kto/trainer.py]()

### Description

Kahneman-Tversky Optimization aligns the model using unpaired scalar-labelled examples. Each example is labelled desirable or undesirable.

### Data format

Single completions with a boolean `kto_tag` column in the dataset. Uses the `"kto"` stage in `get_dataset` [src/llamafactory/train/kto/workflow.py:45]().

### Loss function

KTO loss with separate weighting for desirable and undesirable outputs, controlled by `desirable_weight` and `undesirable_weight` [src/llamafactory/train/kto/trainer.py:78-79]().

### Collator

`KTODataCollatorWithPadding` [src/llamafactory/train/kto/workflow.py:48-54]().

---

## Data Flow for Each Stage

**Per-stage data pipeline connections:**

```mermaid
flowchart LR
    subgraph "Dataset Stage Tags"
        ST_PT["stage=\"pt\""]
        ST_SFT["stage=\"sft\""]
        ST_RM["stage=\"rm\""]
        ST_PPO["stage=\"ppo\""]
        ST_KTO["stage=\"kto\""]
    end

    subgraph "Workflow Functions"
        WF_PT["run_pt()"]
        WF_SFT["run_sft()"]
        WF_RM["run_rm()"]
        WF_DPO["run_dpo()"]
        WF_PPO["run_ppo()"]
        WF_KTO["run_kto()"]
    end

    subgraph "Data Collators"
        DC_PT["DataCollatorForLanguageModeling"]
        DC_SFT["SFTDataCollatorWith4DAttentionMask"]
        DC_RM["PairwiseDataCollatorWithPadding"]
        DC_PPO["MultiModalDataCollatorForSeq2Seq"]
        DC_KTO["KTODataCollatorWithPadding"]
    end

    WF_PT --> ST_PT --> DC_PT
    WF_SFT --> ST_SFT --> DC_SFT
    WF_RM --> ST_RM --> DC_RM
    WF_DPO --> ST_RM --> DC_RM
    WF_PPO --> ST_PPO --> DC_PPO
    WF_KTO --> ST_KTO --> DC_KTO
```

Sources: [src/llamafactory/train/pt/workflow.py:46-48](), [src/llamafactory/train/sft/workflow.py:52-72](), [src/llamafactory/train/rm/workflow.py:45-49](), [src/llamafactory/train/dpo/workflow.py:45-54](), [src/llamafactory/train/ppo/workflow.py:45-49](), [src/llamafactory/train/kto/workflow.py:45-54]()

---

## Model Loading Differences Per Stage

```mermaid
flowchart TD
    subgraph "load_model() call"
        LM_STD["load_model(tokenizer, model_args,\n finetuning_args, is_trainable)"]
        LM_VH["load_model(..., add_valuehead=True)"]
    end

    subgraph "Stages using standard load"
        S_PT["PT"]
        S_SFT["SFT"]
        S_DPO["DPO"]
        S_KTO["KTO"]
    end

    subgraph "Stages using valuehead load"
        S_RM["RM"]
        S_PPO["PPO (policy model)"]
    end

    S_PT --> LM_STD
    S_SFT --> LM_STD
    S_DPO --> LM_STD
    S_KTO --> LM_STD
    S_RM --> LM_VH
    S_PPO --> LM_VH

    LM_VH --> VH["AutoModelForCausalLMWithValueHead\n(trl)"]
```

Sources: [src/llamafactory/train/rm/workflow.py:46](), [src/llamafactory/train/ppo/workflow.py:46]()

---

## Argument Validation for Stage-Specific Rules

`get_train_args` in [src/llamafactory/hparams/parser.py:240-467]() enforces the following cross-stage constraints:

- `predict_with_generate`, `neat_packing`, `train_on_prompt`, and `mask_history` are only valid in `sft` [src/llamafactory/hparams/parser.py:252-260]().
- `load_best_model_at_end` is forbidden in `rm` and `ppo` [src/llamafactory/hparams/parser.py:265-266]().
- In `ppo`, `do_eval` must be `False` [src/llamafactory/hparams/parser.py:269-270]().
- For `rm` and `ppo` with `full` or `freeze` fine-tuning, `resume_from_checkpoint` is cleared [src/llamafactory/hparams/parser.py:412-416]().
- `packing` defaults to `True` only for `pt` [src/llamafactory/hparams/parser.py:456]().

---

# Page: Custom Trainers

# Custom Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/dpo/trainer.py](src/llamafactory/train/dpo/trainer.py)
- [src/llamafactory/train/kto/trainer.py](src/llamafactory/train/kto/trainer.py)
- [src/llamafactory/train/ppo/ppo_utils.py](src/llamafactory/train/ppo/ppo_utils.py)
- [src/llamafactory/train/ppo/trainer.py](src/llamafactory/train/ppo/trainer.py)
- [src/llamafactory/train/pt/trainer.py](src/llamafactory/train/pt/trainer.py)
- [src/llamafactory/train/rm/metric.py](src/llamafactory/train/rm/metric.py)
- [src/llamafactory/train/rm/trainer.py](src/llamafactory/train/rm/trainer.py)
- [src/llamafactory/train/sft/metric.py](src/llamafactory/train/sft/metric.py)
- [src/llamafactory/train/sft/trainer.py](src/llamafactory/train/sft/trainer.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



This page documents the custom `Trainer` subclasses used in LLaMA Factory for each training stage, along with the shared utilities in `trainer_utils.py` that support optimizer construction, scheduler creation, reference model loading, and reward model preparation.

For background on which training stage uses which trainer (e.g. SFT, DPO, PPO), see [Training Methods and Stages](#7.1). For the advanced optimizer integrations (GaLore, APOLLO, BAdam, LoRA+) that `create_custom_optimizer` dispatches to, see [Advanced Optimizers](#7.3). For training callbacks such as `SaveProcessorCallback` and `FixValueHeadModelCallback`, see [Training Callbacks](#7.4).

---

## Trainer Class Hierarchy

Every training stage in LLaMA Factory uses a distinct `Trainer` subclass. All of them override the same set of core hooks (`create_optimizer`, `create_scheduler`, `_get_train_sampler`, `compute_loss`) to inject framework-level customizations.

**Trainer class hierarchy diagram:**

```mermaid
graph TD
    HFTrainer["Trainer\n(transformers)"]
    Seq2SeqTrainer["Seq2SeqTrainer\n(transformers)"]
    DPOTrainer["DPOTrainer\n(trl)"]
    KTOTrainer["KTOTrainer\n(trl)"]
    PPOTrainer["PPOTrainer\n(trl)"]

    CustomTrainer["CustomTrainer\nsrc/llamafactory/train/pt/trainer.py"]
    CustomSeq2SeqTrainer["CustomSeq2SeqTrainer\nsrc/llamafactory/train/sft/trainer.py"]
    PairwiseTrainer["PairwiseTrainer\nsrc/llamafactory/train/rm/trainer.py"]
    CustomDPOTrainer["CustomDPOTrainer\nsrc/llamafactory/train/dpo/trainer.py"]
    CustomKTOTrainer["CustomKTOTrainer\nsrc/llamafactory/train/kto/trainer.py"]
    CustomPPOTrainer["CustomPPOTrainer\nsrc/llamafactory/train/ppo/trainer.py"]
    KDPOTrainer["KDPOTrainer\nsrc/llamafactory/train/dpo/ktrainer.py"]
    KTrainer["KTrainer\n(ktransformers)"]

    HFTrainer --> CustomTrainer
    HFTrainer --> PairwiseTrainer
    Seq2SeqTrainer --> CustomSeq2SeqTrainer
    DPOTrainer --> CustomDPOTrainer
    KTOTrainer --> CustomKTOTrainer
    PPOTrainer --> CustomPPOTrainer
    HFTrainer --> CustomPPOTrainer
    KTrainer --> KDPOTrainer
    CustomDPOTrainer --> KDPOTrainer
```

Sources: [src/llamafactory/train/pt/trainer.py:33-94](), [src/llamafactory/train/sft/trainer.py:47-225](), [src/llamafactory/train/rm/trainer.py:43-151](), [src/llamafactory/train/dpo/trainer.py:44-350](), [src/llamafactory/train/kto/trainer.py:43-313](), [src/llamafactory/train/ppo/trainer.py:64-490]()

---

## Trainer Summary Table

| Class | File | Base | Training Stage |
|---|---|---|---|
| `CustomTrainer` | `train/pt/trainer.py` | `Trainer` | Pre-training (PT) |
| `CustomSeq2SeqTrainer` | `train/sft/trainer.py` | `Seq2SeqTrainer` | Supervised Fine-tuning (SFT) |
| `PairwiseTrainer` | `train/rm/trainer.py` | `Trainer` | Reward Modeling (RM) |
| `CustomDPOTrainer` | `train/dpo/trainer.py` | `DPOTrainer` | DPO / ORPO / SimPO / KTO-pair |
| `CustomKTOTrainer` | `train/kto/trainer.py` | `KTOTrainer` | Kahneman-Tversky Optimization (KTO) |
| `CustomPPOTrainer` | `train/ppo/trainer.py` | `PPOTrainer` + `Trainer` | Proximal Policy Optimization (PPO) |

---

## Common Behavior Across All Trainers

All trainer subclasses share the following override pattern:

### `create_optimizer`

Each trainer delegates to `create_custom_optimizer` before falling back to the parent's optimizer. If `create_custom_optimizer` returns `None` (no special optimizer requested), the parent's standard AdamW is used.

```
CustomSeq2SeqTrainer.create_optimizer()
  -> create_custom_optimizer(model, args, finetuning_args)  # returns None or a special optimizer
  -> super().create_optimizer()  # fallback if None
```

Sources: [src/llamafactory/train/sft/trainer.py:131-134](), [src/llamafactory/train/dpo/trainer.py:126-129](), [src/llamafactory/train/kto/trainer.py:123-127](), [src/llamafactory/train/rm/trainer.py:67-71](), [src/llamafactory/train/pt/trainer.py:71-75]()

### `create_scheduler`

Each trainer calls `create_custom_scheduler` before delegating to the parent. This handles the `warmup_stable_decay` schedule type and ensures per-parameter schedulers are registered when a `DummyOptimizer` is in use.

Sources: [src/llamafactory/train/sft/trainer.py:136-141](), [src/llamafactory/train/trainer_utils.py:550-588]()

### `_get_train_sampler`

When `finetuning_args.disable_shuffling` is `True`, a `SequentialSampler` is substituted for the default random sampler.

Sources: [src/llamafactory/train/sft/trainer.py:143-148](), [src/llamafactory/train/dpo/trainer.py:138-143]()

### BAdam Integration

When `finetuning_args.use_badam` is `True`, all trainers:
1. Monkey-patch `self.accelerator.clip_grad_norm_` with `clip_grad_norm_old_version` from the `badam` package.
2. Register a `BAdamCallback`.

Sources: [src/llamafactory/train/sft/trainer.py:81-85](), [src/llamafactory/train/dpo/trainer.py:114-118]()

---

## Individual Trainer Details

### `CustomTrainer` — Pre-training

[src/llamafactory/train/pt/trainer.py:33-94]()

Inherits `Trainer`. Used by `run_pt` in `train/pt/workflow.py`. Handles FP8 environment setup (`configure_fp8_environment`, `patch_accelerator_for_fp8`) when `training_args.fp8` is set. Adds `SaveProcessorCallback` when a multimodal processor is present. `compute_loss` is a transparent pass-through to the parent.

---

### `CustomSeq2SeqTrainer` — SFT

[src/llamafactory/train/sft/trainer.py:47-225]()

Inherits `Seq2SeqTrainer`. Used by `run_sft`. Key additions:

- **Alternative loss functions** — selects from three custom loss functions based on `FinetuningArguments`:
  - `use_dft_loss` → `dft_loss_func` (difficulty-weighted cross-entropy)
  - `use_eaft_loss` → `eaft_loss_func` (entropy-adaptive weighting)
  - `use_asft_loss` → `asft_loss_func` (KL-regularized vs. a reference model)
- **ASFT reference model** — when `use_asft_loss` is enabled, a frozen `ref_model` is passed in and queried inside `compute_loss` to compute reference logits via `torch.no_grad()`.
- **`prediction_step`** — strips the prompt prefix from generated tokens when `predict_with_generate` is active.

**Loss function selection diagram:**

```mermaid
flowchart LR
    finetuning_args["finetuning_args"]
    use_dft_loss{"use_dft_loss?"}
    use_eaft_loss{"use_eaft_loss?"}
    use_asft_loss{"use_asft_loss?"}
    dft["dft_loss_func\ntrainer_utils.py"]
    eaft["eaft_loss_func\ntrainer_utils.py"]
    asft["asft_loss_func\ntrainer_utils.py"]
    default["Standard cross-entropy\n(Seq2SeqTrainer)"]

    finetuning_args --> use_dft_loss
    use_dft_loss -->|"True"| dft
    use_dft_loss -->|"False"| use_eaft_loss
    use_eaft_loss -->|"True"| eaft
    use_eaft_loss -->|"False"| use_asft_loss
    use_asft_loss -->|"True"| asft
    use_asft_loss -->|"False"| default
```

Sources: [src/llamafactory/train/sft/trainer.py:108-128](), [src/llamafactory/train/sft/trainer.py:150-162]()

---

### `PairwiseTrainer` — Reward Modeling

[src/llamafactory/train/rm/trainer.py:43-151]()

Inherits `Trainer`. Used by `run_rm`. Trains `AutoModelForCausalLMWithValueHead`.

- **`compute_loss`** — expects a batch where the first `n` examples are chosen and the last `n` are rejected. Extracts the scalar reward at the final non-padding position from the value head, then computes a Bradley-Terry loss: `−logsigmoid(chosen_score − rejected_score)`.
- **`_save`** — deduplicates shared tensor pointers before saving to `safetensors` format.
- **`save_predictions`** — writes chosen/rejected score pairs to `generated_predictions.jsonl`.
- Registers `FixValueHeadModelCallback` automatically.

Sources: [src/llamafactory/train/rm/trainer.py:88-110](), [src/llamafactory/train/rm/trainer.py:133-150]()

---

### `CustomDPOTrainer` — DPO and Variants

[src/llamafactory/train/dpo/trainer.py:44-350]()

Inherits `DPOTrainer` from `trl`. Used by `run_dpo`. Supports multiple preference loss types configured via `finetuning_args.pref_loss`.

**Supported loss types:**

| `pref_loss` value | Method | Reference model required |
|---|---|---|
| `sigmoid` | Standard DPO | Yes |
| `hinge` | Hinge DPO | Yes |
| `ipo` | IPO | Yes |
| `kto_pair` | KTO-pair | Yes |
| `orpo` | ORPO (odds-ratio) | No |
| `simpo` | SimPO | No |

Key overrides:

- **`concatenated_forward`** — passes the concatenated chosen+rejected batch through the model, computes log-probabilities via `get_batch_logps`, and normalizes by length for IPO/ORPO/SimPO.
- **`compute_preference_loss`** — routes to `odds_ratio_loss`, `simpo_loss`, or `dpo_loss` (parent) based on `loss_type`.
- **LD-DPO support** — the `ld_alpha` parameter (from `FinetuningArguments.ld_alpha`) is forwarded to `get_batch_logps` to down-weight shared prompt prefix tokens in log-prob sums.

Sources: [src/llamafactory/train/dpo/trainer.py:79-85](), [src/llamafactory/train/dpo/trainer.py:150-317]()

---

### `CustomKTOTrainer` — KTO

[src/llamafactory/train/kto/trainer.py:43-313]()

Inherits `KTOTrainer` from `trl`. Used by `run_kto`.

- **`forward`** — runs a single forward pass and returns `(logits, logps, logps_avg)` using `get_batch_logps`.
- **`_get_train_sampler`** — restores random sampling (trl's `KTOTrainer` uses sequential sampling by default).
- **`log`** — accumulates sums over distributed processes and computes final averages for chosen/rejected metrics.

Sources: [src/llamafactory/train/kto/trainer.py:136-141](), [src/llamafactory/train/kto/trainer.py:149-178]()

---

### `CustomPPOTrainer` — PPO

[src/llamafactory/train/ppo/trainer.py:64-490]()

Inherits both `PPOTrainer` (trl) and `Trainer` (transformers). Used by `run_ppo`. This is the most complex trainer in the codebase.

**Initialization:**

Constructs a `PPOConfig` from `training_args` and `finetuning_args`, then calls `PPOTrainer.__init__`. Also initializes `TrainerState`, `TrainerControl`, and a `CallbackHandler` to provide Trainer-compatible callback support.

**Training loop — `ppo_train`:**

[src/llamafactory/train/ppo/trainer.py:200-309]()

Implements a full custom training loop rather than inheriting `_inner_training_loop`. Each step:
1. Calls `get_inputs` to generate responses from the current policy.
2. Calls `get_rewards` to score responses using the reward model.
3. Calls `self.step(queries, responses, rewards)` (PPOTrainer's RL update step).

**`get_rewards`:**

[src/llamafactory/train/ppo/trainer.py:388-419]()

Three reward model types are supported:

| `reward_model_type` | Behavior |
|---|---|
| `api` | Calls an HTTP reward server via `get_rewards_from_server` |
| `lora` | Swaps LoRA adapter via `replace_model` / `restore_model` |
| `full` | Uses a separate `AutoModelForCausalLMWithValueHead` |

Sources: [src/llamafactory/train/ppo/trainer.py:141-151](), [src/llamafactory/train/ppo/trainer.py:200-309]()

---

## Shared Utilities — `trainer_utils.py`

[src/llamafactory/train/trainer_utils.py:1-970]()

### `create_ref_model`

[src/llamafactory/train/trainer_utils.py:116-148]()

Creates a frozen reference model for DPO or PPO training.

**Logic:**

```mermaid
flowchart TD
    A["create_ref_model called"]
    B{"finetuning_args\n.ref_model is not None?"}
    C["Load separate model from\nref_model path with\nref_model_adapters,\nref_model_quantization_bit"]
    D{"finetuning_type\n== lora?"}
    E["Return None\n(adapter disable used at runtime)"]
    F["Load copy of base model\nin eval mode"]

    A --> B
    B -->|"Yes"| C
    B -->|"No"| D
    D -->|"Yes"| E
    D -->|"No"| F
```

Sources: [src/llamafactory/train/trainer_utils.py:116-148]()

---

### `create_reward_model`

[src/llamafactory/train/trainer_utils.py:151-189]()

Creates the reward model for PPO training. Three modes:

| `reward_model_type` | Behavior |
|---|---|
| `"api"` | Returns the URL string directly |
| `"lora"` | Loads a LoRA adapter onto the existing policy model via `load_adapter`. Registers value head weights as buffers |
| `"full"` | Loads a complete separate `AutoModelForCausalLMWithValueHead` |

Sources: [src/llamafactory/train/trainer_utils.py:151-189]()

---

### `create_custom_optimizer`

[src/llamafactory/train/trainer_utils.py:526-547]()

Dispatcher that checks `finetuning_args` flags and returns a specialized optimizer or `None`.

**Dispatch order:**

```mermaid
flowchart TD
    start["create_custom_optimizer(model, training_args, finetuning_args)"]
    galore{"use_galore?"}
    apollo{"use_apollo?"}
    loraplus{"loraplus_lr_ratio\nis not None?"}
    badam{"use_badam?"}
    muon{"use_muon?"}
    ret_none["Return None\n(use standard AdamW)"]

    galore_fn["_create_galore_optimizer"]
    apollo_fn["_create_apollo_optimizer"]
    lora_fn["_create_loraplus_optimizer"]
    badam_fn["_create_badam_optimizer"]
    muon_fn["_create_muon_optimizer"]

    start --> galore
    galore -->|"True"| galore_fn
    galore -->|"False"| apollo
    apollo -->|"True"| apollo_fn
    apollo -->|"False"| loraplus
    loraplus -->|"True"| lora_fn
    loraplus -->|"False"| badam
    badam -->|"True"| badam_fn
    badam -->|"False"| muon
    muon -->|"True"| muon_fn
    muon -->|"False"| ret_none
```

Sources: [src/llamafactory/train/trainer_utils.py:526-547]()

---

### Loss Utility Functions

These are free functions in `trainer_utils.py` used by `CustomSeq2SeqTrainer`.

| Function | File Location | Purpose |
|---|---|---|
| `get_batch_logps` | [trainer_utils.py:591-635]() | Compute per-example sum log-probs and valid token counts. |
| `dft_loss_func` | [trainer_utils.py:638-654]() | Difficulty-weighted cross-entropy. |
| `eaft_loss_func` | [trainer_utils.py:767-786]() | Entropy-adaptive weighting. |
| `asft_loss_func` | [trainer_utils.py:685-716]() | Combines `dft_loss_func` with a KL-divergence term. |

---

## How Trainers Are Instantiated

Each workflow function (e.g. `run_sft`, `run_dpo`) is responsible for constructing its trainer.

**Trainer instantiation flow diagram:**

```mermaid
flowchart LR
    workflow["run_sft / run_dpo /\nrun_ppo / run_kto / run_rm / run_pt\n(workflow.py)"]
    tokenizer["load_tokenizer()"]
    model["load_model()"]
    ref["create_ref_model()\ncreate_reward_model()"]
    trainer["CustomSeq2SeqTrainer /\nCustomDPOTrainer /\nCustomPPOTrainer / etc."]
    train["trainer.train()"]

    workflow --> tokenizer
    workflow --> model
    workflow --> ref
    tokenizer --> trainer
    model --> trainer
    ref --> trainer
    trainer --> train
```

Sources: [src/llamafactory/train/tuner.py:69-151]()

---

# Page: Advanced Optimizers

# Advanced Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/model_utils/embedding.py](src/llamafactory/model/model_utils/embedding.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/hyper_parallel/__init__.py](src/llamafactory/train/hyper_parallel/__init__.py)
- [src/llamafactory/train/hyper_parallel/trainer.py](src/llamafactory/train/hyper_parallel/trainer.py)
- [src/llamafactory/train/hyper_parallel/workflow.py](src/llamafactory/train/hyper_parallel/workflow.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py](src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py)
- [src/llamafactory/webui/components/eval.py](src/llamafactory/webui/components/eval.py)

</details>



This page documents the non-standard optimizer integrations available in LLaMA Factory: GaLore, APOLLO, BAdam, LoRA+, Adam-mini, and Muon. These optimizers are primarily useful for reducing memory during full-parameter or freeze training, or for improving convergence in LoRA training. For documentation on standard training configuration (learning rate, weight decay, `optim` field), see the argument classes page [4.1](). For details on how trainers invoke optimizer creation, see the custom trainers page [7.2]().

---

## Dispatch Mechanism

All advanced optimizers are created through a single entry point:

**`create_custom_optimizer`** in [src/llamafactory/train/trainer_utils.py:526-547]()

Each trainer subclass (e.g., `CustomSeq2SeqTrainer`, `CustomDPOTrainer`) overrides the standard `create_optimizer` method and calls `create_custom_optimizer` before falling back to the Hugging Face default. If `create_custom_optimizer` returns `None`, the trainer uses its own default optimizer based on the `optim` field in `TrainingArguments`.

**Figure: Optimizer dispatch flow**

```mermaid
flowchart TD
    trainers["Trainer.create_optimizer\n(CustomTrainer / CustomSeq2SeqTrainer\n/ CustomDPOTrainer / etc.)"]
    entry["create_custom_optimizer(model, training_args, finetuning_args)"]
    galore_check{"finetuning_args.use_galore?"}
    apollo_check{"finetuning_args.use_apollo?"}
    loraplus_check{"finetuning_args.loraplus_lr_ratio is not None?"}
    badam_check{"finetuning_args.use_badam?"}
    adammini_check{"finetuning_args.use_adam_mini?"}
    muon_check{"finetuning_args.use_muon?"}
    galore["_create_galore_optimizer"]
    apollo["_create_apollo_optimizer"]
    loraplus["_create_loraplus_optimizer"]
    badam["_create_badam_optimizer"]
    adammini["_create_adam_mini_optimizer"]
    muon["_create_muon_optimizer"]
    default["returns None → Trainer default optimizer"]

    trainers --> entry
    entry --> galore_check
    galore_check -->|"Yes"| galore
    galore_check -->|"No"| apollo_check
    apollo_check -->|"Yes"| apollo
    apollo_check -->|"No"| loraplus_check
    loraplus_check -->|"Yes"| loraplus
    loraplus_check -->|"No"| badam_check
    badam_check -->|"Yes"| badam
    badam_check -->|"No"| adammini_check
    adammini_check -->|"Yes"| adammini
    adammini_check -->|"No"| muon_check
    muon_check -->|"Yes"| muon
    muon_check -->|"No"| default
```

Sources: [src/llamafactory/train/trainer_utils.py:526-547](), [src/llamafactory/train/sft/trainer.py:131-134](), [src/llamafactory/train/pt/trainer.py:71-75](), [src/llamafactory/train/dpo/trainer.py:125-129](), [src/llamafactory/train/kto/trainer.py:122-126](), [src/llamafactory/train/rm/trainer.py:67-71]()

---

## Mutual Exclusion Rules

The following constraints are enforced in `FinetuningArguments.__post_init__` to ensure system stability:

- GaLore, APOLLO, and BAdam are mutually exclusive.
- GaLore, APOLLO, and BAdam cannot be used with LoRA (`finetuning_type == "lora"`).
- LoRA+ (`loraplus_lr_ratio`) is strictly for LoRA training.

Sources: [src/llamafactory/hparams/finetuning_args.py:577-581]()

---

## GaLore

**GaLore** (Gradient Low-Rank Projection) projects gradients into a low-rank subspace before applying the optimizer update, reducing the memory cost of the optimizer state (e.g., Adam moments) without modifying the model weights directly.

### How it works in code

`_create_galore_optimizer` [src/llamafactory/train/trainer_utils.py:199-284]() identifies target linear modules using `find_all_linear_modules`, separates parameters into GaLore and non-GaLore groups, then instantiates one of the following from the `galore_torch` package:

| `training_args.optim` | GaLore class |
|---|---|
| `adamw_torch` | `GaLoreAdamW` |
| `adamw_bnb_8bit`, `adamw_8bit`, `paged_adamw_8bit` | `GaLoreAdamW8bit` |
| `adafactor` | `GaLoreAdafactor` |

### Layerwise mode

When `galore_layerwise=True`, a separate optimizer instance is created per parameter and registered as a post-accumulate gradient hook (`register_post_accumulate_grad_hook`). The trainer is given a `DummyOptimizer` [src/llamafactory/train/trainer_utils.py:68-84]() that performs no operations on `step()` and `zero_grad()`. This eliminates the need to hold all optimizer states in memory simultaneously.

### Configuration fields (`GaloreArguments`)

[src/llamafactory/hparams/finetuning_args.py:263-298]()

| Field | Type | Default | Description |
|---|---|---|---|
| `use_galore` | `bool` | `False` | Enable GaLore |
| `galore_target` | `str` | `"all"` | Module name(s) to apply GaLore |
| `galore_rank` | `int` | `16` | Rank of the low-rank gradient projection |
| `galore_update_interval` | `int` | `200` | Steps between projection basis updates |
| `galore_scale` | `float` | `2.0` | Scaling coefficient for projected gradients |
| `galore_proj_type` | `Literal` | `"std"` | Projection direction (`"std"`, `"reverse_std"`, `"right"`, `"left"`, `"full"`) |
| `galore_layerwise` | `bool` | `False` | Enable per-layer optimizer for lower peak memory |

---

## APOLLO

**APOLLO** is structurally similar to GaLore but uses a different projection algorithm and scaling strategy. It targets linear modules with a low-rank approximation of the gradient subspace.

### How it works in code

`_create_apollo_optimizer` [src/llamafactory/train/trainer_utils.py:287-368]() follows the same pattern as GaLore:
1. Identify target modules.
2. Separate into APOLLO params and non-APOLLO params.
3. Instantiate `APOLLOAdamW` from the `apollo_torch` package.
4. Optionally use layerwise mode via `DummyOptimizer`.

### Configuration fields (`ApolloArguments`)

[src/llamafactory/hparams/finetuning_args.py:302-349]()

| Field | Type | Default | Description |
|---|---|---|---|
| `use_apollo` | `bool` | `False` | Enable APOLLO |
| `apollo_target` | `str` | `"all"` | Module name(s) to apply APOLLO |
| `apollo_rank` | `int` | `16` | Projection rank |
| `apollo_update_interval` | `int` | `200` | Steps between projection updates |
| `apollo_scale` | `float` | `32.0` | Scaling coefficient |
| `apollo_proj` | `Literal` | `"random"` | Projection algorithm (`"svd"`, `"random"`) |
| `apollo_proj_type` | `Literal` | `"std"` | Projection direction (`"std"`, `"right"`, `"left"`) |
| `apollo_scale_type` | `Literal` | `"channel"` | Granularity of gradient scaling (`"channel"`, `"tensor"`) |
| `apollo_layerwise` | `bool` | `False` | Enable per-layer optimizer |

---

## Layerwise Infrastructure

Both GaLore and APOLLO layerwise modes utilize a shared infrastructure to manage per-parameter optimization.

**Figure: Layerwise optimizer and scheduler architecture**

```mermaid
flowchart LR
    param["torch.nn.Parameter"]
    hook["register_post_accumulate_grad_hook\n(optimizer_hook)"]
    optimizer_dict["optimizer_dict\ndict[Parameter, Optimizer]"]
    DummyOptimizer["DummyOptimizer\n(held by Trainer)"]
    scheduler_dict["scheduler_dict\ndict[Parameter, LRScheduler]"]
    sched_hook["register_post_accumulate_grad_hook\n(scheduler_hook)"]

    param -->|"grad accumulated"| hook
    hook -->|"optimizer_dict[param].step()"| optimizer_dict
    DummyOptimizer -->|"references"| optimizer_dict
    DummyOptimizer -->|"passed to create_custom_scheduler"| scheduler_dict
    scheduler_dict -->|"per-param step"| sched_hook
    sched_hook --> param
```

`create_custom_scheduler` [src/llamafactory/train/trainer_utils.py:550-588]() detects a `DummyOptimizer` and creates a per-parameter `LRScheduler`, also registered as a post-accumulate gradient hook.

Sources: [src/llamafactory/train/trainer_utils.py:67-84](), [src/llamafactory/train/trainer_utils.py:252-283](), [src/llamafactory/train/trainer_utils.py:334-368](), [src/llamafactory/train/trainer_utils.py:570-588]()

---

## LoRA+

**LoRA+** assigns a higher learning rate to the LoRA B matrices than to the A matrices, which has been shown to improve convergence and performance in low-rank adaptation.

### How it works in code

`_create_loraplus_optimizer` [src/llamafactory/train/trainer_utils.py:371-408]() partitions trainable parameters into four distinct groups:

| Group | Matched parameters | Learning rate |
|---|---|---|
| `lora_a` | Non-`lora_B`, non-embedding | `training_args.learning_rate` |
| `lora_b` | `lora_B` with weight decay | `base_lr × loraplus_lr_ratio` |
| `lora_b_nodecay` | `lora_B` without weight decay | `base_lr × loraplus_lr_ratio` |
| `embedding` | `lora_embedding_B` | `loraplus_lr_embedding` |

### Configuration fields (in `LoraArguments`)

[src/llamafactory/hparams/finetuning_args.py:91-98]()

| Field | Type | Default | Description |
|---|---|---|---|
| `loraplus_lr_ratio` | `float` | `None` | Ratio of B matrix LR to A matrix LR (`lr_B / lr_A`) |
| `loraplus_lr_embedding` | `float` | `1e-6` | Fixed LR for `lora_embedding_B` parameters |

---

## BAdam

**BAdam** (Block-wise Adam) updates only a subset of the model's parameter blocks per step, significantly reducing the memory required for optimizer states.

### Implementation Details

`_create_badam_optimizer` [src/llamafactory/train/trainer_utils.py:411-469]() supports two modes:
- **Layer mode:** Uses `BlockOptimizer` to cycle through layer-level blocks.
- **Ratio mode:** Uses `BlockOptimizerRatio` to update a specific fraction (`badam_update_ratio`) of parameters per step.

All trainers using BAdam register a `BAdamCallback` and patch `self.accelerator.clip_grad_norm_` with BAdam's specific gradient clipping logic. [src/llamafactory/train/sft/trainer.py:81-85]()

### Configuration fields (`BAdamArgument`)

[src/llamafactory/hparams/finetuning_args.py:352-401]()

| Field | Type | Default | Description |
|---|---|---|---|
| `use_badam` | `bool` | `False` | Enable BAdam |
| `badam_mode` | `Literal` | `"layer"` | Variant: `"layer"` or `"ratio"` |
| `badam_switch_interval` | `int` | `50` | Steps before switching to the next block |
| `badam_update_ratio` | `float` | `0.05` | Fraction of parameters updated per step (ratio mode) |

---

## Adam-mini and Muon

### Adam-mini
Reduces optimizer state memory by partitioning parameters according to attention head structure and using fewer unique learning rates. It is FSDP2/ZeRO-3 aware via the `model_sharding` flag. [src/llamafactory/train/trainer_utils.py:472-494]()

### Muon
Specifically designed for 2D weight matrices, applying Nesterov momentum with orthogonalisation. It routes 1D parameters (biases, norms) and embeddings/heads to standard AdamW. [src/llamafactory/train/trainer_utils.py:497-523]()

**Muon routing logic:**
- **Muon:** `param.ndim == 2` and name not in `["embed", "lm_head", "wte", "wpe", "lora"]`.
- **AdamW:** All other trainable parameters.

Sources: [src/llamafactory/train/trainer_utils.py:472-523](), [src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py:49-66]()

---

# Page: Training Callbacks

# Training Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/dpo/trainer.py](src/llamafactory/train/dpo/trainer.py)
- [src/llamafactory/train/kto/trainer.py](src/llamafactory/train/kto/trainer.py)
- [src/llamafactory/train/ppo/ppo_utils.py](src/llamafactory/train/ppo/ppo_utils.py)
- [src/llamafactory/train/ppo/trainer.py](src/llamafactory/train/ppo/trainer.py)
- [src/llamafactory/train/pt/trainer.py](src/llamafactory/train/pt/trainer.py)
- [src/llamafactory/train/rm/trainer.py](src/llamafactory/train/rm/trainer.py)
- [src/llamafactory/train/sft/trainer.py](src/llamafactory/train/sft/trainer.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



This page documents the training callback system in LLaMA Factory. Callbacks are event-driven components that execute at specific points during the training lifecycle to handle logging, checkpointing, model conversion, performance profiling, and integration with external monitoring tools.

## Overview

LLaMA Factory extends Hugging Face's `TrainerCallback` system to inject custom behavior into the training loop. The framework provides several specialized callbacks that manage:

- **Progress tracking and logging** - Real-time metrics, throughput calculation, and VRAM monitoring via `LogCallback` [src/llamafactory/train/callbacks.py:173-340]().
- **Checkpoint management** - Special handling for valuehead models (`FixValueHeadModelCallback`) and multimodal processors (`SaveProcessorCallback`) [src/llamafactory/train/callbacks.py:101-129]().
- **Adapter conversion** - Managing PiSSA adapter transformations [src/llamafactory/train/callbacks.py:132-171]().
- **Performance Profiling** - Integration with Torch Profiler and per-module timing [src/llamafactory/train/callbacks.py:388-490]().
- **External reporting** - Integration with SwanLab and other experiment trackers [src/llamafactory/train/trainer_utils.py:535-573]().

**Sources:** [src/llamafactory/train/callbacks.py:1-490](), [src/llamafactory/train/tuner.py:70-90]()

## Callback Architecture

The following diagram maps the relationship between configuration arguments and the specific callback entities instantiated in the system.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Logging["Logging & Progress"]
        Checkpointing["Checkpoint Fixing"]
        Adapters["PiSSA Adaptation"]
        Profiling["Performance Profiling"]
        Reporting["External Trackers"]
    end

    subgraph "Code Entity Space"
        LCB["LogCallback"]
        FVH["FixValueHeadModelCallback"]
        SPC["SaveProcessorCallback"]
        PCB["PissaConvertCallback"]
        TPC["TorchProfilerCallback"]
        MPC["ModuleProfilerCallback"]
        SCB["SwanLabCallback"]
    end

    Logging --> LCB
    Checkpointing --> FVH
    Checkpointing --> SPC
    Adapters --> PCB
    Profiling --> TPC
    Profiling --> MPC
    Reporting --> SCB

    LCB -.-> |"writes to"| TLog["trainer_log.jsonl"]
    FVH -.-> |"creates"| VHFile["value_head_model.safetensors"]
    TPC -.-> |"outputs to"| PDir["profiler/"]
```

**Sources:** [src/llamafactory/train/callbacks.py:101-490](), [src/llamafactory/train/tuner.py:70-90]()

## Core Callback Implementations

### LogCallback
The `LogCallback` handles the primary data flow for training metrics. It calculates throughput (tokens per second) and monitors peak memory usage.

- **Throughput Calculation**: Computes tokens processed per second using `total_tokens` and elapsed time [src/llamafactory/train/callbacks.py:288-293]().
- **VRAM Monitoring**: If `RECORD_VRAM` environment variable is enabled, it captures peak GPU/NPU memory [src/llamafactory/train/callbacks.py:294-297]().
- **Web UI Signal**: Monitors for `SIGABRT` to allow graceful termination from the LlamaBoard interface [src/llamafactory/train/callbacks.py:249-258]().

### FixValueHeadModelCallback
Used during Reward Modeling (RM) or PPO training. Since `AutoModelForCausalLMWithValueHead` wraps a base model with a separate value head, standard saving would result in incompatible state dicts. This callback splits the weights into `adapter_model.safetensors` (or `model.safetensors`) and `value_head_model.safetensors` [src/llamafactory/train/callbacks.py:56-99]().

### Profiler Callbacks
LLaMA Factory includes advanced profiling capabilities:
- **TorchProfilerCallback**: Wraps `torch.profiler.profile` to capture execution traces over specific step ranges defined by `profiler_wait_steps`, `warmup_steps`, and `active_steps` [src/llamafactory/train/callbacks.py:388-444]().
- **ModuleProfilerCallback**: Uses forward and backward hooks to measure the execution time of specific module patterns (e.g., `model.layers.*.mlp`) [src/llamafactory/train/callbacks.py:447-490]().

**Sources:** [src/llamafactory/train/callbacks.py:56-490](), [src/llamafactory/hparams/training_args.py:68-117]()

## Data Flow: Metric Logging

The flow of metrics from the Trainer to the filesystem is managed asynchronously to prevent blocking the compute stream.

```mermaid
sequenceDiagram
    participant T as CustomTrainer
    participant C as LogCallback
    participant W as ThreadPoolExecutor
    participant F as trainer_log.jsonl

    T->>C: on_log(metrics)
    activate C
    C->>C: _timing(cur_steps)
    Note over C: Calculate elapsed/remaining time
    C->>C: Calculate Throughput (TPS)
    C->>C: Get Peak Memory (RECORD_VRAM=1)
    C->>W: thread_pool.submit(_write_log, logs)
    deactivate C
    W->>F: Append JSON line
```

**Sources:** [src/llamafactory/train/callbacks.py:214-247](), [src/llamafactory/train/callbacks.py:271-309]()

## Registration Logic

Callbacks are registered within `src/llamafactory/train/tuner.py` inside the `_training_function`. The registration depends on specific fields in `FinetuningArguments` and `TrainingArguments`.

| Callback Class | Condition for Registration | Source |
| :--- | :--- | :--- |
| `LogCallback` | Always registered | [tuner.py:74]() |
| `PissaConvertCallback` | `finetuning_args.pissa_convert` is True | [tuner.py:75-76]() |
| `SwanLabCallback` | `finetuning_args.use_swanlab` is True | [tuner.py:78-79]() |
| `EarlyStoppingCallback` | `finetuning_args.early_stopping_steps` is not None | [tuner.py:81-82]() |
| `TorchProfilerCallback` | `training_args.enable_torch_profiler` is True | [tuner.py:84-85]() |
| `ModuleProfilerCallback` | `training_args.profile_modules` is not None | [tuner.py:87-88]() |
| `ReporterCallback` | Always registered (added last) | [tuner.py:90]() |

**Sources:** [src/llamafactory/train/tuner.py:70-90](), [src/llamafactory/hparams/training_args.py:143-154]()

## Manual Registration

Users can programmatically add custom callbacks by passing a list of `TrainerCallback` instances to the `run_exp` function. These are merged with the default callbacks during training initialization.

```python
# Example of manual registration via run_exp
from llamafactory.train.tuner import run_exp
from transformers import TrainerCallback

class MyCallback(TrainerCallback):
    def on_step_end(self, args, state, control, **kwargs):
        print(f"Step {state.global_step} completed")

run_exp(args=my_args, callbacks=[MyCallback()])
```

**Sources:** [src/llamafactory/train/tuner.py:163-173]()

---

# Page: Training Execution and Monitoring

# Training Execution and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



This page describes how training jobs are executed in LLaMA Factory, from the initial CLI command through distributed training setup to real-time monitoring and logging. It covers the training execution flow, Ray distributed training, performance metrics, and experiment tracking integrations.

For information about training methods and stages, see [Training Methods and Stages](#7.1). For custom trainer implementations, see [Custom Trainers](#7.2). For training callbacks used during execution, see [Training Callbacks](#7.4).

---

## Training Execution Flow

Training in LLaMA Factory follows a well-defined execution path from the CLI entry point through automatic distributed setup to the specific workflow function.

### Tuner Layer and Stage Dispatching

The `tuner.py` module serves as the orchestration layer, dispatching arguments to stage-specific workflows (PT, SFT, RM, PPO, DPO, KTO).

```mermaid
graph TB
    RunExp["run_exp()<br/>[tuner.py:163]"]
    ReadArgs["read_args(args)<br/>[tuner.py:164]"]
    GetRayArgs["get_ray_args(args)<br/>[tuner.py:168]"]
    CheckRay{"ray_args.use_ray?<br/>[tuner.py:170]"}
    
    RayFunc["_ray_training_function()<br/>[tuner.py:171]"]
    TrainFunc["_training_function()<br/>[tuner.py:69]"]
    
    GetTrainArgs["get_train_args(args)<br/>[tuner.py:72]"]
    SetupCallbacks["Setup callbacks<br/>[tuner.py:74-90]"]
    
    SelectStage{"finetuning_args.stage<br/>[tuner.py:92-151]"}
    
    RunPT["run_pt()"]
    RunSFT["run_sft()"]
    RunRM["run_rm()"]
    RunPPO["run_ppo()"]
    RunDPO["run_dpo()"]
    RunKTO["run_kto()"]
    
    RunExp --> ReadArgs
    ReadArgs --> GetRayArgs
    GetRayArgs --> CheckRay
    CheckRay -->|Yes| RayFunc
    CheckRay -->|No| TrainFunc
    
    TrainFunc --> GetTrainArgs
    GetTrainArgs --> SetupCallbacks
    SetupCallbacks --> SelectStage
    
    SelectStage -->|"stage=pt"| RunPT
    SelectStage -->|"stage=sft"| RunSFT
    SelectStage -->|"stage=rm"| RunRM
    SelectStage -->|"stage=ppo"| RunPPO
    SelectStage -->|"stage=dpo"| RunDPO
    SelectStage -->|"stage=kto"| RunKTO
    
    style CheckRay fill:#f9f9f9
    style SelectStage fill:#f9f9f9
```

**Sources:** [src/llamafactory/train/tuner.py:69-151](), [src/llamafactory/train/tuner.py:163-173]()

### Callback Initialization
Inside `_training_function`, several mandatory and optional callbacks are registered based on configuration:
- `LogCallback`: Always added for standard metric logging [src/llamafactory/train/tuner.py:74]().
- `PissaConvertCallback`: Added if `pissa_convert` is enabled [src/llamafactory/train/tuner.py:75-76]().
- `SwanLabCallback`: Added via `get_swanlab_callback` if `use_swanlab` is enabled [src/llamafactory/train/tuner.py:78-79]().
- `EarlyStoppingCallback`: Added if `early_stopping_steps` is provided [src/llamafactory/train/tuner.py:81-82]().
- `ReporterCallback`: Always added last to handle experiment tracking initialization [src/llamafactory/train/tuner.py:90]().

---

## Distributed Training and Ray

LLaMA Factory supports distributed training via `torchrun` and Ray.

### Ray Distributed Training
When `use_ray` is enabled, the execution is handed over to `_ray_training_function`. This function uses the Ray Train library to scale training across a cluster.

| Function | Role | Implementation Detail |
| :--- | :--- | :--- |
| `_ray_training_function` | Orchestrates Ray setup | Initializes `ray`, sets up `PlacementGroup`, and creates `TorchTrainer` [src/llamafactory/train/tuner.py:192-235](). |
| `get_placement_group` | Resource allocation | Calculates required CPUs/GPUs and creates a Ray placement group [src/llamafactory/train/trainer_utils.py:532-552](). |
| `_training_function` | Worker execution | The function executed by each Ray worker to run the actual training stage [src/llamafactory/train/tuner.py:69](). |

**Sources:** [src/llamafactory/train/tuner.py:192-235](), [src/llamafactory/train/trainer_utils.py:532-552]()

---

## Monitoring and Performance Metrics

LLaMA Factory provides utilities to track training efficiency and model convergence.

### Throughput Calculation (`calculate_tps`)
The system calculates effective tokens per second (TPS) to measure training efficiency. This is distinct from raw hardware throughput as it accounts for the actual tokens processed in specific stages.

- **SFT Stage**: Uses `input_ids` length [src/llamafactory/extras/misc.py:109]().
- **RM Stage**: Sums `chosen_input_ids` and `rejected_input_ids` lengths [src/llamafactory/extras/misc.py:111]().
- **Formula**: `(total_tokens * epochs) / train_runtime`, normalized by `world_size` if distributed [src/llamafactory/extras/misc.py:113-114]().

### AverageMeter
A simple utility class used throughout the trainer to track running averages of metrics like loss or latency.
- `update(val, n)`: Updates the sum and count [src/llamafactory/extras/misc.py:69-73]().
- `reset()`: Clears stored values [src/llamafactory/extras/misc.py:63-67]().

**Sources:** [src/llamafactory/extras/misc.py:57-74](), [src/llamafactory/extras/misc.py:104-114]()

### Loss Plotting
The `plot_loss` utility (referenced in workflow functions) generates visual representations of the training progress. It reads from the `trainer_state.json` or `trainer_log.jsonl` files in the save directory to create `loss.png`.

---

## Experiment Tracking and Model Cards

LLaMA Factory integrates with popular experiment tracking platforms and automates model documentation.

### W&B and SwanLab Integration
Experiment tracking is managed via `ReporterCallback` and stage-specific callbacks.

- **Weights & Biases (W&B)**: Integrated via Hugging Face `Trainer`. The `ReporterCallback` initializes the project name and updates the config with `ModelArguments`, `DataArguments`, and `FinetuningArguments` [src/llamafactory/train/callbacks.py:363-373]().
- **SwanLab**: Enabled via `use_swanlab`. The `get_swanlab_callback` function (in `trainer_utils.py`) creates a dedicated callback that logs parameters and metrics to the SwanLab dashboard [src/llamafactory/train/tuner.py:78-79](), [src/llamafactory/train/trainer_utils.py:476-508]().

### Model Card Generation
The `create_modelcard_and_push` function automatically generates a `README.md` for the model repository.

```mermaid
graph LR
    Trainer["Trainer Instance"]
    Args["Arguments<br/>(Model, Data, Finetuning)"]
    CreateCard["create_modelcard_and_push()<br/>[trainer_utils.py:87]"]
    
    subgraph Metadata
        Task["tasks: text-generation"]
        Base["finetuned_from: model_name"]
        Tags["tags: llama-factory, lora/full"]
    end
    
    Trainer --> CreateCard
    Args --> CreateCard
    CreateCard --> Metadata
    Metadata --> Hub["Push to HF Hub<br/>(if push_to_hub=True)"]
    Metadata --> Local["Local model_card.md<br/>(if push_to_hub=False)"]
```

**Sources:** [src/llamafactory/train/trainer_utils.py:87-114]()

### Model Parameters Counting
The `count_parameters` utility provides transparency into model scale:
- Calculates trainable vs. total parameters [src/llamafactory/extras/misc.py:119]().
- Handles **DeepSpeed ZeRO-3** by checking `ds_numel` for partitioned weights [src/llamafactory/extras/misc.py:123-124]().
- Handles **bitsandbytes 4-bit** quantization by adjusting counts based on `quant_storage` item size [src/llamafactory/extras/misc.py:127-135]().

**Sources:** [src/llamafactory/extras/misc.py:117-141]()

---

# Page: Advanced Training Features

# Advanced Training Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/accelerate/fsdp2_config.yaml](examples/accelerate/fsdp2_config.yaml)
- [examples/ascend/qwen3vlmoe_lora_sft_fsdp.yaml](examples/ascend/qwen3vlmoe_lora_sft_fsdp.yaml)
- [examples/extras/fp8/llama3_fp8_deepspeed_sft.yaml](examples/extras/fp8/llama3_fp8_deepspeed_sft.yaml)
- [examples/extras/fp8/llama3_fp8_fsdp_sft.yaml](examples/extras/fp8/llama3_fp8_fsdp_sft.yaml)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/model/model_utils/checkpointing.py](src/llamafactory/model/model_utils/checkpointing.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/train/fp8_utils.py](src/llamafactory/train/fp8_utils.py)
- [src/llamafactory/v1/config/training_args.py](src/llamafactory/v1/config/training_args.py)
- [src/llamafactory/v1/core/base_trainer.py](src/llamafactory/v1/core/base_trainer.py)
- [src/llamafactory/v1/core/model_engine.py](src/llamafactory/v1/core/model_engine.py)
- [src/llamafactory/v1/core/utils/batching.py](src/llamafactory/v1/core/utils/batching.py)
- [src/llamafactory/v1/plugins/data_plugins/converter.py](src/llamafactory/v1/plugins/data_plugins/converter.py)
- [src/llamafactory/v1/plugins/trainer_plugins/batching.py](src/llamafactory/v1/plugins/trainer_plugins/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py)
- [src/llamafactory/v1/utils/constants.py](src/llamafactory/v1/utils/constants.py)
- [src/llamafactory/v1/utils/types.py](src/llamafactory/v1/utils/types.py)
- [tests/model/model_utils/test_checkpointing.py](tests/model/model_utils/test_checkpointing.py)
- [tests_v1/core/utils/test_batching.py](tests_v1/core/utils/test_batching.py)
- [tests_v1/plugins/data_plugins/test_converter.py](tests_v1/plugins/data_plugins/test_converter.py)

</details>



This document covers memory and throughput optimization techniques, advanced training engines, and distributed training configurations in LLaMA Factory. These features enable efficient training of large language models by optimizing VRAM usage and maximizing hardware utilization.

## Memory and Throughput Optimization

LLaMA Factory implements several state-of-the-art techniques to reduce memory footprints and increase training throughput.

### Sequence Packing (packing / neat_packing)

Sequence packing combines multiple short examples into a single sequence of `cutoff_len` to eliminate padding waste.

*   **Packing**: Standard packing concatenates samples.
*   **Neat Packing**: A more advanced implementation that ensures cross-sample attention is properly handled using 4D attention masks.

```mermaid
graph TD
    subgraph "Data Pipeline"
        S1["Sample 1 (len: 100)"] --> Pack["Packing Logic"]
        S2["Sample 2 (len: 150)"] --> Pack
        S3["Sample 3 (len: 200)"] --> Pack
    end
    
    Pack --> PackedSeq["Packed Sequence (len: 450)"]
    PackedSeq --> Unpad["get_unpad_data()"]
    
    subgraph "Attention Handling"
        Unpad --> CuSeq["cu_seqlens: [0, 100, 250, 450]"]
        CuSeq --> FlashAttn["Flash Attention Varlen"]
    end
```

The `get_unpad_data` function prepares indices and cumulative sequence lengths (`cu_seqlens`) for the Flash Attention variable-length kernel, allowing the model to treat packed sequences as distinct samples during the forward pass. [src/llamafactory/model/model_utils/packing.py:76-102]()

Sources: [src/llamafactory/model/model_utils/packing.py:50-102](), [src/llamafactory/v1/plugins/trainer_plugins/batching.py:123-158]()

### Gradient Checkpointing

LLaMA Factory provides enhanced gradient checkpointing implementations to save VRAM by recomputing activations during the backward pass.

*   **Standard GC**: Enabled via `prepare_model_for_training`. [src/llamafactory/model/model_utils/checkpointing.py:143-173]()
*   **Unsloth Gradient Checkpointing**: An optimized version that smartly offloads activations to RAM to further reduce GPU memory pressure. [src/llamafactory/model/model_utils/checkpointing.py:43-77]()

```mermaid
graph LR
    subgraph "UnslothGradientCheckpointing"
        FWD["Forward Pass"] --> Offload["Offload hidden_states to CPU"]
        Offload --> NoGrad["Execute with torch.no_grad()"]
        NoGrad --> BWD["Backward Pass"]
        BWD --> Reload["Reload hidden_states to GPU"]
        Reload --> Recompute["Recompute with torch.enable_grad()"]
    end
```

Sources: [src/llamafactory/model/model_utils/checkpointing.py:43-136](), [src/llamafactory/v1/core/base_trainer.py:91-95]()

### LongLoRA Shifted Sparse Attention

For long-context training, LLaMA Factory supports Shifted Sparse Attention (S2-Attn) from LongLoRA. It splits the attention heads into groups and "shifts" half of them to allow information flow between adjacent windows without the $O(n^2)$ cost of full attention. [src/llamafactory/model/model_utils/longlora.py:91-102]()

Sources: [src/llamafactory/model/model_utils/longlora.py:56-136]()

### FP8 Training

LLaMA Factory supports FP8 training to reduce memory usage and accelerate computation on supported hardware (e.g., NVIDIA H100). This is typically used in conjunction with DeepSpeed or FSDP.

Sources: [src/llamafactory/train/fp8_utils.py:1-20](), [examples/extras/fp8/llama3_fp8_deepspeed_sft.yaml:1-10]()

## Distributed Training Engines (v1)

The v1 engine introduces a highly modular architecture for distributed training, abstracting backend-specific logic into `Engine` classes.

### Engine Architecture

```mermaid
graph TD
    Trainer["BaseTrainer"] --> EngineSelection{"Engine Selection"}
    EngineSelection --> DS["DeepSpeedEngine"]
    EngineSelection --> FSDP["FSDP2Engine"]
    
    subgraph "DeepSpeedEngine"
        DS_Shard["shard_model()"]
        DS_Z3["Zero3 Leaf Modules"]
    end
    
    subgraph "FSDP2Engine"
        FSDP_Shard["fully_shard()"]
        FSDP_MP["MixedPrecisionPolicy"]
        FSDP_CP["CPUOffloadPolicy"]
    end
```

### FSDP2Engine
The `FSDP2Engine` leverages PyTorch's `fully_shard` for data parallelism. It includes specialized handling for `nn.LayerNorm` to ensure dtype safety during mixed-precision training. [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:181-220]()

### DeepSpeedEngine
The `DeepSpeedEngine` supports ZeRO-1, ZeRO-2, and ZeRO-3. For ZeRO-3, it handles "leaf modules" to prevent unnecessary sharding of small layers, which improves communication efficiency. [src/llamafactory/v1/core/model_engine.py:72-92]()

Sources: [src/llamafactory/v1/core/base_trainer.py:97-122](), [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:181-230](), [src/llamafactory/v1/core/model_engine.py:48-92]()

## Throughput Optimization Kernels

### Liger Kernel
Liger Kernels provide fused Triton implementations of common layers (like RMSNorm, RoPE, and CrossEntropyLoss). Using Liger kernels significantly reduces memory overhead and increases training speed by reducing the number of intermediate tensors.

Sources: [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:22-29](), [src/llamafactory/v1/core/base_trainer.py:155-162]()

### Context Parallelism (CP)
LLaMA Factory v1 supports Context Parallelism (Ulysses mode) to shard the sequence dimension across multiple GPUs, enabling the training of extremely long sequences that would otherwise exceed the memory of a single device. [src/llamafactory/v1/core/base_trainer.py:149-162]()

```mermaid
graph LR
    subgraph "Sequence Parallel (Ulysses)"
        Input["Full Sequence"] --> Split["Split across CP_SIZE GPUs"]
        Split --> Attn["All-to-All (Heads)"]
        Attn --> Compute["Attention Computation"]
        Compute --> Merge["All-to-All (Sequence)"]
    end
```

Sources: [src/llamafactory/v1/core/base_trainer.py:149-163](), [src/llamafactory/v1/config/training_args.py:85-92]()

## Training Configuration (v1)

The `TrainingArguments` class in the v1 engine defines the parameters for these advanced features.

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `batching_strategy` | `BatchingStrategy` | `NORMAL` | Supports `PADDING_FREE` and `DYNAMIC`. [src/llamafactory/v1/config/training_args.py:65-68]() |
| `enable_activation_checkpointing` | `bool` | `True` | Global toggle for gradient checkpointing. [src/llamafactory/v1/config/training_args.py:73-76]() |
| `cp_size` | `int` | `1` | Degree of context parallelism. [src/llamafactory/v1/config/training_args.py:85-88]() |
| `cp_mode` | `str` | `"ulysses"` | Implementation for CP (e.g., ulysses). [src/llamafactory/v1/config/training_args.py:89-92]() |

Sources: [src/llamafactory/v1/config/training_args.py:28-116]()

---

# Page: v1 Training Engine

# v1 Training Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/extras/eaft/qwen25_05b_eaft_full.yaml](examples/extras/eaft/qwen25_05b_eaft_full.yaml)
- [examples/v1/train_freeze/train_freeze_sft.yaml](examples/v1/train_freeze/train_freeze_sft.yaml)
- [examples/v1/train_full/train_full_deepspeed.yaml](examples/v1/train_full/train_full_deepspeed.yaml)
- [examples/v1/train_full/train_full_fsdp2.yaml](examples/v1/train_full/train_full_fsdp2.yaml)
- [examples/v1/train_lora/train_lora_dpo.yaml](examples/v1/train_lora/train_lora_dpo.yaml)
- [examples/v1/train_lora/train_lora_sft.yaml](examples/v1/train_lora/train_lora_sft.yaml)
- [examples/v1/train_lora/train_lora_sft_rank0.yaml](examples/v1/train_lora/train_lora_sft_rank0.yaml)
- [examples/v1/train_qlora/quantization.yaml](examples/v1/train_qlora/quantization.yaml)
- [src/llamafactory/v1/accelerator/helper.py](src/llamafactory/v1/accelerator/helper.py)
- [src/llamafactory/v1/accelerator/interface.py](src/llamafactory/v1/accelerator/interface.py)
- [src/llamafactory/v1/config/arg_parser.py](src/llamafactory/v1/config/arg_parser.py)
- [src/llamafactory/v1/config/training_args.py](src/llamafactory/v1/config/training_args.py)
- [src/llamafactory/v1/core/base_trainer.py](src/llamafactory/v1/core/base_trainer.py)
- [src/llamafactory/v1/core/data_engine.py](src/llamafactory/v1/core/data_engine.py)
- [src/llamafactory/v1/core/model_engine.py](src/llamafactory/v1/core/model_engine.py)
- [src/llamafactory/v1/core/utils/batching.py](src/llamafactory/v1/core/utils/batching.py)
- [src/llamafactory/v1/launcher.py](src/llamafactory/v1/launcher.py)
- [src/llamafactory/v1/plugins/data_plugins/converter.py](src/llamafactory/v1/plugins/data_plugins/converter.py)
- [src/llamafactory/v1/plugins/data_plugins/loader.py](src/llamafactory/v1/plugins/data_plugins/loader.py)
- [src/llamafactory/v1/plugins/trainer_plugins/batching.py](src/llamafactory/v1/plugins/trainer_plugins/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py)
- [src/llamafactory/v1/trainers/dpo_trainer.py](src/llamafactory/v1/trainers/dpo_trainer.py)
- [src/llamafactory/v1/trainers/sft_trainer.py](src/llamafactory/v1/trainers/sft_trainer.py)
- [src/llamafactory/v1/utils/constants.py](src/llamafactory/v1/utils/constants.py)
- [src/llamafactory/v1/utils/helper.py](src/llamafactory/v1/utils/helper.py)
- [src/llamafactory/v1/utils/types.py](src/llamafactory/v1/utils/types.py)
- [tests_v1/accelerator/test_interface.py](tests_v1/accelerator/test_interface.py)
- [tests_v1/core/test_data_engine.py](tests_v1/core/test_data_engine.py)
- [tests_v1/core/utils/test_batching.py](tests_v1/core/utils/test_batching.py)
- [tests_v1/plugins/data_plugins/test_converter.py](tests_v1/plugins/data_plugins/test_converter.py)
- [tests_v1/trainers/test_dpo_loss_precision.py](tests_v1/trainers/test_dpo_loss_precision.py)
- [tests_v1/trainers/test_fsdp2_dpo_trainer.py](tests_v1/trainers/test_fsdp2_dpo_trainer.py)

</details>



The v1 Training Engine is an experimental, high-performance training subsystem within Llama Factory designed for advanced distributed training scenarios. Unlike the v0 engine which relies heavily on Hugging Face `Trainer` abstractions, the v1 engine introduces a modular architecture centered around a unified distributed interface, flexible batching strategies, and native support for FSDP2 and DeepSpeed.

## System Architecture

The v1 engine is built on a layered architecture that separates hardware acceleration, data orchestration, and model sharding logic.

### Core Components and Data Flow

The training process follows a structured lifecycle managed by `BaseTrainer` [src/llamafactory/v1/core/base_trainer.py:17-28]():
1.  **Initialization**: Setup of `BatchGenerator`, `ModelEngine`, and distributed backends.
2.  **Model Sharding**: Applying FSDP2 or DeepSpeed ZeRO-3 strategies.
3.  **Training Loop**: Executing micro-batch iterations with gradient accumulation.

**v1 Engine Architecture Diagram**
```mermaid
graph TD
    subgraph "Launcher Layer"
        CLI["llamafactory-cli sft/dpo/rm"] --> Launcher["launcher.py"]
    end

    subgraph "Core Engine"
        Launcher --> ModelEngine["ModelEngine"]
        Launcher --> DataEngine["DataEngine"]
        ModelEngine --> BaseTrainer["BaseTrainer (SFT/DPO/RM)"]
    end

    subgraph "Distributed Interface"
        BaseTrainer --> DistIntf["DistributedInterface"]
        DistIntf --> FSDP2["FSDP2Engine"]
        DistIntf --> DS["DeepSpeedEngine"]
    end

    subgraph "Data Pipeline"
        DataEngine --> Renderer["Renderer"]
        Renderer --> BatchGen["BatchGenerator"]
        BatchGen --> Plugin["BatchingPlugin (Normal/Padding-Free/Dynamic)"]
    end

    BaseTrainer --> TrainingLoop["Training Loop"]
```
Sources: [src/llamafactory/v1/launcher.py:31-185](), [src/llamafactory/v1/core/base_trainer.py:56-117](), [src/llamafactory/v1/core/model_engine.py:48-93](), [src/llamafactory/v1/accelerator/interface.py:122-180]()

## Distributed Interface and Parallelism

The `DistributedInterface` provides a singleton abstraction for managing complex parallelism topologies [src/llamafactory/v1/accelerator/interface.py:122-133](). It uses a `DeviceMesh` to coordinate different dimensions of parallelism [src/llamafactory/v1/accelerator/interface.py:165-174]().

### Parallelism Dimensions (`Dim`)
The engine defines four primary dimensions of parallelism [src/llamafactory/v1/accelerator/interface.py:49-55]():
*   `DP` (Data Parallel): Standard data distribution across ranks.
*   `CP` (Context Parallel): Sharding sequences across ranks (e.g., Ulysses) [src/llamafactory/v1/core/base_trainer.py:155-162]().
*   `MP_REPLICATE`: Model replication.
*   `MP_SHARD`: Model sharding (Tensor Parallelism).

Sources: [src/llamafactory/v1/accelerator/interface.py:49-120](), [src/llamafactory/v1/core/base_trainer.py:74-76]()

## Data Pipeline and Batching

The v1 data pipeline introduces the `Renderer` and `BatchingPlugin` system to handle multimodal data and efficient sequence packing.

### DataEngine and Renderer
*   **DataEngine**: Manages dataset loading and sample conversion [src/llamafactory/v1/core/data_engine.py]().
*   **Renderer**: Transforms raw `Sample` objects into `ModelInput` tensors, handling chat templates and multimodal media placeholders [src/llamafactory/v1/core/rendering.py](), [src/llamafactory/v1/core/model_engine.py:70-71]().
*   **DataConverterPlugin**: Normalizes different formats (Alpaca, ShareGPT) into a unified `SFTSample` or `DPOSample` structure [src/llamafactory/v1/plugins/data_plugins/converter.py:126-193]().

### Batching Strategies
The `BatchingPlugin` system allows for various strategies to optimize throughput [src/llamafactory/v1/plugins/trainer_plugins/batching.py:30-32]():

| Strategy | Description | Implementation |
| :--- | :--- | :--- |
| **Normal** | Standard padding to `cutoff_len`. | `BaseBatcher` default |
| **Padding-Free** | Packs multiple samples into a single sequence without padding, requiring FlashAttention-2. | `PaddingFreeBatcher` [src/llamafactory/v1/plugins/trainer_plugins/batching.py:161-203]() |
| **Dynamic** | Groups samples to fit a token budget per micro-batch, reducing wasted computation on padding. | `DynamicBatcher` [src/llamafactory/v1/plugins/trainer_plugins/batching.py:206-210]() |

Sources: [src/llamafactory/v1/core/utils/batching.py:157-185](), [src/llamafactory/v1/plugins/trainer_plugins/batching.py:60-120](), [tests_v1/core/utils/test_batching.py:49-71]()

## Distributed Training Engines

The v1 engine supports two primary backends for sharded training.

### FSDP2 Engine
The `FSDP2Engine` implements PyTorch's Fully Sharded Data Parallel (version 2). It features:
*   **Dtype Safety**: Automatically registers forward pre-hooks on `LayerNorm` to ensure weight dtype consistency during recomputation [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:76-94]().
*   **Distributed Checkpointing (DCP)**: Saves model and optimizer states in a sharded format for efficient resumption [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:136-148]().
*   **Mixed Precision**: Configurable `bf16` or `fp32` policies [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:187-195]().

### DeepSpeed Engine
The `DeepSpeedEngine` integrates ZeRO-3 sharding. It is required when using specific DeepSpeed features but currently does not support Context Parallelism (`CP`) in the v1 engine [src/llamafactory/v1/core/base_trainer.py:100-102]().

Sources: [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:181-205](), [src/llamafactory/v1/core/base_trainer.py:97-116]()

## V1 Trainers vs V0 Trainers

V1 trainers are designed to be "Hugging Face free" in their internal execution loop to allow for maximum control over distributed states.

| Feature | v0 Trainers (HF-based) | v1 Trainers (Native) |
| :--- | :--- | :--- |
| **Base Class** | `transformers.Trainer` | `llamafactory.v1.core.BaseTrainer` |
| **Batching** | Standard HF Collators | `BatchGenerator` + `BatchingPlugin` |
| **Distributed** | `accelerate` | `DistributedInterface` (Native FSDP2/DS) |
| **Multimodal** | Manual patching | Native `Renderer` pipeline |
| **Checkpointing** | `safetensors` / `bin` | `torch.distributed.checkpoint` (DCP) |

**Code Entity Space: Trainer Hierarchy**
```mermaid
classDiagram
    class BaseTrainer {
        +args: TrainingArguments
        +model: HFModel
        +renderer: Renderer
        +_shard_model()
        +_init_optimizer()
        +train()
    }
    class SFTTrainer {
        +run_sft()
        +compute_loss()
    }
    class DPOTrainer {
        +run_dpo()
        +compute_preference_loss()
    }
    class RMTrainer {
        +run_rm()
    }

    BaseTrainer <|-- SFTTrainer
    BaseTrainer <|-- DPOTrainer
    BaseTrainer <|-- RMTrainer
```
Sources: [src/llamafactory/v1/core/base_trainer.py:56-64](), [src/llamafactory/v1/trainers/sft_trainer.py](), [src/llamafactory/v1/trainers/dpo_trainer.py](), [src/llamafactory/v1/trainers/rm_trainer.py]()

## Launcher and CLI

The v1 engine uses a specialized launcher that detects multi-GPU environments and automatically wraps execution with `torchrun` if `FORCE_TORCHRUN` is enabled or multiple devices are detected [src/llamafactory/v1/launcher.py:48-50]().

**Commands**:
*   `llamafactory-cli sft`: Supervised Fine-Tuning [src/llamafactory/v1/launcher.py:144-147]().
*   `llamafactory-cli dpo`: Direct Preference Optimization [src/llamafactory/v1/launcher.py:148-151]().
*   `llamafactory-cli rm`: Reward Modeling [src/llamafactory/v1/launcher.py:152-155]().

Sources: [src/llamafactory/v1/launcher.py:31-72](), [src/llamafactory/v1/launcher.py:161-185]()

---

# Page: v1 Plugin System

# v1 Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/v1_multimodal_demo.jsonl](data/v1_multimodal_demo.jsonl)
- [data/v1_multimodal_demo.yaml](data/v1_multimodal_demo.yaml)
- [examples/v1/train_batching_strategy/train_full_fsdp2_dynamic_padding_free.yaml](examples/v1/train_batching_strategy/train_full_fsdp2_dynamic_padding_free.yaml)
- [examples/v1/train_batching_strategy/train_full_fsdp2_padding_free.yaml](examples/v1/train_batching_strategy/train_full_fsdp2_padding_free.yaml)
- [examples/v1/train_full/train_full_liger_kernel.yaml](examples/v1/train_full/train_full_liger_kernel.yaml)
- [examples/v1/train_full/train_full_muon.yaml](examples/v1/train_full/train_full_muon.yaml)
- [examples/v1/train_full/train_full_ulysses_cp.yaml](examples/v1/train_full/train_full_ulysses_cp.yaml)
- [examples/v1/train_full/train_multimodal.yaml](examples/v1/train_full/train_multimodal.yaml)
- [src/llamafactory/v1/core/rendering/format.py](src/llamafactory/v1/core/rendering/format.py)
- [src/llamafactory/v1/core/rendering/rendering.py](src/llamafactory/v1/core/rendering/rendering.py)
- [src/llamafactory/v1/core/utils/collation.py](src/llamafactory/v1/core/utils/collation.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/base.py](src/llamafactory/v1/plugins/model_plugins/kernels/base.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/interface.py](src/llamafactory/v1/plugins/model_plugins/kernels/interface.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py](src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_fused_moe.py](src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_fused_moe.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_swiglu.py](src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_swiglu.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/ops/rms_norm/npu_rms_norm.py](src/llamafactory/v1/plugins/model_plugins/kernels/ops/rms_norm/npu_rms_norm.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/ops/rope/npu_rope.py](src/llamafactory/v1/plugins/model_plugins/kernels/ops/rope/npu_rope.py)
- [src/llamafactory/v1/plugins/model_plugins/parallelization/seq_comm.py](src/llamafactory/v1/plugins/model_plugins/parallelization/seq_comm.py)
- [src/llamafactory/v1/plugins/model_plugins/parallelization/sequence_parallel.py](src/llamafactory/v1/plugins/model_plugins/parallelization/sequence_parallel.py)
- [src/llamafactory/v1/plugins/model_plugins/parallelization/ulysses.py](src/llamafactory/v1/plugins/model_plugins/parallelization/ulysses.py)
- [src/llamafactory/v1/plugins/model_plugins/peft.py](src/llamafactory/v1/plugins/model_plugins/peft.py)
- [src/llamafactory/v1/plugins/model_plugins/quantization.py](src/llamafactory/v1/plugins/model_plugins/quantization.py)
- [src/llamafactory/v1/plugins/trainer_plugins/optimizers/__init__.py](src/llamafactory/v1/plugins/trainer_plugins/optimizers/__init__.py)
- [src/llamafactory/v1/plugins/trainer_plugins/optimizers/muon_optimizer.py](src/llamafactory/v1/plugins/trainer_plugins/optimizers/muon_optimizer.py)
- [src/llamafactory/v1/utils/packages.py](src/llamafactory/v1/utils/packages.py)
- [tests_v1/plugins/model_plugins/test_kernel_plugin.py](tests_v1/plugins/model_plugins/test_kernel_plugin.py)
- [tests_v1/plugins/model_plugins/test_quantization_plugin.py](tests_v1/plugins/model_plugins/test_quantization_plugin.py)
- [tests_v1/plugins/model_plugins/test_ulysses_cp.py](tests_v1/plugins/model_plugins/test_ulysses_cp.py)

</details>



The v1 plugin architecture provides a modular framework for extending the LLaMA Factory v1 engine. It facilitates the integration of hardware-specific kernels, advanced parameter-efficient fine-tuning (PEFT) methods, distributed parallelization strategies, and optimized training components.

## Plugin Architecture Overview

The system is built upon a registry-based pattern where plugins inherit from `BasePlugin` and are registered via decorators. This allows the engine to dynamically load and apply optimizations based on configuration.

### Core Registry Classes
*   **`BasePlugin`**: The abstract base class for all plugins, defining the standard interface for parameter parsing and execution [src/llamafactory/v1/utils/plugin.py]().
*   **`KernelPlugin`**: A specialized registry for hardware-accelerated operations (e.g., NPU fused kernels) [src/llamafactory/v1/plugins/model_plugins/kernels/base.py:41-41]().
*   **`DataConverterPlugin`**: Registry for converting raw data formats into the internal `Sample` hierarchy.

### System Entity Mapping
The following diagram illustrates how natural language configuration keys map to specific plugin implementations in the codebase.

**Plugin Registry Mapping**
```mermaid
graph TD
    subgraph "Natural Language Config"
        K_CFG["kernel_config: {name: 'npu_fused_moe'}"]
        P_CFG["peft_config: {name: 'lora'}"]
        SP_CFG["cp_mode: 'ulysses'"]
    end

    subgraph "Code Entity Space"
        KP["KernelPlugin('npu_fused_moe')"]
        NP["NpuFusedMoEKernel"]
        PP["PeftPlugin('lora')"]
        LP["get_lora_model()"]
        SPP["SequenceParallelModelPlugin('ulysses')"]
        USP["apply_sequence_parallel()"]
    end

    K_CFG --> KP
    KP --> NP
    P_CFG --> PP
    PP --> LP
    SP_CFG --> SPP
    SPP --> USP
```
Sources: [src/llamafactory/v1/plugins/model_plugins/kernels/interface.py:57-57](), [src/llamafactory/v1/plugins/model_plugins/peft.py:158-159](), [src/llamafactory/v1/plugins/model_plugins/parallelization/sequence_parallel.py:84-85]()

---

## Model Plugins

Model plugins modify the architecture or execution flow of the model during initialization.

### PEFT Plugin
The `PeftPlugin` handles adapter-based fine-tuning and parameter freezing.
*   **LoRA**: Implemented via `get_lora_model`. It supports `r`, `lora_alpha`, `use_rslora`, and `use_dora` [src/llamafactory/v1/plugins/model_plugins/peft.py:33-64](). It automatically detects all linear modules if `target_modules` is set to "all" [src/llamafactory/v1/plugins/model_plugins/peft.py:171-172]().
*   **Freeze**: Implemented via `FreezeParams`, allowing a specific number of layers to remain trainable [src/llamafactory/v1/plugins/model_plugins/peft.py:67-80]().
*   **Adapter Management**: Includes utilities for `merge_adapters` and `load_adapter` to handle multi-adapter inference and resumed training [src/llamafactory/v1/plugins/model_plugins/peft.py:101-155]().

### Parallelization Plugins
v1 supports **Sequence Parallelism (SP)** via the `SequenceParallelModelPlugin`.
*   **Ulysses**: Implemented in `apply_sequence_parallel`, it replaces the standard `_flash_attention_forward` with `new_flash_attn_forward` [src/llamafactory/v1/plugins/model_plugins/parallelization/sequence_parallel.py:85-129]().
*   **Communication**: Uses `SeqAllToAll4D` to perform `all_to_all` operations on Query, Key, and Value tensors across the sequence dimension [src/llamafactory/v1/plugins/model_plugins/parallelization/ulysses.py:118-120]().
*   **Loss Calculation**: The `sequence_parallel_loss` function synchronizes labels and loss weights across the CP (Context Parallel) group using `dist.all_gather` to ensure correct gradient computation [src/llamafactory/v1/plugins/model_plugins/parallelization/sequence_parallel.py:155-190]().

### Quantization Plugin
Handles model compression using standard backends like `bitsandbytes` or `hqq` during the loading phase.

Sources: [src/llamafactory/v1/plugins/model_plugins/peft.py](), [src/llamafactory/v1/plugins/model_plugins/parallelization/sequence_parallel.py](), [src/llamafactory/v1/plugins/model_plugins/parallelization/ulysses.py]()

---

## Kernel Ops Registry

LLaMA Factory v1 features a robust kernel registry for hardware-specific optimizations, particularly for Huawei NPU (Ascend) and NVIDIA CUDA.

### Registry Interface
The `apply_kernels` function serves as the entry point, dispatching to specific `KernelPlugin` instances based on the `kernel_config.name` parameter [src/llamafactory/v1/plugins/model_plugins/kernels/interface.py:43-59]().

### Supported Kernels
| Kernel Name | Target Hardware | Description |
| :--- | :--- | :--- |
| `npu_fused_moe` | NPU | Uses `npu_moe_token_permute` and `npu_grouped_matmul` (GMM) for optimized MoE routing [src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_fused_moe.py:203-207](). |
| `npu_fused_rmsnorm` | NPU | Replaces `forward` with `torch_npu.npu_rms_norm`. Supports standard, residual, and gated variants [src/llamafactory/v1/plugins/model_plugins/kernels/ops/rms_norm/npu_rms_norm.py:44-117](). |
| `npu_fused_rope` | NPU | Monkey-patches `apply_rotary_pos_emb` using `torch_npu.npu_rotary_mul` with support for Partial RoPE [src/llamafactory/v1/plugins/model_plugins/kernels/ops/rope/npu_rope.py:43-75](). |
| `npu_fused_swiglu` | NPU | Fused activation for MLP layers. |
| `cuda_fused_moe` | CUDA | Fused MoE kernels for NVIDIA GPUs. |
| `liger_kernel` | CUDA | Integration of Liger Kernel for memory-efficient training [src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py](). |

### Kernel Application Flow
```mermaid
sequenceDiagram
    participant C as Config (YAML)
    participant I as interface.apply_kernels
    participant R as KernelPlugin Registry
    participant K as NpuRMSNormKernel
    participant M as HF Model

    C->>I: kernel_config: {name: "npu_fused_rmsnorm"}
    I->>R: get("npu_fused_rmsnorm")
    R->>K: apply(model)
    K->>K: check_device() & check_deps()
    K->>M: patch module.forward with npu_rms_norm_forward
    M-->>I: Patched Model
```
Sources: [src/llamafactory/v1/plugins/model_plugins/kernels/interface.py:57-57](), [src/llamafactory/v1/plugins/model_plugins/kernels/ops/rms_norm/npu_rms_norm.py:158-193]()

---

## Trainer Plugins

Trainer plugins extend the execution capabilities of the v1 training engines (FSDP2/DeepSpeed).

### Distributed Engines
*   **FSDP2Engine**: Implements PyTorch FSDP2 for sharded data parallelism.
*   **DeepSpeedEngine**: Integrates DeepSpeed ZeRO-2/3.

### Optimizers: Muon
v1 includes a plugin for the **Muon** optimizer, an orthogonalized gradient descent method.
*   **Implementation**: Defined in `Muon` class, it applies Newton-Schulz iteration for orthogonalization [src/llamafactory/v1/plugins/trainer_plugins/optimizers/muon_optimizer.py]().
*   **Usage**: Enabled via `optimizer: muon` in the training YAML [examples/v1/train_full/train_full_muon.yaml]().

### Batching Strategies
Plugins control how data is batched for the engine:
*   **Normal**: Standard padding to max length.
*   **Padding-free**: Uses varlen attention to avoid computation on padding tokens [examples/v1/train_batching_strategy/train_full_fsdp2_padding_free.yaml:19-19]().
*   **Dynamic Padding-free**: Dynamically adjusts batching based on sequence length distributions [examples/v1/train_batching_strategy/train_full_fsdp2_dynamic_padding_free.yaml:19-19]().

Sources: [src/llamafactory/v1/plugins/trainer_plugins/optimizers/muon_optimizer.py](), [examples/v1/train_batching_strategy/train_full_fsdp2_padding_free.yaml](), [examples/v1/train_batching_strategy/train_full_fsdp2_dynamic_padding_free.yaml]()

---

## Data Plugins

Data plugins handle the transformation of raw inputs into the `Sample` objects required by the `DataEngine`.

### DataConverterPlugin
Converters translate specific formats (e.g., Alpaca, ShareGPT) into the internal representation.
*   **alpaca_converter**: Processes instruction-input-output triplets.
*   **sharegpt_converter**: Processes multi-turn conversations.
*   **pair_converter**: Processes chosen-rejected pairs for DPO/RLHF.

### Collation and Rendering
*   **Renderer Pipeline**: Handles the application of chat templates to `Sample` objects [src/llamafactory/v1/core/rendering/rendering.py]().
*   **MultiModalDataCollator**: A specialized collator that handles mixed text and vision tensors, ensuring correct padding and device placement [src/llamafactory/v1/core/utils/collation.py]().

Sources: [src/llamafactory/v1/core/rendering/rendering.py](), [src/llamafactory/v1/core/utils/collation.py]()

---

# Page: Hyper-Parallel and MCA Training

# Hyper-Parallel and MCA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [docker/docker-cuda/Dockerfile.mbridge](docker/docker-cuda/Dockerfile.mbridge)
- [docker/docker-cuda/Dockerfile.megatron](docker/docker-cuda/Dockerfile.megatron)
- [docker/docker-cuda/README.md](docker/docker-cuda/README.md)
- [examples/megatron/qwen2_vl_full.yaml](examples/megatron/qwen2_vl_full.yaml)
- [examples/megatron/qwen3_moe_full.yaml](examples/megatron/qwen3_moe_full.yaml)
- [examples/megatron_bridge/llama3_sft.yaml](examples/megatron_bridge/llama3_sft.yaml)
- [scripts/dcp2hf.py](scripts/dcp2hf.py)
- [scripts/hf2dcp.py](scripts/hf2dcp.py)
- [scripts/megatron_merge.py](scripts/megatron_merge.py)
- [src/llamafactory/hparams/__init__.py](src/llamafactory/hparams/__init__.py)
- [src/llamafactory/hparams/megatron_bridge_args.py](src/llamafactory/hparams/megatron_bridge_args.py)
- [src/llamafactory/model/model_utils/embedding.py](src/llamafactory/model/model_utils/embedding.py)
- [src/llamafactory/train/hyper_parallel/__init__.py](src/llamafactory/train/hyper_parallel/__init__.py)
- [src/llamafactory/train/hyper_parallel/trainer.py](src/llamafactory/train/hyper_parallel/trainer.py)
- [src/llamafactory/train/hyper_parallel/workflow.py](src/llamafactory/train/hyper_parallel/workflow.py)
- [src/llamafactory/train/mca/trainer.py](src/llamafactory/train/mca/trainer.py)
- [src/llamafactory/train/mca/workflow.py](src/llamafactory/train/mca/workflow.py)
- [src/llamafactory/train/megatron_bridge/__init__.py](src/llamafactory/train/megatron_bridge/__init__.py)
- [src/llamafactory/v1/core/utils/checkpoint.py](src/llamafactory/v1/core/utils/checkpoint.py)
- [src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py](src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py)
- [src/llamafactory/v1/trainers/rm_trainer.py](src/llamafactory/v1/trainers/rm_trainer.py)
- [src/llamafactory/v1/utils/callbacks/logging_callback.py](src/llamafactory/v1/utils/callbacks/logging_callback.py)
- [src/llamafactory/webui/components/eval.py](src/llamafactory/webui/components/eval.py)

</details>



This section documents the integration of advanced distributed training technologies into LLaMA Factory, specifically focusing on the **Hyper-Parallel** (HSDP/CP) framework and the **Multi-head Control Adapter (MCA)** workflow powered by `mcore_adapter`. These features enable training extremely large models or long-context sequences by leveraging sophisticated parallelism strategies and the Megatron-Core ecosystem.

## Hyper-Parallel Training

The Hyper-Parallel integration allows LLaMA Factory to utilize `hyper_parallel`, a framework that extends PyTorch's FSDP2 with advanced features like Context Parallelism (CP) and optimized activation management.

### HyperParallelTrainer and Workflow
The `HyperParallelTrainer` class inherits from `CustomSeq2SeqTrainer` and overrides the model preparation and distributed orchestration logic to use Hyper-Parallel primitives instead of standard Accelerate FSDP2.

- **Model Preparation**: The trainer replaces standard FSDP2 preparation with `fsdp2_prepare_model` and `cp_prepare_model` from the `hyper_parallel` library [src/llamafactory/train/hyper_parallel/trainer.py:178-182]().
- **Gradient Clipping**: It patches the accelerator's gradient clipping to use `hp_clip_grad_norm_`, which is aware of the Hyper-Parallel sharding strategy [src/llamafactory/train/hyper_parallel/trainer.py:198-202]().
- **Activation Optimization**: A key feature is `setup_activation_optimization`, which installs optimized gradient checkpointing. When enabled, native Hugging Face gradient checkpointing is disabled to prevent conflicts [src/llamafactory/train/hyper_parallel/workflow.py:57-58]().

### Data Flow for Context Parallelism (CP)
When `hyper_parallel_cp_size > 1`, the trainer utilizes a specialized `_CPBatchRepeatedBatchSampler` to ensure that logical batches are repeated across CP peers so they operate on the same samples [src/llamafactory/train/hyper_parallel/trainer.py:54-57]().

| Component | Responsibility |
| :--- | :--- |
| `_prepare_hp_args` | Loads `HyperParallelArguments` and overrides `disable_gradient_checkpointing` if activation optimization is active [src/llamafactory/train/hyper_parallel/workflow.py:41-59](). |
| `HyperParallelTrainer` | Orchestrates the training loop, handling HSDP (Hybrid Sharded Data Parallel) and CP synchronization [src/llamafactory/train/hyper_parallel/trainer.py:135-150](). |
| `shard_inputs_for_cp` | Splits input tensors along the sequence dimension across the CP group [src/llamafactory/train/hyper_parallel/trainer.py:43](). |

**Sources:** [src/llamafactory/train/hyper_parallel/trainer.py:15-46](), [src/llamafactory/train/hyper_parallel/workflow.py:41-59](), [src/llamafactory/train/hyper_parallel/trainer.py:135-182]()

---

## MCA (Multi-head Control Adapter) Training

MCA training utilizes the `mcore_adapter` library to bridge Hugging Face models with Megatron-Core (mcore). This workflow is essential for training models like Qwen2-VL or Qwen3-MoE using Megatron-style parallelism while maintaining compatibility with LLaMA Factory's data pipeline.

### MCA Architecture and Code Entities
The following diagram maps the MCA training components to their code entities:

```mermaid
graph TD
    subgraph "Data Space"
        DS["get_dataset()"] --> DCW["_data_collator_wrapper"]
    end

    subgraph "MCA Training Engine"
        DCW --> McaTrainer["CustomMcaTrainer / McaDPOTrainer"]
        McaTrainer --> McaModel["mcore_adapter.AutoModel"]
    end

    subgraph "Megatron-Core Bridge"
        McaModel --> MB["Megatron Bridge"]
        MB --> DCP["Distributed Checkpoint (DCP)"]
    end

    style McaTrainer stroke-width:2px
    style McaModel stroke-width:2px
```
**Sources:** [src/llamafactory/train/mca/workflow.py:45-50](), [src/llamafactory/train/mca/workflow.py:163-186]()

### Key Classes and Functions
- **`CustomMcaTrainer`**: A specialized trainer for SFT/PT stages using `mcore_adapter` [src/llamafactory/train/mca/workflow.py:49]().
- **`McaDPOTrainer`**: Integrated from `mcore_adapter.trainer` for preference alignment [src/llamafactory/train/mca/workflow.py:46]().
- **`_data_collator_wrapper`**: A critical utility that handles the sequence shift logic required by MCA. It adjusts `input_ids` and `labels` by slicing (e.g., `labels = labels[1:]`) because the MCA model internally handles the shift [src/llamafactory/train/mca/workflow.py:62-90]().
- **`_freeze_model_parameters`**: Specifically handles parameter freezing for multimodal models (e.g., `qwen2_vl`), allowing users to freeze the vision tower or language model via `FinetuningArguments` [src/llamafactory/train/mca/workflow.py:112-140]().

**Sources:** [src/llamafactory/train/mca/workflow.py:42-50](), [src/llamafactory/train/mca/workflow.py:62-90](), [src/llamafactory/train/mca/workflow.py:112-140]()

---

## Megatron Checkpoint Conversion

Training with MCA and Megatron-Core often involves moving between Hugging Face (HF) formats and Megatron Distributed Checkpoints (DCP). LLaMA Factory provides scripts to automate this process.

### Conversion Scripts
- **`hf2dcp.py`**: Converts a standard Hugging Face model/checkpoint into the Megatron DCP format required for MCA training.
- **`dcp2hf.py`**: Converts Megatron DCP checkpoints back into Hugging Face format for inference or deployment.
- **`megatron_merge.py`**: Handles merging of sharded Megatron checkpoints.

### Megatron Bridge Integration
The "Megatron Bridge" refers to the layer that allows LLaMA Factory's `TrainingArguments` to be translated into Megatron-Core configurations.

```mermaid
graph LR
    HF_Config["ModelArguments / FinetuningArguments"] -- "megatron_bridge_args.py" --> MCore_Config["Megatron-Core Config"]
    MCore_Config --> Training["MCA Training Workflow"]
    Training -- "Save" --> DCP_CKPT["Distributed Checkpoint (DCP)"]
    DCP_CKPT -- "dcp2hf.py" --> HF_CKPT["HF SafeTensors"]
```

| Feature | Implementation |
| :--- | :--- |
| Model Loading | `mcore_adapter.models.AutoModel.from_pretrained` [src/llamafactory/train/mca/workflow.py:180]() |
| Model Support | Validated against `MCA_SUPPORTED_MODELS` [src/llamafactory/train/mca/workflow.py:105]() |
| Multi-modal Support | Built-in for Qwen VL series via `AutoModelForImageTextToText` meta-device building [src/llamafactory/train/mca/workflow.py:142-161]() |

**Sources:** [src/llamafactory/train/mca/workflow.py:105-109](), [src/llamafactory/train/mca/workflow.py:142-161](), [src/llamafactory/train/mca/workflow.py:180](), [src/llamafactory/hparams/megatron_bridge_args.py]() (implied by title)

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



This page gives an overview of how LLaMA Factory exposes trained and pre-trained models for inference: the engine abstraction layer, the `ChatModel` wrapper, the OpenAI-compatible HTTP API, and tool calling support. It covers the components in `src/llamafactory/chat/`. For detailed engine internals see [Inference Engines](#8.1); for the `ChatModel` Python API see [ChatModel Interface](#8.2); for the HTTP server see [OpenAI-style API](#8.3); for tool/function calling see [Tool Calling and Function Use](#8.4).

---

## System Overview

The inference layer sits between the CLI/API entry points and the underlying model backends. All inference requests go through a `ChatModel` instance, which delegates to one of four concrete `BaseEngine` implementations depending on the `infer_backend` argument.

**Inference Architecture**

```mermaid
graph TD
    CLI["llamafactory-cli chat"]
    API["llamafactory-cli api"]
    WEBCHAT["llamafactory-cli webchat"]
    PYAPI["Python: ChatModel(args)"]

    CM["ChatModel\nchat_model.py"]

    subgraph Engines["Inference Engines (chat/)"]
        HFE["HuggingfaceEngine\nhf_engine.py"]
        VLLM["VllmEngine\nvllm_engine.py"]
        SGL["SGLangEngine\nsglang_engine.py"]
        KT["KTransformersEngine\nkt_engine.py"]
    end

    subgraph Backend["Underlying Backends"]
        HFM["model.generate\n(transformers)"]
        VBK["AsyncLLMEngine\n(vllm)"]
        SBK["HTTP subprocess\n(sglang)"]
        KBK["KTransformers runtime"]
    end

    CLI --> CM
    API --> CM
    WEBCHAT --> CM
    PYAPI --> CM

    CM --> HFE
    CM --> VLLM
    CM --> SGL
    CM --> KT

    HFE --> HFM
    VLLM --> VBK
    SGL --> SBK
    KT --> KBK
```

Sources: [src/llamafactory/chat/chat_model.py:39-75](), [src/llamafactory/chat/base_engine.py:39-98](), [src/llamafactory/launcher.py:136-167]()

---

## Entry Points

Three CLI commands invoke the inference stack:

| Command | Launcher target | Description |
|---|---|---|
| `llamafactory-cli chat` | `run_chat()` in `chat_model.py` | Interactive CLI chat loop |
| `llamafactory-cli api` | `run_api()` in `api/app.py` | OpenAI-compatible HTTP server |
| `llamafactory-cli webchat` | `run_web_demo()` in `webui/interface.py` | Gradio single-model chat demo |

All three commands parse inference arguments via `get_infer_args()` and instantiate a `ChatModel` (or equivalent) with the resulting argument objects.

Sources: [src/llamafactory/launcher.py:136-167](), [src/llamafactory/chat/chat_model.py:163-171]()

---

## Backend Abstraction

### `BaseEngine` and `Response`

`BaseEngine` ([src/llamafactory/chat/base_engine.py:39-98]()) is the abstract base class all engine implementations must satisfy. `Response` is a plain dataclass returned by every `chat()` call.

```mermaid
classDiagram
    class Response {
        +str response_text
        +int response_length
        +int prompt_length
        +str finish_reason
    }

    class BaseEngine {
        <<abstract>>
        +EngineName name
        +model
        +tokenizer
        +bool can_generate
        +Template template
        +dict generating_args
        +chat(messages, system, tools, images, videos, audios) list~Response~
        +stream_chat(messages, system, tools, images, videos, audios) AsyncGenerator
        +get_scores(batch_input) list~float~
    }

    class HuggingfaceEngine {
        +asyncio.Semaphore semaphore
        +chat()
        +stream_chat()
        +get_scores()
    }

    class VllmEngine {
        +AsyncLLMEngine model
        +LoRARequest lora_request
        +chat()
        +stream_chat()
        +get_scores()
    }

    class SGLangEngine {
        +str base_url
        +server_process
        +chat()
        +stream_chat()
        +get_scores()
    }

    class KTransformersEngine {
        +chat()
        +stream_chat()
        +get_scores()
    }

    BaseEngine <|-- HuggingfaceEngine
    BaseEngine <|-- VllmEngine
    BaseEngine <|-- SGLangEngine
    BaseEngine <|-- KTransformersEngine
    BaseEngine ..> Response
```

Sources: [src/llamafactory/chat/base_engine.py:31-98](), [src/llamafactory/chat/hf_engine.py:44-70](), [src/llamafactory/chat/vllm_engine.py:46-109](), [src/llamafactory/chat/sglang_engine.py:46-128]()

### Backend Selection

`ChatModel.__init__()` reads `model_args.infer_backend` (an `EngineName` enum value) and imports the corresponding engine class:

| `infer_backend` value | Engine class | Required package |
|---|---|---|
| `huggingface` | `HuggingfaceEngine` | `transformers` (always available) |
| `vllm` | `VllmEngine` | `vllm` |
| `sglang` | `SGLangEngine` | `sglang[all]` |
| `ktransformers` | `KTransformersEngine` | `ktransformers` |

Sources: [src/llamafactory/chat/chat_model.py:47-75]()

---

## ChatModel

`ChatModel` ([src/llamafactory/chat/chat_model.py:39-171]()) is the single public class most callers use directly. It wraps a `BaseEngine` and exposes both synchronous and asynchronous methods.

The synchronous methods (`chat`, `stream_chat`, `get_scores`) run the underlying async engine methods on a dedicated background event loop thread (`_thread`), so they can be called from regular (non-async) Python code.

**ChatModel method pairs**

| Sync method | Async counterpart | Returns |
|---|---|---|
| `chat()` | `achat()` | `list[Response]` |
| `stream_chat()` | `astream_chat()` | `Generator[str]` / `AsyncGenerator[str]` |
| `get_scores()` | `aget_scores()` | `list[float]` |

**Programmatic usage example**

```python
from llamafactory.chat import ChatModel

model = ChatModel({
    "model_name_or_path": "Qwen/Qwen3-4B-Instruct",
    "template": "qwen3",
    "infer_backend": "huggingface",
})

responses = model.chat([{"role": "user", "content": "Hello"}])
print(responses[0].response_text)

for token in model.stream_chat([{"role": "user", "content": "Hello"}]):
    print(token, end="", flush=True)
```

Sources: [src/llamafactory/chat/chat_model.py:39-162](), [src/llamafactory/chat/chat_model.py:77-79]()

---

## Generation Parameters

Decoding hyperparameters are defined in the `GeneratingArguments` dataclass. These are passed to the engine constructor and stored as `engine.generating_args` (a plain dict).

| Field | Default | Description |
|---|---|---|
| `do_sample` | `True` | Enable sampling; `False` uses greedy decoding |
| `temperature` | `0.95` | Sampling temperature |
| `top_p` | `0.7` | Nucleus sampling threshold |
| `top_k` | `50` | Top-k filtering |
| `max_new_tokens` | `1024` | Maximum tokens to generate |
| `repetition_penalty` | `1.0` | Repetition penalty (1.0 = no penalty) |
| `skip_special_tokens` | `True` | Strip special tokens from output |

Per-request overrides can be passed as `**input_kwargs` to any engine method and take precedence over the defaults.

Sources: [src/llamafactory/chat/hf_engine.py:121-133](), [src/llamafactory/chat/vllm_engine.py:138-148](), [src/llamafactory/chat/hf_engine.py:62]()

---

## Inference Request Flow

The following diagram shows the path a single chat request takes from the caller to a response, using the HuggingFace engine as the representative example.

**HuggingfaceEngine request flow**

```mermaid
sequenceDiagram
    participant Caller
    participant ChatModel
    participant HuggingfaceEngine
    participant Template
    participant Model

    Caller->>ChatModel: chat(messages, system, tools, images)
    ChatModel->>ChatModel: "asyncio.run_coroutine_threadsafe(achat, _loop)"
    ChatModel->>HuggingfaceEngine: "await engine.chat(...)"
    HuggingfaceEngine->>HuggingfaceEngine: "acquire semaphore"
    HuggingfaceEngine->>Template: "mm_plugin.process_messages()"
    Template-->>HuggingfaceEngine: processed messages
    HuggingfaceEngine->>Template: "encode_oneturn(tokenizer, paired_messages)"
    Template-->>HuggingfaceEngine: prompt_ids
    HuggingfaceEngine->>Template: "mm_plugin.process_token_ids()"
    Template-->>HuggingfaceEngine: multimodal token IDs
    HuggingfaceEngine->>Model: "model.generate(gen_kwargs)"
    Model-->>HuggingfaceEngine: generate_output
    HuggingfaceEngine->>HuggingfaceEngine: "tokenizer.batch_decode(response_ids)"
    HuggingfaceEngine-->>ChatModel: "list[Response]"
    ChatModel-->>Caller: "list[Response]"
```

Sources: [src/llamafactory/chat/chat_model.py:81-95](), [src/llamafactory/chat/hf_engine.py:72-117](), [src/llamafactory/chat/hf_engine.py:230-260]()

---

## Engine Comparison

| Feature | `HuggingfaceEngine` | `VllmEngine` | `SGLangEngine` | `KTransformersEngine` |
|---|---|---|---|---|
| Streaming | `TextIteratorStreamer` in a thread | Async token iteration | HTTP chunked streaming | — |
| Concurrency | `asyncio.Semaphore` (default: 1) | Built-in async batching | HTTP server subprocess | — |
| LoRA adapter | Loaded by `load_model()` | `LoRARequest` at generation time | `--lora-paths` at server start | — |
| `get_scores()` | Supported (reward model) | Not supported | Not supported | — |
| Multimodal | `mm_plugin.process_messages()` | `multi_modal_data` dict | `mm_plugin.process_messages()` | — |
| Extra install | None | `pip install vllm` | `pip install sglang[all]` | `pip install ktransformers` |

The `can_generate` flag on each engine is `True` when `finetuning_args.stage == "sft"` and `False` for reward models. `chat()` and `stream_chat()` require `can_generate=True`; `get_scores()` requires `can_generate=False`.

Sources: [src/llamafactory/chat/hf_engine.py:53-60](), [src/llamafactory/chat/vllm_engine.py:63](), [src/llamafactory/chat/sglang_engine.py:74](), [src/llamafactory/chat/hf_engine.py:70](), [src/llamafactory/chat/vllm_engine.py:106-109](), [src/llamafactory/chat/sglang_engine.py:102]()

---

## OpenAI-Style API

Running `llamafactory-cli api` starts a FastAPI HTTP server that wraps a `ChatModel` and exposes endpoints matching the OpenAI Chat Completions protocol. Clients can use the standard `openai` Python client or `curl` against `http://localhost:8000`.

Key endpoints:
- `POST /v1/chat/completions` — streaming and non-streaming chat
- `POST /v1/score/evaluation` — reward model scoring

For full documentation see [OpenAI-style API](#8.3).

Sources: [src/llamafactory/launcher.py:136-139]()

---

## Tool Calling

When a `tools` argument is provided to any engine method, the engine forwards it to the underlying template system. Model-specific formatting and response parsing is handled by the `ToolUtils` abstraction layer. Each supported model family has a corresponding `ToolUtils` subclass (e.g., `Llama3ToolUtils`, `QwenToolUtils`, `GLM4ToolUtils`).

For full documentation see [Tool Calling and Function Use](#8.4).

Sources: [src/llamafactory/chat/hf_engine.py:81-107](), [src/llamafactory/chat/vllm_engine.py:115-135]()

---

## Batch Inference Script

For offline batch evaluation without the HTTP API, `scripts/vllm_infer.py` provides a standalone script that uses vLLM directly. It loads a dataset via `get_dataset()`, runs `LLM.generate()` with `SamplingParams`, and writes predictions to a `.jsonl` file.

```bash
python scripts/vllm_infer.py \
    --model_name_or_path Qwen/Qwen3-4B-Instruct-2507 \
    --template qwen3_nothink \
    --dataset alpaca_en_demo
```

Sources: [scripts/vllm_infer.py:47-280]()

---

# Page: Inference Engines

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)

</details>



## Purpose and Scope

This page explains the four inference backend engines available in LLaMA Factory: HuggingFace, vLLM, SGLang, and KTransformers. Each engine provides different performance characteristics and capabilities for model inference. This page covers the architecture, configuration, and use cases for each engine.

For information about the unified `ChatModel` interface that wraps these engines, see [ChatModel Interface](). For API serving using these engines, see [OpenAI-style API]().

## Overview

LLaMA Factory provides four inference backends that can be selected via the `infer_backend` parameter:

| Engine | Backend Value | Class | Primary Use Case |
|--------|---------------|-------|-----------------|
| HuggingFace | `hf` | `HuggingfaceEngine` | General-purpose inference, reward models |
| vLLM | `vllm` | `VllmEngine` | High-throughput serving, tensor parallelism |
| SGLang | `sglang` | `SGLangEngine` | Distributed serving, advanced KV caching |
| KTransformers | `ktransformers` | `KTransformersEngine` | CPU+GPU heterogeneous inference |

All four engines implement `BaseEngine` from [src/llamafactory/chat/base_engine.py]() and share:
- The same `chat()`, `stream_chat()`, and `get_scores()` async interface.
- Support for multimodal inputs (images, videos, audio) via `mm_plugin`.
- Chat template formatting via `get_template_and_fix_tokenizer`.
- The same `GeneratingArguments` parameter set (temperature, top_p, etc.).

Sources: [src/llamafactory/chat/base_engine.py:1-81](), [src/llamafactory/chat/hf_engine.py:44-52](), [src/llamafactory/chat/vllm_engine.py:46-54](), [src/llamafactory/chat/sglang_engine.py:46-65](), [src/llamafactory/extras/constants.py:126-131]()

## Engine Selection

`ChatModel.__init__` reads `model_args.infer_backend` and instantiates the matching engine class. The selection logic is in [src/llamafactory/chat/chat_model.py:50-85]().

**`BaseEngine` class hierarchy and selection in `ChatModel`**

```mermaid
graph TB
    CM["ChatModel.__init__\nchat_model.py:47"]
    BA["BaseEngine\nbase_engine.py"]
    HF["HuggingfaceEngine\nhf_engine.py\nEngineName.HF"]
    VL["VllmEngine\nvllm_engine.py\nEngineName.VLLM"]
    SG["SGLangEngine\nsglang_engine.py\nEngineName.SGLANG"]
    KT["KTransformersEngine\nkt_engine.py\nEngineName.KT"]

    CM -->|"infer_backend=hf"| HF
    CM -->|"infer_backend=vllm"| VL
    CM -->|"infer_backend=sglang"| SG
    CM -->|"infer_backend=ktransformers"| KT

    HF --> BA
    VL --> BA
    SG --> BA
    KT --> BA
```

**Engine selection guidance:**

| Criterion | Recommended Engine |
|-----------|-------------------|
| Need `get_scores` (reward model) | `hf` |
| Single GPU, low concurrency | `hf` |
| Multi-GPU, high throughput serving | `vllm` |
| Separate server process, prefix caching | `sglang` |
| Heterogeneous CPU+GPU inference | `ktransformers` |

Sources: [src/llamafactory/chat/chat_model.py:50-85](), [src/llamafactory/chat/base_engine.py:30-81]()

## HuggingFace Engine

The `HuggingfaceEngine` class provides inference using the standard Transformers library. It is the most versatile engine, supporting both generative models and reward models.

### Architecture

**`HuggingfaceEngine` internal structure**

```mermaid
graph TB
    subgraph "HuggingfaceEngine hf_engine.py"
        Init["__init__\nlines 45-70\nload_model, Semaphore"]
        ProcessArgs["_process_args\nlines 72-208\nbuild gen_kwargs"]
        ChatStatic["_chat\nlines 210-263\nmodel.generate"]
        StreamStatic["_stream_chat\nlines 265-310\nTextIteratorStreamer+Thread"]
        ScoresStatic["_get_scores\nlines 312-332\nv_head forward"]
        AsyncChat["chat\nlines 334-363\nasyncio.to_thread(_chat)"]
        AsyncStream["stream_chat\nlines 365-399\nasyncio.to_thread(_stream_chat)"]
        AsyncScores["get_scores\nlines 401-412\nasyncio.to_thread(_get_scores)"]
    end

    Init --> AsyncChat
    Init --> AsyncStream
    Init --> AsyncScores
    AsyncChat --> ChatStatic
    AsyncStream --> StreamStatic
    AsyncScores --> ScoresStatic
    ProcessArgs --> ChatStatic
    ProcessArgs --> StreamStatic
```

Sources: [src/llamafactory/chat/hf_engine.py:44-413]()

### Key Features

**Generative Inference** (`can_generate=True` when `finetuning_args.stage == "sft"`):
- Uses `model.generate()` from Transformers [src/llamafactory/chat/hf_engine.py:240]().
- Synchronous generation with thread-based streaming via `TextIteratorStreamer` [src/llamafactory/chat/hf_engine.py:295-302]().
- Supports all standard generation parameters (do_sample, temperature, top_p, top_k, etc.).

**Reward Model Scoring** (`can_generate=False`):
- Loads model with value head for reward modeling [src/llamafactory/chat/hf_engine.py:60]().
- Computes reward scores from final hidden states [src/llamafactory/chat/hf_engine.py:330-332]().
- Used for preference learning stages (RM, DPO, PPO).

**Concurrency Control**:
- Uses `asyncio.Semaphore` to limit concurrent requests [src/llamafactory/chat/hf_engine.py:70]().
- Configurable via `MAX_CONCURRENT` environment variable (default: 1).

**Multimodal Processing**:
- Processes images, videos, and audio through the template's multimodal plugin [src/llamafactory/chat/hf_engine.py:103-105]().
- Handles model-specific inputs (e.g., `pixel_values`, `image_sizes`) [src/llamafactory/chat/hf_engine.py:181-198]().

Sources: [src/llamafactory/chat/hf_engine.py:44-70](), [src/llamafactory/chat/hf_engine.py:334-412]()

## vLLM Engine

The `VllmEngine` class provides high-throughput inference using the vLLM library. It is optimized for serving scenarios with continuous batching, tensor parallelism, and efficient memory management.

### Architecture

**`VllmEngine` structure and vLLM integration**

```mermaid
graph TB
    subgraph "VllmEngine vllm_engine.py"
        Init["__init__\nlines 46-109\nAsyncEngineArgs + LoRARequest"]
        GenerateMethod["_generate\nlines 111-213\nSamplingParams + mm_data"]
        ChatMethod["chat\nlines 215-242\nawait generator"]
        StreamMethod["stream_chat\nlines 244-260\nyield delta_text"]
    end

    subgraph "vLLM library"
        AE["AsyncLLMEngine\nfrom_engine_args(AsyncEngineArgs)"]
        SP["SamplingParams\nn, temperature, top_p, stop_token_ids"]
        LR["LoRARequest\nadapter_name_or_path[0]"]
        RO["RequestOutput\noutputs[].text, finish_reason"]
    end

    subgraph "Engine args built in __init__"
        EA["model, dtype, tensor_parallel_size\ngpu_memory_utilization, max_lora_rank\nlimit_mm_per_prompt"]
        VC["vllm_config dict override\nmodel_args.vllm_config"]
    end

    Init --> EA
    EA --> VC
    VC --> AE
    Init --> LR
    GenerateMethod --> SP
    GenerateMethod --> AE
    AE --> RO
    RO --> ChatMethod
    RO --> StreamMethod
```

Sources: [src/llamafactory/chat/vllm_engine.py:45-264]()

### Key Features

**Asynchronous Engine**:
- Uses `AsyncLLMEngine.from_engine_args()` for async generation [src/llamafactory/chat/vllm_engine.py:105]().
- Continuous batching for high throughput.
- PagedAttention for efficient KV cache management.

**Tensor Parallelism**:
- Automatically distributes model across GPUs [src/llamafactory/chat/vllm_engine.py:78]().
- `tensor_parallel_size` defaults to all available devices via `get_device_count()`.

**LoRA Support**:
- Enables LoRA adapters when `adapter_name_or_path` is provided [src/llamafactory/chat/vllm_engine.py:82]().
- Creates `LoRARequest` for adapter multiplexing [src/llamafactory/chat/vllm_engine.py:107]().
- Configurable `max_lora_rank` parameter [src/llamafactory/chat/vllm_engine.py:83]().

**Quantization Handling**:
- Automatically adjusts dtype for GPTQ models to float16 [src/llamafactory/chat/vllm_engine.py:57-61]().

**Multimodal Limits**:
- Sets limits per prompt: 4 images, 2 videos, 2 audios [src/llamafactory/chat/vllm_engine.py:94]().
- Regularizes media inputs for model compatibility [src/llamafactory/chat/vllm_engine.py:131-133]().

### Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vllm_maxlen` | int | None | Maximum sequence length (context + generation) |
| `vllm_gpu_util` | float | 0.9 | GPU memory utilization fraction |
| `vllm_enforce_eager` | bool | False | Disable CUDA graph for easier debugging |
| `vllm_max_lora_rank` | int | 32 | Maximum LoRA rank for adapter support |
| `vllm_config` | dict | {} | Additional vLLM AsyncEngineArgs parameters |

**Important notes**:
- `get_scores` raises `NotImplementedError` — vLLM does not support reward model scoring [src/llamafactory/chat/vllm_engine.py:262-268]().
- `length_penalty` is silently ignored with a warning [src/llamafactory/chat/vllm_engine.py:150-151]().
- `stop` strings are passed through to `SamplingParams` [src/llamafactory/chat/vllm_engine.py:148]().
- `repetition_penalty` and `top_p` are floored at `1.0` and `1e-5` respectively to satisfy vLLM validation [src/llamafactory/chat/vllm_engine.py:168-174]().

Sources: [src/llamafactory/chat/vllm_engine.py:72-109]()

### Batch Inference Script

The repository includes `scripts/vllm_infer.py`, a standalone script for dataset-level batch inference using vLLM's synchronous `LLM` class. It bypasses `ChatModel` entirely and constructs vLLM inputs directly from tokenized dataset examples.

The script processes the dataset in batches [scripts/vllm_infer.py:152-222]() and supports:
- Multimodal inputs (images, videos) [scripts/vllm_infer.py:160-184]().
- LoRA adapters via `LoRARequest` [scripts/vllm_infer.py:141-143]().
- Pipeline parallelism via `pipeline_parallel_size` parameter [scripts/vllm_infer.py:114]().

Sources: [scripts/vllm_infer.py:47-280]()

## SGLang Engine

The `SGLangEngine` class provides inference through a separate SGLang HTTP server process. It is designed for distributed serving with advanced features like RadixAttention.

### Architecture

**`SGLangEngine` — subprocess server model**

```mermaid
graph TB
    subgraph "SGLangEngine sglang_engine.py"
        Init["__init__\nlines 58-128\nlaunch_server_cmd + wait_for_server"]
        Cleanup["_cleanup_server\nlines 130-138\nterminate_process"]
        Generate["_generate\nlines 140-229\nasyncio.to_thread(stream_request)"]
        ChatMethod["chat\nlines 231-255\niterate generator"]
        StreamMethod["stream_chat\nlines 257-273\nyield delta_text"]
    end

    subgraph "sglang.utils"
        LSC["launch_server_cmd\nreturns (process, port)"]
        WFS["wait_for_server\ntimeout=300s"]
        TP["terminate_process\natexit registered"]
    end

    subgraph "HTTP endpoints"
        GenEndpoint["POST /generate\ninput_ids, sampling_params\nlora_request"]
        InfoEndpoint["GET /get_model_info\nstartup verification"]
        SSE["SSE stream\ndata: JSON lines\ndata: DONE"]
    end

    Init --> LSC
    LSC --> WFS
    WFS --> InfoEndpoint
    Init --> TP
    Generate --> GenEndpoint
    GenEndpoint --> SSE
    SSE --> ChatMethod
    SSE --> StreamMethod
    Cleanup --> TP
```

Sources: [src/llamafactory/chat/sglang_engine.py:46-290]()

### Key Features

**HTTP Server Architecture**:
- Launches server via `sglang.launch_server` [src/llamafactory/chat/sglang_engine.py:87-106]().
- Communicates through REST API at auto-assigned port [src/llamafactory/chat/sglang_engine.py:111]().
- Server process lifecycle managed with `atexit` cleanup [src/llamafactory/chat/sglang_engine.py:112]().

**LoRA Backend**:
- Configurable LoRA backend (e.g., "flashinfer") [src/llamafactory/chat/sglang_engine.py:101]().
- Supports single LoRA per batch (`max-loras-per-batch 1`) [src/llamafactory/chat/sglang_engine.py:100]().
- Disables RadixAttention cache when using LoRA [src/llamafactory/chat/sglang_engine.py:103]().

**Tensor Parallelism**:
- `tp-size` defaults to all available GPUs via `get_device_count()` [src/llamafactory/chat/sglang_engine.py:93]().

**Streaming via Server-Sent Events**:
- Uses `requests.post(..., stream=True)` [src/llamafactory/chat/sglang_engine.py:217]().
- Parses SSE format: `data: {...}` lines [src/llamafactory/chat/sglang_engine.py:221-227]().

Sources: [src/llamafactory/chat/sglang_engine.py:87-128]()

## KTransformers Engine

The `KTransformersEngine` class targets heterogeneous CPU+GPU inference for large models. It is selected with `infer_backend=ktransformers`.

`ChatModel` instantiates it at [src/llamafactory/chat/chat_model.py:74-83]() when `infer_backend == EngineName.KT`.

**Key characteristics**:
- Intended for scenarios where model weights are too large for GPU VRAM alone.
- Offloads computation between CPU and GPU dynamically.
- Does not support reward model scoring via `get_scores`.

Sources: [src/llamafactory/chat/chat_model.py:74-83]()

## Integration with ChatModel

All four engines are accessed through the `ChatModel` class in [src/llamafactory/chat/chat_model.py](). `ChatModel` selects the engine in its `__init__` by comparing `model_args.infer_backend` against `EngineName` enum values and then runs all async engine calls on a dedicated background thread with its own event loop.

**`ChatModel` sync/async method mapping**

```mermaid
graph TB
    subgraph "ChatModel chat_model.py"
        SyncChat["chat()\nlines 91-105\nrun_coroutine_threadsafe"]
        SyncStream["stream_chat()\nlines 120-137\nrun_coroutine_threadsafe"]
        SyncScore["get_scores()\nlines 155-162\nrun_coroutine_threadsafe"]
        AsyncChat["achat()\nlines 107-118"]
        AsyncStream["astream_chat()\nlines 139-153"]
        AsyncScore["aget_scores()\nlines 164-170"]
        Loop["_loop\nnew_event_loop\nbackground Thread"]
    end

    subgraph "BaseEngine interface"
        EChatA["engine.chat() async"]
        EStreamA["engine.stream_chat() async"]
        EScoreA["engine.get_scores() async"]
    end

    SyncChat --> Loop
    SyncStream --> Loop
    SyncScore --> Loop
    Loop --> AsyncChat
    Loop --> AsyncStream
    Loop --> AsyncScore
    AsyncChat --> EChatA
    AsyncStream --> EStreamA
    AsyncScore --> EScoreA
```

The background event loop thread is started at [src/llamafactory/chat/chat_model.py:87-89](). Sync methods submit coroutines to it via `asyncio.run_coroutine_threadsafe` and block until results arrive.

Sources: [src/llamafactory/chat/chat_model.py:47-170](), [src/llamafactory/chat/base_engine.py:30-81]()

---

# Page: ChatModel Interface

# ChatModel Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



This page documents the `ChatModel` class — the primary Python interface for running inference against any supported backend in LLaMA Factory. It covers how `ChatModel` wraps engine implementations, the threading model that bridges synchronous and asynchronous code, all public method signatures, and how to use `ChatModel` directly from Python.

For documentation on the individual engine implementations (HuggingFace, vLLM, SGLang, KTransformers), see [Inference Engines](#8.1). For the OpenAI-compatible HTTP API that uses `ChatModel` internally, see [OpenAI-style API](#8.3).

---

## Overview

`ChatModel` (in `src/llamafactory/chat/chat_model.py`) is the single entry point for programmatic inference. It:

1. Parses inference arguments using `get_infer_args` [src/llamafactory/chat/chat_model.py:48]().
2. Instantiates the appropriate `BaseEngine` subclass based on `infer_backend` [src/llamafactory/chat/chat_model.py:50-75]().
3. Starts a dedicated background asyncio event loop on a daemon thread [src/llamafactory/chat/chat_model.py:77-79]().
4. Exposes matching **synchronous** and **asynchronous** method pairs so callers can use either style [src/llamafactory/chat/chat_model.py:81-160]().

`ChatModel` is used by:
- `run_chat()` — the `llamafactory-cli chat` interactive terminal session [src/llamafactory/chat/chat_model.py:163-211]().
- `src/llamafactory/api/app.py` — the FastAPI-based OpenAI-style server.
- `src/llamafactory/webui/` — the Web UI chat panel.
- Any custom Python script that imports `from llamafactory.chat import ChatModel`.

---

## Class Hierarchy

**Class and interface relationships:**

```mermaid
classDiagram
    class ChatModel {
        +engine: BaseEngine
        +_loop: AbstractEventLoop
        +_thread: Thread
        +chat(messages, system, tools, images, videos, audios, **kwargs) List~Response~
        +achat(messages, ...) Coroutine~List~Response~~
        +stream_chat(messages, ...) Generator~str~
        +astream_chat(messages, ...) AsyncGenerator~str~
        +get_scores(batch_input, **kwargs) List~float~
        +aget_scores(batch_input, **kwargs) Coroutine~List~float~~
    }

    class BaseEngine {
        <<abstract>>
        +name: EngineName
        +model
        +tokenizer
        +can_generate: bool
        +template: Template
        +generating_args: dict
        +chat()*
        +stream_chat()*
        +get_scores()*
    }

    class Response {
        +response_text: str
        +response_length: int
        +prompt_length: int
        +finish_reason: Literal~stop,length~
    }

    class HuggingfaceEngine {
        +semaphore: asyncio.Semaphore
    }
    class VllmEngine
    class SGLangEngine

    ChatModel --> BaseEngine : "wraps"
    BaseEngine <|-- HuggingfaceEngine
    BaseEngine <|-- VllmEngine
    BaseEngine <|-- SGLangEngine
    BaseEngine ..> Response : "returns"
```

Sources: [src/llamafactory/chat/chat_model.py:39-45](), [src/llamafactory/chat/base_engine.py:31-98]()

---

## Initialization

### Constructor

```python
ChatModel(args: Optional[dict[str, Any]] = None)
```

`args` is an optional dictionary of inference configuration keys. If `None`, arguments are read from the CLI [src/llamafactory/chat/chat_model.py:48]().

Internally, the constructor:

1. Calls `get_infer_args(args)` → `(model_args, data_args, finetuning_args, generating_args)` [src/llamafactory/chat/chat_model.py:48]().
2. Checks `model_args.infer_backend` and instantiates the correct engine [src/llamafactory/chat/chat_model.py:50-75]().
3. Creates a new event loop with `asyncio.new_event_loop()` [src/llamafactory/chat/chat_model.py:77]().
4. Starts a daemon `Thread` running `_start_background_loop(self._loop)`, which calls `loop.run_forever()` [src/llamafactory/chat/chat_model.py:34-36]().

**Engine selection logic:**

```mermaid
flowchart TD
    A["ChatModel.__init__(args)"]
    B["get_infer_args(args)"]
    C{"model_args.infer_backend"}
    HF["HuggingfaceEngine\nhf_engine.py"]
    VLLM["VllmEngine\nvllm_engine.py"]
    SGL["SGLangEngine\nsglang_engine.py"]
    LOOP["asyncio.new_event_loop()"]
    THREAD["Thread(_start_background_loop)"]

    A --> B --> C
    C -->|"EngineName.HF"| HF
    C -->|"EngineName.VLLM"| VLLM
    C -->|"EngineName.SGLANG"| SGL
    HF & VLLM & SGL --> LOOP --> THREAD
```

Sources: [src/llamafactory/chat/chat_model.py:47-80]()

---

## Public API

`ChatModel` exposes three pairs of sync/async methods.

### Method Signatures

```mermaid
classDiagram
    class ChatModel {
        +chat(messages, system, tools, images, videos, audios, **kw) List~Response~
        +achat(messages, system, tools, images, videos, audios, **kw) Coro~List~Response~~
        +stream_chat(messages, system, tools, images, videos, audios, **kw) Gen~str~
        +astream_chat(messages, system, tools, images, videos, audios, **kw) AsyncGen~str~
        +get_scores(batch_input, **kw) List~float~
        +aget_scores(batch_input, **kw) Coro~List~float~~
    }
```

#### `chat` / `achat`

Returns `list[Response]` — one `Response` per generated sequence.

| Parameter | Type | Description |
|---|---|---|
| `messages` | `list[dict[str, str]]` | Conversation turns. |
| `system` | `Optional[str]` | System prompt override. |
| `tools` | `Optional[str]` | Tool/function definitions. |
| `images` | `Optional[list[ImageInput]]` | List of image inputs [src/llamafactory/chat/chat_model.py:86](). |
| `videos` | `Optional[list[VideoInput]]` | List of video inputs [src/llamafactory/chat/chat_model.py:87](). |
| `audios` | `Optional[list[AudioInput]]` | List of audio inputs [src/llamafactory/chat/chat_model.py:88](). |
| `**input_kwargs` | | Per-call generation overrides. |

#### `stream_chat` / `astream_chat`

Yields `str` tokens incrementally. The sync version is a standard Python `Generator` [src/llamafactory/chat/chat_model.py:119](); the async version is an `AsyncGenerator` [src/llamafactory/chat/chat_model.py:138]().

#### `get_scores` / `aget_scores`

Used with reward models. Accepts `batch_input: list[str]` and returns `list[float]` scores [src/llamafactory/chat/chat_model.py:145-160]().

Sources: [src/llamafactory/chat/chat_model.py:81-160]()

---

### Per-call Generation Overrides (`input_kwargs`)

These keyword arguments override the default `GeneratingArguments` values.

| Key | Type | HF Engine | vLLM Engine | SGLang Engine |
|---|---|---|---|---|
| `temperature` | `float` | ✓ [hf_engine.py:122]() | ✓ [vllm_engine.py:138]() | ✓ [sglang_engine.py:167]() |
| `top_p` | `float` | ✓ [hf_engine.py:123]() | ✓ [vllm_engine.py:139]() | ✓ [sglang_engine.py:168]() |
| `top_k` | `int` | ✓ [hf_engine.py:124]() | ✓ [vllm_engine.py:140]() | ✓ [sglang_engine.py:169]() |
| `num_return_sequences` | `int` | ✓ [hf_engine.py:125]() | ✓ [vllm_engine.py:141]() | — |
| `repetition_penalty` | `float` | ✓ [hf_engine.py:126]() | ✓ [vllm_engine.py:142]() | ✓ [sglang_engine.py:171]() |
| `max_new_tokens` | `int` | ✓ [hf_engine.py:130]() | ✓ [vllm_engine.py:146]() | ✓ [sglang_engine.py:175]() |
| `skip_special_tokens` | `bool` | ✓ [hf_engine.py:128]() | ✓ [vllm_engine.py:144]() | ✓ [sglang_engine.py:173]() |

Sources: [src/llamafactory/chat/hf_engine.py:121-173](), [src/llamafactory/chat/vllm_engine.py:138-181](), [src/llamafactory/chat/sglang_engine.py:166-206]()

---

### The `Response` Dataclass

Every completed generation returns a `list[Response]` [src/llamafactory/chat/base_engine.py:31-37]():

```python
@dataclass
class Response:
    response_text: str         # decoded output text
    response_length: int       # number of generated tokens
    prompt_length: int         # number of prompt tokens
    finish_reason: Literal["stop", "length"]
```

Sources: [src/llamafactory/chat/base_engine.py:31-37]()

---

## Threading and Event Loop Design

`ChatModel` uses a **dedicated background asyncio event loop** to enable sync callers to consume async engine methods.

**Sync/async bridging mechanism:**

```mermaid
sequenceDiagram
    participant Caller as "Caller (sync)"
    participant CM as "ChatModel"
    participant Loop as "_loop (background thread)"
    participant Engine as "BaseEngine"

    Caller->>CM: "chat(messages, ...)"
    CM->>Loop: "run_coroutine_threadsafe(achat(...), _loop)"
    Loop->>Engine: "await engine.chat(messages, ...)"
    Engine-->>Loop: "list[Response]"
    Loop-->>CM: "Future.result()"
    CM-->>Caller: "list[Response]"
```

The background thread is started once in `__init__` [src/llamafactory/chat/chat_model.py:78-79](). Sync methods like `chat` [src/llamafactory/chat/chat_model.py:92-95]() and `stream_chat` [src/llamafactory/chat/chat_model.py:124-125]() use `asyncio.run_coroutine_threadsafe` to interact with this loop.

Sources: [src/llamafactory/chat/chat_model.py:34-36](), [src/llamafactory/chat/chat_model.py:77-79](), [src/llamafactory/chat/chat_model.py:92-95]()

---

## Concurrency Control in HuggingfaceEngine

`HuggingfaceEngine` uses an `asyncio.Semaphore` to serialize inference calls [src/llamafactory/chat/hf_engine.py:70](). The default limit is controlled by the `MAX_CONCURRENT` environment variable [src/llamafactory/chat/hf_engine.py:70]().

Sources: [src/llamafactory/chat/hf_engine.py:70]()

---

## CLI Chat Loop

`run_chat()` implements the CLI REPL [src/llamafactory/chat/chat_model.py:163-211](). It maintains a `messages` list and uses `stream_chat` to provide a real-time response experience.

Sources: [src/llamafactory/chat/chat_model.py:163-211]()

---

## Data Flow: messages → Response

```mermaid
flowchart LR
    IN["messages\nsystem, tools\nimages, videos, audios"]
    GET["get_infer_args()"]
    ENC["template.encode_oneturn()\n+ mm_plugin.process_messages()"]
    GEN["engine.chat() or\nengine.stream_chat()"]
    DEC["tokenizer.batch_decode()\nor token stream"]
    OUT["list[Response]\nor Generator[str]"]

    IN --> GET
    GET --> ENC
    ENC --> GEN
    GEN --> DEC
    DEC --> OUT
```

The `template.mm_plugin.process_messages` call [src/llamafactory/chat/hf_engine.py:103-105]() handles multimodal injection, while `template.encode_oneturn` [src/llamafactory/chat/hf_engine.py:107]() produces the token IDs for the engine.

Sources: [src/llamafactory/chat/hf_engine.py:87-118](), [src/llamafactory/chat/vllm_engine.py:121-136]()

---

# Page: OpenAI-style API

# OpenAI-style API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api.py](src/api.py)
- [src/llamafactory/api/app.py](src/llamafactory/api/app.py)
- [src/llamafactory/api/chat.py](src/llamafactory/api/chat.py)
- [src/llamafactory/api/protocol.py](src/llamafactory/api/protocol.py)
- [src/llamafactory/data/formatter.py](src/llamafactory/data/formatter.py)
- [src/llamafactory/data/tool_utils.py](src/llamafactory/data/tool_utils.py)
- [tests/data/test_formatter.py](tests/data/test_formatter.py)

</details>



## Purpose and Scope

The OpenAI-style API provides an OpenAI-compatible FastAPI server for chat completion and model evaluation. This system implements RESTful endpoints following OpenAI's API specification, enabling drop-in replacement for OpenAI API clients while supporting LlamaFactory-specific features like multimodal inputs and multiple inference backends.

The API server can be launched using the CLI command `llamafactory-cli api` [src/llamafactory/cli.py:26]() and is implemented as a FastAPI application [src/llamafactory/api/app.py:71]().

For information about the underlying inference engines that power this API, see page 8.1 (Inference Engines) and page 8.2 (ChatModel Interface).

## Launching the API Server

The API server is launched through the `run_api()` function, which initializes a `ChatModel` and starts a `uvicorn` server:

```bash
# Launch API server with CLI arguments
llamafactory-cli api \
    --model_name_or_path meta-llama/Meta-Llama-3-8B-Instruct \
    --template llama3 \
    --infer_backend huggingface
```

The server exposes OpenAI-compatible endpoints on the configured host and port (default: `0.0.0.0:8000`). Configuration is handled via environment variables:
- `API_HOST`: The host to bind to (default: `0.0.0.0`) [src/llamafactory/api/app.py:130]().
- `API_PORT`: The port to bind to (default: `8000`) [src/llamafactory/api/app.py:131]().
- `API_KEY`: Optional bearer token for authentication [src/llamafactory/api/app.py:79]().
- `API_MODEL_NAME`: The model name returned in the `/v1/models` endpoint [src/llamafactory/api/app.py:93]().

Sources: [src/llamafactory/api/app.py:127-134](), [src/api.py:23-33]()

## API Architecture

**FastAPI Application Structure**

The API is implemented as a FastAPI application with the following module organization:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `api/app.py` | FastAPI server initialization | `create_app()`, `lifespan()`, `verify_api_key()` |
| `api/chat.py` | Request/response handlers | `_process_request()`, `create_chat_completion_response()`, `create_stream_chat_completion_response()` |
| `api/protocol.py` | Pydantic models | `ChatCompletionRequest`, `ChatCompletionResponse`, `ScoreEvaluationRequest` |
| `api/common.py` | Security and formatting | `check_lfi_path()`, `check_ssrf_url()`, `jsonify()` |

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "FastAPI Layer [app.py]"
        App["FastAPI Application"]
        Auth["verify_api_key()"]
        Endpoints["API Endpoints<br/>/v1/chat/completions<br/>/v1/score/evaluation<br/>/v1/models"]
    end
    
    subgraph "Request Handlers [chat.py]"
        ProcessReq["_process_request()<br/>Role validation<br/>Multimodal parsing"]
        CreateResp["create_chat_completion_response()<br/>Non-streaming handler"]
        CreateStream["create_stream_chat_completion_response()<br/>SSE streaming handler"]
        CreateScore["create_score_evaluation_response()<br/>Reward model scoring"]
    end
    
    subgraph "Protocol Types [protocol.py]"
        ChatReq["ChatCompletionRequest"]
        ChatResp["ChatCompletionResponse"]
        StreamResp["ChatCompletionStreamResponse"]
        ScoreReq["ScoreEvaluationRequest"]
    end
    
    subgraph "Inference Backend"
        ChatModel["ChatModel<br/>[src/llamafactory/chat/chat_model.py]"]
        Engines["HuggingfaceEngine | VllmEngine | SGLangEngine"]
    end
    
    Endpoints --> Auth
    Auth --> ProcessReq
    ProcessReq --> CreateResp
    ProcessReq --> CreateStream
    Endpoints --> CreateScore
    
    ChatReq --> ProcessReq
    CreateResp --> ChatResp
    CreateStream --> StreamResp
    ScoreReq --> CreateScore
    
    CreateResp --> ChatModel
    CreateStream --> ChatModel
    CreateScore --> ChatModel
    ChatModel --> Engines
```

Sources: [src/llamafactory/api/app.py:69-124](), [src/llamafactory/api/chat.py:1-42](), [src/llamafactory/api/protocol.py:1-158]()

## API Endpoints

The FastAPI server exposes the following OpenAI-compatible endpoints:

| Endpoint | Method | Handler | Purpose |
|----------|--------|---------|---------|
| `/v1/chat/completions` | POST | `create_chat_completion` | Chat completion with optional streaming [src/llamafactory/api/app.py:96-111]() |
| `/v1/score/evaluation` | POST | `create_score_evaluation` | Reward model scoring [src/llamafactory/api/app.py:113-122]() |
| `/v1/models` | GET | `list_models` | List available models [src/llamafactory/api/app.py:86-94]() |

The routing logic determines whether to use streaming based on the `request.stream` boolean field [src/llamafactory/api/app.py:106-108]().

## Security Checks

To prevent malicious access to the server's filesystem or internal network when processing multimodal inputs (URLs/paths), the API implements security checks in `api/common.py`:

- `check_lfi_path(path)`: Prevents Local File Inclusion by checking if a local file path exists and is not a directory [src/llamafactory/api/chat.py:127]().
- `check_ssrf_url(url)`: Prevents Server-Side Request Forgery by validating external web URIs before fetching [src/llamafactory/api/chat.py:130]().

Sources: [src/llamafactory/api/chat.py:127-130](), [src/llamafactory/api/chat.py:140-156]()

## Request Processing Pipeline

**_process_request() Function Flow**

The `_process_request()` function [src/llamafactory/api/chat.py:73-82]() transforms OpenAI-format `ChatCompletionRequest` into LlamaFactory's internal representation. It handles system prompt extraction, role validation, and multimodal media parsing.

**Processing Pipeline Diagram**

```mermaid
graph TD
    Request["ChatCompletionRequest"]
    
    subgraph "Validation [chat.py:86-107]"
        CheckEmpty["Check len(messages) > 0"]
        CheckPattern["Check u/a/u/a pattern"]
        CheckRoles["Check Role at index i"]
    end
    
    subgraph "System Extraction [chat.py:89-96]"
        CheckFirstRole["Check messages[0].role == SYSTEM"]
        PopSystem["Pop system message"]
    end
    
    subgraph "Content Processing [chat.py:109-168]"
        IterMessages["For each message"]
        CheckToolCalls["Check tool_calls field"]
        ProcessMultimodal["Process MultimodalInputItem list<br/>text, image_url, video_url, audio_url"]
        ROLE_MAP["ROLE_MAPPING lookup"]
        AppendMessage["Append to input_messages"]
    end
    
    subgraph "Media Handling [chat.py:121-159]"
        Security["check_lfi_path() / check_ssrf_url()"]
        ProcessImage["PIL.Image.open()"]
        ProcessVideo["Extract video stream"]
        ProcessAudio["Extract audio stream"]
    end
    
    Request --> CheckEmpty
    CheckEmpty --> CheckPattern
    CheckPattern --> CheckRoles
    CheckRoles --> CheckFirstRole
    CheckFirstRole --> PopSystem
    PopSystem --> IterMessages
    IterMessages --> CheckToolCalls
    IterMessages --> ProcessMultimodal
    ProcessMultimodal --> Security
    Security --> ProcessImage
    IterMessages --> ROLE_MAP
    ROLE_MAP --> AppendMessage
```

**Role Mapping**

The system uses `ROLE_MAPPING` to align OpenAI roles with internal `DataRole` values [src/llamafactory/api/chat.py:64-70]():
- `Role.USER` -> `DataRole.USER`
- `Role.ASSISTANT` -> `DataRole.ASSISTANT`
- `Role.SYSTEM` -> `DataRole.SYSTEM`
- `Role.FUNCTION` -> `DataRole.FUNCTION`
- `Role.TOOL` -> `DataRole.OBSERVATION`

Sources: [src/llamafactory/api/chat.py:64-168]()

## Response Generation

### Standard Chat Completion

The `create_chat_completion_response()` function [src/llamafactory/api/chat.py:184]() handles non-streaming requests. It awaits `chat_model.achat()`, processes tool calls via `template.extract_tool()`, and returns a `ChatCompletionResponse` containing choices and token usage [src/llamafactory/api/chat.py:189-235]().

### Streaming Chat Completion

For streaming, `create_stream_chat_completion_response()` [src/llamafactory/api/chat.py:238]() returns an `EventSourceResponse` (SSE).
- It yields an initial chunk with the `ASSISTANT` role [src/llamafactory/api/chat.py:249-251]().
- It iterates through `chat_model.astream_chat()`, yielding `ChatCompletionStreamResponse` chunks for each new token [src/llamafactory/api/chat.py:252-269]().
- It yields a final chunk with `finish_reason` and a `[DONE]` signal [src/llamafactory/api/chat.py:271-274]().

Sources: [src/llamafactory/api/chat.py:184-274]()

## Score Evaluation

The `/v1/score/evaluation` endpoint is designed for reward models or evaluators. It takes a `ScoreEvaluationRequest` containing a list of messages and returns a `ScoreEvaluationResponse` containing scalar scores for each input [src/llamafactory/api/chat.py:277-285]().

This endpoint is only allowed if the engine is NOT a generation engine (e.g., a reward model) [src/llamafactory/api/app.py:119-120]().

Sources: [src/llamafactory/api/chat.py:277-285](), [src/llamafactory/api/protocol.py:146-158]()

## Tool Calling and Formatters

Tool calling is supported by extracting functions from the `ChatCompletionRequest.tools` list [src/llamafactory/api/chat.py:169-178](). The API layer uses `Formatter` classes to handle tool-specific formatting:

- `FunctionFormatter`: Formats tool calls into the assistant message using model-specific `ToolUtils` [src/llamafactory/data/formatter.py:91-140]().
- `ToolFormatter`: Generates the system message describing available tools [src/llamafactory/data/formatter.py:144-156]().

Supported tool formats include `default`, `glm4`, `llama3`, `qwen`, etc., each with its own prompt template and extraction logic in `tool_utils.py` [src/llamafactory/data/tool_utils.py:31-120]().

Sources: [src/llamafactory/data/formatter.py:91-160](), [src/llamafactory/data/tool_utils.py:124-147]()

---

# Page: Tool Calling and Function Use

# Tool Calling and Function Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/api/chat.py](src/llamafactory/api/chat.py)
- [src/llamafactory/api/protocol.py](src/llamafactory/api/protocol.py)
- [src/llamafactory/data/formatter.py](src/llamafactory/data/formatter.py)
- [src/llamafactory/data/tool_utils.py](src/llamafactory/data/tool_utils.py)
- [tests/data/test_formatter.py](tests/data/test_formatter.py)

</details>



This page documents LLaMA Factory's tool calling and function use system, which enables language models to invoke external functions and tools during inference. The system provides a unified abstraction layer that translates between OpenAI-style tool definitions and model-specific tool formats for over 10 different model architectures.

For information about the data formatting system more broadly, see [Data Formatters and Converters](#5.5). For API endpoint configuration, see [OpenAI-style API](#8.3). For inference engines that execute tool-aware prompts, see [Inference Engines](#8.1).

## Architecture Overview

The tool calling system consists of three primary components: tool format utilities, data formatters, and integration points across the API, Web UI, and training pipeline.

**Component map: `ToolUtils` hierarchy and integration points**

```mermaid
graph TB
    subgraph "Tool Definition"
        ToolJSON["Tool JSON Schema (OpenAI format)"]
    end

    subgraph "Core System (data/tool_utils.py)"
        ToolUtils["ToolUtils (ABC)"]
        GetToolUtils["get_tool_utils(name: str)"]

        subgraph "Format Implementations"
            Default["DefaultToolUtils"]
            GLM4["GLM4ToolUtils"]
            Llama3["Llama3ToolUtils"]
            Mistral["MistralToolUtils"]
            Qwen["QwenToolUtils"]
            Qwen35["Qwen35ToolUtils"]
            GLM4MOE["GLM4MOEToolUtils"]
            Seed["SeedToolUtils"]
            Ling["LingToolUtils"]
            MiniMax1["MiniMaxM1ToolUtils"]
            MiniMax2["MiniMaxM2ToolUtils"]
            LFM2["LFM2ToolUtils"]
        end
    end

    subgraph "Data Processing (data/formatter.py)"
        ToolFormatter["ToolFormatter"]
        FunctionFormatter["FunctionFormatter"]
    end

    subgraph "Integration Points"
        API["_process_request (api/chat.py)"]
        WebUI["WebChatModel.stream (webui/chatter.py)"]
        Dataset["Dataset Converters (data/converter.py)"]
    end

    ToolJSON --> API
    ToolJSON --> WebUI
    ToolJSON --> Dataset

    API --> ToolFormatter
    WebUI --> ToolFormatter
    Dataset --> ToolFormatter

    ToolFormatter --> GetToolUtils
    FunctionFormatter --> GetToolUtils

    GetToolUtils --> ToolUtils
    ToolUtils --> Default & GLM4 & Llama3 & Mistral & Qwen & Qwen35
    ToolUtils --> GLM4MOE & Seed & Ling & MiniMax1 & MiniMax2 & LFM2
```

Sources: [src/llamafactory/data/tool_utils.py:123-743](), [src/llamafactory/data/formatter.py:91-159](), [src/llamafactory/api/chat.py:73-175]()

## ToolUtils System

The `ToolUtils` base class defines a unified interface for tool formatting operations that must be implemented by each model-specific format.

### Base Interface

The abstract `ToolUtils` class in [src/llamafactory/data/tool_utils.py:123-146]() defines three essential static methods:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `tool_formatter` | Generate system prompt with tool definitions | `list[dict[str, Any]]` | `str` |
| `function_formatter` | Generate assistant message with function calls | `list[FunctionCall]` | `str` |
| `tool_extractor` | Extract function calls from model response | `str` | `Union[str, list[FunctionCall]]` |

`tool_extractor` is the inverse of `function_formatter`; it returns either a `list[FunctionCall]` when tool calls are detected, or the original `str` when no valid tool call syntax is found.

The `FunctionCall` named tuple [src/llamafactory/data/tool_utils.py:26-28]() represents a single function invocation:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Function name |
| `arguments` | `str` | JSON-encoded argument dictionary |

### Registered Tool Formats

The `TOOLS` dict at [src/llamafactory/data/tool_utils.py:722-735]() maps string keys to singleton instances. `get_tool_utils(name)` at [src/llamafactory/data/tool_utils.py:738-743]() raises `ValueError` for unknown keys.

| Registry Key | Class |
|---|---|
| `"default"` | `DefaultToolUtils` |
| `"glm4"` | `GLM4ToolUtils` |
| `"llama3"` | `Llama3ToolUtils` |
| `"lfm2"` | `LFM2ToolUtils` |
| `"minimax1"` | `MiniMaxM1ToolUtils` |
| `"minimax2"` | `MiniMaxM2ToolUtils` |
| `"mistral"` | `MistralToolUtils` |
| `"qwen"` | `QwenToolUtils` |
| `"qwen3_5"` | `Qwen35ToolUtils` |
| `"glm4_moe"` | `GLM4MOEToolUtils` |
| `"seed_oss"` | `SeedToolUtils` |
| `"ling"` | `LingToolUtils` |

Sources: [src/llamafactory/data/tool_utils.py:123-743]()

## Tool Format Implementations

Each tool format implementation translates between OpenAI-style tool definitions and model-specific prompt formats.

### Default Tool Format

```mermaid
graph LR
    subgraph "Tool Definition"
        ToolDef["Tool Schema<br/>{name, description, parameters}"]
    end
    
    subgraph "DefaultToolUtils"
        Formatter["tool_formatter()<br/>Line 154"]
        FuncFormatter["function_formatter()<br/>Line 189"]
        Extractor["tool_extractor()<br/>Line 194"]
    end
    
    subgraph "Formatted Output"
        SystemPrompt["System Prompt:<br/>'You have access to...'<br/>'Use the following format...'"]
        AssistantMsg["Assistant Message:<br/>'Action: tool_name'<br/>'Action Input: {...}'"]
        Extracted["Extracted Calls:<br/>list[FunctionCall]"]
    end
    
    ToolDef --> Formatter --> SystemPrompt
    FuncCalls["Function Calls<br/>list[FunctionCall]"] --> FuncFormatter --> AssistantMsg
    ModelResponse["Model Response"] --> Extractor --> Extracted
```

The default format [src/llamafactory/data/tool_utils.py:149-210]() uses a structured Action/Action Input pattern with detailed parameter descriptions.

Sources: [src/llamafactory/data/tool_utils.py:149-210](), [tests/data/test_formatter.py:75-110]()

### GLM-4 Tool Format

`GLM4ToolUtils` [src/llamafactory/data/tool_utils.py:213-248]() uses a simplified format with tool name on one line and arguments on the next:

- **System Prompt**: Chinese-language instruction (`GLM4_TOOL_PROMPT`) with full JSON schema per tool.
- **Function Format**: `{tool_name}\n{arguments_json}`.
- **Constraint**: Only supports single function calls; raises `ValueError` for parallel calls [src/llamafactory/data/tool_utils.py:230-231]().

The system prompt template is defined at [src/llamafactory/data/tool_utils.py:41-44]().

Sources: [src/llamafactory/data/tool_utils.py:213-248](), [tests/data/test_formatter.py:113-135]()

### Llama 3.x Tool Format

`Llama3ToolUtils` [src/llamafactory/data/tool_utils.py:251-286]() follows the official Meta JSON-based tool calling specification:

- **System Prompt**: `LLAMA3_TOOL_PROMPT` — includes current date and full function signatures as JSON.
- **Function Format**: `{"name": "...", "parameters": {...}}` (single) or a JSON array (parallel).
- **Parallel Calls**: Supported — multiple calls serialized as a JSON array [src/llamafactory/data/tool_utils.py:268-271]().
- **Extraction**: Parses raw JSON directly from the response; accepts either a single object or array [src/llamafactory/data/tool_utils.py:276-286]().

The current date is injected at format time [src/llamafactory/data/tool_utils.py:260]().

Sources: [src/llamafactory/data/tool_utils.py:251-286](), [tests/data/test_formatter.py:138-189]()

### Qwen 2.5 Tool Format

`QwenToolUtils` [src/llamafactory/data/tool_utils.py:426-468]() uses XML-style tags with JSON payloads:

- **System Prompt**: `QWEN_TOOL_PROMPT` — tool signatures inside `<tools>` tags.
- **Function Format**: Each call as `<tool_call>\n{"name": ..., "arguments": ...}\n</tool_call>`.
- **Parallel Calls**: Multiple `<tool_call>` blocks joined with newlines.
- **Extraction**: Regex on `<tool_call>...</tool_call>` blocks [src/llamafactory/data/tool_utils.py:451]().

Sources: [src/llamafactory/data/tool_utils.py:426-468](), [tests/data/test_formatter.py:243-294]()

### Qwen 3.5 Tool Format

`Qwen35ToolUtils` [src/llamafactory/data/tool_utils.py:471-519]() uses a more structured XML format differing from Qwen 2.5:

- **System Prompt**: `QWEN35_TOOL_PROMPT` — uses `<tools>` block and explains parameter-level formatting.
- **Function Format**: `<tool_call>\n<function=name>\n<parameter=key>\nvalue\n</parameter>\n</function>\n</tool_call>`.
- **Extraction**: Regex extracts `<function=...>` blocks, then `<parameter=...>` pairs; tries `json.loads()` per value, falls back to raw string [src/llamafactory/data/tool_utils.py:503-518]().

Sources: [src/llamafactory/data/tool_utils.py:471-519]()

### Mistral Tool Format

`MistralToolUtils` [src/llamafactory/data/tool_utils.py:392-423]() uses bracket-delimited tags matching Mistral v0.3's native format:

- **System Prompt**: `[AVAILABLE_TOOLS] {json_array} [/AVAILABLE_TOOLS]`.
- **Function Format**: JSON array of `{"name": "...", "arguments": {...}}`.
- **Parallel Calls**: Supported via a JSON array.
- **Extraction**: Parses raw JSON directly; wraps single objects in a list [src/llamafactory/data/tool_utils.py:415-423]().

Sources: [src/llamafactory/data/tool_utils.py:392-423](), [tests/data/test_formatter.py:192-240]()

### LFM2 Format Detail

`LFM2ToolUtils` [src/llamafactory/data/tool_utils.py:618-719]() is the most structurally distinct format. It uses Python function call syntax rather than JSON or XML:

- **System Prompt**: `List of tools: <|tool_list_start|>{json_array}<|tool_list_end|>`.
- **Function Format**: `<|tool_call_start|>[func_name(arg1="val", arg2=42)]<|tool_call_end|>`.
- **Parallel Calls**: Multiple calls as a Python list: `[func1(...), func2(...)]`.
- **Extraction**: Parses using Python's `ast` module (`ast.parse` in `eval` mode) with `_ast_to_value()` handling JSON-style `true`/`false`/`null` as AST `Name` nodes [src/llamafactory/data/tool_utils.py:648-719]().

Sources: [src/llamafactory/data/tool_utils.py:618-719](), [tests/data/test_formatter.py:297-382]()

## Tool Lifecycle

The tool calling workflow involves three phases: definition formatting, function execution representation, and result extraction.

```mermaid
sequenceDiagram
    participant User
    participant API as "API/WebUI"
    participant Template
    participant Model
    participant Extractor
    
    User->>API: Send message + tools JSON
    API->>Template: Apply ToolFormatter
    Template->>Template: Call tool_formatter()
    Template->>Model: System prompt with tools
    Model->>Model: Generate response
    Model->>API: Response text
    API->>Extractor: Call tool_extractor()
    
    alt Tool calls detected
        Extractor->>API: list[FunctionCall]
        API->>User: Tool calls (finish_reason=TOOL)
    else No tools
        Extractor->>API: Original text
        API->>User: Text response (finish_reason=STOP)
    end
```

Sources: [src/llamafactory/api/chat.py:190-241](), [src/llamafactory/webui/chatter.py:193-246]()

### Phase 1: Tool Definition Formatting

`ToolFormatter` [src/llamafactory/data/formatter.py:144-160]() converts the JSON schema to a model-specific system prompt. Its `apply()` method parses `content` as a JSON array of tool definitions and delegates to `ToolUtils.tool_formatter()` [src/llamafactory/data/formatter.py:153](). It also exposes an `extract()` method that delegates directly to `ToolUtils.tool_extractor()` [src/llamafactory/data/formatter.py:159]().

Sources: [src/llamafactory/data/formatter.py:144-160]()

### Phase 2: Function Call Representation

`FunctionFormatter` [src/llamafactory/data/formatter.py:91-140]() converts internal JSON function call data into model-specific text during dataset preprocessing. Its `apply()` method handles optional `thought_words` and `tool_call_words` to manage reasoning blocks [src/llamafactory/data/formatter.py:99-100]().

The internal JSON representation is parsed into `list[FunctionCall]` via `_parse_functions()` [src/llamafactory/data/formatter.py:102-111]() and then formatted by the active `ToolUtils.function_formatter()`.

Sources: [src/llamafactory/data/formatter.py:91-140]()

### Phase 3: Tool Extraction

During inference, after the model generates a response, the system calls `template.extract_tool()` which is backed by `ToolFormatter.extract()` → `ToolUtils.tool_extractor()`. In the API [src/llamafactory/api/chat.py:215-216]() and Web UI [src/llamafactory/webui/chatter.py:232](), the pattern is identical.

The return value determines the response type:
- `list[FunctionCall]` → tool calls detected; API sets `finish_reason = Finish.TOOL` [src/llamafactory/api/chat.py:228]().
- `str` → no tool calls; API sets `finish_reason = Finish.STOP` or `Finish.LENGTH`.

Sources: [src/llamafactory/api/chat.py:214-229](), [src/llamafactory/webui/chatter.py:231-246](), [src/llamafactory/data/formatter.py:159]()

## API Integration

The OpenAI-compatible API in [src/llamafactory/api/chat.py]() handles tool calling through the request/response cycle.

### Request Processing

Tool definitions arrive via the `tools` field in `ChatCompletionRequest` [src/llamafactory/api/protocol.py:100](), typed as `list[FunctionAvailable] | None`.

`_process_request()` [src/llamafactory/api/chat.py:73-175]() serializes tools to a JSON string passed to the engine [src/llamafactory/api/chat.py:172](). It also maps `tool_calls` on assistant messages into the internal role format [src/llamafactory/api/chat.py:109-115]().

Sources: [src/llamafactory/api/chat.py:73-175](), [src/llamafactory/api/protocol.py:50-108]()

### Response Generation

When `result` is a `list[FunctionCall]`, the API wraps each into a `FunctionCall` protocol object with a unique `call_{uuid}` ID and sets `finish_reason = Finish.TOOL` [src/llamafactory/api/chat.py:219-229]().

The `Finish` enum [src/llamafactory/api/protocol.py:31-36]() defines the possible terminal states: `STOP`, `LENGTH`, and `TOOL` (serialized as `"tool_calls"`).

### Streaming Limitation

Streaming mode rejects requests that include tools [src/llamafactory/api/chat.py:249-250](). Tool extraction requires the complete model output, which is currently incompatible with token-by-token streaming in the API.

Sources: [src/llamafactory/api/chat.py:190-280](), [src/llamafactory/api/protocol.py:31-96]()

## Web UI Integration

The Web UI chatbot interface [src/llamafactory/webui/components/chatbot.py]() provides tool definition input and displays extracted calls.

### Tool Input

A text area allows JSON tool definitions [src/llamafactory/webui/components/chatbot.py:69](). Input validation `check_json_schema` [src/llamafactory/webui/components/chatbot.py:34-46]() checks for valid JSON arrays and mandatory `name` fields.

Sources: [src/llamafactory/webui/components/chatbot.py:34-93]()

### Tool Extraction Display

The streaming response handler in `WebChatModel.stream` [src/llamafactory/webui/chatter.py:231-243]() formats tool calls for display. Tool calls are rendered as formatted JSON code blocks in the chat interface.

Sources: [src/llamafactory/webui/chatter.py:193-246]()

## Key Classes and Functions Reference

| Component | Location | Purpose |
|-----------|----------|---------|
| `ToolUtils` | [tool_utils.py:123-146]() | Abstract base class for tool formats |
| `FunctionCall` | [tool_utils.py:26-28]() | Named tuple representing a function call |
| `get_tool_utils()` | [tool_utils.py:738-743]() | Factory function to retrieve format by name |
| `ToolFormatter` | [formatter.py:144-160]() | Converts tool JSON to system prompts |
| `FunctionFormatter` | [formatter.py:91-140]() | Converts function calls to formatted text |
| `_process_request()` | [api/chat.py:73-175]() | Processes tools from API requests |
| `WebChatModel.stream()` | [webui/chatter.py:193-246]() | Web UI streaming with tool extraction |

Sources: [src/llamafactory/data/tool_utils.py:1-743](), [src/llamafactory/data/formatter.py:1-160](), [src/llamafactory/api/chat.py:1-292](), [src/llamafactory/webui/chatter.py:1-247]()

---

# Page: Web UI (LlamaBoard)

# Web UI (LlamaBoard)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/interface.py](src/llamafactory/webui/interface.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)
- [src/webui.py](src/webui.py)

</details>



LlamaBoard is the Gradio-based web interface for LLaMA Factory, launched via `llamafactory-cli webui`. It provides a graphical way to configure and launch training jobs, monitor progress in real time, and interact with trained models through a chat interface.

For the internal component wiring (`Engine`, `Manager`, `Runner`, locales), see [Web UI Architecture](#9.1). For the training workflow in detail, see [Training with Web UI](#9.2). For the chat interface, see [Chat Interface](#9.3). For the underlying CLI commands, see [CLI Reference](#3). For the training system, see [Training](#7).

---

## Overview

LlamaBoard exposes all of LLaMA Factory's training and inference capabilities without requiring command-line knowledge:

- Configure and launch training jobs across all supported stages (PT, SFT, RM, PPO, DPO, KTO) [src/llamafactory/webui/runner.py:111-113]()
- Monitor training progress with real-time logs, progress bar, and loss curves [src/llamafactory/webui/runner.py:421-461]()
- Save and load training configurations as YAML files [src/llamafactory/webui/common.py:154-168]()
- Preview the equivalent CLI command before running [src/llamafactory/webui/common.py:182-199]()
- Interact with models through a built-in chat interface [src/llamafactory/webui/chatter.py:80-200]()
- Manage checkpoints, adapters, and model paths [src/llamafactory/webui/components/top.py:33-83]()

**Launch command:**
```bash
llamafactory-cli webui
```

Sources: [src/llamafactory/webui/engine.py:1-84](), [src/llamafactory/webui/runner.py:1-506]()

---

## System Architecture

The Web UI is built on four cooperating components in the `src/llamafactory/webui/` package:

**High-level component map**

```mermaid
graph TB
    CLI["llamafactory-cli webui"]

    subgraph "webui/engine.py"
        Engine["Engine\n(orchestrator)"]
        Resume["resume()"]
        ChangeLang["change_lang()"]
        UpdateComponent["_update_component()"]
    end

    subgraph "webui/manager.py"
        Manager["Manager\n(component registry)"]
        IdMap["_id_to_elem\nelem_id -> Component"]
        ElemMap["_elem_to_id\nComponent -> elem_id"]
    end

    subgraph "webui/runner.py"
        Runner["Runner\n(process lifecycle)"]
        ParseTrainArgs["_parse_train_args()"]
        Launch["_launch()"]
        Monitor["monitor()"]
        SetAbort["set_abort()"]
    end

    subgraph "webui/chatter.py"
        Chatter["WebChatModel\n(inference interface)"]
    end

    subgraph "webui/components/"
        Top["top.py\ncreate_top()"]
        Train["train.py\ncreate_train_tab()"]
        Eval["eval.py\ncreate_eval_tab()"]
        Chat["chat.py\ncreate_chat_tab()"]
    end

    subgraph "webui/common.py"
        GenCmd["gen_cmd()"]
        SaveCmd["save_cmd()"]
        AbortProcess["abort_process()"]
        LoadConfig["load_config()"]
    end

    subgraph "webui/locales.py"
        LOCALES["LOCALES dict"]
        ALERTS["ALERTS dict"]
    end

    CLI --> Engine
    Engine --> Manager
    Engine --> Runner
    Engine --> Chatter
    Engine --> Resume
    Engine --> ChangeLang
    Engine --> UpdateComponent

    Manager --> IdMap
    Manager --> ElemMap

    Runner --> ParseTrainArgs
    Runner --> Launch
    Runner --> Monitor
    Runner --> SetAbort

    Manager --> Top
    Manager --> Train
    Manager --> Eval
    Manager --> Chat

    Runner --> AbortProcess
    Runner --> SaveCmd
    Runner --> GenCmd

    Engine --> LoadConfig
    Engine --> LOCALES
    Runner --> ALERTS
```

Sources: [src/llamafactory/webui/engine.py:28-84](), [src/llamafactory/webui/manager.py:23-71](), [src/llamafactory/webui/runner.py:54-125](), [src/llamafactory/webui/common.py:1-57]()

---

## Module Structure

| File | Class / Key Symbols | Role |
|------|---------------------|------|
| `webui/engine.py` | `Engine` | Orchestrator: initialises subsystems, manages language, restores state [src/llamafactory/webui/engine.py:28-38]() |
| `webui/manager.py` | `Manager` | Bidirectional registry mapping element IDs to Gradio components [src/llamafactory/webui/manager.py:23-28]() |
| `webui/runner.py` | `Runner` | Spawns and monitors the `llamafactory-cli train` subprocess [src/llamafactory/webui/runner.py:61-75]() |
| `webui/chatter.py` | `WebChatModel` | Wraps the inference engine for the chat tab [src/llamafactory/webui/chatter.py:80-88]() |
| `webui/common.py` | `gen_cmd`, `save_cmd`, `abort_process`, `load_config`, `save_config` | Shared utilities for config I/O, command generation, process termination [src/llamafactory/webui/common.py:1-43]() |
| `webui/locales.py` | `LOCALES`, `ALERTS` | All user-facing strings in 5 languages (en, ru, zh, ko, ja) [src/llamafactory/webui/locales.py:15-35]() |
| `webui/components/top.py` | `create_top()` | Top-section: model name, path, hub, finetuning type, template, booster [src/llamafactory/webui/components/top.py:33-82]() |
| `webui/components/train.py` | `create_train_tab()` | Training tab: all hyperparameter and optimizer widgets [src/llamafactory/webui/components/train.py:37-173]() |

Sources: [src/llamafactory/webui/engine.py:1-84](), [src/llamafactory/webui/manager.py:1-71](), [src/llamafactory/webui/runner.py:1-55](), [src/llamafactory/webui/common.py:1-43](), [src/llamafactory/webui/locales.py:1-35]()

---

## Core Components

The main classes and their responsibilities are summarised below. Full details are in [Web UI Architecture](#9.1).

**Engine, Manager, Runner, WebChatModel — responsibilities and key methods**

```mermaid
graph LR
    subgraph "engine.py :: Engine"
        EInit["__init__(demo_mode, pure_chat)"]
        EResume["resume() — restore state from user_config.yaml"]
        EChangeLang["change_lang(lang) — update all component labels"]
        EUpdateComp["_update_component(input_dict)"]
    end

    subgraph "manager.py :: Manager"
        MAdd["add_elems(tab_name, elem_dict)"]
        MGetById["get_elem_by_id(elem_id)"]
        MGetByElem["get_id_by_elem(elem)"]
        MGetBase["get_base_elems()"]
    end

    subgraph "runner.py :: Runner"
        RInit["__init__(manager, demo_mode)"]
        RPreview["preview_train() / preview_eval()"]
        RRun["run_train() / run_eval()"]
        RMonitor["monitor()"]
        RAbort["set_abort()"]
        RSaveArgs["save_args() / load_args()"]
    end

    subgraph "chatter.py :: WebChatModel"
        CLoad["load_model()"]
        CUnload["unload_model()"]
        CStream["stream()"]
    end

    EInit --> MAdd
    EInit --> RInit
    EChangeLang --> MGetById
    RRun --> MGetById
    RMonitor --> MGetById
    RSaveArgs --> MGetById
```

**Initialization modes:**

| Mode | Behaviour |
|------|-----------|
| Default | Full training + evaluation + chat |
| `demo_mode=True` | UI is interactive but no subprocess is spawned; previews still work [src/llamafactory/webui/runner.py:99-100]() |
| `pure_chat=True` | Only the chat tab is shown; model loads eagerly [src/llamafactory/webui/interface.py:74-88]() |

**Element ID convention** used by `Manager`:

- Format: `"{tab_name}.{element_name}"`
- Examples: `"top.model_name"`, `"train.dataset"`, `"train.output_box"`, `"infer.chat_box"` [src/llamafactory/webui/manager.py:23-71]()

Sources: [src/llamafactory/webui/engine.py:28-84](), [src/llamafactory/webui/manager.py:23-71](), [src/llamafactory/webui/runner.py:54-125]()

---

## Configuration Files

LlamaBoard reads and writes several YAML files to persist state:

| File | Location | Written by | Purpose |
|------|----------|-----------|---------|
| `user_config.yaml` | `llamaboard_cache/` | `save_config()` | Language, hub, last model, path overrides [src/llamafactory/webui/common.py:83-101]() |
| `{name}.yaml` | `llamaboard_config/` | `Runner.save_args()` | Saved training configuration snapshot [src/llamafactory/webui/runner.py:462-475]() |
| `training_args.yaml` | `{output_dir}/` | `save_cmd()` | YAML passed directly to `llamafactory-cli train` [src/llamafactory/webui/common.py:202-210]() |

Sources: [src/llamafactory/webui/common.py:39-101](), [src/llamafactory/webui/runner.py:462-506]()

---

## UI Tabs

**Top section** (`create_top()` in `webui/components/top.py`) is always visible and contains global settings:

| Element | Type | Purpose |
|---------|------|---------|
| `lang` | Dropdown | Language selector [src/llamafactory/webui/components/top.py:35]() |
| `model_name` | Dropdown | Selects from `SUPPORTED_MODELS` [src/llamafactory/webui/components/top.py:37]() |
| `model_path` | Textbox | Local path or HF identifier [src/llamafactory/webui/components/top.py:38]() |
| `hub_name` | Dropdown | Download source: HF / ModelScope / OpenMind [src/llamafactory/webui/components/top.py:40]() |
| `finetuning_type` | Dropdown | lora / freeze / full [src/llamafactory/webui/components/top.py:43]() |
| `checkpoint_path` | Dropdown | Adapters to load [src/llamafactory/webui/components/top.py:44]() |
| `quantization_bit` | Dropdown | Enable QLoRA (8/4 bit) [src/llamafactory/webui/components/top.py:47]() |
| `template` | Dropdown | Chat template selection [src/llamafactory/webui/components/top.py:49]() |

Sources: [src/llamafactory/webui/components/top.py:33-83](), [src/llamafactory/webui/components/train.py:37-100]()

---

## Training Execution Flow

When the user clicks "Start Training", the following happens:

**High-level subprocess flow**

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant Runner as "Runner (runner.py)"
    participant FS as "Filesystem"
    participant Proc as "llamafactory-cli train (subprocess)"

    UI->>Runner: "run_train(data)"
    Runner->>Runner: "_initialize() — validate inputs"
    Runner->>Runner: "_parse_train_args() — build args dict"
    Runner->>FS: "save_cmd() → {output_dir}/training_args.yaml"
    Runner->>Proc: "Popen(['llamafactory-cli','train', yaml_path])"
    Note over Proc: "LLAMABOARD_ENABLED=1"
    loop "Every 2 s"
        Runner->>FS: "get_trainer_info() — read trainer_log.jsonl"
        Runner->>UI: "yield output_box, progress_bar, loss_viewer"
    end
    Proc-->>Runner: "returncode"
    Runner->>Runner: "_finalize() — torch_gc(), reset state"
```

The subprocess communicates back through `trainer_log.jsonl` which `Runner.monitor()` polls every two seconds [src/llamafactory/webui/runner.py:421-461](). `abort_process()` [src/llamafactory/webui/common.py:46-57]() ensures distributed workers are stopped recursively.

Sources: [src/llamafactory/webui/runner.py:357-461](), [src/llamafactory/webui/common.py:46-57]()

---

## Localization

LlamaBoard supports 5 languages. Strings live in `webui/locales.py`:

- `LOCALES`: Component labels and tooltips [src/llamafactory/webui/locales.py:15-32]().
- `ALERTS`: Status and error messages [src/llamafactory/webui/locales.py:21-35]().

Language switching is handled by `Engine.change_lang(lang)` [src/llamafactory/webui/engine.py:77-84](), which updates all registered components via the `Manager`.

Sources: [src/llamafactory/webui/locales.py:15-35](), [src/llamafactory/webui/engine.py:77-84]()

---

## Integration with the Training System

The Web UI bridges to the CLI via `Runner._parse_train_args()` [src/llamafactory/webui/runner.py:133-290](), which converts Gradio component values into a dict of CLI argument names. This is then serialised to YAML via `save_cmd()` [src/llamafactory/webui/common.py:202-210]().

**Data flow from UI to training**

```mermaid
graph LR
    UIWidgets["Gradio components"]
    ParseArgs["Runner._parse_train_args()"]
    ArgsDict["args: dict"]
    SaveCmd["save_cmd(args)"]
    YAMLFile["training_args.yaml"]
    Popen["subprocess.Popen"]
    RunExp["run_exp()"]

    UIWidgets --> ParseArgs
    ParseArgs --> ArgsDict
    ArgsDict --> SaveCmd
    SaveCmd --> YAMLFile
    YAMLFile --> Popen
    Popen --> RunExp
```

Sources: [src/llamafactory/webui/runner.py:133-290](), [src/llamafactory/webui/common.py:182-210]()

---

## Command Preview

"Preview Command" calls `Runner.preview_train()` [src/llamafactory/webui/runner.py:392-396](), which uses `gen_cmd()` [src/llamafactory/webui/common.py:182-199]() to format the CLI invocation. `gen_cmd()` handles JSON serialisation for dict arguments and space-separation for lists [src/llamafactory/webui/common.py:186-191]().

Sources: [src/llamafactory/webui/common.py:169-199](), [src/llamafactory/webui/runner.py:392-396]()

---

## Summary

LlamaBoard provides a complete graphical interface for LLaMA Factory through:

1. **Component Architecture**: Separation of concerns between `Engine`, `Manager`, and `Runner`.
2. **Process Isolation**: Training runs in a managed subprocess.
3. **Configuration Management**: Persistence of user preferences and training arguments.
4. **Monitoring**: Real-time polling of training logs for UI feedback.
5. **Localization**: Multi-language support with dynamic label updates.

Sources: [src/llamafactory/webui/engine.py:1-84](), [src/llamafactory/webui/runner.py:1-506](), [src/llamafactory/webui/manager.py:1-71]()

---

# Page: Web UI Architecture

# Web UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/engine.py](src/llamafactory/webui/engine.py)
- [src/llamafactory/webui/interface.py](src/llamafactory/webui/interface.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/manager.py](src/llamafactory/webui/manager.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)
- [src/webui.py](src/webui.py)

</details>



This page documents the internal structure of LlamaBoard, the Gradio-based Web UI launched via `llamafactory-cli webui`. It covers the major classes (`Engine`, `Manager`, `Runner`, `WebChatModel`), the component registration system, the i18n layer, and the utility functions in `common.py`.

For information on how to use the Web UI to run training jobs, see [Training with Web UI](#9.2). For the chat interface in the Web UI, see [Chat Interface](#9.3). For how `llamafactory-cli webui` launches the process, see [Export and Utility Commands](#3.3).

---

## Module Overview

All Web UI source lives under `src/llamafactory/webui/`. The primary modules are:

| Module | Purpose |
|--------|---------|
| `engine.py` | Top-level orchestrator; instantiates all subsystems |
| `manager.py` | Component registry; maps element IDs to Gradio objects |
| `runner.py` | Subprocess lifecycle; launches and monitors training |
| `chatter.py` | In-browser chat; wraps `ChatModel` for Gradio |
| `common.py` | Shared utilities: YAML I/O, process abort, path helpers |
| `locales.py` | i18n string tables (`LOCALES`, `ALERTS`) |
| `control.py` | Dynamic control helpers: listing datasets, checkpoints, etc. |
| `components/top.py` | Top-bar component factory |
| `components/train.py` | Train tab component factory |
| `components/eval.py` | Eval tab component factory |
| `components/infer.py` | Inference tab component factory |
| `components/export.py` | Export tab component factory |

Sources: [src/llamafactory/webui/engine.py:1-22](), [src/llamafactory/webui/manager.py:1-21](), [src/llamafactory/webui/runner.py:1-60](), [src/llamafactory/webui/common.py:1-44]()

---

## High-Level Component Relationships

**Diagram: Class relationships within the webui package**

```mermaid
graph TD
    CLI["\"llamafactory-cli webui\""]

    subgraph webui["\"webui package\""]
        Engine["\"Engine\n(engine.py)\""]
        Manager["\"Manager\n(manager.py)\""]
        Runner["\"Runner\n(runner.py)\""]
        Chatter["\"WebChatModel\n(chatter.py)\""]
        Common["\"common.py\n(utilities)\""]
        Locales["\"locales.py\n(LOCALES, ALERTS)\""]
        Components["\"components/*\n(create_top, create_train_tab, etc.)\""]
    end

    TrainProc["\"llamafactory-cli train\n(subprocess)\""]

    CLI --> Engine
    Engine --> Manager
    Engine --> Runner
    Engine --> Chatter
    Runner --> Common
    Runner --> Locales
    Components --> Manager
    Engine --> Components
    Runner -- "Popen" --> TrainProc
```

Sources: [src/llamafactory/webui/engine.py:28-39](), [src/llamafactory/webui/runner.py:64-75]()

---

## Engine

`Engine` in `engine.py` is the top-level orchestrator. It is instantiated once when the Web UI starts and is passed into every tab component factory so that event handlers can reach the `Runner` and `Manager`.

```
Engine.__init__(demo_mode, pure_chat)
  ├── self.manager = Manager()
  ├── self.runner  = Runner(manager, demo_mode)
  ├── self.chatter = WebChatModel(manager, demo_mode, lazy_init=...)
  └── create_ds_config()          # writes DeepSpeed JSON files to llamaboard_cache/
```

### `Engine.resume()`

`resume()` is a Gradio generator called on page load. It performs two actions:

1. **Restore user preferences** — reads `llamaboard_cache/user_config.yaml` (via `load_config`) and yields initial values for `top.lang`, `top.hub_name`, `top.model_name`, `train.current_time`, and `train.output_dir`.
2. **Restore in-progress training** — if `self.runner.running` is `True` (the server restarted mid-run), it re-emits `running_data` and triggers `resume_btn` to restart the monitoring.

[src/llamafactory/webui/engine.py:49-75]()

### `Engine.change_lang()`

Iterates `manager.get_elem_iter()` and returns a dict mapping each Gradio component to a new instance populated from the `LOCALES[elem_name][lang]` table. This is wired to the language dropdown `top.lang`.

[src/llamafactory/webui/engine.py:77-83]()

Sources: [src/llamafactory/webui/engine.py:28-84]()

---

## Manager

`Manager` in `manager.py` is a bidirectional registry between string element IDs and Gradio `Component` objects.

### Element ID Convention

Every component has a namespaced ID of the form `{tab_name}.{elem_name}`:

| Example ID | Tab | Element |
|---|---|---|
| `top.lang` | top | Language dropdown |
| `top.model_name` | top | Model name dropdown |
| `train.dataset` | train | Dataset multiselect |
| `train.output_dir` | train | Output directory textbox |
| `eval.batch_size` | eval | Batch size slider |
| `infer.chat_box` | infer | Chat column component |

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `add_elems` | `(tab_name: str, elem_dict: dict[str, Component])` | Registers a tab's components, building both lookup dicts |
| `get_elem_by_id` | `(elem_id: str) → Component` | Forward lookup: ID → component |
| `get_id_by_elem` | `(elem: Component) → str` | Reverse lookup: component → ID |
| `get_base_elems` | `() → set[Component]` | Returns the 10 shared top-bar elements |
| `get_elem_list` | `() → list[Component]` | All registered components |
| `get_elem_iter` | `() → Generator` | Yields `(elem_name, component)` pairs |

`get_base_elems()` always returns the set `{top.lang, top.model_name, top.model_path, top.finetuning_type, top.checkpoint_path, top.quantization_bit, top.quantization_method, top.template, top.rope_scaling, top.booster}`. These are included as inputs to every tab's event handlers.

**Diagram: Manager internal data structure and access patterns**

```mermaid
graph LR
    subgraph Manager["\"Manager\""]
        id2elem["\"_id_to_elem\n dict[str, Component]\""]
        elem2id["\"_elem_to_id\n dict[Component, str]\""]
    end

    add_elems["\"add_elems(tab_name, elem_dict)\""]
    get_elem_by_id["\"get_elem_by_id('top.lang')\""]
    get_id_by_elem["\"get_id_by_elem(component)\""]
    get_base_elems["\"get_base_elems()\""]

    add_elems --> id2elem
    add_elems --> elem2id
    get_elem_by_id -- "reads" --> id2elem
    get_id_by_elem -- "reads" --> elem2id
    get_base_elems -- "reads 10 fixed keys" --> id2elem
```

Sources: [src/llamafactory/webui/manager.py:23-71]()

---

## Runner

`Runner` in `runner.py` manages the lifecycle of the `llamafactory-cli train` subprocess and routes data between the Gradio UI and the running process.

### State Fields

| Field | Type | Purpose |
|-------|------|---------|
| `trainer` | `Popen \| None` | The active subprocess handle |
| `running` | `bool` | Whether a job is currently active |
| `aborted` | `bool` | Whether the user has clicked Stop |
| `do_train` | `bool` | `True` = training, `False` = evaluation |
| `running_data` | `dict[Component, Any]` | Snapshot of UI state at launch time |

### Training Flow

**Diagram: Runner method call flow for a training job**

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant Runner as "Runner"
    participant Common as "common.py"
    participant CLI as "llamafactory-cli train"

    UI->>Runner: "run_train(data)"
    Runner->>Runner: "_launch(data, do_train=True)"
    Runner->>Runner: "_initialize(data)"
    Runner->>Runner: "_parse_train_args(data) → args dict"
    Runner->>Common: "save_cmd(args) → YAML path"
    Runner->>CLI: "Popen(['llamafactory-cli', 'train', yaml_path])"
    loop "every 2 seconds"
        Runner->>Runner: "monitor() generator"
        Runner->>Common: "get_trainer_info(lang, output_path)"
        Runner-->>UI: "yield {output_box, progress_bar, loss_viewer}"
    end
    Runner->>Runner: "_finalize(lang, finish_info)"
    Runner-->>UI: "yield final state"
```

### `_parse_train_args()`

This method reads the complete UI state (via `manager.get_elem_by_id()`) and assembles a Python dict that maps directly to LLaMA Factory argument names. It handles all conditional argument blocks:

- **Base args**: `stage`, `model_name_or_path`, `learning_rate`, `num_train_epochs`, etc. [src/llamafactory/webui/runner.py:133-182]()
- **Checkpoints**: If `top.checkpoint_path` is set, resolves `adapter_name_or_path` or overrides `model_name_or_path`. [src/llamafactory/webui/runner.py:227-234]()
- **Quantization**: Adds `quantization_bit` and `quantization_method` if not `"none"`. [src/llamafactory/webui/runner.py:236-240]()
- **Multimodal**: Adds vision/projection freeze flags and pixel limits for models in `MULTIMODAL_SUPPORTED_MODELS`. [src/llamafactory/webui/runner.py:257-267]()
- **Optimizer extras**: Adds GaLore, APOLLO, BAdam, or SwanLab configs when enabled. [src/llamafactory/webui/runner.py:174-177]()

### `set_abort()`

Sets `self.aborted = True` and calls `abort_process(self.trainer.pid)` from `common.py`. [src/llamafactory/webui/runner.py:76-79]()

Sources: [src/llamafactory/webui/runner.py:61-505]()

---

## common.py Utilities

`common.py` provides functions shared across the webui package. It has no dependency on `Engine`, `Manager`, or `Runner`.

**Diagram: common.py function map**

```mermaid
graph LR
    subgraph io["\"YAML / Config I/O\""]
        load_config["\"load_config()\nreads user_config.yaml\""]
        save_config["\"save_config(lang, hub_name, ...)\nwrites user_config.yaml\""]
        load_args["\"load_args(config_path)\nreads training YAML\""]
        save_args["\"save_args(config_path, dict)\nwrites training YAML\""]
        save_cmd["\"save_cmd(args)\nwrites YAML to output_dir\""]
        gen_cmd["\"gen_cmd(args)\nproduces bash snippet string\""]
    end

    subgraph paths["\"Path Helpers\""]
        get_save_dir["\"get_save_dir(*paths)\njoins under saves/\""]
    end

    subgraph proc["\"Process Management\""]
        abort_process["\"abort_process(pid)\nrecursive SIGABRT\""]
    end

    subgraph misc["\"Misc\""]
        load_eval_results["\"load_eval_results(path)\nformats JSON output\""]
        get_time["\"get_time()\nreturns timestamp string\""]
    end
```

### Notable Functions

**`abort_process(pid)`** [src/llamafactory/webui/common.py:46-56]()

Recursively walks the process tree using `psutil.Process(pid).children()` and sends `signal.SIGABRT` bottom-up. This ensures child processes spawned by `torchrun` are also terminated.

**`save_cmd(args)` and `gen_cmd(args)`** [src/llamafactory/webui/common.py:182-209]()

- `gen_cmd(args)` formats args as a bash command string for display in the preview box.
- `save_cmd(args)` writes the cleaned args dict as YAML into `{output_dir}/training_args.yaml` and returns the path.

**`load_config()` / `save_config()`** [src/llamafactory/webui/common.py:74-100]()

Reads and writes `llamaboard_cache/user_config.yaml`, which stores the user's language preference, selected model hub, last model name, and a `path_dict` mapping model names to local paths.

Sources: [src/llamafactory/webui/common.py:15-209]()

---

## Localization (locales.py)

`locales.py` exports two module-level dicts:

- **`LOCALES`** — maps `elem_name → lang → {label, info, value, ...}`. Used by `Engine.change_lang()` to re-render component labels. Keys correspond to the short name portion of element IDs (e.g., `"lang"`, `"model_name"`, `"learning_rate"`). [src/llamafactory/webui/locales.py:15-113]()
- **`ALERTS`** — maps `alert_key → lang → str`. Used by `Runner` to display user-facing messages like `"err_no_model"`, `"info_finished"`.

Supported languages: `en`, `ru`, `zh`, `ko`, `ja`. [src/llamafactory/webui/locales.py:15-32]()

Sources: [src/llamafactory/webui/locales.py:1-113](), [src/llamafactory/webui/engine.py:77-83]()

---

## Component Registration Flow

Each tab is built by a factory function (e.g., `create_top()`, `create_train_tab()`) that returns an `elem_dict` of `{elem_name: Component}`. The calling code then calls `manager.add_elems(tab_name, elem_dict)` to register all components.

**Diagram: Component factory → Manager registration**

```mermaid
graph TD
    create_top["\"create_top()\n→ dict[str, Component]\""]
    create_train_tab["\"create_train_tab(engine)\n→ dict[str, Component]\""]
    create_eval_tab["\"create_eval_tab(engine)\n→ dict[str, Component]\""]
    create_infer_tab["\"create_infer_tab(engine)\n→ dict[str, Component]\""]
    create_export_tab["\"create_export_tab(engine)\n→ dict[str, Component]\""]

    manager_add["\"manager.add_elems(tab_name, elem_dict)\""]

    id2elem["\"_id_to_elem\n'top.lang' → Component\n'train.dataset' → Component\n...\""]

    create_top --> manager_add
    create_train_tab --> manager_add
    create_eval_tab --> manager_add
    create_infer_tab --> manager_add
    create_export_tab --> manager_add
    manager_add --> id2elem
```

Inside `create_train_tab()`, every component that participates in training is added to an `input_elems` set (initially seeded from `engine.manager.get_base_elems()`). This set is then used as the inputs for Gradio event handlers. [src/llamafactory/webui/components/train.py:38-48]()

### Top-Bar Components

`create_top()` in `components/top.py` creates the shared model selection row:

| Element name | Type | Description |
|---|---|---|
| `lang` | `gr.Dropdown` | Language selector |
| `model_name` | `gr.Dropdown` | Populated from `SUPPORTED_MODELS` |
| `model_path` | `gr.Textbox` | Local path or HF identifier |
| `hub_name` | `gr.Dropdown` | `huggingface / modelscope / openmind` |
| `finetuning_type` | `gr.Dropdown` | `lora / freeze / full` |
| `checkpoint_path` | `gr.Dropdown` | Multi-select checkpoint list |
| `quantization_bit` | `gr.Dropdown` | `none / 8 / 4` |
| `quantization_method` | `gr.Dropdown` | `bnb / hqq / eetq` |
| `template` | `gr.Dropdown` | Chat template from `TEMPLATES` registry |
| `booster` | `gr.Dropdown` | `auto / flashattn2 / unsloth / liger_kernel` |

[src/llamafactory/webui/components/top.py:33-82]()

Sources: [src/llamafactory/webui/components/top.py:33-82](), [src/llamafactory/webui/components/train.py:37-48](), [src/llamafactory/webui/manager.py:30-70]()

---

## `Engine.resume()` State Restoration

On page load, Gradio calls `Engine.resume()` as a streaming generator. The sequence is:

1. **First yield** — emit initial values from `user_config.yaml` (language, hub, last model, timestamp-based output dir defaults). [src/llamafactory/webui/engine.py:51-68]()
2. **Check `runner.running`** — if `True`, the server was restarted during an active job. The runner's `running_data` (the full component state snapshot) is re-emitted to restore all form inputs. [src/llamafactory/webui/engine.py:70-71]()
3. **Trigger resume button** — sets `train.resume_btn` or `eval.resume_btn` to `True`, which fires a event to reconnect the UI to the running process. [src/llamafactory/webui/engine.py:72-75]()

Sources: [src/llamafactory/webui/engine.py:49-75](), [src/llamafactory/webui/runner.py:61-75]()

---

# Page: Training with Web UI

# Training with Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)

</details>



This page documents the training interface in LLaMA Factory's Gradio-based web UI (LlamaBoard). It explains how to configure training parameters, launch training jobs, and monitor progress through the graphical interface.

For information about the Web UI architecture and component system, see [Web UI Architecture](#9.1). For using the chat interface, see [Chat Interface](#9.3). For CLI-based training, see [Train Command](#3.1).

---

## Overview

The Web UI training tab provides a graphical interface for configuring and executing all training stages supported by LLaMA Factory (PT, SFT, RM, PPO, DPO, KTO, ORPO, SimPO). The interface is implemented in the `Runner` class, which manages the lifecycle of training processes, from argument parsing to execution monitoring.

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `Runner` | [src/llamafactory/webui/runner.py:61-64]() | Manages training execution and monitoring |
| `create_train_tab()` | [src/llamafactory/webui/components/train.py:37-37]() | Creates all UI elements for the training tab |
| `_parse_train_args()` | [src/llamafactory/webui/runner.py:133-133]() | Converts UI inputs to training arguments |
| `monitor()` | [src/llamafactory/webui/runner.py:404-404]() | Tracks training progress and logs |

Sources: [src/llamafactory/webui/runner.py](), [src/llamafactory/webui/components/train.py]()

---

## Training Tab Structure

The training tab is organized into multiple collapsible sections, each controlling different aspects of the training configuration.

### Diagram: Training Tab UI Components

```mermaid
graph TB
    subgraph "Training Tab UI"
        Base["Base Configuration<br/>training_stage, dataset, dataset_dir"]
        Hyper["Hyperparameters<br/>learning_rate, num_train_epochs<br/>batch_size, cutoff_len"]
        Extra["Extra Configurations Accordion<br/>logging_steps, save_steps<br/>packing, train_on_prompt"]
        Freeze["Freeze Tuning Accordion<br/>freeze_trainable_layers<br/>freeze_trainable_modules"]
        LoRA["LoRA Accordion<br/>lora_rank, lora_alpha<br/>use_rslora, use_dora"]
        RLHF["RLHF Accordion<br/>pref_beta, pref_loss<br/>reward_model"]
        MM["Multimodal Accordion<br/>freeze_vision_tower<br/>image_max_pixels"]
        GaLore["GaLore Accordion<br/>galore_rank, galore_scale"]
        Apollo["Apollo Accordion<br/>apollo_rank, apollo_scale"]
        BAdam["BAdam Accordion<br/>badam_mode, badam_switch_mode"]
        SwanLab["SwanLab Accordion<br/>swanlab_project, swanlab_api_key"]
        Controls["Control Buttons<br/>cmd_preview_btn, start_btn<br/>stop_btn, arg_save_btn"]
        Output["Output Display<br/>output_box, progress_bar<br/>loss_viewer"]
    end
    
    Base --> Hyper
    Hyper --> Extra
    Extra --> Freeze
    Freeze --> LoRA
    LoRA --> RLHF
    RLHF --> MM
    MM --> GaLore
    GaLore --> Apollo
    Apollo --> BAdam
    BAdam --> SwanLab
    SwanLab --> Controls
    Controls --> Output
```

Sources: [src/llamafactory/webui/components/train.py:37-447]()

---

## Configuration Workflow

### Diagram: Configuration to Execution Flow

```mermaid
graph LR
    subgraph "User Configuration"
        UI["UI Components<br/>gr.Dropdown, gr.Slider<br/>gr.Textbox, gr.Checkbox"]
    end
    
    subgraph "Argument Collection"
        Manager["Manager.get_elem_by_id()"]
        GetValues["data[component]"]
        ParseArgs["Runner._parse_train_args()"]
    end
    
    subgraph "Validation"
        Initialize["Runner._initialize()"]
        CheckModel["Check top.model_name, top.model_path"]
        CheckDataset["Check train.dataset"]
        CheckOutput["Check train.output_dir"]
        CheckJSON["Validate extra_args JSON"]
    end
    
    subgraph "Command Generation"
        BuildArgs["Build args dict"]
        SaveCmd["save_cmd()"]
        GenCmd["gen_cmd()"]
    end
    
    subgraph "Execution"
        SaveConfig["save_args() to LLAMABOARD_CONFIG"]
        SetEnv["Set environment:<br/>LLAMABOARD_ENABLED=1<br/>LLAMABOARD_WORKDIR"]
        LaunchProcess["Popen(['llamafactory-cli', 'train', ...])"]
        Monitor["Runner.monitor()"]
    end
    
    UI --> Manager
    Manager --> GetValues
    GetValues --> ParseArgs
    ParseArgs --> Initialize
    Initialize --> CheckModel
    Initialize --> CheckDataset
    Initialize --> CheckOutput
    Initialize --> CheckJSON
    CheckJSON --> BuildArgs
    BuildArgs --> SaveCmd
    BuildArgs --> GenCmd
    BuildArgs --> SaveConfig
    SaveConfig --> SetEnv
    SetEnv --> LaunchProcess
    LaunchProcess --> Monitor
```

Sources: [src/llamafactory/webui/runner.py:81-121](), [src/llamafactory/webui/runner.py:133-290](), [src/llamafactory/webui/runner.py:357-379]()

---

## Argument Parsing System

The `_parse_train_args()` method transforms UI component values into a dictionary of training arguments compatible with LLaMA Factory's CLI interface.

### Core Arguments

The method builds a base argument dictionary with mandatory parameters:

| Argument | Source Component ID | Description |
|----------|---------------------|-------------|
| `stage` | `train.training_stage` | Training stage (SFT, PT, etc.) |
| `model_name_or_path` | `top.model_path` | Path to the model |
| `finetuning_type` | `top.finetuning_type` | LoRA, Freeze, or Full |
| `template` | `top.template` | Chat template |
| `dataset` | `train.dataset` | List of selected datasets |
| `learning_rate` | `train.learning_rate` | LR for training |
| `output_dir` | `train.output_dir` | Save directory |

**Argument Building Process:**

| Step | Code Reference | Purpose |
|------|----------------|---------|
| 1. Get UI values | [src/llamafactory/webui/runner.py:135-135]() | Lambda to retrieve component values |
| 2. Load user config | [src/llamafactory/webui/runner.py:137-137]() | Get `cache_dir` from saved config |
| 3. Build base args | [src/llamafactory/webui/runner.py:139-185]() | Set core training parameters |
| 4. Merge extra args | [src/llamafactory/webui/runner.py:186-186]() | Parse and merge JSON `extra_args` |
| 5. Handle checkpoints | [src/llamafactory/webui/runner.py:189-195]() | Configure adapter/checkpoint paths |
| 6. Configure quantization | [src/llamafactory/webui/runner.py:198-201]() | Set `quantization_bit` and method |
| 7. Configure method-specific | [src/llamafactory/webui/runner.py:204-283]() | Freeze/LoRA/RLHF/MM/optimizer settings |
| 8. Configure evaluation | [src/llamafactory/webui/runner.py:285-289]() | Add `eval_strategy` if `val_size > 0` |
| 9. Configure DeepSpeed | [src/llamafactory/webui/runner.py:292-295]() | Set DeepSpeed config path |

Sources: [src/llamafactory/webui/runner.py:133-297]()

---

## Command Preview and Validation

Before launching training, users can preview the generated CLI command and validate their configuration.

### Preview Functionality

The `preview_train()` method ([src/llamafactory/webui/runner.py:392-393]()) calls `_preview()`, which:

1. Validates configuration using `_initialize()` ([src/llamafactory/webui/runner.py:349-349]())
2. Parses arguments using `_parse_train_args()` ([src/llamafactory/webui/runner.py:354-354]())
3. Generates CLI command using `gen_cmd()` ([src/llamafactory/webui/runner.py:355-355]())

The `gen_cmd()` function ([src/llamafactory/webui/common.py:182-199]()) formats arguments as a shell command for the UI output.

### Validation Checks

The `_initialize()` method ([src/llamafactory/webui/runner.py:81-121]()) performs multiple validation checks:

| Check | Error Alert | Condition |
|-------|-------------|-----------|
| Already running | `err_conflict` | `self.running == True` |
| No model | `err_no_model` | `not model_name` |
| No path | `err_no_path` | `not model_path` |
| No dataset | `err_no_dataset` | `not dataset` |
| No output dir | `err_no_output_dir` | `not output_dir` |
| Invalid JSON | `err_json_schema` | JSON parse error in `extra_args` |
| No reward model | `err_no_reward_model` | PPO stage without reward model |

Sources: [src/llamafactory/webui/runner.py:81-121](), [src/llamafactory/webui/common.py:182-199]()

---

## Launching Training

### Process Creation

The `run_train()` method ([src/llamafactory/webui/runner.py:398-399]()) calls `_launch()`, which manages the subprocess lifecycle:

1. **Validation**: Runs `_initialize()` to ensure state is valid ([src/llamafactory/webui/runner.py:360-363]()).
2. **Persistence**: Saves configuration to `LLAMABOARD_CONFIG` in the output directory ([src/llamafactory/webui/runner.py:368-369]()).
3. **Environment**: Sets `LLAMABOARD_ENABLED=1` and `LLAMABOARD_WORKDIR` to allow the training process to communicate back to the UI ([src/llamafactory/webui/runner.py:371-375]()).
4. **Execution**: Launches `llamafactory-cli train` with the saved configuration file as the primary argument ([src/llamafactory/webui/runner.py:378-378]()).
5. **Monitoring**: Starts the `monitor()` generator to update the UI ([src/llamafactory/webui/runner.py:379-379]()).

Sources: [src/llamafactory/webui/runner.py:357-379]()

---

## Training Monitoring

### Progress Tracking

The `monitor()` method ([src/llamafactory/webui/runner.py:404-460]()) tracks training progress in a generator loop:

1. **Abort Detection**: Checks `self.aborted` flag; if true, it sends `SIGABRT` to the process tree ([src/llamafactory/webui/runner.py:422-426]()).
2. **Log Parsing**: Calls `get_trainer_info()` to extract loss, steps, and progress from the process logs ([src/llamafactory/webui/runner.py:428-428]()).
3. **UI Updates**: Yields updates for the log box, progress bar, and loss plot ([src/llamafactory/webui/runner.py:429-439]()).
4. **SwanLab Integration**: If `use_swanlab` is enabled, it provides a link to the experiment dashboard ([src/llamafactory/webui/runner.py:437-438]()).

Sources: [src/llamafactory/webui/runner.py:404-460](), [src/llamafactory/webui/control.py:136-166]()

---

## Configuration Persistence

### Saving and Loading

The UI allows users to save their current configuration to a YAML file for later use.

- **Saving**: `save_args()` builds a configuration dictionary from the UI state and writes it to `DEFAULT_CONFIG_DIR` ([src/llamafactory/webui/runner.py:462-476]()).
- **Loading**: `load_args()` reads a YAML file and maps the values back to the Gradio components via `Manager.get_elem_by_id()` ([src/llamafactory/webui/runner.py:478-490]()).
- **Resume State**: When an output directory is selected, `check_output_dir()` looks for `LLAMABOARD_CONFIG` to restore the UI state used for that specific run ([src/llamafactory/webui/runner.py:492-505]()).

Sources: [src/llamafactory/webui/runner.py:462-505](), [src/llamafactory/webui/common.py:154-166]()

---

## Training Tab Components Reference

### Hyperparameters and Controls

| Component | Element ID | Type | Default |
|-----------|------------|------|---------|
| Learning Rate | `train.learning_rate` | Textbox | `5e-5` |
| Epochs | `train.num_train_epochs` | Textbox | `3.0` |
| Batch Size | `train.batch_size` | Slider | `2` |
| Cutoff Length | `train.cutoff_len` | Slider | `2048` |
| Output Dir | `train.output_dir` | Textbox | - |
| Start Button | `train.start_btn` | Button | - |
| Stop Button | `train.stop_btn` | Button | - |

Sources: [src/llamafactory/webui/components/train.py:51-84](), [src/llamafactory/webui/components/train.py:367-419]()

### Extra Training Options

Located in the "Extra Configurations" accordion ([src/llamafactory/webui/components/train.py:89-150]()):
- **Packing**: Enable sequence packing to improve throughput ([src/llamafactory/webui/components/train.py:99-100]()).
- **Train on Prompt**: Include prompt loss during SFT ([src/llamafactory/webui/components/train.py:103-103]()).
- **Logging/Save Steps**: Control frequency of logs and checkpoints ([src/llamafactory/webui/components/train.py:91-92]()).
- **Thinking Mode**: Enable thinking mode for models like DeepSeek-R1 ([src/llamafactory/webui/components/train.py:111-111]()).

Sources: [src/llamafactory/webui/components/train.py:89-150]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/components/infer.py](src/llamafactory/webui/components/infer.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)

</details>



This page documents the chat interface in the LlamaBoard Web UI, which provides interactive inference capabilities for loaded models. For information about the overall Web UI architecture, see [Web UI Architecture](). For training-related functionality, see [Training with Web UI]().

The chat interface enables users to:
- Load and unload models dynamically through the Web UI.
- Conduct interactive conversations with models.
- Configure generation parameters (temperature, top_p, max tokens).
- Use multimodal inputs (images, videos, audio).
- Enable tool/function calling.
- Toggle thinking mode for reasoning models.
- Stream responses in real-time.

## Chat Interface Components

The chat interface is built using Gradio components defined in [src/llamafactory/webui/components/chatbot.py]().

### Component Structure

```mermaid
graph TB
    subgraph "Chat_Box_Container"
        Chatbot["gr.Chatbot<br/>type='messages'<br/>Shows conversation history"]
        Messages["gr.State<br/>Internal message buffer<br/>List[dict]"]
        
        subgraph "Input_Area"
            Role["gr.Dropdown<br/>User/Observation"]
            System["gr.Textbox<br/>System prompt"]
            Tools["gr.Textbox<br/>JSON tool definitions"]
            
            subgraph "Multimodal_Tabs"
                Image["gr.Image<br/>type='pil'"]
                Video["gr.Video"]
                Audio["gr.Audio<br/>type='filepath'"]
            end
            
            Query["gr.Textbox<br/>User input<br/>lines=8"]
            SubmitBtn["gr.Button<br/>variant='primary'"]
        end
        
        subgraph "Generation_Settings"
            MaxTokens["gr.Slider<br/>max_new_tokens<br/>8-8192"]
            TopP["gr.Slider<br/>top_p<br/>0.01-1.0"]
            Temperature["gr.Slider<br/>temperature<br/>0.01-1.5"]
            SkipSpecial["gr.Checkbox<br/>skip_special_tokens"]
            EscapeHTML["gr.Checkbox<br/>escape_html"]
            EnableThinking["gr.Checkbox<br/>enable_thinking"]
            ClearBtn["gr.Button<br/>Clear conversation"]
        end
    end
    
    Chatbot --> Messages
    SubmitBtn --> Chatbot
    Query --> SubmitBtn
    Role --> SubmitBtn
    System --> SubmitBtn
    Tools --> SubmitBtn
    Image --> SubmitBtn
    Video --> SubmitBtn
    Audio --> SubmitBtn
    MaxTokens --> SubmitBtn
    TopP --> SubmitBtn
    Temperature --> SubmitBtn
    SkipSpecial --> SubmitBtn
    EscapeHTML --> SubmitBtn
    EnableThinking --> SubmitBtn
    ClearBtn --> Chatbot
```

**Diagram: Chat Interface Component Hierarchy**

The chat interface is created by the `create_chat_box` function [src/llamafactory/webui/components/chatbot.py:49](), which returns three values:
- `chatbot`: The Gradio Chatbot component displaying messages [src/llamafactory/webui/components/chatbot.py:61]().
- `messages`: A State component storing the internal message list [src/llamafactory/webui/components/chatbot.py:62]().
- A dictionary of all other components.

Sources: [src/llamafactory/webui/components/chatbot.py:49-146]()

### Key Component Properties

| Component | Type | Purpose | Default Value |
|-----------|------|---------|---------------|
| `chatbot` | `gr.Chatbot` | Displays conversation as message bubbles | Empty list |
| `messages` | `gr.State` | Stores structured message history | Empty list |
| `role` | `gr.Dropdown` | Select message role (user/observation) | "user" |
| `system` | `gr.Textbox` | System prompt for model behavior | Empty |
| `tools` | `gr.Textbox` | JSON tool definitions for function calling | Empty |
| `image`/`video`/`audio` | `gr.Image`/`gr.Video`/`gr.Audio` | Multimodal input | None |
| `query` | `gr.Textbox` | User input text | Empty |
| `max_new_tokens` | `gr.Slider` | Maximum tokens to generate | 1024 |
| `top_p` | `gr.Slider` | Nucleus sampling parameter | 0.7 |
| `temperature` | `gr.Slider` | Sampling temperature | 0.95 |
| `skip_special_tokens` | `gr.Checkbox` | Remove special tokens from output | True |
| `escape_html` | `gr.Checkbox` | Escape HTML in responses | True |
| `enable_thinking` | `gr.Checkbox` | Enable thinking mode for reasoning | True |

Sources: [src/llamafactory/webui/components/chatbot.py:61-92]()

### Tool Definition Validation

The interface validates tool definitions using JSON schema checking. When users input tool definitions, the `check_json_schema` function [src/llamafactory/webui/components/chatbot.py:34]() validates the format:

```python
def check_json_schema(text: str, lang: str) -> None:
    try:
        tools = json.loads(text)
        if tools:
            assert isinstance(tools, list)
            for tool in tools:
                if "name" not in tool:
                    raise NotImplementedError("Name not found.")
    except NotImplementedError:
        gr.Warning(ALERTS["err_tool_name"][lang])
    except Exception:
        gr.Warning(ALERTS["err_json_schema"][lang])
```

This validation runs on the `tools.input` event [src/llamafactory/webui/components/chatbot.py:94]() to provide immediate feedback when users modify tool definitions.

Sources: [src/llamafactory/webui/components/chatbot.py:34-47](), [src/llamafactory/webui/components/chatbot.py:94]()

## WebChatModel Architecture

The `WebChatModel` class [src/llamafactory/webui/chatter.py:80]() extends the base `ChatModel` class to provide Web UI-specific functionality, particularly dynamic model loading/unloading and state management.

```mermaid
graph TB
    subgraph "Inheritance_Hierarchy"
        ChatModel["ChatModel<br/>src/llamafactory/chat/chat_model.py<br/>Base inference interface"]
        WebChatModel["WebChatModel<br/>src/llamafactory/webui/chatter.py<br/>Web UI specific extensions"]
        ChatModel --> WebChatModel
    end
    
    subgraph "WebChatModel_Properties"
        Manager["manager: Manager<br/>Component registry"]
        DemoMode["demo_mode: bool<br/>Restrict operations"]
        Engine["engine: Optional[BaseEngine]<br/>HF/vLLM/SGLang"]
        Loaded["loaded: bool<br/>Model state property"]
    end
    
    subgraph "Key_Methods"
        LoadModel["load_model(data)<br/>Initialize model from UI state"]
        UnloadModel["unload_model(data)<br/>Free model resources"]
        Append["append(...)<br/>Add user message to chat"]
        Stream["stream(...)<br/>Generate streaming response"]
    end
    
    WebChatModel --> Manager
    WebChatModel --> DemoMode
    WebChatModel --> Engine
    WebChatModel --> Loaded
    WebChatModel --> LoadModel
    WebChatModel --> UnloadModel
    WebChatModel --> Append
    WebChatModel --> Stream
```

**Diagram: WebChatModel Class Structure**

Sources: [src/llamafactory/webui/chatter.py:80-99]()

### Initialization Modes

`WebChatModel` supports three initialization modes [src/llamafactory/webui/chatter.py:86-95]():

| Mode | Condition | Behavior |
|------|-----------|----------|
| **Lazy Init** | `lazy_init=True` (default) | Does not initialize model; waits for user to load via UI. |
| **CLI Init** | `lazy_init=False` | Reads arguments from command line and initializes immediately. |
| **Demo Mode** | `demo_mode=True` and env vars set | Loads pre-configured demo model from `DEMO_MODEL`, `DEMO_TEMPLATE`, `DEMO_BACKEND` environment variables. |

Sources: [src/llamafactory/webui/chatter.py:81-95]()

### Property: Model Loaded State

The `loaded` property indicates whether a model is currently loaded:

```python
@property
def loaded(self) -> bool:
    return self.engine is not None
```

This property is used throughout the UI to enable/disable chat controls and display appropriate status messages.

Sources: [src/llamafactory/webui/chatter.py:97-99]()

## Model Lifecycle Management

### Loading Models

The `load_model` method [src/llamafactory/webui/chatter.py:101]() is a generator function that yields status updates during the loading process:

```mermaid
sequenceDiagram
    participant UI as Gradio UI
    participant WCM as WebChatModel
    participant Manager as Manager
    participant CM as ChatModel.__init__
    participant Engine as BaseEngine
    
    UI->>WCM: load_model(data)
    WCM->>Manager: get UI component values
    WCM->>WCM: Validate inputs
    alt Validation Failed
        WCM-->>UI: yield error message
    else Validation Passed
        WCM-->>UI: yield "Loading..."
        WCM->>WCM: Build args dict
        WCM->>CM: super().__init__(args)
        CM->>Engine: Initialize engine
        Engine-->>CM: Engine ready
        CM-->>WCM: Model loaded
        WCM-->>UI: yield "Model loaded"
    end
```

**Diagram: Model Loading Sequence**

Sources: [src/llamafactory/webui/chatter.py:101-160]()

#### Configuration Extraction

The loading process extracts configuration from multiple UI components [src/llamafactory/webui/chatter.py:128-157]():

| Configuration | Source Component | Processing |
|--------------|------------------|------------|
| Model path | `top.model_path` | Direct value. |
| Finetuning type | `top.finetuning_type` | Determines adapter handling. |
| Checkpoint path | `top.checkpoint_path` | Converted to adapter path(s) via `get_save_dir`. |
| Quantization | `top.quantization_bit`, `top.quantization_method` | Only if not "none". |
| Template | `top.template` | Chat format template. |
| Backend | `infer.infer_backend` | HuggingFace/vLLM/SGLang. |
| RoPE scaling | `top.rope_scaling` | Context length extension. |
| Booster | `top.booster` | flashattn2/unsloth/liger_kernel. |
| Extra args | `infer.extra_args` | JSON parsed additional params. |

Sources: [src/llamafactory/webui/chatter.py:128-157]()

### Unloading Models

The `unload_model` method [src/llamafactory/webui/chatter.py:161]() frees model resources and resets state:

```python
def unload_model(self, data) -> Generator[str, None, None]:
    lang = data[self.manager.get_elem_by_id("top.lang")]
    
    if self.demo_mode:
        gr.Warning(ALERTS["err_demo"][lang])
        yield ALERTS["err_demo"][lang]
        return
    
    yield ALERTS["info_unloading"][lang]
    self.engine = None
    torch_gc()
    yield ALERTS["info_unloaded"][lang]
```

This method:
1. Checks demo mode (prevents unloading in demo).
2. Sets `self.engine` to `None` (releases reference) [src/llamafactory/webui/chatter.py:170]().
3. Calls `torch_gc()` [src/llamafactory/webui/chatter.py:171]() to force garbage collection and free GPU memory.
4. Yields status updates for UI feedback.

Sources: [src/llamafactory/webui/chatter.py:161-172]()

## Message Processing and Streaming

### Message Append Workflow

The `append` static method [src/llamafactory/webui/chatter.py:174]() adds user messages to the conversation:

```mermaid
graph LR
    Input["User Input:<br/>role, query, escape_html"]
    Chatbot["chatbot:<br/>List of displayed messages"]
    Messages["messages:<br/>Internal message buffer"]
    
    Input --> Process["Process message"]
    Process --> UpdateChatbot["Append to chatbot<br/>with HTML escaping"]
    Process --> UpdateMessages["Append to messages<br/>raw content"]
    Process --> ClearQuery["Clear query input"]
    
    UpdateChatbot --> Chatbot
    UpdateMessages --> Messages
    ClearQuery --> Output["Return: chatbot,<br/>messages, ''"]
```

**Diagram: Message Append Data Flow**

The method returns a tuple `(updated_chatbot, updated_messages, cleared_query)` which updates three UI components simultaneously [src/llamafactory/webui/chatter.py:187-191]().

Sources: [src/llamafactory/webui/chatter.py:174-191]()

### Streaming Response Generation

The `stream` method [src/llamafactory/webui/chatter.py:193]() generates responses progressively using async streaming:

```mermaid
sequenceDiagram
    participant UI as Gradio UI
    participant Stream as WebChatModel.stream
    participant Update as update_attr context
    participant Engine as BaseEngine
    participant Template as Template
    
    UI->>Stream: stream(chatbot, messages, ...)
    Stream->>Update: Update template.enable_thinking
    Stream->>Stream: Append empty assistant message
    Stream->>Engine: stream_chat(messages, system, tools, ...)
    loop For each token
        Engine-->>Stream: yield new_text
        Stream->>Stream: response += new_text
        alt Tools enabled
            Stream->>Template: extract_tool(response)
            alt Tool call detected
                Template-->>Stream: List of tools
                Stream->>Stream: Format as JSON
            else Regular response
                Template-->>Stream: response text
                Stream->>Stream: Format with thinking
            end
        else No tools
            Stream->>Stream: Format with thinking
        end
        Stream-->>UI: yield (chatbot, messages)
    end
    Update->>Template: Restore original enable_thinking
```

**Diagram: Streaming Response Generation Flow**

Sources: [src/llamafactory/webui/chatter.py:193-246]()

#### Key Streaming Features

1. **Thinking Mode Support**: Uses `update_attr` context manager [src/llamafactory/webui/chatter.py:72]() to temporarily modify `template.enable_thinking` [src/llamafactory/webui/chatter.py:215]().
2. **Tool Extraction**: Calls `template.extract_tool()` [src/llamafactory/webui/chatter.py:231]() to detect tool calls in responses.
3. **Progressive Updates**: Yields updated chatbot and messages after each token [src/llamafactory/webui/chatter.py:246]().
4. **Response Formatting**: Applies `_format_response()` [src/llamafactory/webui/chatter.py:46]() to handle thinking blocks and HTML escaping.

Sources: [src/llamafactory/webui/chatter.py:215-246]()

### Response Formatting

The `_format_response` function [src/llamafactory/webui/chatter.py:46]() handles special formatting for responses, particularly for thinking mode:

```python
def _format_response(text: str, lang: str, escape_html: bool, thought_words: tuple[str, str]) -> str:
    if thought_words[0] not in text:
        return _escape_html(text) if escape_html else text
    
    text = text.replace(thought_words[0], "")
    result = text.split(thought_words[1], maxsplit=1)
    if len(result) == 1:
        summary = ALERTS["info_thinking"][lang]
        thought, answer = text, ""
    else:
        summary = ALERTS["info_thought"][lang]
        thought, answer = result
    
    if escape_html:
        thought, answer = _escape_html(thought), _escape_html(answer)
    
    return (
        f"<details open><summary class='thinking-summary'><span>{summary}</span></summary>\n\n"
        f"<div class='thinking-container'>\n{thought}\n</div>\n</details>{answer}"
    )
```

This function wraps thinking content in collapsible HTML `<details>` elements [src/llamafactory/webui/chatter.py:67-69]() and escapes HTML when enabled.

Sources: [src/llamafactory/webui/chatter.py:46-69]()

## Advanced Features

### Tool Calling Support

When the `tools` field contains valid JSON, the chat interface enables function calling. The `stream()` method uses `template.extract_tool(response)` [src/llamafactory/webui/chatter.py:231]() to parse the assistant's output for tool call patterns. If detected, the response is formatted as a JSON block [src/llamafactory/webui/chatter.py:236]().

Sources: [src/llamafactory/webui/chatter.py:231-243]()

### Multimodal Input Handling

The chat interface supports three types of multimodal inputs [src/llamafactory/webui/components/chatbot.py:71-80]():

| Input Type | Gradio Component | Format |
|------------|------------------|---------|
| Images | `gr.Image(type="pil")` | `images=[image]` |
| Videos | `gr.Video()` | `videos=[video]` |
| Audio | `gr.Audio(type="filepath")` | `audios=[audio]` |

The inputs are passed to `self.astream_chat()` [src/llamafactory/webui/chatter.py:226]() which forwards them to the inference engine.

Sources: [src/llamafactory/webui/chatter.py:218-226](), [src/llamafactory/webui/components/chatbot.py:71-80]()

### HTML Escaping

The `escape_html` checkbox [src/llamafactory/webui/components/chatbot.py:90]() controls whether HTML characters in messages are escaped via `_escape_html` [src/llamafactory/webui/chatter.py:41]().

- **Enabled**: Prevents HTML injection, displays raw text.
- **Disabled**: Allows formatted HTML responses (useful for custom visualizations).

Applied to user messages in `append()` [src/llamafactory/webui/chatter.py:188]() and assistant responses in `stream()` [src/llamafactory/webui/chatter.py:243]().

Sources: [src/llamafactory/webui/chatter.py:41-43](), [src/llamafactory/webui/chatter.py:188](), [src/llamafactory/webui/chatter.py:243]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docker_npu.yml](.github/workflows/docker_npu.yml)
- [docker/docker-cuda/Dockerfile](docker/docker-cuda/Dockerfile)
- [docker/docker-cuda/Dockerfile.base](docker/docker-cuda/Dockerfile.base)
- [docker/docker-cuda/docker-compose.yml](docker/docker-cuda/docker-compose.yml)
- [docker/docker-npu/Dockerfile](docker/docker-npu/Dockerfile)
- [docker/docker-npu/OVERVIEW.md](docker/docker-npu/OVERVIEW.md)
- [docker/docker-npu/OVERVIEW.zh.md](docker/docker-npu/OVERVIEW.zh.md)
- [docker/docker-npu/docker-compose.yml](docker/docker-npu/docker-compose.yml)
- [docker/docker-rocm/Dockerfile](docker/docker-rocm/Dockerfile)
- [docker/docker-rocm/docker-compose.yml](docker/docker-rocm/docker-compose.yml)

</details>



This page describes the production deployment options for LLaMA Factory: containerized deployment via Docker, runtime environment variable configuration, and model export and quantization. It serves as an orientation and decision guide. For detailed coverage of each topic, see the child pages:

- Docker images, build arguments, and compose files → [Docker Deployment](#10.1)
- Runtime environment variables → [Environment Configuration](#10.2)
- Merging adapters, quantizing, and pushing to Hub → [Model Export and Quantization](#10.3)

For launching inference interactively or via the HTTP API, see [Inference](#8) and the [OpenAI-style API](#8.3).

---

## Deployment Options

LLaMA Factory can be deployed in three ways depending on the environment and use case:

| Method | Use Case | Entry Point |
|---|---|---|
| Docker (CUDA) | GPU servers with NVIDIA hardware | `docker/docker-cuda/Dockerfile` |
| Docker (NPU) | Ascend AI hardware (A2/A3) | `docker/docker-npu/Dockerfile` |
| Docker (ROCm) | AMD GPU servers | `docker/docker-rocm/Dockerfile` |
| Bare-metal pip install | Development, custom hardware | `pip install -e .` |
| Exported model | Serving without LLaMA Factory runtime | `llamafactory-cli export` |

The Docker images expose two standard ports: **7860** for the Gradio Web UI (LlamaBoard) and **8000** for the OpenAI-compatible API server.

Sources: [docker/docker-cuda/Dockerfile:49-54](), [docker/docker-npu/Dockerfile:48-53](), [docker/docker-rocm/Dockerfile:50-55]()

---

## Architecture Overview

**Diagram: Deployment topology and entry points**

```mermaid
graph TD
    subgraph "Hardware Targets"
        CUDA["CUDA (NVIDIA)"]
        NPU["NPU (Ascend A2/A3)"]
        ROCm["ROCm (AMD)"]
    end

    subgraph "Container Layer"
        DockerCUDA["docker-cuda/Dockerfile"]
        DockerNPU["docker-npu/Dockerfile"]
        DockerROCm["docker-rocm/Dockerfile"]
        ComposeCUDA["docker-cuda/docker-compose.yml"]
        ComposeNPU["docker-npu/docker-compose.yml"]
        ComposeROCm["docker-rocm/docker-compose.yml"]
    end

    subgraph "LLaMA Factory Runtime"
        CLI["llamafactory-cli"]
        WebUI["webui (port 7860)"]
        API["api (port 8000)"]
        Train["train"]
        Export["export"]
    end

    subgraph "Configuration"
        EnvVars["Environment Variables"]
        YAMLConfig["YAML / JSON Config Files"]
    end

    CUDA --> DockerCUDA
    NPU --> DockerNPU
    ROCm --> DockerROCm

    DockerCUDA --> ComposeCUDA
    DockerNPU --> ComposeNPU
    DockerROCm --> ComposeROCm

    ComposeCUDA & ComposeNPU & ComposeROCm --> CLI

    EnvVars --> CLI
    YAMLConfig --> CLI

    CLI --> WebUI
    CLI --> API
    CLI --> Train
    CLI --> Export
```

Sources: [docker/docker-cuda/Dockerfile](), [docker/docker-npu/Dockerfile](), [docker/docker-rocm/Dockerfile](), [docker/docker-cuda/docker-compose.yml](), [docker/docker-npu/docker-compose.yml](), [docker/docker-rocm/docker-compose.yml]()

---

## Docker Images

Three Dockerfiles are provided, one per hardware target. All share the same structure: a hardware-specific base image, `pip install -e .`, optional extras, and port declarations.

**Diagram: Dockerfile structure (code entities)**

```mermaid
graph LR
    subgraph "docker-cuda/Dockerfile"
        B1["BASE_IMAGE\nhiyouga/pytorch:th2.6.0-cu124-flashattn..."]
        A1["pip install -e ."]
        A2["requirements/metrics.txt\nrequirements/deepspeed.txt"]
        A3["INSTALL_FLASHATTN=true → flash-attn"]
        ENV1["GRADIO_SERVER_PORT=7860\nAPI_PORT=8000"]
    end

    subgraph "docker-npu/Dockerfile"
        B2["BASE_IMAGE\nquay.io/ascend/cann:9.0.0-910b..."]
        A4["requirements/npu.txt"]
        A5["pip install -e ."]
        A6["requirements/metrics.txt\nrequirements/deepspeed.txt"]
        ENV2["GRADIO_SERVER_PORT=7860\nAPI_PORT=8000"]
    end

    subgraph "docker-rocm/Dockerfile"
        B3["BASE_IMAGE\nrocm/pytorch:rocm7.2_ubuntu24.04..."]
        A7["pip install -e . --pre"]
        A8["requirements/deepspeed.txt\nrequirements/liger-kernel.txt\nrequirements/bitsandbytes.txt"]
        A9["INSTALL_FLASHATTN=true → flash-attn"]
        ENV3["GRADIO_SERVER_PORT=7860\nAPI_PORT=8000"]
    end
```

### Build Arguments

All three Dockerfiles accept common build arguments:

| Argument | Default | Effect |
|---|---|---|
| `BASE_IMAGE` | Hardware-specific image (see each Dockerfile) | Base image to build from |
| `PIP_INDEX` | `https://pypi.org/simple` | pip index URL (override for mirrors) |
| `INSTALL_FLASHATTN` | `false` | Rebuild Flash Attention from source inside the image |
| `HTTP_PROXY` | `""` | Proxy URL for pip/apt during build |

For NPU images only, `PYTORCH_INDEX` controls where `torch` and `torch-npu` wheels are fetched from.

Sources: [docker/docker-cuda/Dockerfile:2-8](), [docker/docker-npu/Dockerfile:3-9](), [docker/docker-rocm/Dockerfile:3-9]()

### Exposed Ports

| Port | Service | Environment Variable |
|---|---|---|
| `7860` | Gradio Web UI (LlamaBoard) | `GRADIO_SERVER_PORT` |
| `8000` | OpenAI-compatible API server | `API_PORT` |

Sources: [docker/docker-cuda/Dockerfile:49-54](), [docker/docker-npu/Dockerfile:48-53](), [docker/docker-rocm/Dockerfile:50-55]()

### Docker Compose

Each hardware variant ships a `docker-compose.yml` that builds the image and maps both ports. Hardware devices are reserved as follows:

| Compose file | Device reservation |
|---|---|
| `docker-cuda/docker-compose.yml` | `driver: nvidia`, `count: all`, `capabilities: [gpu]` |
| `docker-npu/docker-compose.yml` | `/dev/davinci0`, `/dev/davinci_manager`, `/dev/devmm_svm`, `/dev/hisi_hdc` |
| `docker-rocm/docker-compose.yml` | `/dev/kfd`, `/dev/dri` |

The NPU compose file defines multiple services for different CANN base images (Ubuntu vs. openEuler) and accelerators (A2 vs. A3), mapping unique host ports (7860-7863) to the container port 7860.

Sources: [docker/docker-cuda/docker-compose.yml:17-23](), [docker/docker-npu/docker-compose.yml:19-23](), [docker/docker-rocm/docker-compose.yml:17-19]()

---

## Environment Variables

Runtime behavior is controlled through environment variables rather than code changes. Key categories are:

| Category | Variables |
|---|---|
| Model hub selection | `USE_MODELSCOPE_HUB`, `USE_OPENMIND_HUB` |
| Authentication | `HF_TOKEN`, `WANDB_API_KEY`, `SWANLAB_API_KEY` |
| Distributed training | `FORCE_TORCHRUN`, `NNODES`, `NPROC_PER_NODE`, `MASTER_ADDR`, `RDZV_ID` |
| Behavior flags | `DISABLE_VERSION_CHECK`, `FORCE_CHECK_IMPORTS` |
| Container ports | `GRADIO_SERVER_PORT`, `API_PORT` |

Hardware-specific variables like `FLASH_ATTENTION_FORCE_BUILD` and `VLLM_WORKER_MULTIPROC_METHOD` are preset in the Dockerfiles.

For full details on every environment variable, see [Environment Configuration](#10.2).

Sources: [docker/docker-cuda/Dockerfile:10-18](), [docker/docker-npu/Dockerfile:11-20](), [docker/docker-rocm/Dockerfile:11-19]()

---

## Model Export

After training, adapters can be merged into the base model weights and optionally quantized using `llamafactory-cli export`. This produces a self-contained model directory that can be served without LLaMA Factory.

Supported operations during export:

- Merge LoRA/QLoRA adapters into base weights
- Quantize with bitsandbytes (4-bit/8-bit), GPTQ, or AWQ
- Push the resulting model to the Hugging Face Hub

The export process is driven by `ExportArguments` fields such as `export_dir`, `export_hub_model_id`, and `export_quantization_bit`.

For full details on export options and the underlying `export_model` function, see [Model Export and Quantization](#10.3).

---

## Pre-built Docker Images on Docker Hub

Images are built and published automatically by GitHub Actions workflows. The NPU images use a detailed tagging scheme including CANN and `torch-npu` versions.

| Image Registry | Hardware Support |
|---|---|
| `docker.io/hiyouga/llamafactory` | CUDA (default), NPU |
| `quay.io/ascend/llamafactory` | NPU (Ascend) |

NPU image tags follow the format: `<version>-cann<cann>-torch_npu<npu>-<accel>-<os>-<python>`.

Sources: [.github/workflows/docker.yml:72-81](), [.github/workflows/docker_npu.yml:104-116](), [docker/docker-npu/OVERVIEW.md:52-73]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docker_npu.yml](.github/workflows/docker_npu.yml)
- [docker/docker-cuda/Dockerfile](docker/docker-cuda/Dockerfile)
- [docker/docker-cuda/Dockerfile.base](docker/docker-cuda/Dockerfile.base)
- [docker/docker-cuda/Dockerfile.mbridge](docker/docker-cuda/Dockerfile.mbridge)
- [docker/docker-cuda/README.md](docker/docker-cuda/README.md)
- [docker/docker-cuda/docker-compose.yml](docker/docker-cuda/docker-compose.yml)
- [docker/docker-npu/Dockerfile](docker/docker-npu/Dockerfile)
- [docker/docker-npu/OVERVIEW.md](docker/docker-npu/OVERVIEW.md)
- [docker/docker-npu/OVERVIEW.zh.md](docker/docker-npu/OVERVIEW.zh.md)
- [docker/docker-npu/docker-compose.yml](docker/docker-npu/docker-compose.yml)
- [docker/docker-rocm/Dockerfile](docker/docker-rocm/Dockerfile)
- [docker/docker-rocm/docker-compose.yml](docker/docker-rocm/docker-compose.yml)
- [examples/megatron_bridge/llama3_sft.yaml](examples/megatron_bridge/llama3_sft.yaml)
- [src/llamafactory/hparams/__init__.py](src/llamafactory/hparams/__init__.py)
- [src/llamafactory/hparams/megatron_bridge_args.py](src/llamafactory/hparams/megatron_bridge_args.py)
- [src/llamafactory/train/megatron_bridge/__init__.py](src/llamafactory/train/megatron_bridge/__init__.py)

</details>



This page documents the Docker images provided for running LLaMA Factory in containerized environments, covering the three hardware targets (CUDA, NPU, ROCm), their Dockerfiles, build arguments, and Docker Compose service definitions. For information about environment variables that affect runtime behaviour beyond Docker, see [Environment Configuration](#10.2). For model export after training, see [Model Export and Quantization](#10.3).

---

## Image Overview

LLaMA Factory ships three independent Docker configurations, one per hardware backend.

| Hardware | Dockerfile | Compose File | Default Base Image |
|---|---|---|---|
| NVIDIA CUDA | `docker/docker-cuda/Dockerfile` | `docker/docker-cuda/docker-compose.yml` | `hiyouga/pytorch:th2.6.0-cu124-flashattn2.7.4-cxx11abi0-devel` |
| Ascend NPU | `docker/docker-npu/Dockerfile` | `docker/docker-npu/docker-compose.yml` | `quay.io/ascend/cann:9.0.0-910b-ubuntu22.04-py3.11` |
| AMD ROCm | `docker/docker-rocm/Dockerfile` | `docker/docker-rocm/docker-compose.yml` | `rocm/pytorch:rocm7.2_ubuntu24.04_py3.12_pytorch_release_2.7.1` |

All three images:
- Set the working directory to `/app` [docker/docker-cuda/Dockerfile:24](), [docker/docker-npu/Dockerfile:25](), [docker/docker-rocm/Dockerfile:25]()
- Expose port **7860** for the Gradio Web UI and port **8000** for the API server [docker/docker-cuda/Dockerfile:49-54](), [docker/docker-npu/Dockerfile:48-53](), [docker/docker-rocm/Dockerfile:50-55]()
- Use Bash as the default shell [docker/docker-cuda/Dockerfile:21](), [docker/docker-npu/Dockerfile:22](), [docker/docker-rocm/Dockerfile:22]()
- Reset the pip index after installation to avoid leaking custom mirrors into the final image [docker/docker-cuda/Dockerfile:61-62](), [docker/docker-npu/Dockerfile:60-61](), [docker/docker-rocm/Dockerfile:68-69]()

---

## Port Mapping

Both services inside the container bind to fixed ports configured via environment variables.

| Service | Container Port | Environment Variable | Host Port (default) |
|---|---|---|---|
| Gradio Web UI (LlamaBoard) | 7860 | `GRADIO_SERVER_PORT=7860` | 7860 |
| OpenAI-style API | 8000 | `API_PORT=8000` | 8000 |

Sources: [docker/docker-cuda/Dockerfile:49-54](), [docker/docker-npu/Dockerfile:48-53](), [docker/docker-rocm/Dockerfile:50-55]()

---

## CUDA Image

### Build Arguments

[docker/docker-cuda/Dockerfile:2-8]()

| Argument | Default | Purpose |
|---|---|---|
| `BASE_IMAGE` | `hiyouga/pytorch:th2.6.0-cu124-flashattn2.7.4-cxx11abi0-devel` | Base PyTorch+CUDA image from Docker Hub |
| `PIP_INDEX` | `https://pypi.org/simple` | PyPI mirror URL used during installation |
| `INSTALL_FLASHATTN` | `false` | When `true`, uninstalls and rebuilds `flash-attn` from source |
| `HTTP_PROXY` | `""` | Proxy for pip and apt during build |

### Build Steps

1. Set pip global index to `PIP_INDEX` and upgrade build tools (`pip`, `packaging`, `wheel`, `setuptools`, `editables`, `hatchling`). [docker/docker-cuda/Dockerfile:27-29]()
2. Copy the repository to `/app`. [docker/docker-cuda/Dockerfile:32]()
3. Install LLaMA Factory in editable mode (`-e .`) plus `requirements/metrics.txt` and `requirements/deepspeed.txt`. [docker/docker-cuda/Dockerfile:35-36]()
4. Conditionally rebuild `flash-attn` from source if `INSTALL_FLASHATTN=true`. [docker/docker-cuda/Dockerfile:39-43]()
5. Reset pip config and unset proxy variables. [docker/docker-cuda/Dockerfile:56-62]()

Sources: [docker/docker-cuda/Dockerfile:27-63]()

### Base Image (`Dockerfile.base`)

The `hiyouga/pytorch` base image is itself built from `docker/docker-cuda/Dockerfile.base`, which starts from `pytorch/pytorch:2.6.0-cuda12.4-cudnn9-devel` and pre-installs:
- `flash-attn` 2.7.4 (`cxx11abi=False` wheel) [docker/docker-cuda/Dockerfile.base:46-47]()
- `flashinfer` 0.2.2 for the matching CUDA/PyTorch combination [docker/docker-cuda/Dockerfile.base:50-51]()

Sources: [docker/docker-cuda/Dockerfile.base:1-56]()

---

## NPU Image

### Build Arguments

[docker/docker-npu/Dockerfile:3-9]()

| Argument | Default | Purpose |
|---|---|---|
| `BASE_IMAGE` | `quay.io/ascend/cann:9.0.0-910b-ubuntu22.04-py3.11` | Ascend CANN runtime image |
| `PIP_INDEX` | `https://pypi.org/simple` | PyPI mirror |
| `HTTP_PROXY` | `""` | Build-time proxy |
| `PYTORCH_INDEX` | `https://download.pytorch.org/whl/cpu` | Index for NPU-specific PyTorch wheels |

### Build Steps

The NPU image has a different package installation path from CUDA because Ascend NPU requires its own `torch-npu` package:

1. Upgrade pip and build tools. [docker/docker-npu/Dockerfile:28-30]()
2. Copy repository to `/app`. [docker/docker-npu/Dockerfile:33]()
3. Uninstall any existing `torch`, `torchvision`, and `torchaudio`. [docker/docker-npu/Dockerfile:37]()
4. Install `requirements/npu.txt` from `PYTORCH_INDEX`, `requirements/triton_ascend.txt`, and `requirements/deepspeed.txt`. [docker/docker-npu/Dockerfile:38-40]()
5. Install LLaMA Factory in editable mode plus `requirements/metrics.txt`. [docker/docker-npu/Dockerfile:41-42]()

Sources: [docker/docker-npu/Dockerfile:28-62]()

### Compose Services

The NPU compose file defines **four** services for different Ascend chip generations and OS variants. [docker/docker-npu/docker-compose.yml:26-81]()

| Service | Container Name | Base Image Override | Host Ports |
|---|---|---|---|
| `llamafactory-a2-ubuntu` | `llamafactory-a2-ubuntu` | *(default: 910b Ubuntu)* | 7860, 8000 |
| `llamafactory-a3-ubuntu` | `llamafactory-a3-ubuntu` | `cann:9.0.0-a3-ubuntu22.04-py3.11` | 7861, 8001 |
| `llamafactory-a2-openeuler`| `llamafactory-a2-openeuler`| `cann:9.0.0-910b-openeuler24.03-py3.11`| 7862, 8002 |
| `llamafactory-a3-openeuler`| `llamafactory-a3-openeuler`| `cann:9.0.0-a3-openeuler24.03-py3.11`| 7863, 8003 |

Services like `llamafactory-a3-ubuntu` are gated behind Compose profiles (e.g., `a3`) and must be activated explicitly. [docker/docker-npu/docker-compose.yml:42]()

All services mount the Ascend driver stack from the host:

| Host Path | Container Path |
|---|---|
| `/usr/local/dcmi` | `/usr/local/dcmi` |
| `/usr/local/bin/npu-smi` | `/usr/local/bin/npu-smi` |
| `/usr/local/Ascend/driver` | `/usr/local/Ascend/driver` |
| `/etc/ascend_install.info` | `/etc/ascend_install.info` |

Sources: [docker/docker-npu/docker-compose.yml:9-24]()

---

## ROCm Image

### Build Arguments

[docker/docker-rocm/Dockerfile:3-9]()

| Argument | Default | Purpose |
|---|---|---|
| `BASE_IMAGE` | `rocm/pytorch:rocm7.2_ubuntu24.04_py3.12_pytorch_release_2.7.1` | Official ROCm PyTorch image |
| `PIP_INDEX` | `https://pypi.org/simple` | PyPI mirror |
| `INSTALL_FLASHATTN` | `false` | Rebuild `flash-attn` from source |
| `HTTP_PROXY` | `""` | Build-time proxy |

### Build Steps

1. Upgrade pip and build tools. [docker/docker-rocm/Dockerfile:28-30]()
2. Copy repository to `/app`. [docker/docker-rocm/Dockerfile:33]()
3. Install LLaMA Factory with `--pre` flag plus `requirements/deepspeed.txt`, `requirements/liger-kernel.txt`, and `requirements/bitsandbytes.txt`. [docker/docker-rocm/Dockerfile:36-37]()
4. Conditionally rebuild `flash-attn`. [docker/docker-rocm/Dockerfile:40-44]()
5. Pin `pydantic==2.10.6` to fix a known compatibility issue. [docker/docker-rocm/Dockerfile:65]()
6. Set `no_proxy="localhost, 127.0.0.1, ::1"`. [docker/docker-rocm/Dockerfile:62]()

Sources: [docker/docker-rocm/Dockerfile:28-70]()

---

## Docker Compose Summary

**Image topology and compose wiring:**

```mermaid
graph TD
    subgraph "docker/docker-cuda"
        A["Dockerfile.base\n(pytorch/pytorch base)"]
        B["Dockerfile\n(hiyouga/pytorch base)"]
        C["docker-compose.yml\nservice: llamafactory"]
    end
    subgraph "docker/docker-npu"
        D["Dockerfile\n(quay.io/ascend/cann base)"]
        E["docker-compose.yml\nservice: llamafactory-a2-ubuntu"]
        F["docker-compose.yml\nservice: llamafactory-a3-ubuntu\n(profile: a3)"]
    end
    subgraph "docker/docker-rocm"
        G["Dockerfile\n(rocm/pytorch base)"]
        H["docker-compose.yml\nservice: llamafactory"]
    end

    A -->|"pre-built as hiyouga/pytorch"| B
    B --> C
    D --> E
    D --> F
    G --> H

    C -->|"port 7860"| W1["Gradio Web UI"]
    C -->|"port 8000"| W2["API Server"]
    E -->|"port 7860"| W3["Gradio Web UI"]
    E -->|"port 8000"| W4["API Server"]
    F -->|"port 7861"| W5["Gradio Web UI"]
    F -->|"port 8001"| W6["API Server"]
    H -->|"port 7860"| W7["Gradio Web UI"]
    H -->|"port 8000"| W8["API Server"]
```

Sources: [docker/docker-cuda/docker-compose.yml](), [docker/docker-npu/docker-compose.yml](), [docker/docker-rocm/docker-compose.yml]()

---

**Hardware device reservation per backend:**

```mermaid
graph LR
    subgraph "CUDA compose"
        cuda_svc["service: llamafactory"]
        cuda_dev["driver: nvidia\ncount: all\ncapabilities: gpu"]
        cuda_svc --> cuda_dev
    end
    subgraph "NPU compose"
        npu_svc["service: llamafactory-a2 / a3"]
        npu_vol["volumes:\n/usr/local/dcmi\n/usr/local/bin/npu-smi\n/usr/local/Ascend/driver"]
        npu_dev["devices:\n/dev/davinci0\n/dev/davinci_manager\n/dev/devmm_svm\n/dev/hisi_hdc"]
        npu_svc --> npu_vol
        npu_svc --> npu_dev
    end
    subgraph "ROCm compose"
        rocm_svc["service: llamafactory"]
        rocm_dev["devices:\n/dev/kfd\n/dev/dri"]
        rocm_svc --> rocm_dev
    end
```

Sources: [docker/docker-cuda/docker-compose.yml:17-23](), [docker/docker-npu/docker-compose.yml:8-24](), [docker/docker-rocm/docker-compose.yml:17-19]()

---

## Installed Requirements by Image

Each image installs a different subset of the optional requirements files located under `requirements/`:

| Requirement File | CUDA | NPU | ROCm |
|---|---|---|---|
| `requirements/metrics.txt` | ✓ | ✓ | — |
| `requirements/deepspeed.txt` | ✓ | ✓ | ✓ |
| `requirements/liger-kernel.txt` | — | — | ✓ |
| `requirements/bitsandbytes.txt` | — | — | ✓ |
| `requirements/npu.txt` | — | ✓ | — |
| `requirements/triton_ascend.txt`| — | ✓ | — |

Sources: [docker/docker-cuda/Dockerfile:36](), [docker/docker-npu/Dockerfile:38-42](), [docker/docker-rocm/Dockerfile:37]()

---

## Common Compose Settings

All three compose files share these settings:

| Setting | Value | Purpose |
|---|---|---|
| `ipc` | `host` | Enables shared memory with host (replaces `shm_size`) |
| `tty` | `true` | Allocates a pseudo-TTY |
| `stdin_open` | `true` | Keeps stdin open for interactive use |
| `command` | `bash` | Default entrypoint drops into a shell |
| `restart` | `unless-stopped` | Automatically restarts unless explicitly stopped |

Sources: [docker/docker-cuda/docker-compose.yml:12-24](), [docker/docker-npu/docker-compose.yml:14-24](), [docker/docker-rocm/docker-compose.yml:12-20]()

---

## CI/CD and Pre-built Images

The project uses GitHub Actions to build and push images to Docker Hub.

- **CUDA Image**: Built on `ubuntu-latest` and tagged as `hiyouga/llamafactory:latest` (or the version number on release). [/.github/workflows/docker.yml:26-81]()
- **NPU Images**: Built for both `linux/amd64` and `linux/arm64` platforms. Tags include detailed CANN and torch-npu version info, e.g., `latest-cann9.0.0-torch_npu2.7.1-A2-ubuntu-py3.11`. [/.github/workflows/docker_npu.yml:51-116]()

Sources: [/.github/workflows/docker.yml](), [/.github/workflows/docker_npu.yml]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.local](.env.local)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)

</details>



This page documents all environment variables that control LLaMA Factory's runtime behaviour, the `print_env()` utility function, and the `VERSION` constant. It covers hub selection, feature flags, training controls, logging verbosity, and hardware-specific settings.

For the CLI command that triggers environment reporting, see [CLI Reference](#3). For Docker-specific build arguments and container configuration, see [Docker Deployment](#10.1). For distributed training launch variables (`NNODES`, `NPROC_PER_NODE`, `MASTER_ADDR`), see [Train Command](#3.1).

---

## The `is_env_enabled` Helper

All boolean environment variables in LLaMA Factory are read through the `is_env_enabled` function defined in [src/llamafactory/extras/misc.py:258-260]().

```python
def is_env_enabled(env_var: str, default: str = "0") -> bool:
    return os.getenv(env_var, default).lower() in ["true", "y", "1"]
```

**Accepted truthy values**: `1`, `y`, `true` (case-insensitive). Anything else is treated as `False`.

Sources: [src/llamafactory/extras/misc.py:258-260]()

---

## LLaMA Factory-Specific Variables

These variables are unique to LLaMA Factory and are read directly by its own modules.

### Feature Flags

| Variable | Default | Effect | Consumed by |
|---|---|---|---|
| `DISABLE_VERSION_CHECK` | `0` | Skip non-mandatory package version checks | `check_version()` in `misc.py` |
| `FORCE_CHECK_IMPORTS` | `0` | Re-enable import checking suppressed for custom models | `skip_check_imports()` in `misc.py` |
| `RECORD_VRAM` | `0` | Include peak VRAM stats in training log JSON | `LogCallback.on_log()` in `callbacks.py` |
| `ALLOW_EXTRA_ARGS` | `0` | Pass unknown keys through `HfArgumentParser` without error | `_parse_train_args()`, `_parse_infer_args()`, `_parse_eval_args()` in `parser.py` |
| `USE_MCA` | `0` | Switch to Megatron-core adapter (`mcore_adapter`) training backend | `get_train_args()` in `parser.py` |
| `USE_RAY` | `0` | Enable Ray for distributed training dispatch | `use_ray()` in `misc.py` |
| `USE_KT` | `0` | Enable KTransformers inference backend | `use_kt()` in `misc.py` |

### Model Hub Selection

| Variable | Default | Effect | Consumed by |
|---|---|---|---|
| `USE_MODELSCOPE_HUB` | `0` | Download models and datasets from ModelScope instead of HF Hub | `use_modelscope()` → `try_download_model_from_other_hub()` in `misc.py` |
| `USE_OPENMIND_HUB` | `0` | Download models and datasets from OpenMind (Modelers Hub) | `use_openmind()` → `try_download_model_from_other_hub()` in `misc.py` |

When `USE_MODELSCOPE_HUB=1`, the `modelscope` package is required [src/llamafactory/extras/misc.py:270-272](). When `USE_OPENMIND_HUB=1`, the `openmind` package is required [src/llamafactory/extras/misc.py:275-277](). Only one of these two can be active at a time; `USE_MODELSCOPE_HUB` is checked first.

### Training Launch

| Variable | Default | Effect | Consumed by |
|---|---|---|---|
| `FORCE_TORCHRUN` | `0` | Force `torchrun` even for single-GPU runs | `launcher.py` |

Setting `FORCE_TORCHRUN=1` is required when using DeepSpeed, because DeepSpeed demands `ParallelMode.DISTRIBUTED`. If DeepSpeed is configured but `FORCE_TORCHRUN` is not set, argument validation in `get_train_args()` raises a `ValueError` [src/llamafactory/hparams/parser.py:287-288]().

### Logging and Verbosity

| Variable | Default | Effect | Consumed by |
|---|---|---|---|
| `LLAMAFACTORY_VERBOSITY` | `INFO` | Transformers logging level; set to `DEBUG` or `INFO` to enable default handler | `_set_transformers_logging()` in `parser.py` |
| `LLAMABOARD_ENABLED` | `0` | Signals that the process is running under the LlamaBoard web UI | `LogCallback.__init__()` in `callbacks.py` |
| `LLAMABOARD_WORKDIR` | *(unset)* | Directory where `LoggerHandler` writes per-step log JSON for the web UI | `LogCallback.__init__()` in `callbacks.py` |

### Experiment Tracking

| Variable | Default | Effect |
|---|---|---|
| `WANDB_PROJECT` | `llamafactory` | W&B project name. If unset, `ReporterCallback` sets it to `llamafactory` on startup |
| `WANDB_API_KEY` | *(unset)* | W&B authentication key |
| `SWANLAB_API_KEY` | *(unset)* | SwanLab authentication key |

The `WANDB_PROJECT` default is applied in [src/llamafactory/train/callbacks.py:355-357]().

Sources: [src/llamafactory/__init__.py:15-26](), [src/llamafactory/extras/misc.py:258-344](), [src/llamafactory/hparams/parser.py:103-116](), [src/llamafactory/train/callbacks.py:186-193]()

---

## Hardware-Specific Variables

### NPU (Ascend)

| Variable | Default | Effect | Consumed by |
|---|---|---|---|
| `NPU_JIT_COMPILE` | `0` | Enable JIT compile mode on Ascend NPU. Disabled by default to avoid compilation overhead | `_set_env_vars()` in `parser.py` |

When `is_torch_npu_available()` is `True`, `_set_env_vars()` calls `torch.npu.set_compile_mode(jit_compile=is_env_enabled("NPU_JIT_COMPILE"))` and forces `VLLM_WORKER_MULTIPROC_METHOD=spawn` to avoid fork-related issues [src/llamafactory/hparams/parser.py:110-115]().

### CUDA

Standard CUDA variables that affect LLaMA Factory's behaviour:

| Variable | Effect |
|---|---|
| `CUDA_VISIBLE_DEVICES` | Restrict visible GPUs (standard PyTorch/CUDA var) |
| `LOCAL_RANK` | Local device rank, read by `get_current_device()` in `misc.py` |

`get_current_device()` reads `LOCAL_RANK` via `os.getenv("LOCAL_RANK", "0")` and selects the appropriate device (xpu/npu/mps/cuda) [src/llamafactory/extras/misc.py:144-157]().

### ROCm

No LLaMA Factory-specific ROCm variables are defined. Standard AMD/ROCm environment variables (`HIP_VISIBLE_DEVICES`, `ROCR_VISIBLE_DEVICES`) apply at the PyTorch level. LLaMA Factory supports ROCm through the standard PyTorch CUDA API abstraction [src/llamafactory/extras/misc.py:179-184]().

Sources: [src/llamafactory/hparams/parser.py:110-115](), [src/llamafactory/extras/misc.py:144-157](), [src/llamafactory/extras/misc.py:179-184]()

---

## Standard Third-Party Variables

These are not defined by LLaMA Factory but are expected to be set by the user or are utilized by the CI system.

| Variable | Effect |
|---|---|
| `HF_TOKEN` | Hugging Face Hub authentication token, used to access gated models |
| `HF_HOME` | Hugging Face cache root directory |
| `HF_HUB_OFFLINE` | If `1`, prevents all HF Hub network calls |
| `HF_ENDPOINT` | Override HF Hub URL (useful for mirrors, e.g. `https://hf-mirror.com`) |
| `UV_NO_SYNC` | Controls `uv` behavior in CI workflows |

Sources: [.github/workflows/tests.yml:51-54](), [.github/workflows/tests.yml:102-103]()

---

## Variable Reference Diagram

The following diagram maps environment variables to the code functions that read them.

**Environment Variables → Code Entities**

```mermaid
graph LR
    subgraph "Feature Flags"
        DVC["DISABLE_VERSION_CHECK"]
        FCI["FORCE_CHECK_IMPORTS"]
        RV["RECORD_VRAM"]
        AEA["ALLOW_EXTRA_ARGS"]
        UMCA["USE_MCA"]
        URAY["USE_RAY"]
        UKT["USE_KT"]
    end

    subgraph "Hub Selection"
        UMS["USE_MODELSCOPE_HUB"]
        UOM["USE_OPENMIND_HUB"]
    end

    subgraph "Launch and Logging"
        FT["FORCE_TORCHRUN"]
        LFV["LLAMAFACTORY_VERBOSITY"]
        LBE["LLAMABOARD_ENABLED"]
        LBW["LLAMABOARD_WORKDIR"]
        NPU_JIT["NPU_JIT_COMPILE"]
    end

    subgraph "extras/misc.py"
        cv["check_version()"]
        sci["skip_check_imports()"]
        um["use_modelscope()"]
        uo["use_openmind()"]
        ur["use_ray()"]
        uk["use_kt()"]
        gcd["get_current_device()"]
        tdm["try_download_model_from_other_hub()"]
    end

    subgraph "hparams/parser.py"
        stl["_set_transformers_logging()"]
        sev["_set_env_vars()"]
        pta["_parse_train_args()"]
        pia["_parse_infer_args()"]
        pea["_parse_eval_args()"]
        gta["get_train_args()"]
    end

    subgraph "train/callbacks.py"
        lc["LogCallback.__init__()"]
        lcl["LogCallback.on_log()"]
        rc["ReporterCallback.__init__()"]
    end

    DVC --> cv
    FCI --> sci
    RV --> lcl
    AEA --> pta
    AEA --> pia
    AEA --> pea
    UMCA --> gta
    URAY --> ur
    UKT --> uk
    UMS --> um --> tdm
    UOM --> uo --> tdm
    FT --> launcher["launcher.py"]
    LFV --> stl
    LBE --> lc
    LBW --> lc
    NPU_JIT --> sev
```

Sources: [src/llamafactory/extras/misc.py](), [src/llamafactory/hparams/parser.py](), [src/llamafactory/train/callbacks.py]()

---

## The `print_env()` Function and `VERSION` Constant

`print_env()` is defined in [src/llamafactory/extras/env.py:25-102]() and is called by `llamafactory-cli env`.

`VERSION` is a module-level string constant at [src/llamafactory/extras/env.py:22]() and is re-exported as `__version__` from [src/llamafactory/__init__.py:29-31](). It is also tracked in [tests/version.txt:2]().

**Output collected by `print_env()`:**

| Field | Source |
|---|---|
| `llamafactory` version | `VERSION` constant |
| Platform | `platform.platform()` |
| Python version | `platform.python_version()` |
| PyTorch version | `torch.__version__` (+ ` (GPU)` or ` (NPU)` suffix) |
| Transformers version | `transformers.__version__` |
| Datasets version | `datasets.__version__` |
| Accelerate version | `accelerate.__version__` |
| PEFT version | `peft.__version__` |
| TRL version | `trl.__version__` (optional) |
| DeepSpeed version | `deepspeed.__version__` (optional) |
| Bitsandbytes version | `bitsandbytes.__version__` (optional) |
| vLLM version | `vllm.__version__` (optional) |
| GPU type / count / memory | `torch.cuda.*` (if CUDA available) |
| NPU type / CANN version | `torch.npu.*` (if NPU available) |
| Git commit hash | `git rev-parse HEAD` (optional) |
| Default data directory | Checks if `./data` exists |

**`print_env()` data flow:**

```mermaid
flowchart TD
    CLI["llamafactory-cli env"]
    PE["print_env()\nextras/env.py"]
    INFO["OrderedDict info"]

    CLI --> PE
    PE --> INFO

    INFO --> V["VERSION constant"]
    INFO --> PY["platform / Python version"]
    INFO --> PT["torch.__version__"]
    INFO --> TF["transformers.__version__"]
    INFO --> DS["datasets.__version__"]
    INFO --> ACC["accelerate.__version__"]
    INFO --> PEFT["peft.__version__"]

    PT --> GPU_CHECK{"is_torch_cuda_available()"}
    GPU_CHECK -- "yes" --> GPU_INFO["GPU type, count, memory"]
    GPU_CHECK -- "no" --> NPU_CHECK{"is_torch_npu_available()"}
    NPU_CHECK -- "yes" --> NPU_INFO["NPU type, CANN version"]

    OPT["Optional packages\ntrl, deepspeed, bitsandbytes, vllm"]
    INFO --> OPT

    INFO --> GIT["git rev-parse HEAD"]
    INFO --> DATA["./data directory check"]
    INFO --> PRINT["stdout"]
```

Sources: [src/llamafactory/extras/env.py:22-102](), [src/llamafactory/__init__.py:28-31](), [tests/version.txt:2]()

---

## Version Check Behaviour

The `check_version()` function [src/llamafactory/extras/misc.py:76-92]() wraps `transformers.utils.versions.require_version`. It accepts an optional `mandatory` flag:

- If `mandatory=False` and `DISABLE_VERSION_CHECK=1`, the check is skipped with a warning [src/llamafactory/extras/misc.py:78-80]().
- If `mandatory=True`, the check always runs regardless of `DISABLE_VERSION_CHECK`.

Mandatory checks are used for packages that are genuinely required to run. Non-mandatory checks cover core dependencies like `transformers`, `peft`, `trl`, and `accelerate` version ranges defined in `check_dependencies()` [src/llamafactory/extras/misc.py:95-101]().

To skip non-mandatory version checks when using a bleeding-edge or pinned version of a dependency:
```bash
DISABLE_VERSION_CHECK=1 llamafactory-cli train my_config.yaml
```

Sources: [src/llamafactory/extras/misc.py:76-101]()

---

## Quick Reference

```mermaid
graph TD
    subgraph "Always available"
        A1["DISABLE_VERSION_CHECK=1\nskip non-mandatory checks"]
        A2["FORCE_TORCHRUN=1\nforce distributed launcher"]
        A3["LLAMAFACTORY_VERBOSITY=WARN\nreduce log noise"]
        A4["RECORD_VRAM=1\nadd vram_allocated/vram_reserved to logs"]
    end

    subgraph "Hub selection (mutually exclusive)"
        B1["USE_MODELSCOPE_HUB=1\nuse ModelScope"]
        B2["USE_OPENMIND_HUB=1\nuse Modelers Hub"]
    end

    subgraph "Advanced backends"
        C1["USE_MCA=1\nMegatron-core adapter"]
        C2["USE_RAY=1\nRay distributed training"]
        C3["USE_KT=1\nKTransformers inference"]
    end

    subgraph "NPU only"
        D1["NPU_JIT_COMPILE=1\nenable JIT compile on Ascend NPU"]
    end

    subgraph "Authentication"
        E1["HF_TOKEN\nHugging Face Hub token"]
        E2["WANDB_API_KEY\nWeights and Biases key"]
        E3["SWANLAB_API_KEY\nSwanLab key"]
    end
```

Sources: [src/llamafactory/__init__.py:15-26](), [src/llamafactory/extras/misc.py](), [src/llamafactory/hparams/parser.py](), [src/llamafactory/train/callbacks.py](), [src/llamafactory/extras/env.py](), [.env.local:1-46]()

---

# Page: Model Export and Quantization

# Model Export and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/qwen_omni_merge.py](scripts/qwen_omni_merge.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



This page documents the model export pipeline: how LoRA adapters are merged into a base model, how the result is optionally quantized (GPTQ/AWQ), and how the final artifact is saved locally or pushed to the Hugging Face Hub.

For documentation of load-time quantization used during training (BitsAndBytes QLoRA), see the adapter and model loading documentation at [6.1]() and [6.3](). For the CLI command that triggers export, see [3.3](). For argument parsing details, see [4.1]().

---

## Entry Point

The export pipeline is triggered through the `llamafactory-cli export` command, which calls `export_model()` in `src/llamafactory/train/tuner.py` [src/llamafactory/train/tuner.py:176]().

**Export pipeline entry point diagram**

```mermaid
flowchart TD
    CLI["\"llamafactory-cli export\""]
    ExportCmd["\"ExportCmd\n(cli.py)\""]
    ExportModel["\"export_model()\ntuner.py:176\""]
    GetInferArgs["\"get_infer_args()\nhparams/parser.py\""]
    LoadTokenizer["\"load_tokenizer()\nmodel/loader.py\""]
    GetTemplate["\"get_template_and_fix_tokenizer()\ndata/template.py\""]
    LoadModel["\"load_model()\nmodel/loader.py\""]
    SavePretrained["\"model.save_pretrained()\ntransformers\""]
    HubUpload["\"model.push_to_hub()\ntransformers\""]

    CLI --> ExportCmd
    ExportCmd --> ExportModel
    ExportModel --> GetInferArgs
    ExportModel --> LoadTokenizer
    ExportModel --> GetTemplate
    ExportModel --> LoadModel
    ExportModel --> SavePretrained
    SavePretrained -.->|"if export_hub_model_id"| HubUpload
```

Sources: [src/llamafactory/train/tuner.py:176-245]()

---

## `ExportArguments` Fields

`ExportArguments` is a dataclass defined in `src/llamafactory/hparams/model_args.py` [src/llamafactory/hparams/model_args.py:354]() that is mixed into `ModelArguments`. All fields below are passed via YAML config or CLI flags.

| Field | Type | Default | Description |
|---|---|---|---|
| `export_dir` | `str \| None` | `None` | Directory where the exported model is saved. **Required.** |
| `export_size` | `int` | `5` | Maximum shard size in GB for the output safetensors files. |
| `export_device` | `"cpu" \| "auto"` | `"cpu"` | Device used during export. Use `"auto"` to allow multi-GPU offload. |
| `export_quantization_bit` | `int \| None` | `None` | Number of bits for export-time quantization (2/3/4/8 for GPTQ). |
| `export_quantization_dataset` | `str \| None` | `None` | Dataset path or name used as calibration data for GPTQ. |
| `export_quantization_nsamples` | `int` | `128` | Number of calibration samples for quantization. |
| `export_quantization_maxlen` | `int` | `1024` | Maximum token length for calibration samples. |
| `export_legacy_format` | `bool` | `False` | Save in `pytorch_model.bin` format instead of safetensors. |
| `export_hub_model_id` | `str \| None` | `None` | Hugging Face Hub repo ID to push the exported model to. |

Sources: [src/llamafactory/hparams/model_args.py:354-420]()

---

## Export Workflow

**Data flow inside `export_model()`**

```mermaid
flowchart TD
    Start["\"export_model(args)\""]
    ParseArgs["\"get_infer_args(args)\nreturns model_args, data_args,\nfinetuning_args\""]
    Validate["\"Validate constraints:\n- export_dir must be set\n- adapter + export_quantization_bit\n  cannot be combined\""]
    LoadTok["\"load_tokenizer(model_args)\nloads tokenizer + processor\""]
    FixTok["\"get_template_and_fix_tokenizer()\napplies chat template\""]
    LoadMdl["\"load_model(tokenizer, model_args,\nfinetuning_args)\nis_trainable=False\""]
    AdapterMerge{"\"adapter_name_or_path\nset?\""}
    MergeNote["\"init_adapter() in loader.py\nmerges PEFT weights into\nbase model at load time\""]
    DtypeSet["\"Set output dtype:\n- quantized model → float16\n- auto → infer_optim_dtype()\n- explicit → torch.{infer_dtype}\""]
    QuantExport{"\"export_quantization_bit\nset?\""}
    GPTQNote["\"Apply GPTQ via GPTQModel\nusing calibration dataset\""]
    Save["\"model.save_pretrained(export_dir,\nmax_shard_size)\ntokenizer.save_pretrained()\nprocessor.save_pretrained()\""]
    OllamaNote["\"template.get_ollama_modelfile()\nwrites Modelfile if template set\""]
    Hub{"\"export_hub_model_id\nset?\""}
    Push["\"model.push_to_hub()\ntokenizer.push_to_hub()\""]

    Start --> ParseArgs --> Validate --> LoadTok --> FixTok --> LoadMdl
    LoadMdl --> AdapterMerge
    AdapterMerge -->|"yes"| MergeNote --> DtypeSet
    AdapterMerge -->|"no"| DtypeSet
    DtypeSet --> QuantExport
    QuantExport -->|"yes"| GPTQNote --> Save
    QuantExport -->|"no"| Save
    Save --> OllamaNote
    Save --> Hub
    Hub -->|"yes"| Push
```

Sources: [src/llamafactory/train/tuner.py:176-245](), [src/llamafactory/model/model_utils/quantization.py:82-165]()

---

## Adapter Merging

When `model_args.adapter_name_or_path` is set and `is_trainable=False`, `load_model()` invokes PEFT's merge-and-unload mechanism. This path folds the low-rank adapter matrices back into the base model weights before the merged model is written to disk [src/llamafactory/model/adapter.py:157-176]().

**Key constraints enforced in `export_model()`:**

- `adapter_name_or_path` and `export_quantization_bit` **cannot** be set simultaneously [src/llamafactory/train/tuner.py:184-188](). Merge first, then quantize in a separate run using the merged output as the base model.
- If the base model was already loaded with a quantization method (e.g., BNB), merging multiple adapters is restricted or blocked depending on the backend [src/llamafactory/model/adapter.py:159-174]().

Sources: [src/llamafactory/train/tuner.py:176-195](), [src/llamafactory/model/adapter.py:141-176]()

---

## Quantization

LLaMA Factory distinguishes between load-time and export-time quantization:

### Load-Time Quantization
Applied via `configure_quantization()` [src/llamafactory/model/model_utils/quantization.py:82](). This is used for training QLoRA or for inference. Backends include `bitsandbytes`, `GPTQ`, `AWQ`, `AQLM`, and `HQQ` [src/llamafactory/model/model_utils/quantization.py:117-128]().

### Export-Time Quantization
Controlled by `export_quantization_bit`. LLaMA Factory uses `GPTQModel` (requiring `gptqmodel>=2.0.0`) to perform post-training quantization (PTQ) during the export process [src/llamafactory/model/model_utils/quantization.py:132-137]().

**Supported quantization methods (from `QuantizationMethod` enum)**

```mermaid
graph TD
    QM["\"QuantizationMethod\nextras/constants.py:136\""]
    BNB["\"BNB = 'bnb'\nbitsandbytes\""]
    GPTQ["\"GPTQ = 'gptq'\nexport-time\""]
    AWQ["\"AWQ = 'awq'\nexport-time\""]
    EETQ["\"EETQ = 'eetq'\nload-time\""]
    HQQ["\"HQQ = 'hqq'\nload-time\""]
    AQLM["\"AQLM = 'aqlm'\nload-time\""]
    MXFP4["\"MXFP4 = 'mxfp4'\nload-time\""]
    FP8["\"FP8 = 'fp8'\ntraining-only\""]

    QM --> BNB
    QM --> GPTQ
    QM --> AWQ
    QM --> EETQ
    QM --> HQQ
    QM --> AQLM
    QM --> MXFP4
    QM --> FP8
```

Sources: [src/llamafactory/extras/constants.py:136-148](), [src/llamafactory/model/model_utils/quantization.py:132-165]()

### Calibration Data for Export
When quantizing during export, `_get_quantization_dataset()` prepares tokenized samples from the dataset specified in `export_quantization_dataset` [src/llamafactory/model/model_utils/quantization.py:43-79](). It randomly selects `export_quantization_nsamples` and clips them to `export_quantization_maxlen`.

---

## Output Dtype Handling

When the model is not already quantized, `export_model()` determines the output dtype [src/llamafactory/train/tuner.py:197-210]():

1. If `infer_dtype == "auto"` (default): reads `torch_dtype` from the model config; if float32, falls back to `infer_optim_dtype(torch.bfloat16)` which selects bf16 if supported, else fp16 [src/llamafactory/extras/misc.py:26]().
2. If `infer_dtype` is explicit (`float16`, `bfloat16`, `float32`): casts directly.
3. If the model has a `quantization_method` set (e.g., loaded with BNB): output dtype is fixed to `torch.float16` [src/llamafactory/train/tuner.py:203]().

Sources: [src/llamafactory/train/tuner.py:197-210](), [src/llamafactory/extras/misc.py:26]()

---

## Saving and File Structure

The `export_size` field controls the shard size via the `max_shard_size` argument to `save_pretrained()` [src/llamafactory/train/tuner.py:220]().

Typical output directory contents after export:
```
export_dir/
├── config.json
├── tokenizer.json
├── tokenizer_config.json
├── special_tokens_map.json
├── model.safetensors.index.json        # if model is sharded
├── model-00001-of-NNNNN.safetensors
└── Modelfile                           # if chat template is set (Ollama)
```

If `export_legacy_format: true` is set, output uses `pytorch_model.bin` files instead of safetensors [src/llamafactory/train/tuner.py:222]().

---

## Ollama Modelfile

When a chat template is active, `export_model()` generates an Ollama-compatible `Modelfile` [src/llamafactory/train/tuner.py:231-233](). This file contains the template structure and stop tokens required for running the model in Ollama.

Sources: [src/llamafactory/train/tuner.py:231-233]()

---

## Hub Upload

When `export_hub_model_id` is set, the model, tokenizer, and processor are pushed to the Hugging Face Hub [src/llamafactory/train/tuner.py:235-245]().

Sources: [src/llamafactory/train/tuner.py:235-245]()

---

## Validation Rules

| Condition | Error |
|---|---|
| `export_dir` is `None` | `ValueError`: specify `export_dir` [src/llamafactory/train/tuner.py:181]() |
| `adapter_name_or_path` set **and** `export_quantization_bit` set | `ValueError`: merge adapters before quantizing [src/llamafactory/train/tuner.py:186]() |
| Base model has `quantization_method` set **and** `adapter_name_or_path` is set | `ValueError`: cannot merge adapters into a quantized model [src/llamafactory/model/adapter.py:159]() |

Sources: [src/llamafactory/train/tuner.py:176-195](), [src/llamafactory/model/adapter.py:157-176]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/model/model_utils/embedding.py](src/llamafactory/model/model_utils/embedding.py)
- [src/llamafactory/train/hyper_parallel/__init__.py](src/llamafactory/train/hyper_parallel/__init__.py)
- [src/llamafactory/train/hyper_parallel/trainer.py](src/llamafactory/train/hyper_parallel/trainer.py)
- [src/llamafactory/train/hyper_parallel/workflow.py](src/llamafactory/train/hyper_parallel/workflow.py)
- [src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py](src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py)
- [src/llamafactory/webui/components/eval.py](src/llamafactory/webui/components/eval.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)

</details>



This page provides technical guidance for developers contributing to or extending the LLaMA Factory framework. It covers the testing infrastructure, code quality tooling, CI/CD workflows, and extension points for adding new functionality.

For information about deploying LLaMA Factory, see [Deployment](#10). For configuration and usage, see [Getting Started](#2) and [Configuration System](#4).

---

## Development Environment Setup

### Installing Development Dependencies

LLaMA Factory uses `pyproject.toml` (with `hatchling` as the build backend) for package metadata and dependency management. The recommended approach in CI and local development is to use [`uv`](https://github.com/astral-sh/uv) for fast, reproducible installs.

```bash
# Create virtual environment and install package (editable) plus CPU-only torch
uv venv
uv pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
uv pip install -e .
uv pip install -r requirements/dev.txt
```

Core package dependencies and version bounds are declared in [pyproject.toml:38-76](). The package version is read dynamically by hatchling from the `VERSION` constant in [src/llamafactory/extras/env.py:22]().

**Sources:** [pyproject.toml:1-91](), [src/llamafactory/extras/env.py:22](), [.github/workflows/tests.yml:67-73]()

### Environment Inspection

The `print_env()` function provides a standardized way to report the development environment, including versions of PyTorch, Transformers, Datasets, PEFT, and hardware-specific info (CUDA/NPU).

[src/llamafactory/extras/env.py:25-102]()

| Component | Detection Method |
|-----------|------------------|
| `llamafactory` version | Constant `VERSION` [src/llamafactory/extras/env.py:22]() |
| Hardware | `is_torch_cuda_available`, `is_torch_npu_available` [src/llamafactory/extras/env.py:34]() |
| Git Commit | `git rev-parse HEAD` [src/llamafactory/extras/env.py:91]() |

**Sources:** [src/llamafactory/extras/env.py:1-103]()

---

## Testing Framework

The LLaMA Factory test suite is organized into unit and integration tests, with specialized utilities for model comparison and dataset validation.

For deep technical details on the testing infrastructure, fixtures, and model loading helpers, see [Testing Framework](#11.1).

### Test Organization

Tests are organized by subsystem under the `tests/` directory, with a parallel `tests_v1/` directory for the experimental engine. Both are included in the default `make test` invocation [Makefile:31]().

The [tests/version.txt:2]() file controls cache invalidation in CI workflows; update its content when tests require fresh model downloads.

**Sources:** [Makefile:3](), [Makefile:31](), [tests/version.txt:1-3]()

### Test Utilities

The `test_utils` module provides reusable components for model testing, such as `compare_model` to verify state dictionaries and `check_lora_model` to validate adapter configurations.

```mermaid
graph LR
    subgraph "test_utils.py"
        LoadTrain["load_train_model()"]
        LoadInfer["load_infer_model()"]
        Compare["compare_model()"]
        CheckLora["check_lora_model()"]
    end
    
    subgraph "Test Cases"
        CollatorTest["test_collator.py"]
        LoraTest["test_lora.py"]
    end
    
    LoadTrain --> Compare
    LoadInfer --> Compare
    Compare --> LoraTest
    CheckLora --> LoraTest
```

**Sources:** [tests/data/test_collator.py:24-30]()

---

## Code Quality and CI/CD

LLaMA Factory maintains high code quality through automated linting, formatting, and a robust CI/CD pipeline. For details on GitHub Actions workflows and the release process, see [Code Quality and CI/CD](#11.2).

### Makefile and Tooling

The project uses a `Makefile` to standardize development tasks. It auto-detects `uv` for execution [Makefile:7-10]().

| Command | Action |
|---------|--------|
| `make style` | Fixes linting and formatting issues using `ruff` [Makefile:26-28]() |
| `make quality` | Checks linting and formatting without applying fixes [Makefile:22-24]() |
| `make license` | Verifies Apache-2.0 headers via `tests/check_license.py` [Makefile:19-20]() |
| `make test` | Runs `pytest` with `WANDB_DISABLED=true` [Makefile:30-31]() |

### CI/CD Workflows

The main `tests` workflow [.github/workflows/tests.yml:1-104]() runs on every push and PR to `main`.

```mermaid
graph TB
    subgraph "GitHub Actions: tests.yml"
        Trigger["Push / PR to main"]
        Matrix["Matrix: OS (Ubuntu, Win, Mac) x Python (3.11-3.13)"]
        Steps["Steps"]
        
        Setup["Install uv & deps"]
        Quality["make quality & make license"]
        Build["make build"]
        Test["make test"]
    end
    
    Trigger --> Matrix
    Matrix --> Steps
    Steps --> Setup --> Quality --> Build --> Test
```

**Sources:** [Makefile:1-32](), [.github/workflows/tests.yml:1-104](), [.github/workflows/publish.yml:1-38]()

---

## Extending LLaMA Factory

LLaMA Factory is designed to be modular. For a step-by-step guide on adding new templates, tools, multimodal plugins, or hardware kernels, see [Extending LLaMA Factory](#11.3).

### Key Extension Points

*   **Data Processing:** New data formats can be added by implementing a `DataConverterPlugin` or extending the `DatasetProcessor` hierarchy [src/llamafactory/data/processor/supervised.py:51]().
*   **Model Initialization:** Custom embedding initialization (e.g., description-based) can be added to the embedding module [src/llamafactory/model/model_utils/embedding.py:132]().
*   **Training Engines:** The `hyper_parallel` integration demonstrates how to extend the trainer for specialized distributed strategies like Context Parallelism (CP) [src/llamafactory/train/hyper_parallel/trainer.py:135]().

### Example: HyperParallel Integration

The `HyperParallelTrainer` extends `CustomSeq2SeqTrainer` to replace Accelerate's FSDP2 with a specialized implementation supporting `cp_size` for sequence parallelism.

```mermaid
graph TD
    subgraph "Training Extension Space"
        CustomSeq2SeqTrainer["CustomSeq2SeqTrainer<br/>(sft/trainer.py)"]
        HyperParallelTrainer["HyperParallelTrainer<br/>(hyper_parallel/trainer.py)"]
        HSDPModule["HSDPModule<br/>(hyper_parallel.integration)"]
    end

    CustomSeq2SeqTrainer -- inherits --> HyperParallelTrainer
    HyperParallelTrainer -- uses --> HSDPModule
    
    subgraph "Logic Association"
        RunSFT["run_sft()<br/>(hyper_parallel/workflow.py)"]
        PrepareHP["_prepare_hp_args()"]
    end

    RunSFT --> PrepareHP
    PrepareHP --> HyperParallelTrainer
```

**Sources:** [src/llamafactory/train/hyper_parallel/trainer.py:135-150](), [src/llamafactory/train/hyper_parallel/workflow.py:41-59](), [src/llamafactory/data/processor/supervised.py:34-49]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests_cuda.yml](.github/workflows/tests_cuda.yml)
- [.github/workflows/tests_npu.yml](.github/workflows/tests_npu.yml)
- [.gitignore](.gitignore)
- [requirements/npu.txt](requirements/npu.txt)
- [src/llamafactory/train/test_utils.py](src/llamafactory/train/test_utils.py)
- [src/llamafactory/v1/config/__init__.py](src/llamafactory/v1/config/__init__.py)
- [src/llamafactory/v1/plugins/model_plugins/add_token.py](src/llamafactory/v1/plugins/model_plugins/add_token.py)
- [src/llamafactory/v1/plugins/model_plugins/initialization.py](src/llamafactory/v1/plugins/model_plugins/initialization.py)
- [src/llamafactory/v1/utils/plugin.py](src/llamafactory/v1/utils/plugin.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/test_train.py](tests/e2e/test_train.py)
- [tests/model/model_utils/test_attention.py](tests/model/model_utils/test_attention.py)
- [tests/model/test_base.py](tests/model/test_base.py)
- [tests/model/test_freeze.py](tests/model/test_freeze.py)
- [tests/model/test_full.py](tests/model/test_full.py)
- [tests/model/test_lora.py](tests/model/test_lora.py)
- [tests/model/test_pissa.py](tests/model/test_pissa.py)
- [tests/train/test_sft_trainer.py](tests/train/test_sft_trainer.py)
- [tests_v1/config/test_args_parser.py](tests_v1/config/test_args_parser.py)
- [tests_v1/conftest.py](tests_v1/conftest.py)
- [tests_v1/core/test_model_loader.py](tests_v1/core/test_model_loader.py)
- [tests_v1/plugins/model_plugins/test_init_plugin.py](tests_v1/plugins/model_plugins/test_init_plugin.py)

</details>



The LLaMA Factory testing framework is built on `pytest` and integrated with GitHub Actions to provide comprehensive validation across diverse hardware (CUDA, NPU, ROCm, CPU), software environments (Python 3.9-3.12), and library versions (Transformers backward compatibility).

---

## Pytest Configuration and Fixtures

The testing environment is configured via `conftest.py` files located in the `tests/` and `tests_v1/` directories. These files define custom markers, manage distributed environments, and handle device visibility.

### Custom Markers
LLaMA Factory defines three primary markers to categorize and control test execution:
- `@pytest.mark.slow`: Identifies time-consuming tests. These are skipped unless the `RUN_SLOW=1` environment variable is set [tests/conftest.py:38-40](), [tests/conftest.py:68-73]().
- `@pytest.mark.runs_on(['device_type'])`: Restricts tests to specific hardware (e.g., `cpu`, `cuda`, `npu`, `mps`). Tests are skipped if the current device does not match [tests/conftest.py:41-44](), [tests/conftest.py:52-64]().
- `@pytest.mark.require_distributed(num_devices)`: Marks tests that require multi-accelerator setups. It defaults to 2 devices if not specified [tests/conftest.py:45-48]().

### Device Visibility and Distributed Management
The framework dynamically adjusts device visibility to prevent resource contention and simulate specific environments:
- **Visibility Logic**: The `_get_visible_devices_env` helper identifies the correct environment variable for the hardware (`CUDA_VISIBLE_DEVICES` for NVIDIA, `ASCEND_RT_VISIBLE_DEVICES` for NPU) [tests/conftest.py:75-83]().
- **Automatic Scaling**: For non-distributed tests, the framework monkey-patches `torch.cuda.device_count` or `torch.npu.device_count` to return `1`, ensuring the test only sees a single device even on multi-GPU systems [tests/conftest.py:152-163]().
- **Distributed Cleanup**: The `_cleanup_distributed_state` fixture ensures `dist.destroy_process_group()` is called after every test to prevent hang-ups in subsequent tests [tests/conftest.py:123-128]().

### Mistral Regex Patch
To avoid unnecessary network checks during tokenizer initialization, the framework includes a session-scoped fixture `bypass_mistral_regex_check`. This monkey-patches `TokenizersBackend._patch_mistral_regex` in the Transformers library into a no-op [tests/conftest.py:171-205]().

**Sources:** [tests/conftest.py:35-205](), [tests_v1/conftest.py:36-205]()

---

## Test Utilities (`test_utils.py`)

The `llamafactory.train.test_utils` module provides standardized helpers for loading models and datasets, comparing model states, and verifying adapter configurations.

### Key Functions
| Function | Description |
| :--- | :--- |
| `load_train_model` | Loads a model with `is_trainable=True` using `get_train_args` and `load_model` [src/llamafactory/train/test_utils.py:63-66](). |
| `load_infer_model` | Loads a model with `is_trainable=False` using `get_infer_args` [src/llamafactory/train/test_utils.py:69-72](). |
| `load_reference_model` | Loads a raw `AutoModelForCausalLM` or `PeftModel` directly from a path to serve as a baseline for comparison [src/llamafactory/train/test_utils.py:75-98](). |
| `compare_model` | Asserts that two models have identical `state_dict` keys and values (within `rtol=1e-4`). Supports `diff_keys` to exclude specific modules [src/llamafactory/train/test_utils.py:34-42](). |
| `check_lora_model` | Inspects a `LoraModel` to verify that LoRA weights (`lora_A`, `lora_B`) are `float32` and trainable, while base weights are `float16` and frozen [src/llamafactory/train/test_utils.py:45-60](). |
| `load_dataset_module` | Orchestrates the data pipeline (tokenizer, template, and `get_dataset`) to return a `DatasetModule` for testing [src/llamafactory/train/test_utils.py:101-106](). |

### Model Loading Data Flow
The following diagram illustrates how `test_utils` bridges the high-level configuration to the model loading subsystem:

```mermaid
graph TD
    subgraph "Natural Language Space (Test Args)"
        Args["Dict: model_name_or_path, finetuning_type, etc."]
    end

    subgraph "Code Entity Space (llamafactory.train.test_utils)"
        LTM["load_train_model()"]
        LIM["load_infer_model()"]
        GTA["get_train_args()"]
        GIA["get_infer_args()"]
        LTK["load_tokenizer()"]
        LM["load_model()"]
    end

    Args --> LTM
    Args --> LIM
    LTM --> GTA
    LIM --> GIA
    GTA --> LTK
    GIA --> LTK
    LTK --> LM
    LM --> FinalModel["PreTrainedModel / PeftModel"]
```
**Sources:** [src/llamafactory/train/test_utils.py:15-106]()

---

## Test Organization

The test suite is divided into two main directories to support the stable v0 architecture and the experimental v1 engine.

### Directory Structure
- `tests/`: Contains tests for the primary HuggingFace-based trainers and inference engines.
    - `model/`: Validates model loading, patching, and adapter initialization (e.g., `test_lora.py`, `test_pissa.py`) [tests/model/test_lora.py:1-104](), [tests/model/test_pissa.py:1-65]().
    - `e2e/`: End-to-end tests that run the full `run_exp` workflow for different stages like `pt`, `sft`, `dpo`, and `kto` [tests/e2e/test_train.py:52-66]().
    - `train/`: Tests specific trainer implementations like `CustomSeq2SeqTrainer`.
- `tests_v1/`: Contains tests for the v1 hyper-parallel engine.
    - `config/`: Validates the new YAML-based argument parsing system (`test_args_parser.py`) [tests_v1/config/test_args_parser.py:22-71]().
    - `plugins/`: Tests the v1 plugin architecture, including model initialization and kernel registration [src/llamafactory/v1/utils/plugin.py:1-10]().

### End-to-End Workflow Verification
End-to-end tests verify the integration between the `tuner` and the data pipeline:

```mermaid
graph LR
    subgraph "Test Execution (tests/e2e/test_train.py)"
        RunExp["run_exp(TRAIN_ARGS)"]
        Export["export_model(INFER_ARGS)"]
    end

    subgraph "System Components"
        GD["get_dataset()"]
        Trainer["CustomSeq2SeqTrainer"]
        Merge["model.merge_and_unload()"]
    end

    RunExp --> GD
    GD --> Trainer
    Trainer --> OutputDir["Checkpoint Save"]
    Export --> Merge
    Merge --> ExportDir["Merged Model Save"]
```
**Sources:** [tests/e2e/test_train.py:52-74](), [tests/model/test_lora.py:58-104]()

---

## Continuous Integration (CI)

LLaMA Factory uses specialized GitHub Actions workflows for different hardware backends.

### NPU Testing (`tests_npu.yml`)
The NPU workflow runs on `linux-aarch64` runners using the `ascendai/cann` container. It performs the following steps:
1. **Environment Setup**: Installs `uv` for fast dependency management [ .github/workflows/tests_npu.yml:58-64]().
2. **Dependency Installation**: Installs core requirements plus `requirements/npu.txt` and `requirements/dev.txt` [ .github/workflows/tests_npu.yml:65-71]().
3. **Quality Checks**: Executes `make style`, `make quality`, and `make license` [ .github/workflows/tests_npu.yml:79-85]().
4. **Pytest Execution**: Sources the Ascend toolkit environment and runs `make test` [ .github/workflows/tests_npu.yml:91-96]().

### CUDA Testing (`tests_cuda.yml`)
The CUDA workflow targets GPU-enabled runners and includes `bitsandbytes` in its dependency set to validate quantization features [ .github/workflows/tests_cuda.yml:59-65]().

**Sources:** [.github/workflows/tests_npu.yml:1-96](), [.github/workflows/tests_cuda.yml:1-81]()

---

# Page: Code Quality and CI/CD

# Code Quality and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docker_npu.yml](.github/workflows/docker_npu.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [docker/docker-npu/OVERVIEW.md](docker/docker-npu/OVERVIEW.md)
- [docker/docker-npu/OVERVIEW.zh.md](docker/docker-npu/OVERVIEW.zh.md)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/model/model_utils/embedding.py](src/llamafactory/model/model_utils/embedding.py)
- [src/llamafactory/train/hyper_parallel/__init__.py](src/llamafactory/train/hyper_parallel/__init__.py)
- [src/llamafactory/train/hyper_parallel/trainer.py](src/llamafactory/train/hyper_parallel/trainer.py)
- [src/llamafactory/train/hyper_parallel/workflow.py](src/llamafactory/train/hyper_parallel/workflow.py)
- [src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py](src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py)
- [src/llamafactory/webui/components/eval.py](src/llamafactory/webui/components/eval.py)
- [tests/check_license.py](tests/check_license.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)

</details>



## Purpose and Scope

This document describes the code quality standards, testing infrastructure, and continuous integration/continuous deployment (CI/CD) pipelines for LLaMA Factory. It covers linting and formatting tools, dependency management via `uv`, automated testing, and GitHub Actions workflows for building Docker images and publishing releases. For information about the testing framework and test utilities, see [Testing Framework](#11.1). For information about Docker deployment configurations, see [Docker Deployment](#10.1).

---

## Code Quality Standards

### Ruff Configuration

LLaMA Factory uses **Ruff** as the primary linting and formatting tool, configured in `pyproject.toml` [pyproject.toml:93-150](). Ruff provides high-performance Python linting and formatting.

**Configuration Parameters:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `target-version` | `py311` | Support Python 3.11+ [pyproject.toml:94]() |
| `line-length` | `119` | Maximum line length [pyproject.toml:95]() |
| `indent-width` | `4` | Standard Python indentation [pyproject.toml:96]() |

**Enabled Rule Sets [pyproject.toml:115-125]():**

- **C** (complexity) - McCabe complexity checks
- **E** (error) - PEP 8 errors
- **F** (pyflakes) - Undefined names, unused imports
- **I** (isort) - Import sorting
- **W** (warning) - PEP 8 warnings
- **UP** (pyupgrade) - Python version-specific upgrades
- **D** (pydocstyle) - Docstring conventions (Google style)
- **PT009** (pytest assert) - Assert statement checks
- **RUF022** (sort `__all__`) - Sorted `__all__` lists

**Ignored Rules [pyproject.toml:99-114]():**

```
C408  # Unnecessary collection call
C901  # Complex function (high cyclomatic complexity)
E501  # Line too long (handled by formatter)
E731  # Lambda assignment
E741  # Ambiguous variable name
UP007/UP045 # No upgrade union/optional
D100-D107  # Missing docstrings (various levels)
```

Sources: [pyproject.toml:93-125]()

### Code Formatting

Ruff format uses the following configuration [pyproject.toml:144-149]():

| Setting | Value |
|---------|-------|
| `quote-style` | `double` |
| `indent-style` | `space` |
| `docstring-code-format` | `true` |
| `skip-magic-trailing-comma` | `false` |
| `line-ending` | `auto` |

Sources: [pyproject.toml:144-150]()

### Import Sorting

The `isort` integration organizes imports into specific groups [pyproject.toml:127-139]():

```
lines-after-imports = 2
known-first-party = ["llamafactory"]
known-third-party = [
    "accelerate", "datasets", "gradio", "numpy",
    "peft", "torch", "transformers", "trl"
]
```

Sources: [pyproject.toml:127-139]()

---

## Dependency Management

### UV Integration

LLaMA Factory has migrated to `uv` for faster dependency management and virtual environment handling. The `Makefile` detects `uv` presence to wrap commands [Makefile:7-10]():

```makefile
RUN := $(shell command -v uv >/dev/null 2>&1 && echo "uv run" || echo "")
BUILD := $(shell command -v uv >/dev/null 2>&1 && echo "uv build" || echo "python -m build")
RUFF := $(shell command -v uv >/dev/null 2>&1 && echo "uvx ruff@$(ruff_version)" || echo "ruff")
```

Sources: [Makefile:7-10]()

### Core Dependencies

Dependencies are defined in `pyproject.toml` using `hatchling` as the build backend [pyproject.toml:1-76]().

**Core Package Constraints [pyproject.toml:40-48]():**

| Package | Version Range |
|---------|---------------|
| `torch` | `>=2.4.0` |
| `transformers` | `>=4.55.0,<=5.8.0` (excluding 4.57.0, 5.6.0) |
| `datasets` | `>=2.16.0,<=4.0.0` |
| `accelerate` | `>=1.3.0,<=1.11.0` |
| `peft` | `>=0.18.0,<=0.18.1` |
| `trl` | `>=0.18.0,<=0.24.0` |

**Version Tracking:**

The package version is defined as a dynamic field in `pyproject.toml:7` and stored in `src/llamafactory/extras/env.py:22` [pyproject.toml:89-91]().

```python
VERSION = "0.9.6.dev0"
```

Sources: [pyproject.toml:40-48](), [src/llamafactory/extras/env.py:22]()

---

## Testing Infrastructure

### Test Execution

Tests are executed via `pytest` with environment overrides to ensure stability [Makefile:30-31]():

```bash
WANDB_DISABLED=true $(RUN) pytest -vv --import-mode=importlib tests/ tests_v1/
```

This ensures:
- Distributed logging (W&B) is disabled.
- Both legacy `tests/` and new `tests_v1/` suites are executed.
- Importlib mode is used to avoid module name conflicts.

Sources: [Makefile:30-31]()

### Test Matrix

The CI system tests across multiple dimensions to ensure broad compatibility:

```mermaid
graph TB
    subgraph "Test Matrix Dimensions"
        Python["Python Versions<br/>3.11, 3.12, 3.13"]
        OS["Operating Systems<br/>ubuntu-latest<br/>windows-latest<br/>macos-latest"]
        Trans["Transformers Versions<br/>latest<br/>4.55.0<br/>4.57.1"]
    end
    
    subgraph "Test Execution Flow"
        Checkout["Checkout Code<br/>actions/checkout@v6"]
        InstallUV["Install uv<br/>astral-sh/setup-uv@v7"]
        InstallDeps["Install Dependencies<br/>uv pip install .[dev]"]
        Quality["Quality Checks<br/>make style && make quality"]
        License["License Check<br/>make license"]
        Build["Build Check<br/>make build"]
        Test["Run Tests<br/>make test"]
    end
    
    Python --> InstallUV
    OS --> Checkout
    Trans --> InstallDeps
    Checkout --> InstallUV
    InstallUV --> InstallDeps
    InstallDeps --> Quality
    Quality --> License
    License --> Build
    Build --> Test
    
    subgraph "Test Caching"
        HFCache["HF Hub Cache<br/>actions/cache@v5<br/>Key: huggingface-{os}-{python}-{transformers}"]
        CacheVer["tests/version.txt<br/>0.9.5.108"]
    end
    
    InstallDeps --> HFCache
    CacheVer --> HFCache
    HFCache --> Test
```

**Matrix Configuration:**

The `tests.yml` workflow defines the strategy [.github/workflows/tests.yml:24-44]():

```yaml
matrix:
  python: ["3.11", "3.12", "3.13"]
  os: ["ubuntu-latest", "windows-latest", "macos-latest"]
  transformers: [""]
include:
  - python: "3.11"
    os: "ubuntu-latest"
    transformers: "4.55.0"
```

Sources: [.github/workflows/tests.yml:24-44](), [tests/version.txt:2]()

---

## Continuous Integration

### Docker Build Workflow

The Docker workflow [.github/workflows/docker.yml]() builds images for CUDA.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        PR["Pull Request to main"]
        Release["Release Published"]
    end
    
    subgraph "Docker Build Steps"
        FreeDisk["Free Disk Space<br/>jlumbroso/free-disk-space@v1.3.1"]
        Checkout["Checkout Code"]
        GetVer["Get Version<br/>grep src/llamafactory/extras/env.py"]
        SetupDocker["Setup Docker Buildx"]
        LoginHub["Login Docker Hub"]
        BuildPush["Build and Push (CUDA)<br/>docker/build-push-action@v6"]
    end
    
    Push --> FreeDisk
    PR --> FreeDisk
    Release --> FreeDisk
    
    FreeDisk --> Checkout
    Checkout --> GetVer
    GetVer --> SetupDocker
    SetupDocker --> LoginHub
    LoginHub --> BuildPush
    
    subgraph "Registry Targets"
        HubCUDA["docker.io/hiyouga/llamafactory:tag"]
    end
    
    BuildPush --> HubCUDA
```

**Build Configuration:**

| Device | Dockerfile | Tag Strategy |
|--------|-----------|--------------|
| CUDA | `./docker/docker-cuda/Dockerfile` | `latest` (push) or `VERSION` (release) |

Sources: [.github/workflows/docker.yml:53-81]()

### Publish Workflow

The publish workflow [.github/workflows/publish.yml]() automates PyPI releases using Trusted Publishers.

**Steps:**
1. Checkout code via `actions/checkout@v4`.
2. Setup Python 3.11.
3. Build package via `make build` (uses `uv build` or `python -m build`).
4. Publish to PyPI via `pypa/gh-action-pypi-publish@release/v1`.

Sources: [.github/workflows/publish.yml:1-37]()

---

## Development Commands

### Makefile Targets

The `Makefile` [Makefile:1-32]() provides the standard interface for quality control:

| Target | Command Implementation | Purpose |
|--------|------------------------|---------|
| `build` | `$(BUILD)` | Builds the wheel and sdist [Makefile:12-13]() |
| `quality` | `$(RUFF) check` & `format --check` | Static analysis without modification [Makefile:22-24]() |
| `style` | `$(RUFF) check --fix` & `format` | Auto-formatting and lint fixing [Makefile:26-28]() |
| `license` | `$(RUN) python3 tests/check_license.py` | Verifies Apache-2.0 headers [Makefile:19-20]() |
| `test` | `pytest tests/ tests_v1/` | Runs full test suite [Makefile:30-31]() |

Sources: [Makefile:1-32]()

---

## Environment Information

The `llamafactory-cli env` command provides a snapshot of the system state for debugging.

**Implementation Details:**

The `print_env()` function in `src/llamafactory/extras/env.py:25-102` aggregates metadata from multiple libraries:

```python
info = OrderedDict({
    "`llamafactory` version": VERSION,
    "Platform": platform.platform(),
    "Python version": platform.python_version(),
    "PyTorch version": torch.__version__,
    "Transformers version": transformers.__version__,
    "PEFT version": peft.__version__,
})
```

**Hardware-Specific Metadata [src/llamafactory/extras/env.py:49-59]():**

- **CUDA**: Appends `(GPU)`, retrieves device name, count, and total memory.
- **NPU**: Appends `(NPU)`, retrieves device name and CANN version via `torch.version.cann`.

Sources: [src/llamafactory/extras/env.py:25-102]()

---

# Page: Extending LLaMA Factory

# Extending LLaMA Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [examples/v1/train_full/train_full_liger_kernel.yaml](examples/v1/train_full/train_full_liger_kernel.yaml)
- [src/llamafactory/api/chat.py](src/llamafactory/api/chat.py)
- [src/llamafactory/api/protocol.py](src/llamafactory/api/protocol.py)
- [src/llamafactory/data/collator.py](src/llamafactory/data/collator.py)
- [src/llamafactory/data/formatter.py](src/llamafactory/data/formatter.py)
- [src/llamafactory/data/mm_plugin.py](src/llamafactory/data/mm_plugin.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/data/tool_utils.py](src/llamafactory/data/tool_utils.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/model/model_utils/visual.py](src/llamafactory/model/model_utils/visual.py)
- [src/llamafactory/v1/plugins/data_plugins/converter.py](src/llamafactory/v1/plugins/data_plugins/converter.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/base.py](src/llamafactory/v1/plugins/model_plugins/kernels/base.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/interface.py](src/llamafactory/v1/plugins/model_plugins/kernels/interface.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py](src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py)
- [src/llamafactory/v1/plugins/trainer_plugins/batching.py](src/llamafactory/v1/plugins/trainer_plugins/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/utils/constants.py](src/llamafactory/v1/utils/constants.py)
- [src/llamafactory/v1/utils/types.py](src/llamafactory/v1/utils/types.py)
- [tests/data/test_formatter.py](tests/data/test_formatter.py)
- [tests/data/test_mm_plugin.py](tests/data/test_mm_plugin.py)
- [tests/data/test_template.py](tests/data/test_template.py)
- [tests_v1/core/utils/test_batching.py](tests_v1/core/utils/test_batching.py)
- [tests_v1/plugins/data_plugins/test_converter.py](tests_v1/plugins/data_plugins/test_converter.py)

</details>



## Purpose and Scope

This page provides a guide for developers extending LLaMA Factory with new capabilities. It covers registering chat templates, implementing tool-calling utilities, adding multimodal plugins, registering hardware kernels for the v1 engine, and implementing data format converters.

---

## 1. Registering Chat Templates

Chat templates define how multi-turn messages, system prompts, and tool calls are formatted into token sequences.

### 1.1 Template Registration Flow

Templates are registered in `src/llamafactory/data/template.py` using the `register_template` function. This function associates a template name with a `Template` instance (or subclass like `ReasoningTemplate`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Msg["List of Messages<br/>(role, content)"]
        Sys["System Prompt"]
        Tools["Tool Definitions"]
    end

    subgraph "Code Entity Space"
        Reg["register_template()<br/>template.py"]
        Tmpl["Template Class<br/>template.py"]
        Fmt["Formatter Class<br/>formatter.py"]
        
        Reg --> Tmpl
        Tmpl --> Fmt
        Fmt --> EmptyFormatter
        Fmt --> StringFormatter
        Fmt --> FunctionFormatter
        Fmt --> ToolFormatter
    end

    Msg & Sys & Tools --> Tmpl
    Tmpl --> Encode["encode_oneturn() / encode_multiturn()"]
    Encode --> IDs["Token IDs"]
```
**Sources:** [src/llamafactory/data/template.py:41-58](), [src/llamafactory/data/template.py:459-465]()

### 1.2 Implementation Details

A template requires several `Formatter` objects to handle different message roles:
- `format_user`: Formats user queries.
- `format_assistant`: Formats model responses.
- `format_system`: Formats system instructions.
- `format_tools`: Formats available tool descriptions.
- `format_prefix`: Formats the start of the sequence (e.g., `<|begin_of_text|>`).

**Example Template Structure:**
```python
register_template(
    name="llama3",
    format_user=StringFormatter(slots=[(Role.USER, "...")], ...),
    format_system=StringFormatter(slots=[(Role.SYSTEM, "...")], ...),
    stop_words=["<|eot_id|>"],
    efficient_eos=True,
)
```
**Sources:** [src/llamafactory/data/template.py:41-58](), [src/llamafactory/data/formatter.py:27-41]()

---

## 2. Implementing ToolUtils for New Model Families

Tool calling requires model-specific logic to format tool definitions and extract function calls from model outputs.

### 2.1 ToolUtils Subclassing

To support tool calling for a new model family, implement a subclass of `ToolUtils` in `src/llamafactory/data/tool_utils.py`.

| Function | Responsibility |
| :--- | :--- |
| `tool_formatter` | Converts a list of JSON tools into a system prompt string. |
| `function_formatter` | Converts `FunctionCall` objects into the assistant's response string. |
| `tool_extractor` | Parses the assistant's string response back into `FunctionCall` objects. |

**Sources:** [src/llamafactory/data/tool_utils.py:124-147]()

### 2.2 Data Flow for Tools

```mermaid
graph LR
    subgraph "Inference Path"
        Tools["JSON Tools"] --> TF["tool_formatter()"]
        TF --> Prompt["System Prompt"]
    end
    
    subgraph "Extraction Path"
        Resp["Assistant Content"] --> TE["tool_extractor()"]
        TE --> FC["list[FunctionCall]"]
    end
    
    subgraph "Training Path"
        FC --> FF["function_formatter()"]
        FF --> Target["Label Tokens"]
    end
```
**Sources:** [src/llamafactory/data/tool_utils.py:124-147](), [src/llamafactory/data/formatter.py:144-160]()

---

## 3. Adding Multimodal Plugins

Multimodal plugins handle the preprocessing and tensor generation for non-text inputs (images, videos, audio).

### 3.1 BasePlugin Interface

New plugins must inherit from `BasePlugin` in `src/llamafactory/data/mm_plugin.py`.

- `process_messages`: Modifies message content (e.g., inserting `<image>` placeholders). [src/llamafactory/data/mm_plugin.py:393-402]()
- `process_token_ids`: Adjusts token sequences (e.g., expanding image tokens to the model's required patch length). [src/llamafactory/data/mm_plugin.py:404-414]()
- `get_mm_inputs`: Generates the actual tensors (e.g., `pixel_values`, `image_grid_thw`). [src/llamafactory/data/mm_plugin.py:416-431]()

### 3.2 Multimodal Processing Diagram

```mermaid
graph TD
    Input["Raw Images/Videos"] --> Reg["_regularize_images() / _regularize_videos()"]
    Reg --> Proc["Processor (HF ProcessorMixin)"]
    Proc --> MMInputs["get_mm_inputs()"]
    
    MMInputs --> Collator["MultiModalDataCollatorForSeq2Seq"]
    Collator --> Batch["Training Batch (pixel_values, etc.)"]
```
**Sources:** [src/llamafactory/data/mm_plugin.py:241-268](), [src/llamafactory/data/collator.py:137-144]()

---

## 4. Hardware Kernels via v1 Registry

The v1 engine uses a Registry system to dispatch optimized hardware kernels (e.g., NPU fused operators).

### 4.1 Kernel Registry

Kernels are registered using `register_kernel` and must implement the `BaseKernel` interface.

- **File Path:** `src/llamafactory/v1/plugins/model_plugins/kernels/`
- **Key Class:** `BaseKernel` [src/llamafactory/v1/plugins/model_plugins/kernels/base.py:19-25]()
- **Registration:** `register_kernel(name, kernel_cls)` [src/llamafactory/v1/plugins/model_plugins/kernels/interface.py:24-30]()

### 4.2 Kernel Implementation

A kernel implementation typically wraps hardware-specific fused ops (like Liger Kernel or NPU-fused RoPE).

```python
@register_kernel("liger_rms_norm")
class LigerRMSNormKernel(BaseKernel):
    def apply(self, module):
        # Patch module with optimized kernel
        pass
```
**Sources:** [src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py:20-40]()

---

## 5. Adding Data Format Converters

The v1 engine introduces `DataConverterPlugin` to handle dataset format normalization.

### 5.1 Converter Architecture

Converters transform raw dataset rows into typed Sample objects (`SFTSample`, `DPOSample`).

```mermaid
graph LR
    Raw["Raw Dataset Row"] --> Conv["DataConverterPlugin"]
    Conv --> Sample["SFTSample / DPOSample"]
    Sample --> Renderer["Renderer (Tokenization)"]
    Renderer --> Batch["BatchingPlugin"]
```
**Sources:** [src/llamafactory/v1/plugins/data_plugins/converter.py:24-40](), [src/llamafactory/v1/utils/types.py:40-60]()

### 5.2 Implementing a Converter

To add a new format, implement the `convert` method:

1. **Inherit** from `DataConverterPlugin`.
2. **Define** the conversion logic for the specific schema (e.g., Alpaca, ShareGPT).
3. **Return** a `Sample` object containing messages and multimodal metadata.

**Sources:** [src/llamafactory/v1/plugins/data_plugins/converter.py:42-100]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/llamafactory/v1/config/training_args.py](src/llamafactory/v1/config/training_args.py)
- [src/llamafactory/v1/core/base_trainer.py](src/llamafactory/v1/core/base_trainer.py)
- [src/llamafactory/v1/core/model_engine.py](src/llamafactory/v1/core/model_engine.py)
- [src/llamafactory/v1/core/utils/batching.py](src/llamafactory/v1/core/utils/batching.py)
- [src/llamafactory/v1/plugins/data_plugins/converter.py](src/llamafactory/v1/plugins/data_plugins/converter.py)
- [src/llamafactory/v1/plugins/trainer_plugins/batching.py](src/llamafactory/v1/plugins/trainer_plugins/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py)
- [src/llamafactory/v1/utils/constants.py](src/llamafactory/v1/utils/constants.py)
- [src/llamafactory/v1/utils/types.py](src/llamafactory/v1/utils/types.py)
- [tests_v1/core/utils/test_batching.py](tests_v1/core/utils/test_batching.py)
- [tests_v1/plugins/data_plugins/test_converter.py](tests_v1/plugins/data_plugins/test_converter.py)

</details>



This glossary provides definitions for codebase-specific terminology, training methodologies, and infrastructure components used within LLaMA Factory. It is intended to orient onboarding engineers to the jargon and architectural concepts found across the `v0` (Hugging Face-based) and `v1` (Custom Engine) implementations.

## Training Methods

LLaMA Factory supports a wide array of training stages, primarily dispatched via `finetuning_args.stage` in the `tuner` layer [src/llamafactory/train/tuner.py:122-151]().

| Term | Full Name | Description |
| :--- | :--- | :--- |
| **PT** | Pre-Training | Continuous pre-training on raw text data using causal language modeling loss. [src/llamafactory/train/pt.py]() |
| **SFT** | Supervised Fine-Tuning | Training on instruction-response pairs. Uses `IGNORE_INDEX` (-100) to mask prompt tokens from loss calculation. [src/llamafactory/train/sft.py]() |
| **RM** | Reward Modeling | Training a model to output a scalar score representing human preference using pairwise comparison data. [src/llamafactory/train/rm.py]() |
| **PPO** | Proximal Policy Optimization | An RLHF method using a reward model to provide feedback to a policy model. Requires a `valuehead`. [src/llamafactory/train/ppo.py]() |
| **DPO** | Direct Preference Optimization | A preference tuning method that optimizes the policy directly on preference pairs without an explicit reward model. [src/llamafactory/train/dpo.py]() |
| **KTO** | Kahneman-Tversky Optimization | A preference tuning method that works on binary signals (desirable/undesirable) rather than pairs. [src/llamafactory/train/kto.py]() |
| **ORPO** | Odds Ratio Preference Optimization | A method that combines SFT and preference alignment into a single objective. [src/llamafactory/hparams/finetuning_args.py:183]() |
| **SimPO** | Simple Preference Optimization | A reference-free preference optimization method using a target reward margin. [src/llamafactory/hparams/finetuning_args.py:199]() |
| **BCO** | Binary Classifier Optimization | A coefficient used within preference training to improve classification accuracy. [src/llamafactory/hparams/finetuning_args.py:179]() |

**Sources:** [src/llamafactory/extras/constants.py:125-132](), [src/llamafactory/train/tuner.py:122-151](), [src/llamafactory/hparams/finetuning_args.py:168-202]()

## PEFT Techniques

LLaMA Factory integrates Parameter-Efficient Fine-Tuning (PEFT) methods via the `adapter.py` module [src/llamafactory/model/adapter.py]().

*   **LoRA (Low-Rank Adaptation):** Injects trainable low-rank matrices into frozen layers [src/llamafactory/hparams/finetuning_args.py:56-90]().
*   **QLoRA:** LoRA applied to quantized models (e.g., 4-bit NF4) [src/llamafactory/model/adapter.py:159]().
*   **DoRA (Weight-Decomposed Low-Rank Adaptation):** Decomposes weights into magnitude and direction for adaptation [src/llamafactory/hparams/finetuning_args.py:103-106]().
*   **PiSSA (Principal Singular values and Singular vectors Adaptation):** Initializes LoRA matrices using SVD for faster convergence [src/llamafactory/hparams/finetuning_args.py:107-118]().
*   **OFT / QOFT (Orthogonal Fine-Tuning):** Adapts models by learning orthogonal transformations to preserve the hyperspherical structure of weights [src/llamafactory/hparams/finetuning_args.py:126-165]().
*   **GaLore (Gradient Low-Rank Projection):** An optimizer-level technique that allows full-parameter learning with memory efficiency by projecting gradients into low-rank spaces [src/llamafactory/train/trainer_utils.py:43-44]().
*   **APOLLO:** A memory-efficient optimizer for high-dimensional parameter spaces [src/llamafactory/train/trainer_utils.py:47-48]().
*   **BAdam:** Block-wise Adam optimizer that updates specific blocks of parameters to save memory [src/llamafactory/train/trainer_utils.py:5]().
*   **LoRA+:** Uses different learning rates for the $A$ and $B$ matrices in LoRA to improve training stability [src/llamafactory/hparams/finetuning_args.py:91-98]().
*   **Muon:** A high-performance optimizer supported in the `v1` engine [src/llamafactory/v1/utils/constants.py]().

**Sources:** [src/llamafactory/model/adapter.py:141-176](), [src/llamafactory/hparams/finetuning_args.py:56-165](), [src/llamafactory/train/trainer_utils.py:1-48]()

## Model & Data Concepts

### Template
A class that handles the transformation of raw messages into tokenized sequences according to a specific model's chat format (e.g., Llama3, Qwen). It manages system prompts, user queries, and assistant responses [src/llamafactory/data/template.py:41-58]().

### mm_plugin (Multi-Modal Plugin)
A system for processing non-text inputs (images, video, audio). It provides the `BasePlugin` interface to handle token ID injection and tensor preparation for multimodal models [src/llamafactory/data/template.py:25]().

### IGNORE_INDEX
A constant (set to -100) used in data collators to mask out tokens that should not contribute to the loss calculation, typically the prompt/instruction tokens in SFT [src/llamafactory/extras/constants.py:50]().

### 4D Attention Mask
An advanced attention mask used for sequence packing, allowing multiple independent sequences to be processed in a single batch without cross-contamination [src/llamafactory/train/sft.py]().

### mRoPE & cu_seqlens
*   **mRoPE:** Multimodal Rotary Positional Embeddings, used in models like Qwen2-VL to handle spatial/temporal dimensions [src/llamafactory/extras/constants.py:97-109]().
*   **cu_seqlens:** Cumulative sequence lengths, used by FlashAttention to identify sequence boundaries in a packed batch.

### valuehead
A scalar output head added to the base model for Reward Modeling and PPO to predict values or rewards [src/llamafactory/extras/constants.py:142-144]().

**Sources:** [src/llamafactory/data/template.py:41-138](), [src/llamafactory/extras/constants.py:50-144](), [src/llamafactory/model/model_utils/moe.py:32-34]()

## Infrastructure & Parallelism

### Distributed Training
*   **DeepSpeed ZeRO-3:** Partitions model states, gradients, and optimizer states across GPUs. LLaMA Factory includes specific handling for "leaf modules" in MoE models to prevent inefficient partitioning [src/llamafactory/model/model_utils/moe.py:43-158]().
*   **FSDP2 (Fully Sharded Data Parallel v2):** A PyTorch-native sharding strategy used in the `v1` engine for efficient distributed training [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py]().
*   **MCA (Multi-head Control Adapter):** Integration with Megatron-Core for advanced parallelism [src/llamafactory/train/tuner.py:122-136]().
*   **Megatron Bridge:** A layer that bridges Hugging Face models with Megatron-LM training loops [src/llamafactory/train/tuner.py:104-121]().

### Performance Kernels
*   **Unsloth:** Provides highly optimized kernels for LoRA training on NVIDIA GPUs [src/llamafactory/model/model_utils/unsloth.py]().
*   **Liger Kernel:** A collection of Triton-based kernels (e.g., Fused Linear Cross Entropy) to reduce memory and increase throughput [src/llamafactory/model/model_utils/liger_kernel.py:31-111]().
*   **KTransformers:** A backend for running large models on local hardware with heterogeneous compute (CPU/GPU) [src/llamafactory/extras/constants.py:155-158]().

**Sources:** [src/llamafactory/model/model_utils/moe.py:43-158](), [src/llamafactory/model/model_utils/liger_kernel.py:31-111](), [src/llamafactory/train/tuner.py:104-136]()

## v1 Engine Terminology

The `v1` engine represents a custom training subsystem designed for higher performance and custom parallelism strategies.

*   **DataEngine:** The orchestrator for the data pipeline in v1.
*   **Renderer:** Responsible for converting `Sample` objects into model-ready tensors using a `Processor` [src/llamafactory/v1/core/base_trainer.py:48]().
*   **DistributedInterface:** An abstraction layer for handling device placement and process group communication across different backends (NCCL, etc.) [src/llamafactory/v1/accelerator/interface.py]().
*   **Dim (Dimension Enum):** Used to specify types of parallelism, such as `Dim.DP` (Data Parallel) or `Dim.CP` (Context Parallel) [src/llamafactory/v1/core/base_trainer.py:75-76]().
*   **BatchingStrategy:** Defines how sequences are grouped. `PADDING_FREE` uses FlashAttention's varlen interface to avoid padding tokens [src/llamafactory/v1/plugins/trainer_plugins/batching.py]().
*   **Sample / SFTSample / DPOSample:** Type-safe dataclasses representing different data formats throughout the v1 pipeline [src/llamafactory/v1/utils/types.py]().

### Data Flow in v1 Engine

The following diagram maps the transition from raw data (Natural Language Space) to the internal representations (Code Entity Space) within the `v1` engine.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW["Raw Dataset (JSON/CSV)"]
    end

    subgraph "Code Entity Space (v1 Engine)"
        DC["DataConverterPlugin"]
        SMP["Sample / SFTSample"]
        RND["Renderer"]
        BG["BatchGenerator"]
        BT["BaseTrainer"]
        
        RAW -->|"_load_single_dataset"| DC
        DC -->|"convert"| SMP
        SMP -->|"render"| RND
        RND -->|"collate"| BG
        BG -->|"next_batch"| BT
    end

    style RAW stroke-dasharray: 5 5
```

**Sources:** [src/llamafactory/v1/core/base_trainer.py:56-180](), [src/llamafactory/v1/plugins/data_plugins/converter.py](), [src/llamafactory/v1/core/utils/batching.py]()

### Training Execution Dispatch

This diagram illustrates how the `tuner` layer dispatches training requests to various specialized backends and trainers.

```mermaid
graph TD
    subgraph "Entry Point"
        CLI["llamafactory-cli train"]
        RE["run_exp()"]
    end

    subgraph "Tuner Dispatch Logic"
        TF["_training_function"]
        HP["HyperParallelTrainer"]
        MB["Megatron Bridge"]
        MCA["McaDPOTrainer"]
        HF["HuggingFace Trainer (v0)"]
    end

    CLI --> RE
    RE --> TF
    TF -->|"use_hyper_parallel"| HP
    TF -->|"use_megatron_bridge"| MB
    TF -->|"use_mca"| MCA
    TF -->|"default"| HF

    subgraph "Specialized Trainers"
        HF --> SFT["run_sft"]
        HF --> DPO["run_dpo"]
    end
```

**Sources:** [src/llamafactory/train/tuner.py:69-152](), [src/llamafactory/train/tuner.py:163-174]()