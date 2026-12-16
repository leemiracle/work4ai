<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 1 LlamaFactory Overview · fetched 2026-11-19 -->

# LlamaFactory Overview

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



## Purpose and Scope

This document provides a high-level introduction to LlamaFactory, a unified framework for efficient fine-tuning of 100+ large language models. It covers the system's architecture, core components, and how they interact to support training, evaluation, and inference workflows. This overview is intended to orient new developers and users to the codebase structure before diving into specific subsystems.

LlamaFactory supports a vast array of models, training methods, and advanced algorithms, ranging from standard Supervised Fine-Tuning (SFT) to complex Reinforcement Learning from Human Feedback (RLHF) pipelines.

For detailed information on specific topics, see:
- Installation and usage: Getting Started
- Configuration details: Configuration System
- Data processing: Data Pipeline
- Model operations: Model Loading and Configuration
- Training specifics: Training System
- Deployment: Inference and Deployment
- Web interface: Web UI (LLaMA Board)

**Sources:** [README.md:1-105](), [README_zh.md:1-106]()

---

## What is LlamaFactory?

LlamaFactory is a comprehensive fine-tuning framework designed to simplify and unify the process of training large language models. It provides:

- **Multi-model support**: 100+ model families including LLaMA, Qwen, GLM, Mistral, Gemma, Phi, and DeepSeek [src/llamafactory/extras/constants.py:188-274]().
- **Flexible training methods**: Full-tuning, freeze-tuning, LoRA, and OFT [src/llamafactory/extras/constants.py:76-76]().
- **Multiple training stages**: Pre-training (PT), supervised fine-tuning (SFT), reward modeling (RM), PPO, DPO, KTO, ORPO, and SimPO [src/llamafactory/extras/constants.py:108-115]().
- **Three user interfaces**: Command-line interface (`llamafactory-cli`), Web UI (LLaMA Board), and OpenAI-style API server [README.md:33-33]().
- **Multiple inference backends**: HuggingFace Transformers, vLLM, and SGLang [src/llamafactory/extras/constants.py:138-141]().
- **Advanced features**: Multimodal support (images, videos, audio), quantization (2/4/8-bit), distributed training (DeepSpeed, FSDP), and custom optimizers (GaLore, BAdam, APOLLO, Muon) [README.md:90-98]().

The framework is built on PyTorch and leverages HuggingFace Transformers, making it accessible to researchers and practitioners familiar with these ecosystems.

**Sources:** [README.md:90-98](), [src/llamafactory/extras/constants.py:76-115]()

---

## System Architecture Overview

### High-Level Component Interaction

Title: LlamaFactory Component Interaction
```mermaid
graph TB
    subgraph "Entry Points"
        CLI["llamafactory-cli<br/>(cli.py)"]
        WebUI["LLaMA Board<br/>(web_ui/interface.py)"]
        API["API Server<br/>(api/app.py)"]
    end
    
    subgraph "Core Configuration"
        Parser["HfArgumentParser<br/>(hparams/parser.py)"]
        ModelArgs["ModelArguments"]
        DataArgs["DataArguments"]
        FinetuningArgs["FinetuningArguments"]
        TrainingArgs["TrainingArguments"]
        GeneratingArgs["GeneratingArguments"]
    end
    
    subgraph "Data System"
        DataLoader["get_dataset()<br/>(data/loader.py)"]
        Templates["Template Registry<br/>(data/template.py)"]
        Collator["Data Collators<br/>(data/collator.py)"]
    end
    
    subgraph "Model System"
        ModelLoader["load_model()<br/>(model/loader.py)"]
        AdapterLoader["load_adapter()<br/>(model/adapter.py)"]
        ModelPatcher["patch_model()<br/>(model/patcher.py)"]
    end
    
    subgraph "Training System"
        CustomTrainer["CustomTrainer<br/>(train/sft/trainer.py)"]
        Callbacks["TrainerCallback"]
        Optimizers["create_optimizer()"]
    end
    
    subgraph "Inference System"
        ChatModel["ChatModel<br/>(chat/chat_model.py)"]
        HFEngine["HuggingfaceEngine"]
        VLLMEngine["VllmEngine"]
        SGLEngine["SGLangEngine"]
    end
    
    CLI --> Parser
    WebUI --> Parser
    API --> Parser
    
    Parser --> ModelArgs
    Parser --> DataArgs
    Parser --> FinetuningArgs
    Parser --> TrainingArgs
    Parser --> GeneratingArgs
    
    ModelArgs --> DataLoader
    DataArgs --> DataLoader
    ModelArgs --> ModelLoader
    FinetuningArgs --> AdapterLoader
    
    DataLoader --> Templates
    Templates --> Collator
    
    ModelLoader --> ModelPatcher
    ModelPatcher --> AdapterLoader
    
    ModelArgs --> CustomTrainer
    DataArgs --> CustomTrainer
    TrainingArgs --> CustomTrainer
    FinetuningArgs --> CustomTrainer
    
    CustomTrainer --> Callbacks
    CustomTrainer --> Optimizers
    
    ModelArgs --> ChatModel
    DataArgs --> ChatModel
    FinetuningArgs --> ChatModel
    GeneratingArgs --> ChatModel
    
    ChatModel --> HFEngine
    ChatModel --> VLLMEngine
    ChatModel --> SGLEngine
```

