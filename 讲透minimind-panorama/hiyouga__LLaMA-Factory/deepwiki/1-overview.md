<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 1 Overview · fetched 2026-11-26 -->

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

