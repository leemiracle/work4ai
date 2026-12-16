<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/source/GetStarted/SWIFT-installation.md](docs/source/GetStarted/SWIFT-installation.md)
- [docs/source/Megatron-SWIFT/Quick-start.md](docs/source/Megatron-SWIFT/Quick-start.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source_en/GetStarted/SWIFT-installation.md](docs/source_en/GetStarted/SWIFT-installation.md)
- [docs/source_en/Megatron-SWIFT/Quick-start.md](docs/source_en/Megatron-SWIFT/Quick-start.md)
- [docs/source_en/index.rst](docs/source_en/index.rst)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/install_all.sh](requirements/install_all.sh)
- [swift/version.py](swift/version.py)

</details>



## Purpose and Scope

MS-SWIFT (Scalable lightWeight Infrastructure for Fine-Tuning) is a comprehensive, production-ready framework designed for the full lifecycle management—pre-training, supervised fine-tuning (SFT), human alignment (RLHF), inference, evaluation, quantization, and deployment—of large language models (LLMs) and multimodal large models (MLLMs) [README.md:53-54](). Provided by the ModelScope community, MS-SWIFT bridges the gap between massive-scale distributed training and lightweight single-device tuning.

This page serves as the parent overview of the MS-SWIFT repository. For deep technical dives into specific areas, refer to the following child pages:
- **Installation & Quick Start**: Detailed installation paths, dependency stacks, hardware requirements, and minimal end-to-end examples [Installation and Quick Start](#1.1).
- **System Architecture**: The three-layer interface design, pipeline mappings, and model/dataset sourcing mechanisms [System Architecture](#1.2).
- **Examples & Recipes Catalog**: Comprehensive guide to the `examples/` directory (`531` files), including model family recipes, GRPO/RLHF scripts, Megatron setups, and YAML configurations [Examples and Recipes Catalog](#1.3).

Sources: [README.md:1-81](), [README_CN.md:1-102]()

## Core Capabilities

MS-SWIFT natively supports **600+ text-only large models** and **400+ multimodal large models**, providing unified interfaces across all functional stages [README.md:60]():

| Capability Category | Supported Features & Methods | Primary Code Entry Points / CLI |
|-------------------|-----------------------------------|-----------------------------------|
| **Training Tasks** | Pre-training, SFT, RLHF (GRPO/DPO/KTO/PPO/GKD), Reward Modeling, Embedding, Reranker, Sequence Classification [README.md:56, 69-71]() | `swift sft`, `swift pt`, `swift rlhf`, `megatron sft` |
| **PEFT / Tuners** | LoRA, QLoRA, DoRA, LoRA+, Adapter, GaLore, LLaMAPro, ReFT, RS-LoRA, LISA [README.md:63]() | `swift sft --tuner_type lora` |
| **Distributed Systems** | DDP, DeepSpeed ZeRO-2/3, FSDP/FSDP2, Megatron-SWIFT (TP/PP/CP/EP/SP/VPP), Ray [README.md:66, 70]() | `deepspeed`, `megatron sft`, `ray` |
| **Reinforcement Learning** | GRPO, DAPO, GSPO, SAPO, CISPO, CHORD, RLOO, Reinforce++, async vLLM engine [README.md:71]() | `swift rlhf --rlhf_type grpo`, `swift rollout` |
| **Inference Engines** | TransformersEngine, vLLM, SGLang, LMDeploy [README.md:74]() | `swift infer --infer_backend vllm` |
| **Deployment & UI** | OpenAI-compatible API servers (`swift deploy`), Gradio Web-UI (`swift app`) [README.md:72-74]() | `swift deploy`, `swift app` |
| **Quantization & Export** | LoRA merging, AWQ, GPTQ, BNB 4/8-bit, FP8, EntroPack, ModelScope/Hub push [README.md:76]() | `swift export` |
| **Evaluation** | 100+ evaluation datasets via EvalScope backend [README.md:75]() | `swift eval` |

Sources: [README.md:53-81](), [docs/source_en/Megatron-SWIFT/Quick-start.md:3-18]()

## System Architecture Overview

The following diagram maps MS-SWIFT's high-level software layers to specific codebase modules, illustrating how user interfaces dispatch to core training systems, model loader registries, and inference backends.

Title: MS-SWIFT System Component Mapping
```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Dispatcher<br/>"swift/cli/main.py"<br/>"swift.cli.sft:sft_main""]
        WebUI["Web-UI Application<br/>"swift.ui.base:BaseUI"<br/>"swift.ui.SwiftWebUI""]
        PythonAPI["Python API Surface<br/>"swift.llm.sft_main"<br/>"swift.llm.infer_main""]
    end
    
    subgraph "Core Framework & Registries"
        Trainers["Trainer Registry<br/>"Seq2SeqTrainer"<br/>"GRPOTrainer"<br/>"BaseMegatronTrainer""]
        ModelMgmt["Model Management<br/>"MODEL_MAPPING"<br/>"ModelLoader"<br/>"get_model_processor""]
        TemplateSys["Template System<br/>"Template" base class<br/>"TEMPLATE_MAPPING""]
    end
    
    subgraph "Data & Tuners"
        DatasetSys["Dataset Registry<br/>"DATASET_MAPPING"<br/>"load_dataset"<br/>"AutoPreprocessor""]
        TunerFramework["PEFT / Tuner Engine<br/>"Swift.prepare_model"<br/>"SwiftModel" wrapper"]
    end
    
    subgraph "Inference & Deployment Backends"
        TransformersEngine[""TransformersEngine""]
        VllmEngine[""VllmEngine""]
        SGLangEngine[""SGLangEngine""]
        LMDeployEngine[""LMDeployEngine""]
    end
    
    CLI --> Trainers
    WebUI --> CLI
    PythonAPI --> Trainers
    
    Trainers --> ModelMgmt
    Trainers --> TemplateSys
    Trainers --> DatasetSys
    Trainers --> TunerFramework
    
    CLI --> TransformersEngine
    CLI --> VllmEngine
    CLI --> SGLangEngine
    CLI --> LMDeployEngine
    
    ModelMgmt --> TransformersEngine
```

**Architectural Highlights:**
1. **Interface Layer**: Supports CLI execution via `swift/cli/main.py`, a Gradio-based Web UI (`swift.ui`), and programmatic Python entry points [docs/source_en/index.rst:20]().
2. **Core Abstractions**: Decouples model instantiation (`get_model_processor`), prompt formatting (`Template`), and dataset ingestion (`load_dataset`) from underlying training loops [README.md:58-68]().
3. **Execution Engine**: Standard training relies on Hugging Face `Seq2SeqTrainer` or TRL-based alignment trainers, while massive multi-node training delegates to `BaseMegatronTrainer` [docs/source_en/Megatron-SWIFT/Quick-start.md:6-17]().

Sources: [README.md:53-81](), [docs/source_en/Megatron-SWIFT/Quick-start.md:3-18]()

## Training Pipeline Flow

The following diagram illustrates the lifecycle of a training run, tracking inputs from configuration dataclasses through model/dataset loading, tuner injection, and final output persistence.

Title: MS-SWIFT Training Pipeline Flow
```mermaid
graph LR
    subgraph "Configuration Space"
        Args["Arguments Dataclasses<br/>"BaseArguments"<br/>"SftArguments"<br/>"RLHFArguments""]
    end
    
    subgraph "Resource Loading"
        LoadModel[""get_model_processor"<br/>"ModelLoader""]
        LoadData[""load_dataset"<br/>"AutoPreprocessor""]
    end
    
    subgraph "Model Adaptation"
        InjectTuner[""Swift.prepare_model"<br/>"LoraParallelLinear"<br/>"peft.get_peft_model""]
    end
    
    subgraph "Execution Loop"
        TrainLoop[""Trainer.train()" / "Seq2SeqTrainer"<br/>Distributed: DDP / DeepSpeed / FSDP / Megatron"]
    end
    
    subgraph "Persistence"
        Save[""save_pretrained"<br/>HF Safetensors / Mcore Weights"]
    end
    
    Args --> LoadModel
    Args --> LoadData
    LoadModel --> InjectTuner
    LoadData --> TrainLoop
    InjectTuner --> TrainLoop
    TrainLoop --> Save
```

**Pipeline Sequence:**
1. **Parsing**: Command-line or YAML configurations are parsed into strong-typed argument dataclasses [docs/source_en/Instruction/Command-line-parameters.md:1]().
2. **Loading**: `get_model_processor` initializes the tokenizer, processor, and model architecture, while `load_dataset` pulls and preprocesses records [README.md:58]().
3. **Adaptation**: Parameter-efficient methods wrap the model using `Swift.prepare_model` [README.md:63]().
4. **Execution & Saving**: Training proceeds across chosen distributed topologies, eventually saving checkpoints via standard serialization routines [README.md:66, 70]().

Sources: [README.md:53-81](), [docs/source_en/Megatron-SWIFT/Quick-start.md:89-107]()

## High-Level Workflow & Child Pages

For concrete implementation guides and deep-dive technical documentation, proceed to the child pages:
- **[Installation and Quick Start](#1.1)**: Review installation requirements (`requirements/framework.txt`), wheel packages, Megatron/Eval extras, and the minimal end-to-end `swift sft` -> `swift infer` workflow.
- **[System Architecture](#1.2)**: Explore the three-layer interface design, pipeline dispatchers, and uniform model/dataset sourcing.
- **[Examples and Recipes Catalog](#1.3)**: Browse the `examples/` directory for production-ready shell scripts, YAML configs, and model-specific adaptation recipes.

Sources: [docs/source_en/GetStarted/SWIFT-installation.md:1-20](), [requirements/framework.txt:1-38]()

## Project Information & Requirements

- **Core Framework Dependencies**: Built on top of `transformers`, `peft`, `trl`, `modelscope`, and `accelerate` [requirements/framework.txt:1, 15, 21, 34, 36]().
- **Python & PyTorch Version**: Requires Python $\ge 3.10$ (Python 3.12 recommended) and PyTorch $\ge 2.0$ [README.md:15-16]().
- **Hardware Ecosystem**: Fully compatible with NVIDIA CUDA GPUs, AMD ROCm GPUs, Huawei Ascend NPUs, MetaX GPUs, Moore Threads MUSA, Apple MPS, and CPU [README.md:62]().

Sources: [requirements/framework.txt:1-38](), [README.md:15-62]()

---