**Architecture Overview**

LlamaFactory follows a modular architecture where all entry points converge on a unified configuration system. The `cli.py` entry point acts as a router, dispatching to either the stable `v0` architecture or the experimental `v1` architecture based on the `USE_V1` environment variable [src/llamafactory/cli.py:16-25]().

The system is organized into major subsystems:
1. **Configuration System**: Central validation and routing hub using `HfArgumentParser`.
2. **Data System**: Handles loading via `get_dataset`, formatting using model-specific `Template` classes [src/llamafactory/data/template.py:41-58](), and batching.
3. **Model System**: Manages model loading, patching, quantization, and adapter application.
4. **Training System**: Provides stage-specific trainers (SFT, DPO, PPO, etc.) with custom loss functions.
5. **Inference System**: Offers multiple backends (`HF`, `VLLM`, `SGLANG`) for deployment scenarios via `ChatModel` [src/llamafactory/chat/chat_model.py:47-75]().

**Sources:** [src/llamafactory/cli.py:16-31](), [src/llamafactory/data/template.py:41-58](), [src/llamafactory/chat/chat_model.py:47-75]()

---

## Parallel Architectures: V0 vs. V1

LlamaFactory currently maintains two parallel architectures. The selection is controlled by the `USE_V1` environment variable.

| Feature | V0 Architecture (Stable) | V1 Architecture (Experimental) |
|---------|-------------------------|-------------------------------|
| **Entry Point** | `src/llamafactory/launcher.py` | `src/llamafactory/v1/launcher.py` |
| **Logic Flow** | Imperative, script-based workflows | Plugin-based, modular Engine architecture |
| **Configuration** | `hparams` dataclasses | Unified `config` system |
| **Distributed** | Accelerate/DeepSpeed/FSDP | Enhanced FSDP2/DeepSpeed support |
| **Primary Goal** | Stability and broad model support | Performance and modularity |

When `USE_V1` is enabled, the `main()` function in `cli.py` imports the `v1.launcher` instead of the standard `launcher` [src/llamafactory/cli.py:16-25]().

**Sources:** [src/llamafactory/cli.py:16-25](), [src/llamafactory/extras/misc.py:19-35]()

---

## Entry Points and Command Structure

### Command-Line Interface

The primary entry point is the `llamafactory-cli` command, which dispatches to different workflows:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `train` | Train models | Launches training stage workflows |
| `chat` | Interactive CLI chat | Uses `ChatModel` for inference [src/llamafactory/chat/chat_model.py:163-170]() |
| `api` | OpenAI-style API server | Launches FastAPI app |
| `webui` | LLaMA Board GUI | Launches Gradio interface |
| `export` | Merge/export models | Merges LoRA adapters and exports |

Title: Command Execution and Argument Flow
```mermaid
graph LR
    User["User"] --> CLI["llamafactory-cli"]
    
    CLI --> Train["train"]
    CLI --> Chat["chat"]
    CLI --> API["api"]
    CLI --> WebUI["webui"]
    CLI --> Export["export"]
    
    Train --> Launcher["launcher.launch()<br/>(launcher.py)"]
    Chat --> ChatModel["ChatModel<br/>(chat/chat_model.py)"]
    
    Launcher --> Parser["HfArgumentParser<br/>(hparams/parser.py)"]
    ChatModel --> Parser
```

**Command Execution Flow**

All commands follow this pattern:
1. Parse command-line arguments or YAML/JSON config files using the `hparams` system.
2. Setup hardware-specific configurations (e.g., `CUDA_VISIBLE_DEVICES` or `ASCEND_RT_VISIBLE_DEVICES`) [examples/README.md:14-14]().
3. Execute the requested workflow via the `launcher` or specialized classes like `ChatModel`.

**Sources:** [src/llamafactory/cli.py:16-31](), [src/llamafactory/chat/chat_model.py:39-75](), [examples/README.md:14-22]()

---

## Configuration System Architecture

### Argument Types

The configuration system is built around five primary argument categories:

1. **`ModelArguments`**: Model selection, quantization method (`BNB`, `GPTQ`, `AWQ`, `AQLM`, `FP8`) [src/llamafactory/extras/constants.py:151-162](), and attention mechanism (`SDPA`, `FA2`, `FA3`) [src/llamafactory/extras/constants.py:130-136]().
2. **`DataArguments`**: Dataset selection and chat templates.
3. **`FinetuningArguments`**: Training stage (PT, SFT, RM, PPO, DPO, KTO) [src/llamafactory/extras/constants.py:108-115]() and adapter parameters.
4. **`TrainingArguments`**: Distributed training settings and optimization.
5. **`GeneratingArguments`**: Inference parameters for chat and evaluation.

**Sources:** [src/llamafactory/extras/constants.py:108-162]()

---

## Major Subsystem Summary

### Data Pipeline and Templates

The data pipeline transforms raw datasets into tokenized batches. Central to this is the `Template` class [src/llamafactory/data/template.py:41-58](), which handles:
- **Role Mapping**: Formatting `USER`, `ASSISTANT`, `SYSTEM`, `FUNCTION`, and `OBSERVATION` roles [src/llamafactory/data/template.py:155-166]().
- **Tool Use**: Formatting function calls and observations via `format_tools` [src/llamafactory/data/template.py:47-47]().
- **Multimodal**: Integrating image, video, and audio placeholders via `mm_plugin` [src/llamafactory/data/template.py:58-58]().
- **Reasoning**: Support for "Thinking" models using `thought_words` [src/llamafactory/data/template.py:51-51]().

### Model and Quantization System

LlamaFactory supports diverse quantization methods and precision modes. It handles model-specific patches for:
- **Attention**: Support for `FlashAttention-2`, `FlashAttention-3`, and `SDPA` [src/llamafactory/extras/constants.py:130-136]().
- **LongLoRA**: Support for `S2-Attention` in LLaMA models [src/llamafactory/model/model_utils/longlora.py:28-28]().
- **Packing**: Sequence packing for efficient training via `get_unpad_data` [src/llamafactory/model/model_utils/packing.py:76-102]().

### Training and Optimization

The framework supports advanced optimizers like `GaLore`, `BAdam`, `APOLLO`, `Adam-mini`, and `Muon` [README.md:93-93](). It calculates performance metrics like Tokens Per Second (TPS) during training [src/llamafactory/extras/misc.py:104-115]().

**Sources:** [src/llamafactory/data/template.py:41-170](), [src/llamafactory/extras/constants.py:24-170](), [src/llamafactory/extras/misc.py:104-115](), [src/llamafactory/model/model_utils/packing.py:76-102]()

---

## Extension Points

LlamaFactory is designed for extensibility:

1. **New Models**: Registered via `register_model_group` in `constants.py` [src/llamafactory/extras/constants.py:172-186]().
2. **Hardware Support**: Currently supports CUDA, NPU (Ascend), MPS (Apple), XPU, and ROCm [src/llamafactory/extras/misc.py:144-173]().
3. **Multimodal Plugins**: Support for new media types via the `mm_plugin` system [src/llamafactory/data/template.py:25-25]().

**Sources:** [src/llamafactory/extras/constants.py:172-186](), [src/llamafactory/extras/misc.py:144-173](), [src/llamafactory/data/template.py:25-25]()

---

