# Page: Overview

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

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_CN.md](CONTRIBUTING_CN.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/source/GetStarted/Quick-start.md](docs/source/GetStarted/Quick-start.md)
- [docs/source/GetStarted/SWIFT-installation.md](docs/source/GetStarted/SWIFT-installation.md)
- [docs/source/Megatron-SWIFT/Ascend.md](docs/source/Megatron-SWIFT/Ascend.md)
- [docs/source/Megatron-SWIFT/Quick-start.md](docs/source/Megatron-SWIFT/Quick-start.md)
- [docs/source_en/GetStarted/Quick-start.md](docs/source_en/GetStarted/Quick-start.md)
- [docs/source_en/GetStarted/SWIFT-installation.md](docs/source_en/GetStarted/SWIFT-installation.md)
- [docs/source_en/Megatron-SWIFT/Ascend.md](docs/source_en/Megatron-SWIFT/Ascend.md)
- [docs/source_en/Megatron-SWIFT/Quick-start.md](docs/source_en/Megatron-SWIFT/Quick-start.md)
- [examples/ascend/megatron/train_sft_full.sh](examples/ascend/megatron/train_sft_full.sh)
- [examples/ascend/train/qwen3_omni/qwen3_omni_full_mindspeed.sh](examples/ascend/train/qwen3_omni/qwen3_omni_full_mindspeed.sh)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/install_all.sh](requirements/install_all.sh)
- [setup.py](setup.py)

</details>



This document provides complete instructions for installing `ms-swift` across various environments (pip wheel, source code, and pre-built Docker containers), detailing the dependency stacks by feature area, hardware requirements, and walking through a minimal end-to-end workflow running `swift sft` followed by `swift infer`, alongside the Megatron-SWIFT distributed training pathway.

---

## Installation Paths

### Pip Wheel Installation
The standard installation method uses `pip` to install release packages from PyPI or ModelScope. `ms-swift` uses setup extras to manage module-specific dependencies (such as Megatron or evaluation).

```shell
# Standard core installation
pip install 'ms-swift' -U

# Install with Megatron dependencies
pip install 'ms-swift[megatron]' -U

# Install with evaluation capabilities
pip install 'ms-swift[eval]' -U

# Full capabilities installation
pip install 'ms-swift[all]' -U

# High-speed installation via uv
pip install uv
uv pip install 'ms-swift' --torch-backend=auto
```
Sources: [docs/source_en/GetStarted/SWIFT-installation.md:3-20](), [setup.py:121-132]()

### Source Code Installation
For development work or to utilize the latest features from the `main` branch (version 4.x), clone the repository and install in editable mode:

```shell
git clone https://github.com/modelscope/ms-swift.git
cd ms-swift
pip install -e .

# Full capabilities from source
pip install -e '.[all]'
```
Sources: [docs/source_en/GetStarted/SWIFT-installation.md:22-36](), [setup.py:160-161]()

### Docker Images & Pre-built Mirrors
ModelScope provides pre-built container images containing optimized stacks of PyTorch, vLLM, and `ms-swift`.

| Version | Container Image Tag / Registry URI |
| :--- | :--- |
| **swift 4.6.0** | `modelscope-registry.cn-hangzhou.cr.aliyuncs.com/modelscope-repo/modelscope:ubuntu22.04-cuda13.0.3-py312-torch2.14.0-vllm0.33.0-modelscope1.40.3-swift4.6.0` |
| **swift 4.5.3** | `modelscope-registry.cn-hangzhou.cr.aliyuncs.com/modelscope-repo/modelscope:ubuntu22.04-cuda13.0.3-py312-torch2.13.0-vllm0.28.0-modelscope1.40.0-swift4.5.3` |
| **swift 4.4.3** | `modelscope-registry.cn-hangzhou.cr.aliyuncs.com/modelscope-repo/modelscope:ubuntu22.04-cuda13.0.3-py312-torch2.11.0-vllm0.25.1-modelscope1.39.0-swift4.4.3` |

Sources: [docs/source_en/GetStarted/SWIFT-installation.md:58-74](), [docs/source_en/GetStarted/SWIFT-installation.md:75-92]()

---

## Dependency Stack and Hardware Requirements

### Hardware Support Matrix
`ms-swift` accommodates heterogeneous hardware accelerators via modular backend hooks.

| Hardware Environment | Support Status | Remarks |
| :--- | :--- | :--- |
| NVIDIA GPUs (A10/A100/H100/RTX) | ✅ | Native CUDA support, Flash-Attention 2/3, FP8 training via Transformer Engine |
| Huawei Ascend NPU | ✅ | CANN, HCCL, MindSpeed, and vLLM-Ascend integration |
| AMD GPUs (MI300 Series) | ✅ | ROCm backend support |
| Apple MPS | ✅ | Mac local deployment and small-scale testing |
| CPU | ✅ | Inference and lightweight unit testing |

Sources: [README.md:60-62](), [docs/source_en/GetStarted/Quick-start.md:11](), [README_CN.md:57-59]()

### Feature-Specific Dependency Stacks
Dependencies are divided across configuration files and setup extras:
1. **Core Framework**: Main libraries defined in `requirements/framework.txt` including `torch`, `transformers`, `datasets`, `peft`, `accelerate`, and `modelscope`.
2. **Inference and Serving Engines**: `vllm`, `sglang`, `lmdeploy`, `openai`, `fastapi`, `uvicorn`.
3. **Evaluation Stack**: `evalscope` via the `[eval]` extra.
4. **Megatron-SWIFT Stack**: 
   - `transformer-engine` (>=2.3)
   - `apex` (optional fused operator support)
   - `megatron-core` (>=0.18, <0.21)
   - `mcore-bridge` (>=1.6.5)
   - `flash-attn` (Recommended `2.8.3`)

Sources: [requirements/framework.txt:1-38](), [setup.py:121-132](), [docs/source_en/Megatron-SWIFT/Quick-start.md:19-51](), [docs/source_en/Megatron-SWIFT/Quick-start.md:80-96]()

---

## Minimal End-to-End Quick Start

This workflow illustrates fine-tuning a model using LoRA for self-cognition via `swift sft`, followed by interactive or accelerated inference via `swift infer`.

### 1. Supervised Fine-Tuning (SFT)
Launch training using the CLI entrypoint:

```shell
CUDA_VISIBLE_DEVICES=0 \
swift sft \
    --model Qwen/Qwen3-4B-Instruct-2507 \
    --tuner_type lora \
    --dataset 'AI-ModelScope/alpaca-gpt4-data-zh#500' \
              'AI-ModelScope/alpaca-gpt4-data-en#500' \
              'swift/self-cognition#500' \
    --torch_dtype bfloat16 \
    --num_train_epochs 1 \
    --per_device_train_batch_size 1 \
    --learning_rate 1e-4 \
    --lora_rank 8 \
    --lora_alpha 32 \
    --target_modules all-linear \
    --gradient_accumulation_steps 16 \
    --output_dir output \
    --model_author swift \
    --model_name swift-robot
```
Sources: [docs/source_en/GetStarted/Quick-start.md:38-64]()

### 2. Inference
Run interactive CLI inference or merge adapters for vLLM acceleration. `swift infer` reads the base model configuration automatically from the checkpoint directory's `args.json`.

```shell
# Interactive command line inference using saved LoRA adapter
CUDA_VISIBLE_DEVICES=0 \
swift infer \
    --adapters output/vx-xxx/checkpoint-xxx \
    --stream true \
    --temperature 0 \
    --max_new_tokens 2048

# Merge LoRA and utilize vLLM backend
CUDA_VISIBLE_DEVICES=0 \
swift infer \
    --adapters output/vx-xxx/checkpoint-xxx \
    --stream true \
    --merge_lora true \
    --infer_backend vllm \
    --vllm_max_model_len 8192 \
    --temperature 0
```
Sources: [docs/source_en/GetStarted/Quick-start.md:77-96]()

---

## Megatron-SWIFT Distributed Workflow

For large-scale model pre-training and fine-tuning, `ms-swift` provides integration with `megatron-core` via weight conversion or `mcore-bridge`.

### Megatron Execution Architecture

Diagram: Megatron Command Dispatch and Bridge Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["megatron sft --mcore_model Qwen2.5-7B-Instruct-mcore --tensor_model_parallel_size 2"]
    end

    subgraph "Code Entity Space"
        Entry["swift.cli._megatron.main:cli_main"]
        Args["MegatronSftArguments"]
        Bridge["GPTBridge"]
        Trainer["BaseMegatronTrainer"]
        MCoreLoop["megatron.core.pipeline_parallel"]
    end

    CLI --> Entry
    Entry --> Args
    Args --> Bridge
    Bridge --> Trainer
    Trainer --> MCoreLoop
```
Sources: [setup.py:162-164](), [docs/source_en/Megatron-SWIFT/Quick-start.md:1-135]()

### Quick Start Example (Megatron SFT)
Convert HuggingFace weights to Megatron format and execute SFT across multiple GPUs:

```shell
# 1. Convert HF weights to mcore format
CUDA_VISIBLE_DEVICES=0 \
swift export \
    --model Qwen/Qwen2.5-7B-Instruct \
    --to_mcore true \
    --torch_dtype bfloat16 \
    --output_dir Qwen2.5-7B-Instruct-mcore \
    --test_convert_precision true

# 2. Run Megatron SFT training
PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True' \
NPROC_PER_NODE=2 \
CUDA_VISIBLE_DEVICES=0,1 \
megatron sft \
    --mcore_model Qwen2.5-7B-Instruct-mcore \
    --save_safetensors false \
    --dataset 'swift/self-cognition#500' \
    --tensor_model_parallel_size 2 \
    --sequence_parallel true \
    --micro_batch_size 16 \
    --global_batch_size 16 \
    --recompute_granularity full \
    --output_dir megatron_output/Qwen2.5
```
Sources: [docs/source_en/Megatron-SWIFT/Quick-start.md:104-144](), [docs/source/Megatron-SWIFT/Quick-start.md:104-144]()

---

## Implementation Overview and Dispatch Logic

Commands entered into the terminal are parsed and routed through command-line dispatch tables to downstream execution components.

Diagram: CLI Dispatch Router Flow
```mermaid
graph LR
    subgraph "CLI Entry"
        CLI["swift.cli.main:cli_main"]
    end

    subgraph "Routing Table"
        ROUTE["ROUTE_MAPPING"]
    end

    subgraph "Engine Handlers"
        SFT["swift.cli.sft:sft_main"]
        INFER["swift.cli.infer:infer_main"]
        EXPORT["swift.cli.export:export_main"]
        MEGATRON["swift.cli._megatron.main:cli_main"]
    end

    CLI --> ROUTE
    ROUTE --> SFT
    ROUTE --> INFER
    ROUTE --> EXPORT
    ROUTE --> MEGATRON
```
Sources: [setup.py:161-166](), [README.md:70-76]()

Sources:
- [README.md:1-80]()
- [setup.py:1-166]()
- [docs/source_en/GetStarted/SWIFT-installation.md:1-124]()
- [docs/source_en/Megatron-SWIFT/Quick-start.md:1-150]()
- [requirements/framework.txt:1-38]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/source/GetStarted/SWIFT-installation.md](docs/source/GetStarted/SWIFT-installation.md)
- [docs/source/Megatron-SWIFT/Quick-start.md](docs/source/Megatron-SWIFT/Quick-start.md)
- [docs/source_en/GetStarted/SWIFT-installation.md](docs/source_en/GetStarted/SWIFT-installation.md)
- [docs/source_en/Megatron-SWIFT/Quick-start.md](docs/source_en/Megatron-SWIFT/Quick-start.md)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/install_all.sh](requirements/install_all.sh)
- [swift/cli/main.py](swift/cli/main.py)
- [swift/pipelines/train/sft.py](swift/pipelines/train/sft.py)
- [swift/utils/io_utils.py](swift/utils/io_utils.py)
- [tests/utils/test_cli_config_args.py](tests/utils/test_cli_config_args.py)
- [tests/utils/test_flash_checkpoint_compat.py](tests/utils/test_flash_checkpoint_compat.py)
- [tests/utils/test_io_utils.py](tests/utils/test_io_utils.py)

</details>



This page describes the structural design of ms-swift: the three-layer interface design (CLI / Web-UI / Python API), how those layers map to the training, inference, evaluation, and export pipelines, and how model and dataset sourcing is uniformly handled across all components.

For installation paths and hardware requirements, see [docs/source_en/GetStarted/SWIFT-installation.md:1-20](). For full argument reference, see [docs/source_en/Instruction/Supported-models-and-datasets.md:1-10](). For the CLI dispatch table in detail, see [swift/cli/main.py:14-27]().

---

## Interface Layers

ms-swift exposes three independent entry points that all converge on the same underlying pipeline functions, argument dataclasses, and model/dataset resolution logic.

**Interface Layer Overview**

```mermaid
flowchart TD
    CLI["CLI_Dispatcher\nswift/cli/main.py"]
    WebUI["Gradio_WebUI\nswift/ui/app.py"]
    PythonAPI["Python_API\nswift/__init__.py"]

    CLI --> Core["Core_Pipeline_Functions\nsft_main / infer_main / rlhf_main\neval_main / export_main"]
    WebUI --> Core
    PythonAPI --> Core

    Core --> ArgParse["Argument_Dataclasses\nSftArguments / RLHFArguments\nInferArguments / ExportArguments"]
    Core --> ModelLoad["Model_Loading\nget_model_processor / ModelLoader"]
    Core --> TemplateLoad["Template_System\nget_template / TemplateMeta"]
    Core --> DataLoad["Dataset_Loading\nload_dataset / DATASET_MAPPING"]

    ArgParse --> Train["Training_Pipeline\nSeq2SeqTrainer / RLHFTrainer"]
    ArgParse --> Infer["Inference_Pipeline\nTransformersEngine / VllmEngine\nSGLangEngine / LMDeployEngine"]
    ArgParse --> Eval["Evaluation_Pipeline\nEvalScope backend"]
    ArgParse --> Export["Export_Pipeline\nLoRA merge / quantization / push_to_hub"]
```

Sources: [README.md:54-77](), [swift/cli/main.py:14-27](), [swift/ui/app.py:1-70]()

---

## Layer 1: Command Line Interface

The CLI is the primary recommended interface for production and experimentation. It is implemented as a dispatcher in `swift/cli/main.py` via the `ROUTE_MAPPING` table which maps command names to their respective handler modules [swift/cli/main.py:14-27]().

| Command | Handler Module | Argument Class |
|---|---|---|
| `swift sft` | `swift.cli.sft` | `SftArguments` |
| `swift pt` | `swift.cli.pt` | `SftArguments` |
| `swift rlhf` | `swift.cli.rlhf` | `RLHFArguments` |
| `swift infer` | `swift.cli.infer` | `InferArguments` |
| `swift deploy` | `swift.cli.deploy` | `DeployArguments` |
| `swift eval` | `swift.cli.eval` | `EvalArguments` |
| `swift export` | `swift.cli.export` | `ExportArguments` |
| `swift app` | `swift.cli.app` | `WebUIArguments` |
| `swift web-ui` | `swift.cli.web_ui` | `WebUIArguments` |
| `swift rollout` | `swift.cli.rollout` | `RolloutArguments` |
| `swift sample` | `swift.cli.sample` | `SamplingArguments` |

Arguments are parsed and YAML configuration files are injected via `parse_yaml_args` [swift/cli/main.py:38-72](). Distributed training environments are automatically detected and wrapped with `torchrun` via `use_torchrun` and `get_torchrun_args` [swift/cli/main.py:30-83]().

Sources: [swift/cli/main.py:14-106](), [README.md:66-70]()

---

## Layer 2: Web-UI

The Web-UI is a Gradio-based graphical interface launched via `swift web-ui` or `swift app`. It is implemented in `swift/ui/app.py` as the `SwiftWebUI` class, which aggregates multiple tab-scoped sub-UI classes.

Each tab in the Web-UI maps directly to a core backend pipeline:

| Tab Class | Underlying Pipeline | Argument Class |
|---|---|---|
| `LLMTrain` | `sft_main` | `SftArguments` |
| `LLMRLHF` | `rlhf_main` | `RLHFArguments` |
| `LLMGRPO` | `rlhf_main` | `RLHFArguments` (`rlhf_type=grpo`) |
| `LLMInfer` | `infer_main` / `deploy_main` | `InferArguments` / `DeployArguments` |
| `LLMExport` | `export_main` | `ExportArguments` |
| `LLMEval` | `eval_main` | `EvalArguments` |
| `LLMSample` | `sample_main` | `SamplingArguments` |

UI components dynamically construct controls from argument dataclasses. When executed, subprocesses are spawned to run the underlying command pipelines.

Sources: [swift/ui/app.py:1-70]()

---

## Layer 3: Python API

The Python API allows developers to embed ms-swift directly into custom scripts, pipelines, or Jupyter notebooks.

| Symbol | Role |
|---|---|
| `get_model_processor` | Load model + tokenizer/processor uniformly |
| `get_template` | Instantiate chat/prompt templates via `TemplateMeta` |
| `load_dataset` | Load and preprocess built-in or custom datasets |
| `Seq2SeqTrainer` | Core training loop wrapper for SFT/PT |
| `TransformersEngine` | Native Transformers inference engine backend |
| `InferRequest` | Encapsulates single inference inputs |
| `RequestConfig` | Generation parameter configuration object |

Sources: [README.md:54-57](), [swift/pipelines/train/sft.py:6-12]()

---

## Pipeline Architecture

All pipelines share a uniform execution structure: configuration parsing via dataclasses, model/tokenizer loading, dataset loading/encoding, and execution.

**Pipeline Data Flow**

```mermaid
flowchart LR
    subgraph "Argument_Resolution"
        YAML["YAML_Config\n--config path/to/cfg.yaml"]
        CLI_FLAGS["CLI_Flags\n--model --dataset ..."]
        YAML --> ArgClass["Argument_Dataclass\nSftArguments / RLHFArguments\nInferArguments / ExportArguments"]
        CLI_FLAGS --> ArgClass
    end

    subgraph "Model_And_Template"
        ArgClass --> MLoad["get_model_processor\nswift/model/loader.py"]
        MLoad --> ModelObj["model + tokenizer/processor"]
        ArgClass --> TLoad["get_template\nswift/template/base.py"]
        TLoad --> TemplObj["Template_Instance"]
    end

    subgraph "Data_Handling"
        ArgClass --> DLoad["load_dataset\nswift/dataset/loader.py"]
        DLoad --> DSObj["HuggingFace_Dataset"]
    end

    subgraph "Execution"
        ModelObj --> Train["Seq2SeqTrainer\nRLHFTrainer\nMegatronTrainer"]
        DSObj --> Train
        ModelObj --> InferEng["TransformersEngine\nVllmEngine\nSGLangEngine\nLMDeployEngine"]
        ModelObj --> ExportOp["export_main\nLoRA merge / quantize"]
    end
```

Sources: [swift/cli/main.py:14-106](), [swift/pipelines/train/sft.py:22-126](), [README.md:69-76]()

### Training Pipeline
The training pipeline supports both HuggingFace `transformers`-based training (via `Seq2SeqTrainer` and `SwiftSft` [swift/pipelines/train/sft.py:22]()) and large-scale parallel training via `Megatron-SWIFT` (supporting TP, PP, CP, EP, SP) [docs/source_en/Megatron-SWIFT/Quick-start.md:3-4](). It handles SFT, pre-training, and alignment tasks such as GRPO, DPO, and KTO [README.md:69-71]().

### Inference Pipeline
The inference pipeline abstracts inference execution across backends via `--infer_backend`. Supported backends include `Transformers`, `vLLM`, `SGLang`, and `LMDeploy` [README.md:74](). `swift deploy` exposes an OpenAI-compatible HTTP server interface.

### Evaluation and Export Pipelines
Evaluation tasks (`swift eval`) leverage `EvalScope` as the evaluation backend supporting numerous benchmarks [README.md:75](). Export tasks (`swift export`) handle LoRA weight merging, quantization (AWQ, GPTQ, BNB, FP8, EntroPack), and HuggingFace-to-Megatron format conversions [README.md:76](), [docs/source_en/Megatron-SWIFT/Quick-start.md:104-116]().

Sources: [swift/pipelines/train/sft.py:22-126](), [README.md:69-76](), [docs/source_en/Megatron-SWIFT/Quick-start.md:3-116]()

---

## Model and Dataset Sourcing

Model and dataset loading is unified across all interfaces. Models can be fetched from ModelScope Hub, HuggingFace Hub, or local filesystems. Datasets are resolved through built-in registries or custom file paths.

**Model and Dataset Resolution**

```mermaid
flowchart TD
    Input["Model_Input\n--model model_id_or_path"]
    Input --> Resolver["ModelLoader\nget_model_processor"]
    Resolver --> MSHub["ModelScope_Hub\n(Default)"]
    Resolver --> HFHub["HuggingFace_Hub"]
    Resolver --> LocalFS["Local_Filesystem"]
    MSHub --> Weights["Model weights + config"]
    HFHub --> Weights
    LocalFS --> Weights
    Weights --> LoadedModel["Loaded model + tokenizer"]

    DataInput["Dataset_Input\n--dataset dataset_id_or_path"]
    DataInput --> DataResolver["load_dataset\nDATASET_MAPPING"]
    DataResolver --> BuiltIn["Built_in_Datasets\n150+ entries"]
    DataResolver --> CustomPath["Custom_Path\n.jsonl / .csv / .json"]
    BuiltIn --> RawData["HuggingFace_Dataset"]
    CustomPath --> RawData
```

Sources: [README.md:54-61](), [swift/pipelines/train/sft.py:81-88]()

---

## Configuration Flow

All interfaces map their parameters into a strictly typed argument dataclass hierarchy originating from `BaseArguments`.

**Argument Class Hierarchy**

```mermaid
flowchart TD
    BaseArgs["BaseArguments\nswift/arguments/base_args/base_args.py"]
    ModelArgs["ModelArguments\n--model --torch_dtype"]
    DataArgs["DataArguments\n--dataset --max_length"]
    RLHFArgs["RLHFArguments\n--rlhf_type"]
    SftArgs["SftArguments"]
    InferArgs["InferArguments\n--infer_backend --adapters"]
    ExportArgs["ExportArguments\n--merge_lora --push_to_hub"]
    WebUIArgs["WebUIArguments\n--lang --server_port"]

    BaseArgs --> ModelArgs
    BaseArgs --> DataArgs
    ModelArgs --> SftArgs
    DataArgs --> SftArgs
    SftArgs --> RLHFArgs
    ModelArgs --> InferArgs
    ModelArgs --> ExportArgs
    BaseArgs --> WebUIArgs
```

Sources: [swift/arguments/__init__.py:1-13](), [swift/pipelines/train/sft.py:6-8]()

---

# Page: Examples and Recipes Catalog

# Examples and Recipes Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Qwen3-VL-Best-Practice.md](docs/source/BestPractices/Qwen3-VL-Best-Practice.md)
- [docs/source_en/BestPractices/Qwen3-VL-Best-Practice.md](docs/source_en/BestPractices/Qwen3-VL-Best-Practice.md)
- [examples/deploy/client/llm/chat/openai_client.py](examples/deploy/client/llm/chat/openai_client.py)
- [examples/deploy/client/llm/chat/swift_client.py](examples/deploy/client/llm/chat/swift_client.py)
- [examples/deploy/client/mllm/openai_client.py](examples/deploy/client/mllm/openai_client.py)
- [examples/deploy/client/mllm/swift_client.py](examples/deploy/client/mllm/swift_client.py)
- [examples/infer/demo.py](examples/infer/demo.py)
- [examples/infer/demo_agent.py](examples/infer/demo_agent.py)
- [examples/infer/demo_mllm.py](examples/infer/demo_mllm.py)
- [examples/megatron/lora/mtp.sh](examples/megatron/lora/mtp.sh)
- [examples/megatron/multimodal/lora_llm_vit_full/sft.sh](examples/megatron/multimodal/lora_llm_vit_full/sft.sh)
- [examples/megatron/multimodal/omni/dense.sh](examples/megatron/multimodal/omni/dense.sh)
- [examples/megatron/multimodal/omni/moe.sh](examples/megatron/multimodal/omni/moe.sh)
- [examples/models/qwen3_5/mcore.sh](examples/models/qwen3_5/mcore.sh)
- [examples/models/qwen3_5/packing.sh](examples/models/qwen3_5/packing.sh)
- [examples/models/qwen3_5/transformers.sh](examples/models/qwen3_5/transformers.sh)
- [examples/models/qwen3_next/mcore.sh](examples/models/qwen3_next/mcore.sh)
- [examples/models/qwen3_next/mtp.sh](examples/models/qwen3_next/mtp.sh)
- [examples/models/qwen3_omni/zero3.sh](examples/models/qwen3_omni/zero3.sh)
- [examples/train/agent/deepseek_r1.sh](examples/train/agent/deepseek_r1.sh)
- [examples/train/agent/loss_scale/infer_lora.py](examples/train/agent/loss_scale/infer_lora.py)
- [examples/train/grpo/qwen2_5_omni/grpo.sh](examples/train/grpo/qwen2_5_omni/grpo.sh)
- [examples/train/multimodal/omni/infer.sh](examples/train/multimodal/omni/infer.sh)
- [examples/train/multimodal/omni/sft.sh](examples/train/multimodal/omni/sft.sh)
- [examples/train/packing/qwen2_5_omni.sh](examples/train/packing/qwen2_5_omni.sh)
- [examples/train/packing/qwen2_5_vl.sh](examples/train/packing/qwen2_5_vl.sh)
- [examples/train/packing/streaming.sh](examples/train/packing/streaming.sh)

</details>



The `examples/` directory contains 531 reference files demonstrating end-to-end usage of `ms-swift`. These files serve as ready-to-use scripts, shell recipes, and notebook guides covering supervised fine-tuning (SFT), pre-training, GRPO/RLHF, Megatron-Core large-scale training, multimodal orchestration, inference engines, deployment clients, and custom data processing. 

---

## 1. Directory Structure and Naming Conventions

The `examples/` directory is organized hierarchically by subsystem, task type, and model family. Scripts use shell (`.sh`) format for distributed training/inference via the CLI dispatcher and Python (`.py`) format for programmatic API integration.

```
examples/
├── train/          # SFT, pre-training, packing, multimodal, RLHF/GRPO scripts
├── infer/          # Programmatic inference demos (Transformers, vLLM, SGLang, LMDeploy)
├── deploy/         # Client integration examples and deployment wrappers
├── models/         # Model-family specific recipes (Qwen3, Qwen3.5, Qwen3-Next, Omni)
├── megatron/       # Megatron-Core (mcore) parallel training recipes and bridges
├── sampler/        # Data sampling, RFT, and distillation scripts
└── notebook/       # Interactive Jupyter notebook workflows
```

*   **Training Recipes (`examples/train/`)**: Encapsulate multi-GPU distributed shell configurations using `torchrun`, `DeepSpeed` (Zero2/Zero3), or custom environment flags (`CUDA_VISIBLE_DEVICES`, `NPROC_PER_NODE`, `MAX_PIXELS`, `FPS_MAX_FRAMES`).
*   **Inference Demos (`examples/infer/`)**: Programmatic entry points utilizing `TransformersEngine`, `VllmEngine`, `SglangEngine`, or `LmdeployEngine` for text, multimodal, and agent tasks.
*   **Deployment Clients (`examples/deploy/client/`)**: Reference clients illustrating how to consume OpenAI-compatible or native SWIFT endpoints via `InferClient` or standard HTTP libraries.
*   **Megatron Recipes (`examples/megatron/`, `examples/models/`)**: Large-scale training scripts targeting Megatron-Core, configuring tensor parallelism (`--tensor_model_parallel_size`), pipeline parallelism, and expert parallelism (`--expert_model_parallel_size`).

### Architectural Mapping: Natural Language to Code Entity Space

The following diagram maps high-level user recipes to their underlying core execution modules in the codebase.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Shell Recipe / CLI Command"]
        B["Inference Demo Script"]
        C["Deployment Client Script"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        D["swift/cli/main.py:ROUTE_MAPPING"]
        E["swift.infer_engine.TransformersEngine"]
        F["swift.infer_engine.VllmEngine"]
        G["swift.infer_client.InferClient"]
        H["swift.trainer.Seq2SeqTrainer"]
    end

    A -->|"Dispatches via CLI"| D
    D -->|"Instantiates Trainer"| H
    B -->|"Initializes Backend"| E
    B -->|"Initializes Backend"| F
    C -->|"Connects via HTTP"| G
```

*Sources: `examples/infer/demo.py`, `examples/train/multimodal/omni/sft.sh`*

---

## 2. Training and Fine-Tuning Recipes

Training recipes in `examples/train/` configure parameters such as learning rates, LoRA ranks, dataset splitting, multimodal token limits, and packing strategies.

### Multimodal and Streaming Recipes
Multimodal recipes configure environment variables for vision and audio token limits (`MAX_PIXELS`, `VIDEO_MAX_PIXELS`, `FPS_MAX_FRAMES`) before invoking `swift sft`. For instance, the Qwen2.5-Omni training recipe configures 4-GPU distributed training with `deepspeed zero2`:

```bash
# Example snippet from examples/train/multimodal/omni/sft.sh
swift sft \
    --model Qwen/Qwen2.5-Omni-7B \
    --dataset 'AI-ModelScope/alpaca-gpt4-data-zh#2000' \
              'AI-ModelScope/LaTeX_OCR:human_handwrite#2000' \
    --tuner_type lora \
    --torch_dtype bfloat16 \
    --num_train_epochs 1 \
    --per_device_train_batch_size 1 \
    --deepspeed zero2
```

For large datasets, streaming recipes use Hugging Face streaming loaders with shuffle buffers and sequence packing [examples/train/packing/streaming.sh:1-34]():

```bash
# Example snippet from examples/train/packing/streaming.sh
swift sft \
    --model Qwen/Qwen2.5-VL-7B-Instruct \
    --tuner_type lora \
    --dataset 'HF::linxy/LaTeX_OCR:full#20000' \
    --streaming true \
    --shuffle_buffer_size 1000 \
    --packing true \
    --max_steps 1000 \
    --deepspeed zero2
```

### Architectural Mapping: Training Pipeline

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        X["Multimodal SFT Recipe"]
        Y["Streaming Packed Training"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        S["swift/cli/main.py:sft_main"]
        T["swift.trainer.Seq2SeqTrainer"]
        P["swift.dataset.packing.packing_dataset"]
        D["swift.utils.load_dataset"]
    end

    X -->|"Invokes cli"| S
    Y -->|"Invokes cli"| S
    S -->|"Calls dataset loader"| D
    D -->|"Applies packing"| P
    P -->|"Feeds batches"| T
```

*Sources: `examples/train/multimodal/omni/sft.sh`, `examples/train/packing/streaming.sh`*

---

## 3. Inference and Deployment Client Examples

The `examples/infer/` and `examples/deploy/client/` directories provide programmatic patterns for single-turn, multi-turn, streaming, multimodal, and agentic inference [examples/infer/demo.py:1-57](), [examples/infer/demo_mllm.py:1-145](), [examples/infer/demo_agent.py:1-114](), [examples/deploy/client/mllm/swift_client.py:1-127]().

### Inference Engine Integration
The following pattern demonstrates how inference engines are instantiated and queried via `InferRequest` and `RequestConfig`:

```python
# Programmatic pattern from examples/infer/demo.py
from swift import InferEngine, InferRequest, InferStats, RequestConfig, TransformersEngine, load_dataset

model = 'Qwen/Qwen2.5-1.5B-Instruct'
engine = TransformersEngine(model, max_batch_size=64)

infer_request = InferRequest(messages=[{'role': 'user', 'content': 'who are you?'}])
request_config = RequestConfig(max_tokens=512, temperature=0, stream=True)

gen_list = engine.infer([infer_request], request_config)
for resp in gen_list[0]:
    if resp is not None:
        print(resp.choices[0].delta.content, end='', flush=True)
```

### Agent and Tool-Calling Recipes
Agent demos configure stop sequences (e.g., observation markers) and multi-turn tool response injection [examples/infer/demo_agent.py:1-114]():

```python
# Programmatic pattern from examples/infer/demo_agent.py
stop = [engine.template.agent_template.keyword.observation]
request_config = RequestConfig(max_tokens=512, temperature=0, stop=stop)
resp_list = engine.infer([infer_request], request_config)
```

### Architectural Mapping: Inference and Client Execution

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        U["Batch / Stream Inference Script"]
        V["Agent Tool-Calling Script"]
        W["Deployment Client Script"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        E1["swift.infer_engine.TransformersEngine"]
        E2["swift.infer_engine.VllmEngine"]
        E3["swift.infer_client.InferClient"]
        R["swift.plugin.InferRequest"]
        C["swift.plugin.RequestConfig"]
    end

    U -->|"Constructs"| R
    U -->|"Configures"| C
    U -->|"Executes on"| E1
    V -->|"Executes on"| E2
    W -->|"Connects via"| E3
```

*Sources: `examples/infer/demo.py`, `examples/infer/demo_agent.py`, `examples/deploy/client/mllm/swift_client.py`*

---

## 4. Megatron-Core and Advanced Model Recipes

Recipes under `examples/megatron/` and `examples/models/` target large-scale distributed training using Megatron-Core (`mcore`), covering tensor parallelism, pipeline parallelism, expert parallelism (`--expert_model_parallel_size`), sequence parallelism (`--sequence_parallel`), and multi-token prediction (`--mtp_num_layers`) [examples/models/qwen3_5/mcore.sh:1-70](), [examples/models/qwen3_next/mcore.sh:1-58](), [examples/models/qwen3_next/mtp.sh:1-55]().

### Megatron Fine-Tuning Recipe Example
The following script configures MoE parameter-efficient fine-tuning with expert parallelism on 4 GPUs [examples/models/qwen3_5/mcore.sh:1-70]():

```bash
# Example snippet from examples/models/qwen3_5/mcore.sh
PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True' \
NPROC_PER_NODE=4 \
megatron sft \
    --model Qwen/Qwen3.5-35B-A3B \
    --dataset 'AI-ModelScope/alpaca-gpt4-data-zh#500' \
    --tuner_type lora \
    --lora_rank 8 \
    --lora_alpha 32 \
    --target_modules all-linear \
    --expert_model_parallel_size 4 \
    --moe_permute_fusion true \
    --moe_grouped_gemm true \
    --sequence_parallel true \
    --attention_backend flash \
    --output_dir megatron_output/Qwen3.5-35B-A3B
```

---

## 5. How to Adapt a Recipe

To adapt an existing example script to custom hardware or datasets, modify the following parameters:

1.  **Hardware Topology (`NPROC_PER_NODE`, `CUDA_VISIBLE_DEVICES`)**: Adjust the process count and visible device IDs to match available cluster nodes.
2.  **Model Identifier (`--model`)**: Replace model paths with local model directories or Hub identifiers.
3.  **Dataset Specification (`--dataset`)**: Provide custom local datasets or Hugging Face repository strings with optional slice limits (e.g., `'dataset_name#1000'`).
4.  **Memory Optimization Flags**: Toggle activation recomputation (`--recompute_granularity full`), sequence parallelism (`--sequence_parallel true`), or DeepSpeed stages (`--deepspeed zero3`) based on GPU memory constraints.

*Sources: `examples/train/multimodal/omni/sft.sh`, `examples/models/qwen3_5/mcore.sh`*

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/cli/main.py](swift/cli/main.py)
- [swift/utils/__init__.py](swift/utils/__init__.py)
- [swift/utils/torch_utils.py](swift/utils/torch_utils.py)
- [swift/utils/utils.py](swift/utils/utils.py)
- [tests/utils/test_cli_config_args.py](tests/utils/test_cli_config_args.py)

</details>



This page provides an introductory overview of the four core modules that underpin every execution path in ms-swift: the **CLI dispatcher** (`swift/cli/main.py`), the **Python API surface** (`swift/`), the **argument dataclasses** (`swift/arguments/`), and the **utility helpers** (`swift/utils/`). 

As a parent page, this document summarizes how these core components interact at a high level. For comprehensive technical details, consult the respective child pages:
- For CLI commands, `ROUTE_MAPPING`, torchrun integration, and YAML configuration loading, see [Command Line Interface](#2.1).
- For public Python API entry points, model/template loaders, datasets, and execution scripts, see [Python API](#2.2).
- For argument class references and YAML inheritance, see [Arguments and Configuration](#2.3).
- For shared utility functions, logging, and device management, see [Utilities and Device Management](#2.4).

Sources: [swift/cli/main.py:14-106](), [swift/utils/__init__.py:1-104]()

---

## Core Modules Overview

The ms-swift core framework bridges user intents (expressed via CLI commands, Python scripts, or YAML configurations) to underlying training, inference, and evaluation backends.

| Module Group | Primary Code Entities | Role | Child Page |
|---|---|---|---|
| CLI Dispatcher | `cli_main`, `ROUTE_MAPPING`, `parse_yaml_args`, `get_torchrun_args` [swift/cli/main.py:14-83]() | Routes commands, parses YAML configs, sets up torchrun [swift/cli/main.py:86-103]() | [Command Line Interface](#2.1) |
| Python API | `get_model_processor`, `get_template`, `load_dataset`, `Seq2SeqTrainer` | Programmatic entry points for model processing and training [swift/utils/__init__.py:6-43]() | [Python API](#2.2) |
| Argument Dataclasses | `HfArgumentParser`, `parse_args`, `parse_args_from_dict` [swift/utils/utils.py:182-198]() | Type-safely converts string arguments or dicts into dataclasses | [Arguments and Configuration](#2.3) |
| Utilities & Device Management | `seed_everything`, `get_device`, `set_device`, `synchronize`, `safe_ddp_context` [swift/utils/torch_utils.py:65-117]() | Hardware abstraction, multi-rank synchronization, environment setup [swift/utils/__init__.py:25-30]() | [Utilities and Device Management](#2.4) |

**Diagram: Natural-to-Code Entity Mapping for Core Framework**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLICommand["CLI Command Execution\n(swift sft config.yaml)"]
        PythonScript["Python Script API\n(get_model_processor, Seq2SeqTrainer)"]
        DeviceMgmt["Device & DDP Synchronization\n(CUDA/NPU, Distributed Barriers)"]
    end

    subgraph "CodeEntitySpace"
        cli_main["cli_main()\nswift/cli/main.py:86"]
        ROUTE_MAPPING["ROUTE_MAPPING\nswift/cli/main.py:14"]
        parse_yaml_args["parse_yaml_args()\nswift/cli/main.py:38"]
        parse_args["parse_args()\nswift/utils/utils.py:182"]
        get_device["get_device()\nswift/utils/torch_utils.py:123"]
        safe_ddp_context["safe_ddp_context()\nswift/utils/torch_utils.py:95"]
    end

    CLICommand -->|"dispatches"| cli_main
    cli_main --> ROUTE_MAPPING
    cli_main --> parse_yaml_args
    parse_yaml_args --> parse_args
    PythonScript --> parse_args
    DeviceMgmt --> get_device
    DeviceMgmt --> safe_ddp_context
```

Sources: [swift/cli/main.py:14-83](), [swift/cli/main.py:86-103](), [swift/utils/utils.py:182-198](), [swift/utils/torch_utils.py:65-123]()

---

## 2.1 Command Line Interface

The command-line interface acts as the primary user-facing entry point for ms-swift. It relies on `cli_main()` defined in `swift/cli/main.py` [swift/cli/main.py:86](), which uses the `ROUTE_MAPPING` dispatch table to route commands like `sft`, `pt`, `infer`, `deploy`, and `rlhf` to their respective module handlers [swift/cli/main.py:14-27]().

It also integrates natively with `torch.distributed.run` via `use_torchrun()` and `get_torchrun_args()` when cluster environment variables such as `NPROC_PER_NODE` or `NNODES` are present [swift/cli/main.py:30-83](). YAML or JSON configuration files passed as arguments are expanded in-place via `parse_yaml_args()` [swift/cli/main.py:38-72]().

For detailed documentation on all CLI commands, routing logic, and configuration files, see [Command Line Interface](#2.1).

Sources: [swift/cli/main.py:14-106]()

---

## 2.2 Python API

The Python API provides programmatic access to ms-swift core functionalities for use in custom training scripts, evaluation pipelines, and Jupyter notebooks. It exposes core functions for loading processors, building message templates, loading and preprocessing datasets, and managing sequence-to-sequence training loops [swift/utils/__init__.py:6-36]().

For details on public function signatures, inference engines (`TransformersEngine`), request configs (`InferRequest`), and typical end-to-end script patterns, see [Python API](#2.2).

Sources: [swift/utils/__init__.py:6-36]()

---

## 2.3 Arguments and Configuration

ms-swift structures configuration using Python dataclasses managed via Hugging Face's `HfArgumentParser` wrapper [swift/utils/utils.py:182-198](). Functions like `parse_args()` and `parse_args_from_dict()` parse raw command-line arguments or dictionary structures into strongly-typed dataclasses [swift/utils/utils.py:182-198](). 

The argument hierarchy covers models, datasets, templates, generation, quantization, training, tuners, and RLHF. For full reference documentation on each argument class, YAML config syntax, and inheritance rules, see [Arguments and Configuration](#2.3).

Sources: [swift/utils/utils.py:182-198]()

---

## 2.4 Utilities and Device Management

The `swift/utils` module collection supplies critical infrastructure helpers spanning hardware device detection, random seed setting, subprocess execution, logging, tensorboard utilities, and distributed process group initialization [swift/utils/__init__.py:1-43]().

Key utilities include `seed_everything()` [swift/utils/utils.py:123](), `parse_args()` [swift/utils/utils.py:182](), `get_device()` [swift/utils/torch_utils.py:123](), `synchronize()` [swift/utils/torch_utils.py:65](), and `safe_ddp_context()` [swift/utils/torch_utils.py:95](). For complete documentation on all utility modules and helper functions, see [Utilities and Device Management](#2.4).

**Diagram: Utility and Device Control Flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DeviceInit["Initialize Device & Seed\n(seed_everything, set_device)"]
        MultiRankSync["Distributed Rank Synchronization\n(safe_ddp_context, synchronize)"]
        ArgParsing["Parse CLI or Dict Arguments\n(parse_args, parse_args_from_dict)"]
    end

    subgraph "CodeEntitySpace"
        seed_everything["seed_everything()\nswift/utils/utils.py:123"]
        set_device["set_device()\nswift/utils/torch_utils.py:169"]
        synchronize["synchronize()\nswift/utils/torch_utils.py:65"]
        safe_ddp_context["safe_ddp_context()\nswift/utils/torch_utils.py:95"]
        parse_args["parse_args()\nswift/utils/utils.py:182"]
        parse_args_from_dict["parse_args_from_dict()\nswift/utils/utils.py:194"]
    end

    DeviceInit --> seed_everything
    DeviceInit --> set_device
    MultiRankSync --> synchronize
    MultiRankSync --> safe_ddp_context
    ArgParsing --> parse_args
    ArgParsing --> parse_args_from_dict
```

Sources: [swift/utils/utils.py:123-198](), [swift/utils/torch_utils.py:65-169]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Ray.md](docs/source/Instruction/Ray.md)
- [docs/source_en/Instruction/Ray.md](docs/source_en/Instruction/Ray.md)
- [swift/arguments/sampling_args.py](swift/arguments/sampling_args.py)
- [swift/cli/main.py](swift/cli/main.py)
- [swift/cli/sample.py](swift/cli/sample.py)
- [swift/cli/sft.py](swift/cli/sft.py)
- [swift/pipelines/sampling/base.py](swift/pipelines/sampling/base.py)
- [swift/pipelines/sampling/distill_sampler.py](swift/pipelines/sampling/distill_sampler.py)
- [swift/pipelines/sampling/utils.py](swift/pipelines/sampling/utils.py)
- [swift/pipelines/sampling/vanilla_sampler.py](swift/pipelines/sampling/vanilla_sampler.py)
- [swift/ray/__init__.py](swift/ray/__init__.py)
- [tests/general/test_sampler_engine_kwargs.py](tests/general/test_sampler_engine_kwargs.py)
- [tests/utils/test_cli_config_args.py](tests/utils/test_cli_config_args.py)

</details>



## Purpose and Scope

This document provides a technical reference for the Command Line Interface (CLI) of the `ms-swift` framework. It details the dispatch mechanism in `swift/cli/main.py`, the mapping of top-level commands to their implementation modules, configuration loading via YAML or JSON files, and integration with distributed training backends like `torchrun`.

The CLI serves as the primary entry point for the framework's core capabilities, including Supervised Fine-Tuning (`swift sft`), Pre-training (`swift pt`), Reinforcement Learning from Human Feedback (`swift rlhf`), inference (`swift infer`), deployment (`swift deploy`), and evaluation (`swift eval`).

Sources: [swift/cli/main.py:1-27](), [swift/cli/sft.py:1-20]()

---

## Dispatch Mechanism and Route Mapping

The `ms-swift` CLI uses a centralized dispatch table called `ROUTE_MAPPING` defined in `swift/cli/main.py` [swift/cli/main.py:14-27](). When a user executes a command such as `swift sft`, `cli_main()` parses the arguments, normalizes the method name, looks up the corresponding internal module in `ROUTE_MAPPING`, and executes it via a subprocess [swift/cli/main.py:86-103]().

### ROUTE_MAPPING Table

The following table maps top-level CLI commands to their internal Python modules:

| CLI Command | Internal Module Path | Purpose |
|:---|:---|:---|
| `pt` | `swift.cli.pt` | Pre-training |
| `sft` | `swift.cli.sft` | Supervised Fine-Tuning |
| `rlhf` | `swift.cli.rlhf` | Reinforcement Learning (DPO, GRPO, KTO, etc.) |
| `infer` | `swift.cli.infer` | Interactive Inference |
| `deploy` | `swift.cli.deploy` | OpenAI-compatible API Server |
| `eval` | `swift.cli.eval` | Model Evaluation |
| `export` | `swift.cli.export` | Model Merging and Quantization |
| `app` | `swift.cli.app` | Gradio-based Interactive App |
| `web-ui` | `swift.cli.web_ui` | Full-featured Web Interface |
| `rollout` | `swift.cli.rollout` | RLHF Rollout/Generation Server |
| `sample` | `swift.cli.sample` | Dataset Sampling and Distillation |
| `merge-lora`| `swift.cli.merge_lora` | Static LoRA weight merging |

Sources: [swift/cli/main.py:14-27]()

### Data Flow: CLI to Module Execution

The `cli_main()` function handles the lifecycle of a command, from parsing configuration files to determining if a distributed backend is required [swift/cli/main.py:86-103]().

```mermaid
graph TD
    User["UserCommand: 'swift sft --model ...'"] --> Main["swift/cli/main.py:cli_main()"]
    Main --> Route["ROUTE_MAPPING Lookup"]
    Route --> Config["parse_yaml_args(): Parse YAML/JSON Config"]
    Config --> Dist["use_torchrun(): Check Env Vars"]
    
    subgraph "ExecutionBranch"
        Single["subprocess.run(['python', 'swift/cli/sft.py', ...])"]
        Multi["subprocess.run(['python', '-m', 'torch.distributed.run', ..., 'swift/cli/sft.py', ...])"]
    end
    
    Dist -- "No Env Vars" --> Single
    Dist -- "NPROC_PER_NODE/NNODES set" --> Multi
```
Sources: [swift/cli/main.py:30-103]()

---

## Configuration Loading via YAML and JSON

The CLI supports loading arguments directly from configuration files. If the first argument provided to a sub-command ends in `.yaml`, `.yml`, or `.json`, `parse_yaml_args()` intercepts and processes it [swift/cli/main.py:38-47]().

### Implementation Details
- **File Parsing**: Uses `yaml.safe_load` for YAML files and `json.load` for JSON files [swift/cli/main.py:42-47]().
- **Environment Injection**: The `ENV` key within the configuration file can set environment variables before argument parsing [swift/cli/main.py:53-59]().
- **Argument Rewriting**: Dictionary keys are converted into `--key` command-line flags. Lists (such as float lists or int lists) are flattened into space-separated string arguments, and nested dictionaries are serialized into JSON strings so that the launcher constructs a valid command line [swift/cli/main.py:61-71](), [tests/utils/test_cli_config_args.py:8-58]().
- **Config Persistence**: The path to the loaded configuration file is stored in `os.environ['SWIFT_CONFIG_FILE']` [swift/cli/main.py:51]().

Sources: [swift/cli/main.py:38-71](), [tests/utils/test_cli_config_args.py:8-58]()

---

## Torchrun and Distributed Integration

The CLI automatically detects whether distributed execution via `torchrun` is required by inspecting environment variables [swift/cli/main.py:30-35]().

### Environment Variable Detection
The function `use_torchrun()` returns `True` if either `NPROC_PER_NODE` or `NNODES` is present in the environment [swift/cli/main.py:30-35]().

### Argument Mapping
When `torchrun` is enabled, `get_torchrun_args()` maps environment variables to `torch.distributed.run` command flags [swift/cli/main.py:74-83]():

| Environment Variable | torchrun Flag |
|:---|:---|
| `NPROC_PER_NODE` | `--nproc_per_node` |
| `MASTER_PORT` | `--master_port` |
| `NNODES` | `--nnodes` |
| `NODE_RANK` | `--node_rank` |
| `MASTER_ADDR` | `--master_addr` |

### Command Construction
In `cli_main()`, if distributed training is detected and the command is compute-intensive (`pt`, `sft`, `rlhf`, or `infer`), the command string is prepended with `-m torch.distributed.run` and its associated flags [swift/cli/main.py:93-98]().

Sources: [swift/cli/main.py:30-35](), [swift/cli/main.py:74-83](), [swift/cli/main.py:93-98]()

---

## Top-Level Commands Detail

### Training and Alignment
- **`sft` & `pt`**: Primary entry points for Supervised Fine-Tuning and Pre-training. For example, `swift/cli/sft.py` initializes single-device mode or Ray if configured, and invokes `sft_main()` [swift/cli/sft.py:13-20]().
- **`rlhf`**: Unified interface for preference optimization algorithms (DPO, GRPO, KTO, etc.) mapped through `ROUTE_MAPPING` [swift/cli/main.py:22]().
- **`rollout`**: Launches the generation server utilized in online RLHF and GRPO training workflows [swift/cli/main.py:21]().

### Inference and Serving
- **`infer`**: Launches an interactive chat inference session [swift/cli/main.py:17]().
- **`deploy`**: Exposes models via an OpenAI-compatible API server endpoint [swift/cli/main.py:20]().
- **`app`**: Launches the Gradio-based interactive application [swift/cli/main.py:26]().

### Evaluation and Utilities
- **`eval`**: Executes automated evaluation benchmarks [swift/cli/main.py:25]().
- **`export`**: Manages LoRA weight merging and model quantization [swift/cli/main.py:24]().
- **`sample`**: Performs dataset sampling and distillation tasks using samplers such as `VanillaSampler` [swift/cli/main.py:23](), [swift/pipelines/sampling/vanilla_sampler.py:27-31]().

Sources: [swift/cli/main.py:14-27](), [swift/cli/sft.py:13-20](), [swift/pipelines/sampling/vanilla_sampler.py:27-31]()

---

## Code Entity to System Mapping

The following diagrams bridge the gap between CLI command identifiers, module paths, and argument dataclasses.

### Command to Argument Mapping

```mermaid
graph LR
    subgraph "CLICommandSpace"
        SFT["swift sft"]
        RLHF["swift rlhf"]
        INF["swift infer"]
        EXP["swift export"]
        EVAL["swift eval"]
    end

    subgraph "ArgumentClassSpace"
        SFT_ARGS["SftArguments"]
        RLHF_ARGS["RLHFArguments"]
        INF_ARGS["InferArguments"]
        EXP_ARGS["ExportArguments"]
        EVAL_ARGS["EvalArguments"]
    end

    SFT --> SFT_ARGS
    RLHF --> RLHF_ARGS
    INF --> INF_ARGS
    EXP --> EXP_ARGS
    EVAL --> EVAL_ARGS
```
Sources: [swift/cli/main.py:14-27]()

### Execution Logic Flow

```mermaid
classDiagram
    class cli_main {
        +ROUTE_MAPPING: Dict
        +parse_yaml_args(argv)
        +get_torchrun_args()
        +cli_main()
    }
    class VanillaSampler {
        +infer_engine
        +generate(data)
    }
    class DistillSampler {
        +infer_engine
        +generate(data)
    }

    cli_main ..> VanillaSampler : "dispatches sample"
    VanillaSampler <|-- DistillSampler : "inherits"
```
Sources: [swift/cli/main.py:86-103](), [swift/pipelines/sampling/vanilla_sampler.py:27-31](), [swift/pipelines/sampling/distill_sampler.py:70-75]()

---

## Summary of CLI Execution Flow

| Step | Action | Code Reference |
|:---|:---|:---|
| 1 | Capture `sys.argv` and identify sub-command | [swift/cli/main.py:88-89]() |
| 2 | Locate module origin via `importlib` | [swift/cli/main.py:91]() |
| 3 | Parse configuration file (YAML/JSON) if provided | [swift/cli/main.py:92]() |
| 4 | Check environment for `NPROC_PER_NODE` or `NNODES` | [swift/cli/main.py:30-35]() |
| 5 | Construct `python` or `torch.distributed.run` command | [swift/cli/main.py:95-98]() |
| 6 | Execute via `subprocess.run` | [swift/cli/main.py:100-102]() |

Sources: [swift/cli/main.py:86-103]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/source/GetStarted/SWIFT-installation.md](docs/source/GetStarted/SWIFT-installation.md)
- [docs/source/Megatron-SWIFT/Quick-start.md](docs/source/Megatron-SWIFT/Quick-start.md)
- [docs/source_en/GetStarted/SWIFT-installation.md](docs/source_en/GetStarted/SWIFT-installation.md)
- [docs/source_en/Megatron-SWIFT/Quick-start.md](docs/source_en/Megatron-SWIFT/Quick-start.md)
- [examples/deploy/client/llm/chat/openai_client.py](examples/deploy/client/llm/chat/openai_client.py)
- [examples/deploy/client/llm/chat/swift_client.py](examples/deploy/client/llm/chat/swift_client.py)
- [examples/deploy/client/mllm/openai_client.py](examples/deploy/client/mllm/openai_client.py)
- [examples/deploy/client/mllm/swift_client.py](examples/deploy/client/mllm/swift_client.py)
- [examples/infer/demo.py](examples/infer/demo.py)
- [examples/infer/demo_agent.py](examples/infer/demo_agent.py)
- [examples/infer/demo_mllm.py](examples/infer/demo_mllm.py)
- [examples/train/agent/deepseek_r1.sh](examples/train/agent/deepseek_r1.sh)
- [examples/train/agent/loss_scale/infer_lora.py](examples/train/agent/loss_scale/infer_lora.py)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/install_all.sh](requirements/install_all.sh)
- [swift/trainers/__init__.py](swift/trainers/__init__.py)
- [swift/trainers/seq2seq_trainer.py](swift/trainers/seq2seq_trainer.py)
- [swift/trainers/utils.py](swift/trainers/utils.py)
- [tests/train/test_seq2seq_trainer_ddp.py](tests/train/test_seq2seq_trainer_ddp.py)

</details>



This page documents the public Python API of `ms-swift`: the functions and classes imported directly in Python scripts to perform model loading, dataset preparation, training, and inference. It covers the typical end-to-end patterns shown in the codebase and official test files.

For documentation on the CLI commands that wrap this same logic, see [Command Line Interface](#2.1). For the argument dataclasses that configure these pipelines, see [Arguments and Configuration](#2.3).

---

## Public API Overview

The Python API divides into a training surface and an inference surface. Both are accessible from the top-level `swift` package or its submodules.

| Symbol | Import Path | Role |
|---|---|---|
| `get_model_processor` | `swift` | Load model + tokenizer/processor from ID or path |
| `get_template` | `swift` | Create a `Template` for a model's tokenizer |
| `load_dataset` | `swift` | Download and split datasets |
| `EncodePreprocessor` | `swift` | Apply template encoding to a raw dataset |
| `Seq2SeqTrainer` | `swift.trainers` | HuggingFace-compatible trainer with template support |
| `TransformersEngine` | `swift` | Native Transformers inference engine |
| `InferRequest` | `swift` | Describes a single inference request (messages + media) |
| `RequestConfig` | `swift` | Generation parameters (temperature, max_tokens, etc.) |
| `sft_main` / `SftArguments` | `swift` | High-level SFT entry point |
| `infer_main` / `InferArguments` | `swift` | High-level inference entry point |

Sources: `[swift/pipelines/train/sft.py:54-88]()`, `[swift/trainers/seq2seq_trainer.py:26-38]`, `[swift/infer_engine/transformers_engine.py:50-75]()`

---

## Training API

Title: "Training Data Flow and Code Entities"
```mermaid
flowchart TD
    A["get_model_processor(model_id_or_path)"] -->|"returns"| B["(PreTrainedModel, Processor)"]
    B -->|"processor"| C["get_template(processor, template_type, ...)"]
    C -->|"returns"| D["Template"]
    E["load_dataset(dataset_id_or_path, ...)"] -->|"returns"| F["(train_dataset, val_dataset)"]
    D -->|"template"| G["EncodePreprocessor(template=template)"]
    F -->|"dataset"| G
    G -->|"returns"| H["Encoded HuggingFace Dataset"]
    B -->|"model"| I["Seq2SeqTrainer(model, args, template, ...)"]
    D -->|"template"| I
    H -->|"train_dataset / eval_dataset"| I
    I -->|"trainer.train()"| J["Checkpoint on disk"]
```
Sources: `[swift/pipelines/train/sft.py:54-88]`, `[swift/trainers/seq2seq_trainer.py:26-38]()`

### `get_model_processor`

Loads a model and its tokenizer or processor. It resolves the `model_type`, applies quantization, sets the attention implementation, and attaches model metadata as attributes on the returned model object.

```python
from swift import get_model_processor

model, tokenizer = get_model_processor(
    'Qwen/Qwen2.5-7B-Instruct',
    torch_dtype='bfloat16',
    device_map='auto',
    attn_impl='flash_attn',
)
```

For multimodal models, the `tokenizer` returned is often a full `Processor` (e.g., `Qwen2VLProcessor`).

Sources: `[swift/pipelines/train/sft.py:54-63]()`, `[swift/infer_engine/transformers_engine.py:125-139]()`

---

### `get_template`

Creates a `Template` instance bound to a specific tokenizer/processor.

```python
from swift import get_template

template = get_template(
    tokenizer,
    template_type='qwen',
    max_length=2048,
)
```

The template handles the conversion of chat messages (and multimodal inputs) into the specific prompt format required by the model.

Sources: `[swift/pipelines/train/sft.py:70-79]()`, `[swift/infer_engine/transformers_engine.py:102-102]()`

---

### `load_dataset`

Downloads and splits one or more datasets. Supports built-in IDs, local files, or Hub paths. The `#N` suffix (e.g., `dataset_name#100`) limits the number of samples.

```python
from swift import load_dataset

train_dataset, val_dataset = load_dataset(
    ['DAMO_NLP/jd#1000'],
    split_dataset_ratio=0.1,
)
```

Sources: `[swift/pipelines/train/sft.py:84-88]()`

---

### `EncodePreprocessor`

Encodes raw dataset rows into token IDs and labels using a `Template`.

```python
from swift import EncodePreprocessor

# Encodes the dataset using the provided template
train_dataset = EncodePreprocessor(template=template)(train_dataset)
```

Sources: `[swift/pipelines/train/sft.py:7-8]()`, `[swift/pipelines/train/sft.py:111-111]()`

---

### `Seq2SeqTrainer`

ms-swift's extension of HuggingFace's `Trainer`. It accepts a `template` parameter and handles template-aware data collation and loss computation.

```python
from swift.trainers import Seq2SeqTrainer
from transformers import Seq2SeqTrainingArguments

trainer = Seq2SeqTrainer(
    model=model,
    args=Seq2SeqTrainingArguments(output_dir='output', ...),
    template=template,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
)
trainer.train()
```

Sources: `[swift/trainers/__init__.py:23-23]()`, `[swift/trainers/seq2seq_trainer.py:26-38]()`

---

## Inference API

Title: "Inference Engine Interaction"
```mermaid
flowchart TD
    subgraph Initialization
        A1["TransformersEngine(model, template=None, adapters=[...])"]
        A2["TransformersEngine(model_nn_module, template=template)"]
    end
    A1 --> B["TransformersEngine instance"]
    A2 --> B
    C["InferRequest(messages=[...])"] --> D["engine.infer(infer_requests, request_config)"]
    E["RequestConfig(max_tokens, temperature, ...)"] --> D
    B --> D
    D -->|"returns"| F["List[ChatCompletionResponse]"]
```
Sources: `[swift/infer_engine/transformers_engine.py:50-123]`, `[swift/infer_engine/transformers_engine.py:164-166]()`

### `TransformersEngine`

The primary inference engine for Transformers models. It can be initialized with a model ID (which it loads internally) or an existing model/template pair. It supports loading multiple LoRA adapters via the `adapters` argument.

```python
from swift import TransformersEngine

# Load by ID
engine = TransformersEngine('Qwen/Qwen2.5-7B-Instruct')

# Load with adapters
engine = TransformersEngine('base_model_id', adapters=['path/to/lora'])
```

Sources: `[swift/infer_engine/transformers_engine.py:50-123]()`, `[swift/infer_engine/transformers_engine.py:125-139]()`

---

### `InferRequest` and `RequestConfig`

`InferRequest` encapsulates the input (messages, images, videos), while `RequestConfig` controls generation hyperparameters.

```python
from swift import InferRequest, RequestConfig

request = InferRequest(messages=[{'role': 'user', 'content': 'Hello!'}])
config = RequestConfig(max_tokens=128, temperature=0)

resp = engine.infer([request], request_config=config)
print(resp[0].choices[0].message.content)
```

Sources: `[swift/infer_engine/transformers_engine.py:29-32]()`, `[swift/infer_engine/transformers_engine.py:47-48]()`

---

## High-Level Entry Points

ms-swift provides `*_main` functions that accept argument dataclasses. These are useful for scripting end-to-end workflows in a single Python process.

```python
from swift import sft_main, SftArguments, infer_main, InferArguments

# Run SFT
output = sft_main(SftArguments(
    model='Qwen/Qwen2.5-0.5B',
    dataset=['DAMO_NLP/jd#100'],
    output_dir='output'
))

# Run Inference on the result
infer_main(InferArguments(
    model=output['last_model_checkpoint'],
    val_dataset_sample=5
))
```

Sources: `[swift/pipelines/train/sft.py:22-26]()`, `[swift/infer_engine/infer_engine.py:1-50]()`

---

## Typical End-to-End Pattern

The typical script pattern combines model loading, dataset preparation, and training into a single flow.

```python
from swift import get_model_processor, get_template, load_dataset, EncodePreprocessor
from swift.trainers import Seq2SeqTrainer
from transformers import Seq2SeqTrainingArguments

# 1. Model & Template
model, processor = get_model_processor('Qwen/Qwen2.5-0.5B')
template = get_template(processor)

# 2. Data
train_ds, val_ds = load_dataset(['DAMO_NLP/jd#100'])
preprocessor = EncodePreprocessor(template=template)
train_ds = preprocessor(train_ds)
val_ds = preprocessor(val_ds)

# 3. Train
trainer = Seq2SeqTrainer(
    model=model,
    template=template,
    train_dataset=train_ds,
    eval_dataset=val_ds,
    args=Seq2SeqTrainingArguments(output_dir='output', num_train_epochs=1)
)
trainer.train()
```

Sources: `[swift/pipelines/train/sft.py:54-126]()`, `[swift/trainers/seq2seq_trainer.py:26-38]()`

---

# Page: Arguments and Configuration

# Arguments and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Command-line-parameters.md](docs/source/Instruction/Command-line-parameters.md)
- [docs/source_en/Instruction/Command-line-parameters.md](docs/source_en/Instruction/Command-line-parameters.md)
- [swift/arguments/base_args/base_args.py](swift/arguments/base_args/base_args.py)
- [swift/arguments/base_args/template_args.py](swift/arguments/base_args/template_args.py)
- [swift/arguments/sft_args.py](swift/arguments/sft_args.py)
- [swift/loss_scale/agent.py](swift/loss_scale/agent.py)
- [swift/loss_scale/base.py](swift/loss_scale/base.py)
- [swift/loss_scale/config/ignore_think_prefix.json](swift/loss_scale/config/ignore_think_prefix.json)
- [swift/loss_scale/mapping.py](swift/loss_scale/mapping.py)
- [swift/loss_scale/other.py](swift/loss_scale/other.py)
- [swift/trainers/arguments.py](swift/trainers/arguments.py)
- [swift/trainers/mixin.py](swift/trainers/mixin.py)
- [swift/ui/llm_grpo/runtime.py](swift/ui/llm_grpo/runtime.py)
- [swift/ui/llm_rlhf/runtime.py](swift/ui/llm_rlhf/runtime.py)
- [swift/ui/llm_train/utils.py](swift/ui/llm_train/utils.py)
- [tests/loss_scale/test_ignore_think_prefix.py](tests/loss_scale/test_ignore_think_prefix.py)
- [tests/models/test_olmo3.py](tests/models/test_olmo3.py)
- [tests/test_align/test_decision_thx02_align.py](tests/test_align/test_decision_thx02_align.py)

</details>



This page provides a comprehensive reference for all configuration and argument classes in `ms-swift`. It covers argument categorization, inheritance relationships, atomic and integrated argument dataclasses (`BaseArguments`, `ModelArguments`, `DataArguments`, `TemplateArguments`, `GenerationArguments`, `QuantizationArguments`, `TunerArguments`, `TrainingArguments`, and `RLHFArguments`), and the YAML configuration syntax and resolution precedence.

For CLI execution consuming these arguments, see [Command Line Interface](#2.1). For Python API surface usage, see [Python API](#2.2).

---

## 1. Overview and Argument Taxonomy

`ms-swift` uses Python dataclasses to manage parameters across training, inference, evaluation, quantization, and deployment. Arguments are categorized into **atomic** dataclasses (representing single subsystems) and a root **`BaseArguments`** class. Each CLI entry point or pipeline runner consumes an **integrated** argument class that inherits from `BaseArguments` and relevant atomic classes.

**Argument Class Taxonomy Diagram:**

```mermaid
flowchart TD
  subgraph "Atomic Argument Dataclasses"
    MA["ModelArguments"]
    DA["DataArguments"]
    TA["TemplateArguments"]
    GA["GenerationArguments"]
    QA["QuantizationArguments"]
    TuA["TunerArguments"]
  end

  subgraph "Base Layer"
    BA["BaseArguments"]
  end

  subgraph "Integrated Argument Classes swift/arguments/"
    SA["SftArguments"]
    IA["InferArguments"]
    RA["RLHFArguments"]
    ExA["ExportArguments"]
    EvalA["EvalArguments"]
    DepA["DeployArguments"]
  end

  subgraph "Trainer Arguments swift/trainers/arguments.py"
    TAM["TrainArgumentsMixin"]
    TrA["TrainingArguments"]
    S2SA["Seq2SeqTrainingArguments"]
    HfTA["HfTrainingArguments"]
  end

  BA --> SA
  MA --> SA
  DA --> SA
  TA --> SA
  TuA --> SA

  SA --> RA
  
  BA --> IA
  MA --> IA
  DA --> IA
  TA --> IA
  GA --> IA

  BA --> ExA
  MA --> ExA

  BA --> DepA
  IA --> DepA

  TAM --> TrA
  HfTA --> TrA

  TAM --> S2SA
```

*Sources: [swift/arguments/base_args/base_args.py:75-81](), [swift/arguments/sft_args.py:125-133](), [swift/trainers/arguments.py:18-123]() scipy*

---

## 2. Argument Loading and Resolution Precedence

When an integrated argument class (such as `SftArguments` or `InferArguments`) is instantiated, parameters are loaded and merged following strict precedence (later sources override earlier ones):

1. **Dataclass Field Defaults**: Hardcoded default values defined in the argument dataclasses.
2. **YAML Configuration File (`--config`)**: Settings defined in the YAML file passed via the command line.
3. **Checkpoint `args.json`**: Parameters loaded automatically from saved checkpoints or adapter directories when `--load_args` is active (`True` for inference/export, `False` for training by default).
4. **Explicit CLI Flags / Constructor Kwargs**: Direct command-line arguments or python keyword arguments passed during invocation.

**Argument Resolution Flow:**

```mermaid
flowchart LR
  defaults["Dataclass Defaults"] --> yaml["--config YAML File"]
  yaml --> argsjson["args.json from Checkpoint\n(when load_args=True)"]
  argsjson --> cli["Explicit CLI Flags /\nPython Kwargs"]
  cli --> final["Final Resolved Arguments"]
```

*Sources: [docs/source_en/Instruction/Command-line-parameters.md:26-27](), [swift/arguments/base_args/base_args.py:101-106]()*

---

## 3. Base and Atomic Argument Reference

### 3.1 Base Arguments (`BaseArguments`)
Defined in [swift/arguments/base_args/base_args.py:75-124](), `BaseArguments` is inherited by all integrated pipelines and aggregates core execution settings, plugin loaders, random seeds, and distributed configurations.

| Argument | Type | Default | Description |
|---|---|---|---|
| `tuner_backend` | `Literal['peft', 'unsloth']` | `'peft'` | Backend engine for parameter-efficient fine-tuning [swift/arguments/base_args/base_args.py:125-125](). |
| `tuner_type` | `str` | `'lora'` | Type of tuner applied (e.g., `'lora'`, `'full'`, `'adalora'`, `'vera'`, `'boft'`, `'reft'`) [swift/arguments/base_args/base_args.py:84-86](). |
| `adapters` | `List[str]` | `[]` | List of adapter IDs or paths. Loads incremental adapter weights only, without optimizer states [swift/arguments/base_args/base_args.py:87-89](). |
| `external_plugins` | `List[str]` | `[]` | External `plugin.py` files to import for custom model, template, dataset, or reward function registration [swift/arguments/base_args/base_args.py:90-91](). |
| `seed` | `int` | `42` | Global random seed for reproducibility (independent of `data_seed`) [swift/arguments/base_args/base_args.py:96-97](). |
| `model_kwargs` | `Optional[str]` | `None` | JSON string or env-var overrides for model-specific extra arguments (e.g. `fps_max_frames`) [swift/arguments/base_args/base_args.py:98-100](). |
| `load_args` | `bool` | `True/False` | Controls loading `args.json` when resuming or loading adapters (`True` for inference/export, `False` for training) [swift/arguments/base_args/base_args.py:101-104](). |
| `use_hf` | `bool` | `False` | Whether to use Hugging Face Hub instead of ModelScope for downloads/uploads [swift/arguments/base_args/base_args.py:115-116](). |
| `ddp_backend` | `Optional[str]` | `None` | Distributed backend (`"nccl"`, `"gloo"`, `"mpi"`, `"ccl"`, `"hccl"`, `"cncl"`, `"mccl"`) [swift/arguments/base_args/base_args.py:118-120](). |

*Sources: [swift/arguments/base_args/base_args.py:75-125](), [docs/source_en/Instruction/Command-line-parameters.md:11-33]()*

### 3.2 Model Arguments (`ModelArguments`)
Configures model weights, task type, data types, attention implementations, and hardware placement.

| Argument | Type | Default | Description |
|---|---|---|---|
| `model` | `str` | `None` | Model ID (ModelScope/HuggingFace) or local directory path [docs/source_en/Instruction/Command-line-parameters.md:36-36](). |
| `model_type` | `str` | `None` | Architecture group identifier unifying model loading and template configuration [docs/source_en/Instruction/Command-line-parameters.md:37-37](). |
| `task_type` | `str` | `'causal_lm'` | Task category: `'causal_lm'`, `'seq_cls'`, `'embedding'`, `'reranker'`, or `'generative_reranker'` [docs/source_en/Instruction/Command-line-parameters.md:41-41](). |
| `torch_dtype` | `str` | `None` | Weight data type (`'float16'`, `'bfloat16'`, `'float32'`) [docs/source_en/Instruction/Command-line-parameters.md:42-42](). |
| `attn_impl` | `str` | `None` | Attention mechanism (`'sdpa'`, `'eager'`, `'flash_attn'`, `'flash_attention_2'`, etc.) [docs/source_en/Instruction/Command-line-parameters.md:43-43](). |
| `device_map` | `str/dict` | `None` | Strategy or mapping for model placement across devices (`'auto'`, `'cpu'`, etc.) [docs/source_en/Instruction/Command-line-parameters.md:54-54](). |
| `rope_scaling` | `str/dict` | `None` | RoPE scaling configuration (string like `'linear'`, `'yarn'`, or JSON dictionary) [docs/source_en/Instruction/Command-line-parameters.md:52-52](). |

*Sources: [docs/source_en/Instruction/Command-line-parameters.md:35-58]()*

### 3.3 Data Arguments (`DataArguments`)
Manages dataset paths, subset selection, streaming, preprocessing concurrency, and cached dataset bindings.

| Argument | Type | Default | Description |
|---|---|---|---|
| `dataset` | `List[str]` | `[]` | List of training datasets formatted as `dataset_id_or_path:subset#count` [docs/source_en/Instruction/Command-line-parameters.md:61-61](). |
| `val_dataset` | `List[str]` | `[]` | List of validation datasets [docs/source_en/Instruction/Command-line-parameters.md:64-64](). |
| `split_dataset_ratio` | `float` | `0.0` | Proportion of training set to split off as validation if `val_dataset` is empty [docs/source_en/Instruction/Command-line-parameters.md:70-70](). |
| `cached_dataset` | `List[str]` | `[]` | Pre-tokenized dataset directory paths generated via `swift export --to_cached_dataset true` [docs/source_en/Instruction/Command-line-parameters.md:65-65](). |
| `dataset_num_proc` | `int` | `1` | Number of worker processes used during dataset preprocessing and mapping. |
| `streaming` | `bool` | `False` | Enables streaming mode for large datasets without full local download. |

*Sources: [docs/source_en/Instruction/Command-line-parameters.md:60-70]()*

### 3.4 Template Arguments (`TemplateArguments`)
Controlled via [swift/arguments/base_args/template_args.py:13-100](), these parameters dictate chat formatting, token truncation, loss scaling weights, sequence packing, and multimodal/agent structures.

| Argument | Type | Default | Description |
|---|---|---|---|
| `template` | `Optional[str]` | `None` | Dialogue template identifier (auto-selected from model type if `None`) [swift/arguments/base_args/template_args.py:20-21](). |
| `max_length` | `Optional[int]` | `None` | Maximum token length per sample before truncation [swift/arguments/base_args/template_args.py:28-31](). |
| `truncation_strategy` | `Literal` | `'delete'` | Strategy for over-length samples: `'delete'`, `'left'`, `'right'`, or `'split'` [swift/arguments/base_args/template_args.py:32-34](). |
| `padding_free` | `bool` | `False` | Flattens batch sequences to bypass padding (requires Flash Attention and `transformers>=4.44`) [swift/arguments/base_args/template_args.py:60-62](). |
| `packing` | `bool` | `False` | Packs multiple short sequences together up to `max_length` to maximize training throughput. |
| `loss_scale` | `str` | `'default'` | Token loss weighting configuration (e.g., `'default'`, `'last_round'`, `'all'`, or combined strategies like `'last_round+ignore_empty_think'`) [swift/arguments/base_args/template_args.py:65-79](). |
| `sequence_parallel_size` | `int` | `1` | Sequence parallelism degree across devices for CPT, SFT, DPO, and GRPO [swift/arguments/base_args/template_args.py:91-92](). |

*Sources: [swift/arguments/base_args/template_args.py:13-92]()*

### Loss Scale Composition
The `loss_scale` string is parsed and dispatched via `swift/loss_scale/mapping.py`. Basic strategies (`default`, `last_round`, `all`) can be chained with modifier plugins using `+` syntax [swift/arguments/base_args/template_args.py:65-79]().

```mermaid
flowchart TD
    LS["loss_scale string (e.g. last_round+ignore_empty_think)"] --> Split["Split by '+'"]
    Split --> Base["Base Strategy: default / last_round / all"]
    Split --> Mod["Modifier Plugins: ignore_empty_think / ignore_think_prefix / react / hermes"]
    Base --> Concat["ConcatLossScale / Composite Weighted Mask"]
    Mod --> Concat
```

*Sources: [swift/arguments/base_args/template_args.py:65-79](), [swift/loss_scale/base.py:12-46](), [swift/loss_scale/mapping.py:7-58]()*

---

## 4. Training Arguments and Mixins

### `TrainArgumentsMixin`
Defined in [swift/trainers/arguments.py:18-123](), `TrainArgumentsMixin` extends HuggingFace's `TrainingArguments` and `Seq2SeqTrainingArguments` with `ms-swift` training extensions, hyperparameter controls, and plugin hooks.

| Argument | Type | Default | Description |
|---|---|---|---|
| `per_device_train_batch_size` | `int` | `1` | Training batch size per device [swift/trainers/arguments.py:22-22](). |
| `gradient_checkpointing` | `bool` | `True` | Enables activation recomputation to reduce memory overhead [swift/trainers/arguments.py:28-30](). |
| `use_liger_kernel` | `bool` | `False` | Enables Liger Kernel optimizations for reduced memory and higher speed [swift/trainers/arguments.py:55-56](). |
| `loss_type` | `Optional[str]` | `None` | Custom loss function selector registered in `loss/mapping.py` [swift/trainers/arguments.py:78-80](). |
| `optimizer` | `Optional[str]` | `None` | Custom optimizer plugin selector (takes precedence over `--optim`) [swift/trainers/arguments.py:77-78](). |
| `resume_only_model` | `bool` | `False` | Restores model weights only from checkpoint, discarding optimizer/scheduler states [swift/trainers/arguments.py:73-76](). |
| `eval_use_evalscope` | `bool` | `False` | Enables EvalScope-based evaluation during training intervals [swift/trainers/arguments.py:90-92](). |

*Sources: [swift/trainers/arguments.py:18-123]*

### Integrated Training Classes (`SftArguments`, `RLHFArguments`)
- **`SftArguments`**: Inherits from `SwanlabArguments`, `TunerArguments`, `BaseArguments`, and `Seq2SeqTrainingArguments` [swift/arguments/sft_args.py:125-133]().
- **`RLHFArguments`**: Extends training arguments with reinforcement learning specific hyperparameters (e.g. GRPO group sizes, rollout temperature, reward weights).

---

## 5. YAML Configuration Syntax and Inheritance

Any combination of arguments can be supplied via YAML configuration files using the `--config <file.yaml>` flag. 

### Example Configuration (`sft_config.yaml`)
```yaml
# sft_config.yaml
model: Qwen/Qwen2.5-7B-Instruct
tuner_type: lora
torch_dtype: bfloat16
dataset:
  - AI-ModelScope/alpaca-gpt4-data-en#2000
val_dataset:
  - AI-ModelScope/alpaca-gpt4-data-en#200
output_dir: output/qwen_sft
per_device_train_batch_size: 2
gradient_accumulation_steps: 8
learning_rate: 1.0e-4
max_length: 2048
padding_free: true
attn_impl: flash_attention_2
```

### Execution Command
```bash
swift sft --config sft_config.yaml --learning_rate 2.0e-5
```
*Note: CLI arguments explicitly passed at invocation (such as `--learning_rate 2.0e-5` above) take highest precedence and override values specified in `sft_config.yaml`.*

*Sources: [docs/source_en/Instruction/Command-line-parameters.md:3-10]()*

---

# Page: Utilities and Device Management

# Utilities and Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/MUSA-support.md](docs/source/BestPractices/MUSA-support.md)
- [docs/source_en/BestPractices/MUSA-support.md](docs/source_en/BestPractices/MUSA-support.md)
- [examples/export/quantize/awq.sh](examples/export/quantize/awq.sh)
- [examples/export/quantize/gptq.sh](examples/export/quantize/gptq.sh)
- [examples/export/quantize/gptq_v2.sh](examples/export/quantize/gptq_v2.sh)
- [examples/export/quantize/mllm/awq.sh](examples/export/quantize/mllm/awq.sh)
- [examples/export/quantize/mllm/gptq.sh](examples/export/quantize/mllm/gptq.sh)
- [examples/export/quantize/moe/awq.sh](examples/export/quantize/moe/awq.sh)
- [requirements/musa.txt](requirements/musa.txt)
- [swift/hub/hub.py](swift/hub/hub.py)
- [swift/utils/__init__.py](swift/utils/__init__.py)
- [swift/utils/env.py](swift/utils/env.py)
- [swift/utils/hub_utils.py](swift/utils/hub_utils.py)
- [swift/utils/logger.py](swift/utils/logger.py)
- [swift/utils/tb_utils.py](swift/utils/tb_utils.py)
- [swift/utils/torch_utils.py](swift/utils/torch_utils.py)
- [swift/utils/utils.py](swift/utils/utils.py)
- [tests/utils/test_hub_utils.py](tests/utils/test_hub_utils.py)
- [tests/utils/test_local_rank.py](tests/utils/test_local_rank.py)
- [tests/utils/test_log_level.py](tests/utils/test_log_level.py)
- [tests/utils/test_tb_utils.py](tests/utils/test_tb_utils.py)

</details>



This document covers the utility systems and device management infrastructure in `ms-swift`. These foundational components provide cross-cutting functionality for device abstraction, distributed training coordination, serialization, environment configuration, hub downloading, logging, and monitoring helpers.

The utilities are organized across the `swift/utils/` package [swift/utils/__init__.py:1-104]() and include:
- **Device Management**: Hardware abstraction for CUDA, NPU (Huawei Ascend), MUSA, and MPS (Apple Silicon).
- **Distributed Training Helpers**: Safe DDP context managers, process group initialization, and synchronization utilities.
- **Environment Detection (`env.py`)**: Distributed rank/world-size queries and training platform detection.
- **General Utilities**: Argument parsing (`parse_args`, `parse_args_from_dict`), JSON handling (`json_parse_to_dict`, `check_json_format`), subprocess execution, seed management (`seed_everything`), and benchmarking.
- **Hub Utilities**: Model snapshot downloading and repository interactions (`safe_snapshot_download`, `git_clone_github`).
- **Logging System**: Hierarchical loggers, context managers, and master-rank filtering (`get_logger`, `logger_context`).
- **TensorBoard Utilities**: Event file reading, smoothing, and metric plotting (`read_tensorboard_file`, `plot_images`).

For training-specific configuration, see [Arguments and Configuration](2.3). For model-specific parameter utilities, see [Model Loading and Registration](3.1).

---

## Device Management System

The device management system provides a unified interface for working with multiple hardware backends. The framework automatically detects available hardware and provides consistent APIs across CUDA GPUs, Huawei NPU (Ascend), Moore Threads MUSA, and Apple MPS devices [swift/utils/torch_utils.py:123-138]().

### Device Detection and Selection

The following diagram maps the high-level device detection logic to the specific functions in `swift/utils/torch_utils.py`.

**Device Detection Logic to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Device Detection Flow"
        GetDevice["get_device(local_rank)"]
        CheckNPU["is_torch_npu_available()"]
        CheckMUSA["is_torch_musa_available()"]
        CheckMPS["is_torch_mps_available()"]
        CheckCUDA["is_torch_cuda_available()"]
        
        NPUDevice["'npu:{local_rank}'"]
        MUSADevice["'musa:{local_rank}'"]
        MPSDevice["'mps:{local_rank}'"]
        CUDADevice["'cuda:{local_rank}'"]
        CPUDevice["'cpu'"]
    end
    
    subgraph "Device Operations"
        SetDevice["set_device(local_rank)"]
        GetCurrent["get_current_device()"]
        GetCount["get_device_count()"]
        EmptyCache["empty_cache()"]
        GCCollect["gc_collect()"]
    end
    
    GetDevice --> CheckNPU
    CheckNPU -->|"True"| NPUDevice
    CheckNPU -->|"False"| CheckMUSA
    CheckMUSA -->|"True"| MUSADevice
    CheckMUSA -->|"False"| CheckMPS
    CheckMPS -->|"True"| MPSDevice
    CheckMPS -->|"False"| CheckCUDA
    CheckCUDA -->|"True"| CUDADevice
    CheckCUDA -->|"False"| CPUDevice
    
    NPUDevice --> SetDevice
    MUSADevice --> SetDevice
    CUDADevice --> SetDevice
    MPSDevice --> SetDevice
    
    SetDevice --> GetCurrent
    GetCurrent --> GetCount
    GetCount --> EmptyCache
    EmptyCache --> GCCollect
```
Sources: [swift/utils/torch_utils.py:123-189]()

#### Core Device Functions

| Function | Purpose | Return Type | File Citation |
|----------|---------|-------------|---------------|
| `get_device(local_rank)` | Returns device string (e.g., `'cuda:0'`, `'npu:1'`) | `str` | [swift/utils/torch_utils.py:123-138]() |
| `get_current_device()` | Returns current active device index or name | `Union[int, str]` | [swift/utils/torch_utils.py:141-152]() |
| `get_torch_device()` | Returns torch device module (`torch.cuda`, `torch.npu`, etc.) | `module` | [swift/utils/torch_utils.py:155-167]() |
| `set_device(local_rank)` | Sets active device for current process | `None` | [swift/utils/torch_utils.py:169-178]() |
| `get_device_count()` | Returns number of available accelerators | `int` | [swift/utils/torch_utils.py:180-189]() |
| `is_torch_rocm()` | Detects AMD ROCm/HIP PyTorch builds | `bool` | [swift/utils/torch_utils.py:191-199]() |
| `get_physical_device_count()` | Returns number of physical accelerators, ignoring visibility masks | `int` | [swift/utils/torch_utils.py:201-204]() |

The device selection logic follows a priority order: NPU → MUSA → MPS → CUDA → CPU [swift/utils/torch_utils.py:123-138](). `get_physical_device_count` provides a robust way to discover the full device set on AMD ROCm/HIP by querying the kfd topology nodes in sysfs [swift/utils/torch_utils.py:201-204]().

Sources: [swift/utils/torch_utils.py:123-204]()

### Time Synchronization

The `time_synchronize()` function provides accurate timing measurements by synchronizing accelerator operations [swift/utils/torch_utils.py:76-79]():

```python
def time_synchronize() -> float:
    synchronize()
    return time.perf_counter()  # second
```

`synchronize()` internally calls `torch.npu.synchronize`, `torch.musa.synchronize`, or `torch.cuda.synchronize` based on hardware availability [swift/utils/torch_utils.py:65-74]().

Sources: [swift/utils/torch_utils.py:65-79]()

---

## Distributed Training Utilities and Process Group Initialization

The distributed training utilities provide safe coordination primitives for multi-process and multi-node training.

### Safe DDP Context Manager

The `safe_ddp_context` context manager ensures safe execution of non-idempotent operations (like downloading models or creating directories) in distributed settings. It uses either distributed barriers or file locks depending on the execution mode [swift/utils/torch_utils.py:95-121]().

**Safe DDP Context Flow**
```mermaid
graph TB
    subgraph "Safe DDP Context Flow"
        Entry["safe_ddp_context(hash_id, use_barrier)"]
        CheckDisable["_DISABLE_USE_BARRIER?"]
        CheckInit["dist.is_initialized()?"]
        
        subgraph "Barrier Mode"
            IsDist["is_dist()?"]
            PreMaster["Wait: !is_master()"]
            PreLocal["Wait: !is_local_master()"]
            Yield["yield"]
            PostMaster["Wait: is_master()"]
            PostLocal["Wait: is_local_master()"]
        end
        
        subgraph "File Lock Mode"
            HashLock["FileLock(hash_id)"]
            YieldLock["yield under lock"]
        end
        
        NoSync["yield (no sync)"]
    end
    
    Entry --> CheckDisable
    CheckDisable -->|"True"| NoSync
    CheckDisable -->|"False"| CheckInit
    
    CheckInit -->|"True"| IsDist
    CheckInit -->|"False + hash_id"| HashLock
    CheckInit -->|"False + no hash_id"| NoSync
    
    IsDist --> PreMaster
    PreMaster --> PreLocal
    PreLocal --> Yield
    Yield --> PostMaster
    PostMaster --> PostLocal
    
    HashLock --> YieldLock
```
Sources: [swift/utils/torch_utils.py:95-121]()

**Key behaviors:**
- **Barrier mode**: Slaves wait before the operation, master waits after, ensuring serialization across the cluster [swift/utils/torch_utils.py:98-111]().
- **File lock mode**: Uses filesystem locks (via `FileLock`) when distributed training is not initialized, using a SHA256 hash of the `hash_id` [swift/utils/torch_utils.py:112-118]().
- **Multi-machine support**: Separate local and global barriers handle scenarios where each machine uses different storage hardware [swift/utils/torch_utils.py:99-106]().

Sources: [swift/utils/torch_utils.py:81-121]()

---

## Environment Helpers (`env.py`)

The `swift/utils/env.py` module provides lightweight functions that read distributed and platform state from environment variables [swift/utils/env.py:1-98]().

**Environment Variable Mapping**
```mermaid
graph LR
    subgraph "Environment Variables"
        RANK_ENV["RANK"]
        LOCAL_RANK_ENV["LOCAL_RANK"]
        WORLD_SIZE_ENV["WORLD_SIZE"]
        LOCAL_WORLD_SIZE_ENV["LOCAL_WORLD_SIZE"]
        NODE_RANK_ENV["NODE_RANK"]
        NNODES_ENV["NNODES"]
    end

    subgraph "swift/utils/env.py Functions"
        get_dist_setting["get_dist_setting()"]
        get_node_setting["get_node_setting()"]
        is_dist["is_dist()"]
        is_master["is_master()"]
        is_local_master["is_local_master()"]
        is_last_rank["is_last_rank()"]
        is_mp["is_mp()"]
        use_hf_hub["use_hf_hub()"]
    end

    RANK_ENV --> get_dist_setting
    LOCAL_RANK_ENV --> get_dist_setting
    WORLD_SIZE_ENV --> get_dist_setting
    LOCAL_WORLD_SIZE_ENV --> get_dist_setting
    NODE_RANK_ENV --> get_node_setting
    NNODES_ENV --> get_node_setting

    get_dist_setting --> is_dist
    get_dist_setting --> is_master
    get_dist_setting --> is_local_master
    get_dist_setting --> is_last_rank
    get_dist_setting --> is_mp
```
Sources: [swift/utils/env.py:12-85]()

### Key `env.py` Functions

| Function | Returns | Description | File Citation |
|----------|---------|-------------|---------------|
| `get_dist_setting()` | `Tuple[int, int, int, int]` | `(rank, local_rank, world_size, local_world_size)` from env vars | [swift/utils/env.py:27-34]() |
| `get_node_setting()` | `Tuple[int, int]` | `(node_rank, nnodes)` from `NODE_RANK` / `NNODES` | [swift/utils/env.py:37-40]() |
| `is_dist()` | `bool` | `True` when both `rank >= 0` and `local_rank >= 0` | [swift/utils/env.py:58-61]() |
| `is_master()` | `bool` | `True` when `rank in {-1, 0}` | [swift/utils/env.py:48-50]() |
| `is_local_master()` | `bool` | `True` when `local_rank in {-1, 0}` | [swift/utils/env.py:43-45]() |
| `is_last_rank()` | `bool` | `True` when `rank` equals `world_size - 1` | [swift/utils/env.py:53-56]() |
| `is_mp()` | `bool` | `True` when model parallelism is active (`n_gpu // local_world_size >= 2`) | [swift/utils/env.py:64-75]() |
| `use_hf_hub()` | `bool` | Reads `USE_HF` env var; defaults to `0` (ModelScope) | [swift/utils/env.py:12-13]() |
| `select_device(device_ids)` | `None` | Sets visible device IDs for CUDA, Ascend NPU, and MUSA | [swift/utils/env.py:87-91]() |

Sources: [swift/utils/env.py:1-98]()

---

## General Utilities and Argument Parsing (`swift/utils/utils.py`)

The `swift/utils/utils.py` file provides core helper functions for argument parsing, JSON repair, seed initialization, and versioning.

### Argument Parsing Helpers
- **`parse_args(class_type, argv)`**: Wraps `HfArgumentParser` and patches type hints via `_patch_get_type_hints()` to correctly handle `Union[dict, str, type(None)]` arguments parsed from the CLI [swift/utils/utils.py:182-191]().
- **`parse_args_from_dict(class_type, args)`**: Parses argument dataclasses directly from a Python dictionary [swift/utils/utils.py:194-197]().

### JSON and Data Formatting Helpers
- **`json_parse_to_dict(value)`**: Converts a JSON string or file path into a dictionary, using `json_repair` to recover robustly from malformed syntax [swift/utils/utils.py:9]().
- **`check_json_format(obj, token_safe)`**: Recursively checks and formats objects for logging/serialization, stripping sensitive keys containing `_token` [swift/utils/utils.py:35-72]().

### Process Execution and Seed Management
- **`subprocess_run(command, ...)`**: Executes system subprocesses while streaming output and raising exceptions on failure [swift/utils/utils.py:16]().
- **`seed_everything(seed, full_determinism)`**: Sets reproducibility seeds across `random`, `numpy`, and `torch`, supporting full deterministic execution modes via Hugging Face transformers [swift/utils/utils.py:123-133]().
- **`add_version_to_work_dir(work_dir)`**: Automatically generates versioned subfolders (e.g., `v0-20260330-120000`) and synchronizes them across distributed ranks using broadcast [swift/utils/utils.py:136-147]().

Sources: [swift/utils/utils.py:1-221]()

---

## Hub Utilities (`swift/utils/hub_utils.py`)

The `swift/utils/hub_utils.py` module manages downloading and cloning artifacts from Hugging Face Hub and ModelScope.

- **`safe_snapshot_download`**: Safely retrieves model snapshots, wrapping download routines with `safe_ddp_context` to avoid race conditions across distributed worker processes. It supports custom ignore patterns, subfolder specifications (`model_id:subfolder`), and local path checking [swift/utils/hub_utils.py:22-114]().
- **`git_clone_github`**: Clones or updates remote GitHub repositories into local cache directories under process-safe barriers [swift/utils/hub_utils.py:117-150]().

Sources: [swift/utils/hub_utils.py:22-150](), [tests/utils/test_hub_utils.py:1-109]()

---

## Logging System (`swift/utils/logger.py`)

The logging infrastructure in `swift/utils/logger.py` provides standardized formatting, rank-aware log redirection, and conditional logging context managers.

- **`get_logger(log_file, log_level, file_mode)`**: Returns a configured logger. On worker processes (`rank > 0`), it automatically silences console output above `ERROR` level to prevent log spam, while worker 0 logs to both console and optional file handlers [swift/utils/logger.py:72-127]().
- **Once and Conditional Methods**: Attached dynamically to loggers (`info_once`, `warning_once`, `info_if`, `warning_if`) to filter redundant logs [swift/utils/logger.py:44-70,123-126]().
- **Context Managers**: `logger_context` and `ms_logger_context` temporarily alter logging levels within code blocks [swift/utils/logger.py:141-155]().

Sources: [swift/utils/logger.py:1-171]()

---

## TensorBoard Utilities (`swift/utils/tb_utils.py`)

The `swift/utils/tb_utils.py` module provides helper routines for reading, smoothing, and rendering TensorBoard event logs [swift/utils/tb_utils.py:1-81]().

- **`read_tensorboard_file(fpath)`**: Extracts scalar metric logs from TensorBoard event files into structured dictionaries [swift/utils/tb_utils.py:10-24]().
- **`tensorboard_smoothing(values, smooth)`**: Applies exponential decay smoothing to metric values [swift/utils/tb_utils.py:27-36]().
- **`plot_images(images_dir, tb_dir, ...)`**: Generates and saves matplotlib plots for tracked scalar metrics, supporting optional smoothed curves [swift/utils/tb_utils.py:39-81]().

Sources: [swift/utils/tb_utils.py:1-81]()

---

# Page: Models and Templates

# Models and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Supported-models-and-datasets.md](docs/source/Instruction/Supported-models-and-datasets.md)
- [docs/source_en/Instruction/Supported-models-and-datasets.md](docs/source_en/Instruction/Supported-models-and-datasets.md)
- [swift/agent_template/mapping.py](swift/agent_template/mapping.py)
- [swift/agent_template/nemotron.py](swift/agent_template/nemotron.py)
- [swift/model/constant.py](swift/model/constant.py)
- [swift/model/model_arch.py](swift/model/model_arch.py)
- [swift/model/models/__init__.py](swift/model/models/__init__.py)
- [swift/model/models/flint.py](swift/model/models/flint.py)
- [swift/model/models/llm.py](swift/model/models/llm.py)
- [swift/model/register.py](swift/model/register.py)
- [swift/template/constant.py](swift/template/constant.py)
- [swift/template/templates/__init__.py](swift/template/templates/__init__.py)
- [swift/template/templates/flint.py](swift/template/templates/flint.py)
- [swift/template/templates/llm.py](swift/template/templates/llm.py)
- [tests/general/test_nemotron_agent_template.py](tests/general/test_nemotron_agent_template.py)
- [tests/test_align/test_template/test_agent.py](tests/test_align/test_template/test_agent.py)
- [tests/test_align/test_template/test_llm.py](tests/test_align/test_template/test_llm.py)
- [tests/test_align/test_template/test_video.py](tests/test_align/test_template/test_video.py)
- [tests/test_align/test_template/test_vision.py](tests/test_align/test_template/test_vision.py)

</details>



This page serves as the parent overview for the model loading, registration, and template subsystems in `ms-swift`. These subsystems form the foundational layer that bridges raw neural network weights and multi-turn conversational data into unified training, inference, and evaluation pipelines.

For detailed technical implementations, see the child pages:
- [Model Loading and Registration](#3.1) — Explains `ModelMeta`, `ModelLoader`, `get_model_processor`, architecture mappings, patchers, and device map/quantization handling.
- [Template System](#3.2) — Documents the `Template` base class, `TemplateMeta`, message encoding, truncation, padding-free/packing options, and loss scaling.
- [Supported Models and Datasets](#3.3) — Catalogs supported model families, `model_type` identifiers, default chat templates, and Megatron support flags.
- [Multimodal Models](#3.4) — Details image, video, and audio handling, vision utilities, environment variables (`MAX_PIXELS`, `FPS_MAX_FRAMES`), and multimodal templates.
- [Agent and Tool-Calling Templates](#3.5) — Covers agent templates in `agent_template_map`, tool prompt formatting, and function-call parsing.

---

## Purpose and Big Picture

Every operation in `ms-swift`—whether supervised fine-tuning (`swift sft`), reinforcement learning (`swift rlhf`), or deployment (`swift deploy`)—relies on two core objects:
1. **Model & Processor**: Loaded via `get_model_processor` using records stored in `MODEL_MAPPING` (`[swift/model/register.py:31-43]()`, `[swift/model/model_meta.py:20-20]()`).
2. **Template**: Instantiated via `get_template` using records stored in `TEMPLATE_MAPPING` (`[swift/template/register.py:16-40]()`).

The subsystems are coupled so that each `ModelMeta` references a default template type, ensuring automatic harmonization between model tokenizers and conversational formatting.

### System Architecture and Code Entity Mapping

The diagram below bridges the high-level operational spaces to the concrete code entities responsible for model resolution and formatting.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["User CLI / Python Script"] -->|"--model_type qwen2"| API["get_model_processor()"]
    end

    subgraph "CodeEntitySpace"
        API --> MODEL_LOADER["ModelLoader\n(swift/model/register.py)"]
        MODEL_LOADER --> MODEL_META["ModelMeta\n(swift/model/model_meta.py)"]
        MODEL_META --> MODEL_MAP["MODEL_MAPPING\n(swift/model/constant.py)"]
        
        API --> TEMPLATE_LOADER["get_template()\n(swift/template/register.py)"]
        TEMPLATE_LOADER --> TEMPLATE_META["TemplateMeta\n(swift/template/templates/llm.py)"]
        TEMPLATE_META --> TEMPLATE_MAP["TEMPLATE_MAPPING\n(swift/template/constant.py)"]
    end

    Sources: ["swift/model/register.py:31-43", "swift/model/model_meta.py:20-20", "swift/template/register.py:16-40"]
```

---

## 3.1. Model Loading and Registration

The model subsystem provides a unified abstraction layer over Hugging Face `transformers` and custom model repositories via `ModelMeta` and `ModelLoader`. 

- **Model Registration**: Models are registered using `register_model` in `swift/model/register.py` `[swift/model/register.py:31-43]()`, associating a unique `model_type` string (defined in `LLMModelType`, `MLLMModelType`, or `RMModelType` in `[swift/model/constant.py:6-145]()`) with metadata groups and loader classes.
- **Architectural Mappings**: Module hierarchies (such as attention layers, multi-layer perceptrons, embeddings, and language model heads) are declared via `ModelKeys` and registered using `register_model_arch` in `[swift/model/model_arch.py:165-175]()`.
- **Patching and Quantization**: `ModelLoader` handles automatic attention implementation routing (`AttnImpl`), quantization configuration (AWQ, GPTQ, BitsAndBytes), and device mapping `[swift/model/register.py:160-171]()`.

For full implementation details, see [Model Loading and Registration](#3.1).

```mermaid
flowchart LR
    A["ModelMeta"] -->|registers via| B["register_model()\n(swift/model/register.py)"]
    B --> C["MODEL_MAPPING"]
    C --> D["ModelLoader.load()\n(swift/model/register.py)"]
    D --> E["Transformers Model & Processor"]

    Sources: ["swift/model/register.py:31-43", "swift/model/register.py:160-171"]
```

---

## 3.2. Template System

The template subsystem converts structured chat messages, system prompts, images, and tool definitions into tokenized training tensors (`input_ids` and `labels`) and inference prompts.

- **Base Class & Meta**: The `Template` base class in `swift/template/base.py` manages formatting, while `TemplateMeta` (declared in `[swift/template/register.py:16-40]()`) defines structural boundaries such as `prefix`, `prompt`, `chat_sep`, and `suffix`.
- **Encoding & Loss Scaling**: Messages are encoded into token IDs with configurable truncation, padding-free sequence lengths, sequence packing, and selective loss scaling (e.g., masking user tokens out of supervision labels).
- **Backends**: Supports both the native `'swift'` encoding backend and the standard Hugging Face/jinja template backend `[swift/template/base.py:101-101]()`.

For detailed documentation, see [Template System](#3.2).

---

## 3.3. Supported Models and Datasets

`ms-swift` maintains broad coverage of mainstream and emerging open-source model families across text, multimodal, embedding, and reward tasks.

- **Model Families**: Integrated models include Qwen (`LLMModelType.qwen2` in `[swift/model/constant.py:8]()`), LLaMA, ChatGLM, DeepSeek, InternLM, Baichuan, and Phi series.
- **Identifiers & Defaults**: Each entry specifies its `model_type`, default chat template, Megatron training compatibility flags (`Support Megatron` in `[docs/source_en/Instruction/Supported-models-and-datasets.md:12]`), and required dependency versions.
- **Datasets Registry**: Built-in dataset mappings connect standard datasets to text and multimodal ingestion pipelines.

For the comprehensive catalog, see [Supported Models and Datasets](#3.3).

---

## 3.4. Multimodal Models

Multimodal models integrate vision and audio encoders with large language model backbones.

- **Modality Handling**: Processes images, videos, and audio streams through specialized utilities (`vision_utils` and format processors) as seen in video/vision alignment tests (`[tests/test_align/test_template/test_vision.py:40-101]()`, `[tests/test_align/test_template/test_video.py:32-40]()`).
- **Environment Controls**: Behavior is governed by runtime environment variables such as `MAX_PIXELS`, `VIDEO_MAX_PIXELS`, and `FPS_MAX_FRAMES` (`[tests/test_align/test_template/test_video.py:33-35]()`).
- **Model-Specific Templates**: Special template variants handle multimodal cross-attention tokens for families like InternVL, MiniCPM-V/O, Qwen2-VL, Qwen2.5-VL, and GLM-4V (`[swift/model/constant.py:147-244]`, `[swift/template/constant.py:149-247]()`).

For deeper coverage, see [Multimodal Models](#3.4).

---

## 3.5. Agent and Tool-Calling Templates

Agent workflows require precise formatting of tool declarations, execution steps, tool calls, and observations.

- **Agent Registry**: Agent templates are registered in `agent_template_map` (`[swift/agent_template/mapping.py:30-79]()`), including variants for ReAct (`'react_en'`, `'react_zh'`), Qwen function calling (`'qwen_en'`, `'qwen3_coder'`), Hermes, ChatGLM4, and DeepSeek-V3.1/V4.
- **Prompt Formatting & Parsing**: Formats system prompts to include tool schemas, serializes assistant function calls into structured roles (`tool_call`), and parses incoming text back into executable tool requests tested in `[tests/test_align/test_template/test_agent.py:63-117]()`.

For details on agent construction and tool parsing, see [Agent and Tool-Calling Templates](#3.5).

---

# Page: Model Loading and Registration

# Model Loading and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Export-and-push.md](docs/source/Instruction/Export-and-push.md)
- [docs/source_en/Instruction/Export-and-push.md](docs/source_en/Instruction/Export-and-push.md)
- [examples/models/unlimited_ocr2/train.sh](examples/models/unlimited_ocr2/train.sh)
- [swift/agent_template/mapping.py](swift/agent_template/mapping.py)
- [swift/agent_template/nemotron.py](swift/agent_template/nemotron.py)
- [swift/model/model_meta.py](swift/model/model_meta.py)
- [swift/model/models/__init__.py](swift/model/models/__init__.py)
- [swift/model/models/deepseek.py](swift/model/models/deepseek.py)
- [swift/model/models/flint.py](swift/model/models/flint.py)
- [swift/model/models/llava.py](swift/model/models/llava.py)
- [swift/model/models/llm.py](swift/model/models/llm.py)
- [swift/model/models/valley.py](swift/model/models/valley.py)
- [swift/model/patcher.py](swift/model/patcher.py)
- [swift/model/register.py](swift/model/register.py)
- [swift/model/utils.py](swift/model/utils.py)
- [swift/pipelines/export/merge_lora.py](swift/pipelines/export/merge_lora.py)
- [swift/pipelines/export/quant.py](swift/pipelines/export/quant.py)
- [swift/template/templates/__init__.py](swift/template/templates/__init__.py)
- [swift/template/templates/deepseek.py](swift/template/templates/deepseek.py)
- [swift/template/templates/flint.py](swift/template/templates/flint.py)
- [swift/template/templates/llava.py](swift/template/templates/llava.py)
- [swift/template/templates/llm.py](swift/template/templates/llm.py)
- [tests/export/test_gptq_save.py](tests/export/test_gptq_save.py)
- [tests/export/test_startlux_merge.py](tests/export/test_startlux_merge.py)
- [tests/general/test_nemotron_agent_template.py](tests/general/test_nemotron_agent_template.py)
- [tests/test_align/test_template/test_agent.py](tests/test_align/test_template/test_agent.py)
- [tests/test_decision_export.py](tests/test_decision_export.py)

</details>



This page documents the model loading and registration system in MS-SWIFT 4.x. The framework provides a unified interface for loading, configuring, and accessing large language models (LLMs) and multimodal large models (MLLMs) from ModelScope and HuggingFace.

## System Overview

The model loading system is built around a centralized registry that maps model identifiers to metadata and specialized loading logic.

*   **Model Registry**: A global dictionary `MODEL_MAPPING` storing `ModelMeta` objects [swift/model/model_meta.py:133]().
*   **ModelMeta**: A dataclass defining model characteristics, including architecture, default templates, and loading functions [swift/model/model_meta.py:57-81]().
*   **ModelLoader**: The core class responsible for the lifecycle of model and processor initialization [swift/model/register.py:160]().
*   **Processor**: A unified interface that can wrap a `tokenizer`, `image_processor`, or a combination of both for multimodal models [swift/utils/__init__.py]() (referenced via [swift/model/register.py:17]()).

### Code Entity Space to System Architecture
The following diagram bridges the high-level loading logic with specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Registry_Space"
        MODEL_MAPPING["MODEL_MAPPING"]
        ModelMeta["ModelMeta"]
        ModelGroup["ModelGroup"]
        Model["Model"]
    end

    subgraph "Loading_Logic_swift/model/register.py"
        get_model_processor["get_model_processor"]
        ModelLoader_class["ModelLoader"]
        load_by_unsloth["load_by_unsloth"]
        register_model["register_model"]
    end

    subgraph "Model_Families_swift/model/models/"
        DeepseekLoader["DeepseekLoader"]
        GrokLoader["GrokLoader"]
        PolyLMLoader["PolyLMLoader"]
    end

    get_model_processor --> ModelLoader_class
    ModelLoader_class --> MODEL_MAPPING
    MODEL_MAPPING --> ModelMeta
    ModelMeta --> ModelGroup
    ModelGroup --> Model
    register_model --> MODEL_MAPPING
    
    DeepseekLoader -- "inherits" --> ModelLoader_class
    GrokLoader -- "inherits" --> ModelLoader_class
    PolyLMLoader -- "inherits" --> ModelLoader_class
```
Sources: [swift/model/model_meta.py:20-27](), [swift/model/register.py:31-43](), [swift/model/register.py:160](), [swift/model/models/deepseek.py:18](), [swift/model/models/llm.py:15]()

---

## Model Metadata and Registration

Models are registered using the `register_model` function, which adds a `ModelMeta` instance to the global mapping [swift/model/register.py:31-43]().

### ModelMeta Structure
`ModelMeta` encapsulates all necessary information to handle a model family:
*   **model_type**: Unique identifier (e.g., `qwen`, `llama`, `deepseek`) [swift/model/model_meta.py:58]().
*   **model_groups**: A list of `ModelGroup` containing specific ModelScope/HF IDs [swift/model/model_meta.py:61]().
*   **loader**: The class used to load the model (defaults to `ModelLoader`) [swift/model/model_meta.py:62]().
*   **template**: The default chat template ID [swift/model/model_meta.py:64]().
*   **architectures**: List of supported `config.json` architecture strings [swift/model/model_meta.py:67]().
*   **model_arch**: The architecture type used for tuner targeting (e.g., `ModelArch.deepseek_v2`) [swift/model/models/deepseek.py:65]().

### Custom Model Registration
To register a custom model, define a `ModelMeta` and call `register_model`:

```python
from swift.model import ModelMeta, ModelGroup, Model, register_model, ModelLoader
from swift.template import TemplateType

register_model(
    ModelMeta(
        "my-custom-model",
        [ModelGroup([Model("ms_id", "hf_id")])],
        ModelLoader,
        template=TemplateType.default,
        architectures=["MyModelForCausalLM"]
    )
)
```
Sources: [swift/model/register.py:31-43](), [swift/model/model_meta.py:57-81](), [swift/model/models/deepseek.py:31-43]()

---

## The Model Loading Pipeline

The entry point for loading is `get_model_processor`. It identifies the model, downloads weights if necessary, and initializes the `ModelLoader`.

### 1. Model Discovery
The system resolves the model location (ModelScope vs HuggingFace) based on the `USE_HF` environment variable [swift/model/register.py:144-157](). It matches the provided model identifier against the `MODEL_MAPPING` to find the corresponding `ModelMeta` [swift/model/model_meta.py:176-184]().

### 2. Configuration Application
The `ModelLoader` applies several configurations during initialization:
*   **Quantization**: Detects and applies quantization configurations (AWQ, GPTQ, BNB). MS-SWIFT handles compatibility for `transformers>=4.50` [swift/model/register.py:98-115]().
*   **Attention Implementation**: Configures `attn_impl` (e.g., `flash_attn`, `flash_attention_2`) via `AttnImpl.update_attn_impl` [swift/model/utils.py:37-53]().
*   **Device Map**: Resolves `device_map` using utility helpers to handle multi-GPU or CPU offloading [swift/model/register.py:84](), [swift/model/utils.py:24]().
*   **Patcher Utilities**: Applies model patching functions such as `patch_device_map`, `patch_frozen_module`, and `patch_output_to_input_device` from `swift/model/patcher.py` [swift/model/patcher.py:33-171]().

```mermaid
sequenceDiagram
    participant User
    participant GMP as get_model_processor()
    participant ML as ModelLoader
    participant HF as Transformers/PEFT

    User->>GMP: model_id, model_kwargs
    GMP->>ML: get_model_processor(model_id)
    ML->>ML: get_processor(model_dir)
    ML->>HF: AutoTokenizer.from_pretrained()
    HF-->>ML: tokenizer
    ML->>ML: get_model(model_dir)
    ML->>HF: AutoModel.from_pretrained(quantization_config, device_map)
    HF-->>ML: model
    ML->>ML: patch_model(model)
    ML-->>GMP: model, processor
    GMP-->>User: model, processor
```
Sources: [swift/model/register.py:160-171](), [swift/model/patcher.py:33-171](), [swift/model/utils.py:26-53]()

---

## Specialized Loaders

Certain model families require custom logic for weight mapping, attention patching, or multimodal input handling.

### DeepseekLoader
The `DeepseekLoader` handles specific initialization logic for Deepseek models, ensuring proper dtype handling and output device placement for MLP layers [swift/model/models/deepseek.py:18-29]().

### GrokLoader and PolyLMLoader
Loaders like `GrokLoader` and `PolyLMLoader` override `get_processor` to fetch custom tokenizers or configure legacy behaviors [swift/model/models/llm.py:15-40]().

Sources: [swift/model/models/deepseek.py:18-29](), [swift/model/models/llm.py:15-40]()

---

## Quantization and Unsloth Integration

MS-SWIFT supports optimized loading paths for quantization and the Unsloth library.

### Unsloth Loading
If `tuner_backend='unsloth'` is detected, `load_by_unsloth` is triggered. It uses `FastLanguageModel`, `FastVisionModel`, or `FastModel` (for MoE) to load models with 4-bit/8-bit quantization and optimized kernels [swift/model/register.py:45-95]().

### AWQ Compatibility
The framework includes a patch function `_patch_awq_compat` for `AwqQuantizer` to handle compatibility with `transformers>=4.50`, ensuring modules that should not be converted are correctly excluded [swift/model/register.py:98-115]().

Sources: [swift/model/register.py:45-115]()

---

## Key Data Entities Reference

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `MODEL_MAPPING` | [swift/model/model_meta.py:133]() | Global registry of model metadata. |
| `ModelMeta` | [swift/model/model_meta.py:57]() | Dataclass for model family definitions. |
| `ModelLoader` | [swift/model/register.py:160]() | Orchestrates the `from_pretrained` calls. |
| `register_model` | [swift/model/register.py:31]() | API to add new models to the framework. |
| `AttnImpl` | [swift/model/utils.py:26]() | Attention implementation configuration helper. |
| `ModelArch` | [swift/model/model_arch.py]() | Combined architecture registry for LLM and MLLM. |

Sources: [swift/model/model_meta.py](), [swift/model/register.py](), [swift/model/utils.py](), [swift/model/model_arch.py]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/arguments/base_args/template_args.py](swift/arguments/base_args/template_args.py)
- [swift/loss_scale/agent.py](swift/loss_scale/agent.py)
- [swift/loss_scale/base.py](swift/loss_scale/base.py)
- [swift/loss_scale/config/ignore_think_prefix.json](swift/loss_scale/config/ignore_think_prefix.json)
- [swift/loss_scale/mapping.py](swift/loss_scale/mapping.py)
- [swift/loss_scale/other.py](swift/loss_scale/other.py)
- [swift/model/models/gemma.py](swift/model/models/gemma.py)
- [swift/model/models/qwen.py](swift/model/models/qwen.py)
- [swift/template/base.py](swift/template/base.py)
- [swift/template/templates/gemma.py](swift/template/templates/gemma.py)
- [swift/template/templates/qwen.py](swift/template/templates/qwen.py)
- [tests/general/test_gemma3_template.py](tests/general/test_gemma3_template.py)
- [tests/llm/test_template.py](tests/llm/test_template.py)
- [tests/llm/test_web_ui.py](tests/llm/test_web_ui.py)
- [tests/loss_scale/test_ignore_think_prefix.py](tests/loss_scale/test_ignore_think_prefix.py)
- [tests/train/test_embedding.py](tests/train/test_embedding.py)
- [tests/utils/test_gemma4_text_packing.py](tests/utils/test_gemma4_text_packing.py)

</details>



## Purpose and Scope

The Template System in `ms-swift` serves as a unified interface for converting conversational messages, system prompts, and multimodal data into model-specific input tensors (`input_ids`, `labels`, and media tensors) [swift/template/base.py:42-56](). It handles chat formatting, special token insertion (BOS/EOS), and complex vision-language processing for a vast library of LLMs and MLLMs [swift/template/base.py:42-56](). The system supports multiple training and inference strategies, including padding-free training, packing, and specialized task types such as Causal LM, Sequence Classification, Embedding, Reranking, and PRM [swift/template/base.py:53-56]().

Sources: [swift/template/base.py:42-56]()

## Core Classes and Data Structures

### TemplateMeta
`TemplateMeta` is a dataclass that defines the static properties of a template, such as its unique identifier, prompt components (`prefix`, `prompt`, `chat_sep`, `suffix`), default system prompt, and reasoning/thinking behavior [swift/template/template_meta.py:13-54]().

| Attribute | Description |
| :--- | :--- |
| `template_type` | Unique identifier for the template (e.g., `gemma`, `qwen`) [swift/template/template_meta.py:34](). |
| `prefix` | Tokens added at the very beginning of the sequence (e.g., `<bos>`) [swift/template/template_meta.py:35](). |
| `prompt` | The format for a single user-assistant turn, including `{{QUERY}}` [swift/template/template_meta.py:36](). |
| `chat_sep` | Separator between multiple rounds of conversation [swift/template/template_meta.py:37](). |
| `suffix` | The ending sequence, usually `eos_token_id` [swift/template/template_meta.py:38](). |
| `template_cls` | The implementation class, defaults to `Template` [swift/template/template_meta.py:39](). |
| `is_thinking` | Flag to indicate if the model supports reasoning blocks [swift/template/template_meta.py:47](). |

Sources: [swift/template/template_meta.py:13-54](), [swift/template/templates/gemma.py:19-30]()

### Template (Base Class)
The `Template` class handles the runtime logic of encoding messages, tokenization, truncation, and multimodal orchestration [swift/template/base.py:42-56](). It extends `ProcessorMixin` to manage integration with transformers processors and tokenizers [swift/template/base.py:43]().

#### Natural Language to Code Entity Mapping
The following diagram bridges natural language conversation structures to code entities within the template subsystem.

**Conversation Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        System["System_Prompt"]
        User["User_Query"]
        Assistant["Assistant_Response"]
        Images["Images_And_Media"]
    end

    subgraph "Code_Entity_Space"
        StdIn["StdTemplateInputs"]
        TMeta["TemplateMeta"]
        TBase["Template._encode"]
        LS["LossScale"]
    end

    System -->|"template_meta.system_prefix"| TMeta
    User -->|"template_meta.prompt"| TMeta
    Assistant -->|"template_meta.chat_sep"| TMeta
    Images -->|"Template.replace_tag"| TBase
    StdIn -->|"inputs.messages"| TBase
    TBase -->|"base_strategy"| LS
```
Sources: [swift/template/base.py:42-154](), [swift/template/template_meta.py:13-54](), [swift/loss_scale/base.py:12-31]()

## Encoding and Data Flow

The primary entry point for processing conversation inputs into model-ready tensors is executed via the encoding pipeline [swift/template/base.py:46-56]().

1.  **Tag Replacement**: Media placeholders (e.g., `<image>`, `<img>`) are replaced with model-specific token sequences via `replace_tag` [swift/template/templates/gemma.py:36-44]().
2.  **Tokenization**: Text segments are converted to `input_ids` using the underlying processor or tokenizer [swift/template/template_meta.py:117-142]().
3.  **Label Generation**: Labels are generated by masking non-assistant tokens (e.g., system and user prompts) with `-100`, while assistant responses remain active for loss computation [swift/loss_scale/base.py:91-112]().
4.  **Loss Scaling**: The `LossScale` class applies custom weight mappings to specific tokens based on the selected `loss_scale` strategy [swift/loss_scale/base.py:66-87]().

### Truncation and Padding Strategies
*   **Truncation Strategy**: Configured via `truncation_strategy` supporting `raise`, `left`, `right`, and `split` [swift/arguments/base_args/template_args.py:32-38](). The `split` strategy is restricted to pre-training workflows to avoid wasting sequence tokens [swift/arguments/base_args/template_args.py:35-36]().
*   **Padding Free & Packing**: `padding_free` flattens batched sequences into unpadded 1D tensors to eliminate padding overhead, requiring `flash_attn` and `transformers>=4.44` [swift/arguments/base_args/template_args.py:60-64](). `packing` groups multiple short sequences up to `max_length` [swift/arguments/base_args/template_args.py:64]().

Sources: [swift/template/base.py:81-154](), [swift/arguments/base_args/template_args.py:12-92]()

## Task Types and Variants

Templates dynamically adapt their encoding pipeline based on the model's `task_type` and architecture:
*   **causal_lm**: Standard next-token prediction over text or multimodal dialogues [swift/template/base.py:53]().
*   **seq_cls**: Sequence classification tasks (e.g., rerankers and classifiers) [swift/template/base.py:53]().
*   **embedding**: Retrieval tasks mapping queries/documents into embedding vectors [swift/template/base.py:53]().
*   **prm**: Process Reward Model tasks involving reasoning step placeholders [swift/template/base.py:53]().

Sources: [swift/template/base.py:53-56](), [swift/template/templates/qwen.py:102-162]()

## Loss Scaling Strategies

The `LossScale` framework offers granular control over token-level loss contribution during model training [swift/loss_scale/base.py:12-31]().

| Strategy | Behavior |
| :--- | :--- |
| `default` | Loss calculated only on assistant responses (excluding system, user, and tool responses) [swift/arguments/base_args/template_args.py:80-82](). |
| `last_round` | Loss calculated exclusively on the final assistant response in multi-turn dialogues [swift/arguments/base_args/template_args.py:83-84](). |
| `all` | Loss calculated on all sequence tokens, used for pre-training (`swift pt`) [swift/arguments/base_args/template_args.py:85](). |
| `ignore_empty_think` | Ignores loss computation for empty reasoning blocks matching `\n\n` [swift/arguments/base_args/template_args.py:86-87](). |
| `ignore_think_prefix` | Ignores loss computation for the opening `<think>` prefix while keeping reasoning content trainable [swift/arguments/base_args/template_args.py:88-89](). |

Strategies can be chained together using `+` syntax (e.g., `'last_round+hermes+ignore_empty_think'`) [swift/arguments/base_args/template_args.py:71-79](), which are resolved via `get_loss_scale` [swift/loss_scale/mapping.py:20-58]().

Sources: [swift/loss_scale/base.py:12-46](), [swift/loss_scale/mapping.py:7-58](), [swift/arguments/base_args/template_args.py:65-90]()

## Custom Template Registration

To define and register a custom template, developers instantiate a `TemplateMeta` or subclass `Template`, and register it using `register_template` [swift/template/templates/gemma.py:30]().

**Data Flow: Custom Template Registration and Lookup**
```mermaid
graph LR
    subgraph "Registration_Phase"
        TM["TemplateMeta"] -->|"register_template"| TRegistry["TEMPLATE_MAPPING"]
    end

    subgraph "Resolution_Phase"
        GT["get_template"] -->|"Lookup template_type"| TRegistry
        TRegistry -->|"Instantiate"| TInst["Template Instance"]
    end
```
Sources: [swift/template/templates/gemma.py:30-70](), [swift/arguments/base_args/template_args.py:6-7]()

---

# Page: Supported Models and Datasets

# Supported Models and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Supported-models-and-datasets.md](docs/source/Instruction/Supported-models-and-datasets.md)
- [docs/source_en/Instruction/Supported-models-and-datasets.md](docs/source_en/Instruction/Supported-models-and-datasets.md)
- [examples/models/glm5_3/megatron_sft.sh](examples/models/glm5_3/megatron_sft.sh)
- [examples/models/qwen4_exp/megatron_sft.sh](examples/models/qwen4_exp/megatron_sft.sh)
- [scripts/utils/run_dataset_info.py](scripts/utils/run_dataset_info.py)
- [scripts/utils/run_model_info.py](scripts/utils/run_model_info.py)
- [swift/model/constant.py](swift/model/constant.py)
- [swift/model/model_arch.py](swift/model/model_arch.py)
- [swift/model/models/glm.py](swift/model/models/glm.py)
- [swift/template/constant.py](swift/template/constant.py)
- [swift/template/templates/glm.py](swift/template/templates/glm.py)
- [tests/test_align/test_template/test_glm5_3.py](tests/test_align/test_template/test_glm5_3.py)
- [tests/test_align/test_template/test_llm.py](tests/test_align/test_template/test_llm.py)
- [tests/test_align/test_template/test_video.py](tests/test_align/test_template/test_video.py)
- [tests/test_align/test_template/test_vision.py](tests/test_align/test_template/test_vision.py)

</details>



This page details the model and dataset registry systems in `ms-swift`, cataloging supported model families, their `model_type` identifiers [swift/model/constant.py:6-244](), default templates [swift/template/constant.py:6-247](), Megatron training support flags [scripts/utils/run_model_info.py:77-94](), architecture keys [swift/model/model_arch.py:118-175](), and built-in dataset mappings [scripts/utils/run_dataset_info.py:41-44]().

---

## 1. Model Registry and Architecture Mapping

The `ms-swift` model framework resolves human-facing model identifiers (from ModelScope or Hugging Face Hub) into executable backend components through global registries: `MODEL_MAPPING` and `MODEL_ARCH_MAPPING` [swift/model/model_arch.py:162-175](), [scripts/utils/run_model_info.py:58](). A model entry is structured via `ModelMeta`, which aggregates `ModelGroup` structures, custom loaders (subclassing `ModelLoader`), default templates, required dependency constraints, and architectural mappings (`ModelKeys`) [swift/model/model_arch.py:118-175](), [swift/model/models/glm.py:74-91]().

### Diagram: Model Registry & Architecture Entity Mapping
```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language & Hub Space"]
        ModelID["ZhipuAI/chatglm2-6b"]
        HFID["zai-org/chatglm2-6b"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ModelMetaObj["ModelMeta(LLMModelType.chatglm2, ...) [swift/model/models/glm.py:74-91]"]
        ModelGroupObj["ModelGroup([Model('ZhipuAI/chatglm2-6b', ...)]) [swift/model/models/glm.py:77-80]"]
        LoaderObj["ChatGLMLoader [swift/model/models/glm.py:43]"]
        ArchObj["ModelKeys(arch_name='chatglm', ...) [swift/model/model_arch.py:207]"]
        GlobalReg["MODEL_MAPPING [scripts/utils/run_model_info.py:58]"]
        ArchReg["MODEL_ARCH_MAPPING['chatglm'] [swift/model/model_arch.py:174]"]
    end

    ModelID --> ModelGroupObj
    HFID --> ModelGroupObj
    ModelGroupObj --> ModelMetaObj
    ModelMetaObj --> GlobalReg
    LoaderObj --> ModelMetaObj
    ArchObj --> ArchReg
    ModelMetaObj --> ArchReg
```
Sources: [swift/model/model_arch.py:118-175](), [swift/model/models/glm.py:43-91](), [scripts/utils/run_model_info.py:58]()

---

## 2. Model Families and Identifiers

Models are categorized into Large Language Models (LLMs), Multi-Modal Large Language Models (MLLMs), Reward Models (RMs), and embedding/reranker encoders using constants defined in `swift/model/constant.py` [swift/model/constant.py:6-244]().

### Large Language Models (LLMs)

The framework registers hundreds of text-only model configurations. Each entry specifies requirements (e.g., specific `transformers` version bounds) and Megatron support via `mcore_model_type` or bridge compatibility [scripts/utils/run_model_info.py:77-94]().

| Model Family | `model_type` | Default Template | Megatron Support | Notes & Requirements |
| :--- | :--- | :--- | :--- | :--- |
| **Qwen (v1)** | `qwen` | `qwen` | ✗ | Requires Hermes agent template [docs/source_en/Instruction/Supported-models-and-datasets.md:19-34]() |
| **Qwen1.5 / Qwen2** | `qwen2` | `qwen2` | ✓ | Requires `transformers>=4.37` [docs/source_en/Instruction/Supported-models-and-datasets.md:38-53]() |
| **Qwen2.5** | `qwen2` | `qwen2_5` | ✓ | Native Jinja and swift template backend support [tests/test_align/test_template/test_llm.py:39-44]() |
| **Qwen3** | `qwen3` | `qwen3` | ✓ | Supports thinking and non-thinking mode configurations [swift/template/constant.py:15-18]() |
| **DeepSeek-V2/V3/R1** | `deepseek_v2` / `deepseek_v3` | `deepseek_v2_5` / `deepseek_r1` | ✓ | MoE architecture support with custom loader handling [swift/model/models/deepseek.py:18-128]() |
| **LLaMA 3 / 3.1** | `llama3` | `llama3` | ✓ | Standard Llama architecture with chat formatting [tests/test_align/test_template/test_llm.py:195-198]() |
| **ChatGLM4 / GLM-4** | `chatglm4` / `glm4` | `chatglm4` / `glm4` | ✓ | Requires `transformers>=4.51` for newer GLM-4 variants [swift/model/models/glm.py:120-157]() |
| **InternLM 2/3** | `internlm2` / `internlm3` | `internlm2` / `internlm3` | ✓ | Custom tokenizers and feed-forward mappings [swift/model/model_arch.py:193-203]() |
| **Baichuan M1** | `baichuan_m1` | `baichuan_m1` | ✗ | Specialized attention and model loader handling [tests/test_align/test_template/test_llm.py:32-36]() |
| **Phi-4 / mini** | `phi4` | `phi4` | ✗ | Standard Microsoft Phi-4 architectures [tests/test_align/test_template/test_llm.py:73-87]() |

Sources: [swift/model/constant.py:6-131](), [swift/model/models/glm.py:74-157](), [scripts/utils/run_model_info.py:57-94]()

### Multi-Modal Large Language Models (MLLMs)

Multimodal models incorporate vision towers, audio encoders, or aligners mapped via `MLLMModelArch` [swift/model/model_arch.py:27-111]().

| Modality | `model_type` | Default Template | Megatron Support | Key Files |
| :--- | :--- | :--- | :--- | :--- |
| **Qwen2-VL / Qwen2.5-VL** | `qwen2_vl` / `qwen2_5_vl` | `qwen2_vl` / `qwen2_5_vl` | ✓ | [tests/test_align/test_template/test_vision.py:32-58]() |
| **Qwen3-Omni** | `qwen3_omni_moe` | `qwen3_omni` | ✗ | [tests/test_align/test_template/test_vision.py:132-154]() |
| **InternVL 2/2.5** | `internvl2` / `internvl2_5` | `internvl2` | ✓ | [tests/test_align/test_template/test_video.py:43-54]() |
| **MiniCPM-V 2.6** | `minicpmv2_6` | `minicpmv2_6` | ✗ | [tests/test_align/test_template/test_video.py:88-92]() |
| **MiniCPM-o 2.6** | `minicpmo` | `minicpmo` | ✗ | [tests/test_align/test_template/test_video.py:95-110]() |
| **DeepSeek Janus** | `deepseek_janus` | `deepseek_janus` | ✗ | [swift/model/constant.py:233]() |

Sources: [swift/model/constant.py:147-244](), [swift/model/model_arch.py:27-111]()

### Reward Models (RMs)

Reward models evaluate sequence quality or step-wise verification for alignment workflows.

| `model_type` | Template Type | Task Role | Example Identifier |
| :--- | :--- | :--- | :--- |
| `internlm2_reward` | `internlm2_reward` | Outcome Reward Model | `Shanghai_AI_Laboratory/internlm2-7b-reward` |
| `qwen2_reward` | `qwen` | Outcome Reward Model | `Qwen/Qwen2-Math-RM-72B` |
| `qwen2_5_prm` | `qwen2_5_math_prm` | Process Reward Model (PRM) | `Qwen/Qwen2.5-Math-7B-PRM800K` |

Sources: [swift/model/constant.py:139-145](), [swift/template/constant.py:145-147]()

---

## 3. Template Subsystem and Mapping

Templates define how conversation messages, system prompts, and tool calls are serialized into `input_ids` and `labels`. Templates are instantiated via `get_template` and registered using `register_template` with a `TemplateMeta` configuration object [swift/template/templates/glm.py:10-67](), [scripts/utils/run_dataset_info.py:7-92]().

### Diagram: Template System & Metadata Entity Mapping
```mermaid
graph TB
    subgraph Natural_Language_Space ["Chat Format & Prompt Syntax"]
        PromptSyntax["<|user|>\n{{QUERY}}<|assistant|>\n"]
        SystemPrefix["<|system|>\n{{SYSTEM}}"]
    end

    subgraph Code_Entity_Space ["Template Entity Space"]
        MetaObj["ChatGLM4TemplateMeta [swift/template/templates/glm.py:50]"]
        BaseTemplate["Template Base Class [swift/template/base.py]"]
        TemplateReg["TEMPLATE_MAPPING [scripts/utils/run_dataset_info.py:55]"]
    end

    PromptSyntax --> MetaObj
    SystemPrefix --> MetaObj
    MetaObj --> BaseTemplate
    MetaObj --> TemplateReg
```
Sources: [swift/template/templates/glm.py:17-67](), [scripts/utils/run_dataset_info.py:54-55]()

---

## 4. Built-in Datasets Registry and Data Flow

`ms-swift` maintains a built-in dataset registry (`DATASET_MAPPING`) containing over 150 datasets spanning standard SFT, math reasoning, multimodal tasks, and reinforcement learning preference pairs [scripts/utils/run_dataset_info.py:5]().

### Dataset Loading and Preprocessing Pipeline

When a dataset is requested via CLI (`--dataset`) or Python API (`load_dataset`), the framework queries `DATASET_MAPPING`, retrieves subset structures, and passes raw samples through `EncodePreprocessor` to tokenize text and align labels [scripts/utils/run_dataset_info.py:5-69]().

```mermaid
graph TD
    subgraph Dataset_Query ["Invocation Space"]
        CLIArg["--dataset dataset_name [swift/cli/]"]
        PythonAPI["load_dataset(name: str) [swift/dataset/loader.py]"]
    end

    subgraph Registry_Space ["Registry & Processing Space"]
        DatasetMetaObj["DatasetMeta [scripts/utils/run_dataset_info.py:41]"]
        SubsetObj["SubsetDataset [swift/dataset/utils.py]"]
        PreprocessorObj["EncodePreprocessor(template) [scripts/utils/run_dataset_info.py:68]"]
    end

    CLIArg --> DatasetMetaObj
PythonAPI --> DatasetMetaObj
    DatasetMetaObj --> SubsetObj
    SubsetObj --> PreprocessorObj
```
Sources: [scripts/utils/run_dataset_info.py:5-69]()

Sources: [docs/source_en/Instruction/Supported-models-and-datasets.md:1-54](), [swift/model/constant.py:6-244](), [swift/template/constant.py:6-247](), [swift/model/model_arch.py:118-175](), [scripts/utils/run_model_info.py:57-94](), [scripts/utils/run_dataset_info.py:5-76]()

---

# Page: Multimodal Models

# Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/model/models/minicpm.py](swift/model/models/minicpm.py)
- [swift/model/models/mllm.py](swift/model/models/mllm.py)
- [swift/pipelines/infer/deploy.py](swift/pipelines/infer/deploy.py)
- [swift/template/templates/dots.py](swift/template/templates/dots.py)
- [swift/template/templates/mimo.py](swift/template/templates/mimo.py)
- [swift/template/templates/minicpm.py](swift/template/templates/minicpm.py)
- [swift/template/vision_utils.py](swift/template/vision_utils.py)
- [swift/tuner_plugin/mapping.py](swift/tuner_plugin/mapping.py)
- [swift/tuner_plugin/minicpm_ocr.py](swift/tuner_plugin/minicpm_ocr.py)
- [swift/utils/media_utils.py](swift/utils/media_utils.py)
- [swift/utils/url_utils.py](swift/utils/url_utils.py)
- [tests/deploy/test_deploy.py](tests/deploy/test_deploy.py)
- [tests/deploy/test_rollout_auth_comprehensive.py](tests/deploy/test_rollout_auth_comprehensive.py)
- [tests/general/test_load_image_transparency.py](tests/general/test_load_image_transparency.py)
- [tests/general/test_media_path.py](tests/general/test_media_path.py)
- [tests/general/test_minicpm_ocr_template.py](tests/general/test_minicpm_ocr_template.py)
- [tests/general/test_minicpmo_template.py](tests/general/test_minicpmo_template.py)
- [tests/general/test_optional_template_dependencies.py](tests/general/test_optional_template_dependencies.py)
- [tests/test_align/test_template/test_audio.py](tests/test_align/test_template/test_audio.py)
- [tests/utils/test_url_utils.py](tests/utils/test_url_utils.py)

</details>



## Purpose and Scope

This page documents the multimodal model support in `ms-swift`, covering vision-language models (VLMs), audio-language models, and omni-modal models that process multiple modalities (images, videos, audio) alongside text. The framework provides unified abstractions for multimodal input parsing, media materialization, template encoding, environment variable configuration, and model-specific loaders.

For text-only language models, see [Supported Models and Datasets](#3.3). For model loading and registration mechanisms, see [Model Loading and Registration](#3.1). For general template configuration, see [Template System](#3.2).

Sources: [swift/model/constant.py:140-244](), [swift/template/constant.py:141-243]()

## Overview and Multimodal Architecture

Multimodal models in `ms-swift` extend traditional language models to condition generations on visual, audio, and video inputs. The subsystem unifies media handling across training pipelines, local inference engines (`TransformersEngine`), and deployment serving APIs (`SwiftDeploy`).

The core components involve:
- **Modality Loaders & Vision Utilities (`swift/template/vision_utils.py`)**: Handles robust fetching of local files, URLs, base64 strings, image format conversions (including alpha transparency compositing onto white), and dynamic resizing (`rescale_image`, `load_image`, `load_file`).
- **Multimodal Templates (`swift/template/templates/`)**: Model-specific template classes (e.g., `MiniCPMVTemplate`, `MiMoV2Template`) that override tag replacement and encoding to construct model-specific tensors (`pixel_values`, `image_bound`, audio features).
- **Model Loaders (`swift/model/models/`)**: Custom initialization logic (e.g., `MiniCPMVLoader`, `MiniCPMO2Loader`) that patch device maps, handle resampler weights, and configure submodel functions.

Sources: [swift/template/vision_utils.py:1-179](), [swift/template/templates/minicpm.py:44-138](), [swift/model/models/minicpm.py:58-75]()

## Media Handling and Vision Utilities

Media files passed via `InferRequest` or training datasets undergo standardized validation and preprocessing in `swift/template/vision_utils.py`.

### Image Loading and Transparency Compositing
The function `load_image()` uses `load_file()` to fetch data from paths, HTTP URLs, or base64 streams [swift/template/vision_utils.py:129-168](). When loaded images contain alpha transparency (`RGBA`, `LA`, `PA`, or transparency tags), they are composited onto a white background rather than dropping alpha channels, preventing transparent regions from defaulting to black [swift/template/vision_utils.py:168-179]().

```python
# Internal handling inside swift/template/vision_utils.py
image = image.convert('RGBA')
background = Image.new('RGB', image.size, (255, 255, 255))
background.paste(image, mask=image.getchannel('A'))
image = background
```

### Media Materialization in Deployment
During deployment or server requests (`SwiftDeploy`), helper methods like `_materialize_media()` and `_prepare_request_media()` inspect request payloads, fetch remote URLs securely via `SafeUrlFetcher`, and write temporary media files for downstream template processing [swift/pipelines/infer/deploy.py:165-166]().

Sources: [swift/template/vision_utils.py:129-179](), [swift/pipelines/infer/deploy.py:165-166](), [tests/deploy/test_deploy.py:37-64]()

### Diagram: Natural Language Space to Code Entity Space (Media Pipeline)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest["User / API Request with URL or Base64 Media"]
    end

    subgraph "CodeEntitySpace"
        Deploy["SwiftDeploy._materialize_media()"]
        Fetcher["SafeUrlFetcher.read()"]
        VisionUtils["swift/template/vision_utils.py"]
        LoadFile["load_file()"]
        LoadImage["load_image()"]
        Rescale["rescale_image(img, max_pixels)"]
    end

    UserRequest --> Deploy
    Deploy --> Fetcher
    Fetcher --> VisionUtils
    VisionUtils --> LoadFile
    LoadFile --> LoadImage
    LoadImage --> Rescale
```
Sources: [swift/template/vision_utils.py:89-179](), [swift/pipelines/infer/deploy.py:165-166]()

## Environment Variables Configuration

Multimodal memory consumption and frame sampling are heavily controlled via environment variables:

| Environment Variable | Target Modality | Default / Description |
|---|---|---|
| `MAX_PIXELS` | Images | Controls maximum total pixels via `rescale_image()` [swift/template/vision_utils.py:89-94]() |
| `VIDEO_MAX_PIXELS` | Videos | Maximum pixels per frame for video processing |
| `FPS_MAX_FRAMES` | Videos | Maximum number of frames to sample from video streams |
| `VIDEO_MAX_SLICE_NUMS` | MiniCPM-O / Videos | Maximum slices allowed for video frames in MiniCPM-O models [swift/model/models/minicpm.py:142-144]() |
| `ROOT_IMAGE_DIR` | Images / Videos | Base directory prefix resolved by `_check_path()` for relative paths [swift/template/vision_utils.py:113-116]() |

Sources: [swift/template/vision_utils.py:89-116](), [swift/model/models/minicpm.py:142-144]()

## Model-Specific Templates and Implementations

Multimodal templates differ significantly in how they parse placeholder tags (e.g., `<image>`, `<video>`, `<audio>`), format prompts, and construct auxiliary tensors (`pixel_values`, `image_bound`, `tgt_sizes`).

### MiniCPM-V and MiniCPM-O Series
`MiniCPMVTemplate` (defined in `swift/template/templates/minicpm.py`) handles complex slice modes and query numbers. It overrides `_encode()` to compute dynamic image bounds and transform image tensors [swift/template/templates/minicpm.py:86-134]().
The corresponding model loader `MiniCPMVLoader` patches device maps and registers submodel functions for the LLM backbone [swift/model/models/minicpm.py:58-75]().

### MiMo-V2 Series
`MiMoV2Template` (defined in `swift/template/templates/mimo.py`) processes multi-modal inputs including audio waveforms (`load_audio()`), converting raw audio into log-mel spectrograms via `_wav_to_log_mel()` and token codes via `_pad_codes_to_group()` [swift/template/templates/mimo.py:28-53]().

### Diagram: Natural Language Space to Code Entity Space (Template Encoding)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ChatMessage["Messages with <image>, <video>, <audio> Tags"]
    end

    subgraph "CodeEntitySpace"
        BaseTemplate["Template.encode()"]
        MiniCPMV["MiniCPMVTemplate._encode()"]
        MiMoTemplate["MiMoV2Template._encode()"]
        AudioHelper["_wav_to_log_mel() / load_audio()"]
        TensorOutput["Encoded Dict: input_ids, labels, pixel_values, image_bound"]
    end

    ChatMessage --> BaseTemplate
    BaseTemplate --> MiniCPMV
    BaseTemplate --> MiMoTemplate
    MiMoTemplate --> AudioHelper
    MiniCPMV --> TensorOutput
    MiMoTemplate --> TensorOutput
```
Sources: [swift/template/templates/minicpm.py:86-134](), [swift/template/templates/mimo.py:28-143]()

## Summary of Supported Multimodal Families

| Family | Model Types | Template Types | Key Features / Loaders |
|---|---|---|---|
| **Qwen-VL Series** | `qwen_vl`, `qwen2_vl`, `qwen2_5_vl` | `qwen_vl`, `qwen2_vl`, `qwen2_5_vl` | `Qwen2VLLoader`, native flash-attn & dynamic resolution |
| **Qwen Omni Series** | `qwen2_5_omni`, `qwen3_omni` | `qwen2_5_omni`, `qwen3_omni` | Integrated audio/vision/text modalities |
| **MiniCPM-V / O** | `minicpmv`, `minicpmv2_5`, `minicpmv2_6`, `minicpmo` | `minicpmv`, `minicpmv2_5`, `minicpmv2_6`, `minicpmo` | `MiniCPMVLoader`, `MiniCPMO2Loader`, slice modes |
| **InternVL** | `internvl`, `internvl2`, `internvl2_5` | `internvl`, `internvl2`, `internvl2_5` | Dynamic tile-based high-res vision encoding |
| **GLM-4V** | `glm4v`, `chatglm4v` | `glm4v`, `chatglm4v` | Vision-language transformer alignment |
| **MiMo** | `mimo_v2` | `mimo_v2` | `MiMoV2Template`, mel-spectrogram audio tokenization |

Sources: [swift/model/constant.py:140-244](), [swift/template/constant.py:141-243](), [swift/template/templates/minicpm.py:44-148](), [swift/template/templates/mimo.py:55-155]()

---

# Page: Agent and Tool-Calling Templates

# Agent and Tool-Calling Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Agent-support.md](docs/source/Instruction/Agent-support.md)
- [docs/source_en/Instruction/Agent-support.md](docs/source_en/Instruction/Agent-support.md)
- [swift/agent_template/base.py](swift/agent_template/base.py)
- [swift/agent_template/deepseek_v3_1.py](swift/agent_template/deepseek_v3_1.py)
- [swift/agent_template/extra.py](swift/agent_template/extra.py)
- [swift/agent_template/flint.py](swift/agent_template/flint.py)
- [swift/agent_template/gemma4.py](swift/agent_template/gemma4.py)
- [swift/agent_template/glm4.py](swift/agent_template/glm4.py)
- [swift/agent_template/hermes.py](swift/agent_template/hermes.py)
- [swift/agent_template/hy_v3.py](swift/agent_template/hy_v3.py)
- [swift/agent_template/ling3.py](swift/agent_template/ling3.py)
- [swift/agent_template/minicpm5.py](swift/agent_template/minicpm5.py)
- [swift/agent_template/minimax_m2.py](swift/agent_template/minimax_m2.py)
- [swift/agent_template/minimax_m3.py](swift/agent_template/minimax_m3.py)
- [swift/agent_template/qwen3_coder.py](swift/agent_template/qwen3_coder.py)
- [swift/agent_template/react.py](swift/agent_template/react.py)
- [swift/agent_template/seed_oss.py](swift/agent_template/seed_oss.py)
- [swift/agent_template/spark.py](swift/agent_template/spark.py)
- [swift/agent_template/xing4_0.py](swift/agent_template/xing4_0.py)
- [swift/agent_template/youtu.py](swift/agent_template/youtu.py)
- [tests/general/test_glm4_5_agent_template.py](tests/general/test_glm4_5_agent_template.py)
- [tests/general/test_qwen3_coder_agent_template.py](tests/general/test_qwen3_coder_agent_template.py)
- [tests/utils/test_gemma4_tool_responses.py](tests/utils/test_gemma4_tool_responses.py)
- [tests/utils/test_gemma4_toolcall.py](tests/utils/test_gemma4_toolcall.py)
- [tests/utils/test_tool_user_av.py](tests/utils/test_tool_user_av.py)
- [tests/utils/test_tool_user_followup.py](tests/utils/test_tool_user_followup.py)
- [tests/utils/test_tool_user_images.py](tests/utils/test_tool_user_images.py)

</details>



## Purpose and Scope

This document details the agent template system in `ms-swift`, which abstracts and formats agent-based reasoning, tool definitions, function calls, and multi-turn execution results [docs/source_en/Instruction/Agent-support.md:1-6](). By decoupling model implementations from dataset agent schemas, `ms-swift` enables users to define tool calls in a unified JSONL format and automatically map them to target model prompt structures (`react_en`, `hermes`, `glm4`, `qwen3_coder`, `gemma4`, `deepseek_v3_1`, etc.) [docs/source_en/Instruction/Agent-support.md:6-14]().

For general model template mechanics, refer to **3.2 Template System**. For SFT involving agent trajectories, see **4.1 Supervised Fine-Tuning (SFT)**.

## Agent Template Architecture

The agent subsystem is organized around the `BaseAgentTemplate` abstract base class and the `agent_template_map` registry [swift/agent_template/base.py:161](). It provides parsing of raw model outputs into `Function` dataclasses and formats system tool declarations as well as conversation turns [swift/agent_template/base.py:60]().

### Natural Language to Code Entity Mapping: Architecture & Registry

The following diagram bridges natural language tool concepts to their corresponding classes and modules in the codebase:

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLQuery["User Query & Goal"]
        NLTools["Tool Signatures / JSON Schema"]
        NLThought["Model <think> / Reasoning"]
        NLCall["Function Name & Arguments"]
        NLObs["Tool Execution Output (Observation)"]
    end

    subgraph "Code Entity Space"
        Registry["swift/agent_template/mapping.py: agent_template_map"]
        BaseClass["swift/agent_template/base.py: BaseAgentTemplate"]
        Mixin["swift/agent_template/base.py: ReactCompatMixin"]
        Keywords["swift/agent_template/base.py: AgentKeyword"]
        FuncModel["swift/infer_engine: Function"]
        Templates["swift/agent_template/qwen3_coder.py: Qwen3CoderAgentTemplate"]
    end

    NLQuery --> BaseClass
    NLTools --> Registry
    Registry --> Templates
    Templates --> BaseClass
    BaseClass --> Mixin
    Mixin --> Keywords
    NLObs --> Keywords
    NLCall --> FuncModel
```

**Sources:** [swift/agent_template/base.py:19-161](), [swift/agent_template/qwen3_coder.py:33-73]()

### Core Components and Registry

| Component | Class / Function | Location | Role |
|-----------|------------------|----------|------|
| Registry | `agent_template_map` | `swift/agent_template/mapping.py` | Maps template strings to agent template classes |
| Base Template | `BaseAgentTemplate` | [swift/agent_template/base.py:161]() | Abstract interface for parsing/formatting agent turns |
| ReAct Mixin | `ReactCompatMixin` | [swift/agent_template/base.py:35-41]() | Handles parsing/formatting of ReAct Action/Input/Observation |
| Keyword Config | `AgentKeyword` | [swift/agent_template/base.py:19-24]() | Defines tokens like `Action:`, `Action Input:`, `Observation:` |
| Function Schema | `Function` | [swift/infer_engine]() | Dataclass holding extracted function name and arguments |

**Sources:** [swift/agent_template/base.py:19-161](), [swift/agent_template/mapping.py:1-68]()

## Tool Definition and Dataset Format

`ms-swift` enforces a unified dataset format for agent fine-tuning and inference [docs/source_en/Instruction/Agent-support.md:4-6](). Datasets include a `tools` JSON string property alongside a list of `messages` containing roles such as `tool_call` and `tool_response` (or `tool`) [docs/source_en/Instruction/Agent-support.md:15-18]().

### Unified Dataset Example

```jsonl
{
  "tools": "[{\"type\": \"function\", \"function\": {\"name\": \"realtime_aqi\", \"description\": \"Get real-time air quality.\", \"parameters\": {\"type\": \"object\", \"properties\": {\"city\": {\"type\": \"string\"}}, \"required\": [\"city\"]}}}]",
  "messages": [
    {"role": "user", "content": "What is the air quality in Beijing?"},
    {"role": "tool_call", "content": "{\"name\": \"realtime_aqi\", \"arguments\": {\"city\": \"Beijing\"}}"},
    {"role": "tool_response", "content": "{\"city\": \"Beijing\", \"aqi\": \"10\"}"},
    {"role": "assistant", "content": "The air quality index in Beijing is 10."}
  ]
}
```

**Sources:** [docs/source_en/Instruction/Agent-support.md:11-15]()

### Natural Language to Code Entity Mapping: Execution Data Flow

The following diagram depicts how dataset entries flow through template encoding and inference parsing layers:

```mermaid
graph TB
    subgraph "Natural Language Space"
        DSJSONL["Dataset JSONL Record"]
        PromptText["Rendered Prompt Text with XML/ReAct Tags"]
        ModelCompletion["Raw Model Generation Output"]
        ParsedFuncs["Extracted Tool Call Arguments"]
    end

    subgraph "Code Entity Space"
        Loader["swift/dataset: load_dataset"]
        TemplateEnc["swift/template: Template.encode()"]
        AgentFmt["swift/agent_template/base.py: BaseAgentTemplate._format_tool_calls"]
        EngineInfer["swift/infer_engine: TransformersEngine / vLLM"]
        Parser["swift/agent_template/base.py: BaseAgentTemplate.get_toolcall"]
    end

    DSJSONL --> Loader
    Loader --> TemplateEnc
    TemplateEnc --> AgentFmt
    AgentFmt --> PromptText
    PromptText --> EngineInfer
    EngineInfer --> ModelCompletion
    ModelCompletion --> Parser
    Parser --> ParsedFuncs
```

**Sources:** [swift/agent_template/base.py:60-74](), [docs/source_en/Instruction/Agent-support.md:11-20]()

## Supported Agent Template Variants

`ms-swift` supports an extensive catalog of vendor and open-source agent formats registered via `agent_template_map`.

| Template Identifier | Implementation Class | Key Characteristics & Syntax Tags |
|---------------------|----------------------|-----------------------------------|
| `react_en` | `ReactEnAgentTemplate` | Classic ReAct format (`Action:`, `Action Input:`, `Observation:`) [swift/agent_template/base.py:21-23]() |
| `hermes` | `HermesAgentTemplate` | XML tags `<tools>`, `<tool_call>` [docs/source_en/Instruction/Agent-support.md:35-40]() |
| `glm4` | `GLM4AgentTemplate` | Zhipu GLM-4 native tool call with `<|observation|>` [swift/agent_template/glm4.py:11-78]() |
| `glm4_5`, `glm4_7`, `glm5_1` | `GLM4_5AgentTemplate` | GLM-4.5/5 format using `<tool_call>`, `<arg_key>`, `<arg_value>` [swift/agent_template/glm4.py:83-142]() |
| `qwen3_coder` | `Qwen3CoderAgentTemplate` | Deep nested XML parameters with `<function=name>` and `<parameter=name>` [swift/agent_template/qwen3_coder.py:33-60]() |
| `gemma4` | `Gemma4AgentTemplate` | Custom DSL structure wrapped in `<|tool>`, `<|tool_call>`, `<|tool_response>` [swift/agent_template/gemma4.py:14-22]() |
| `deepseek_v3_1` | `DeepSeekV31AgentTemplate` | DeepSeek V3.1 optimized tool-calling format [swift/agent_template/deepseek_v3_1.py]() |
| `ling3` | `Ling3AgentTemplate` | Bailing V3 format using `<tool_call>`, `<arg_key>`, `<arg_value>` with explicit role boundaries [swift/agent_template/ling3.py:19-24]() |
| `minicpm5` | `MiniCPM5AgentTemplate` | MiniCPM5 XML tags `<function name="...">`, `<param name="...">` [swift/agent_template/minicpm5.py:11-21]() |
| `hy_v3` | `HyV3AgentTemplate` | HyperCLOVA/HY-V3 format with `<tool_calls>`, `<tool_call>`, `<tool_sep>` [swift/agent_template/hy_v3.py:104-105]() |
| `flint` | `FlintAgentTemplate` | Flint format based on GLM-4.5 with unified system preamble [swift/agent_template/flint.py:12-21]() |

**Sources:** [swift/agent_template/base.py:19-24](), [swift/agent_template/glm4.py:11-142](), [swift/agent_template/qwen3_coder.py:33-60](), [swift/agent_template/gemma4.py:14-22]()

## Deep-Dive Implementation Case Studies

### 1. Qwen3-Coder (`Qwen3CoderAgentTemplate`)

`Qwen3CoderAgentTemplate` subclasses `HermesAgentTemplate` to parse and render complex multi-line parameter definitions [swift/agent_template/qwen3_coder.py:33]()

*   **Tool Prompt Formatting**: Injecting tool definitions wraps them inside `<tools><function>...</function></tools>` and attaches `TOOL_DESC_SUFFIX` instructing the model to reply using `<tool_call><function=name><parameter=name>...</parameter></function></tool_call>` [swift/agent_template/qwen3_coder.py:20-30]() [swift/agent_template/qwen3_coder.py:75-132]().
*   **Parsing Function Calls**: `_find_function_call()` uses regular expressions to isolate `<function=...>` tags and extract individual `<parameter=name>` blocks across multiple lines [swift/agent_template/qwen3_coder.py:36-60]().
*   **Extra Key Handling**: `render_extra_keys()` processes unhandled JSON schema attributes dynamically [swift/agent_template/qwen3_coder.py:10-17]().

**Sources:** [swift/agent_template/qwen3_coder.py:10-132]()

### 2. GLM-4.5 / 5 Style (`GLM4_5AgentTemplate`)

Used by modern GLM variants and related architectures [swift/agent_template/glm4.py:83]()

*   **Schema Decoding**: Relies on `_decode_schema_args()` to map extracted `<arg_key>` and `<arg_value>` pairs back to the tool schema definitions [swift/agent_template/glm4.py:89-100]().
*   **Argument Rendering**: Non-string arguments are formatted using `json.dumps(..., ensure_ascii=False)` to guarantee compliance with model expectations [tests/general/test_glm4_5_agent_template.py:17-28]().

**Sources:** [swift/agent_template/glm4.py:83-142](), [tests/general/test_glm4_5_agent_template.py:13-28]()

### 3. Gemma-4 (`Gemma4AgentTemplate`)

Implements Google Gemma-4's native DSL parser and renderer [swift/agent_template/gemma4.py:14]()

*   **DSL Structs**: Formats tool declarations inside `<|tool>declaration:NAME{...}<tool|>` blocks [swift/agent_template/gemma4.py:18-22]() [swift/agent_template/gemma4.py:100-120]().
*   **Parameter Serialization**: `_format_parameters()` and `_format_argument()` recursively compile JSON schema properties into custom quoted key-value syntax (`{description:"...",type:"STRING"}`) [swift/agent_template/gemma4.py:25-97]().

**Sources:** [swift/agent_template/gemma4.py:14-120]()

## Training, Label Masking, and Follow-Up Handling

During supervised fine-tuning (`swift sft`), agent trajectories require specific label masking (`labels = -100`) to ensure gradient updates apply exclusively to the model's generated responses [docs/source_en/Instruction/Agent-support.md:17-18]().

*   **System and Tools Preamble**: Combined system prompts and tool schemas are masked out of the loss calculation [docs/source_en/Instruction/Agent-support.md:16]().
*   **Tool Responses / Observations**: Messages with roles `tool_response` or `tool` are treated equivalently to `user` turns and do not incur loss [docs/source_en/Instruction/Agent-support.md:18]().
*   **Assistant and Tool Calls**: Consecutive assistant segments and structured tool calls serve as target labels for optimization [docs/source_en/Instruction/Agent-support.md:17]().
*   **Tool-User Follow-ups**: Templates properly segment turns when a user prompt follows a sequence of tool outputs, maintaining correct ChatML or vendor-specific boundary tokens [tests/utils/test_tool_user_followup.py:51-100]().

**Sources:** [docs/source_en/Instruction/Agent-support.md:16-20](), [tests/utils/test_tool_user_followup.py:51-138]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Pre-training-and-Fine-tuning.md](docs/source/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source/Instruction/RLHF.md](docs/source/Instruction/RLHF.md)
- [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md](docs/source_en/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source_en/Instruction/RLHF.md](docs/source_en/Instruction/RLHF.md)
- [swift/rlhf_trainers/dpo_trainer.py](swift/rlhf_trainers/dpo_trainer.py)
- [swift/rlhf_trainers/kto_trainer.py](swift/rlhf_trainers/kto_trainer.py)
- [swift/rlhf_trainers/ppo_trainer.py](swift/rlhf_trainers/ppo_trainer.py)
- [swift/rlhf_trainers/rlhf_mixin.py](swift/rlhf_trainers/rlhf_mixin.py)
- [swift/trainers/__init__.py](swift/trainers/__init__.py)
- [swift/trainers/seq2seq_trainer.py](swift/trainers/seq2seq_trainer.py)
- [swift/trainers/utils.py](swift/trainers/utils.py)
- [tests/general/test_selective_log_softmax.py](tests/general/test_selective_log_softmax.py)
- [tests/test_align/test_dpo_exo_loss.py](tests/test_align/test_dpo_exo_loss.py)
- [tests/test_align/test_rlhf_loss.py](tests/test_align/test_rlhf_loss.py)
- [tests/train/test_seq2seq_trainer_ddp.py](tests/train/test_seq2seq_trainer_ddp.py)
- [tests/utils/test_dpo_discopop_loss.py](tests/utils/test_dpo_discopop_loss.py)
- [tests/utils/test_dpo_precompute.py](tests/utils/test_dpo_precompute.py)

</details>



The training system provides the infrastructure for all model training tasks in `ms-swift`, including pre-training (PT), supervised fine-tuning (SFT), reinforcement learning from human feedback (RLHF), parameter-efficient fine-tuning (PEFT), and specialized tasks such as embedding, reranker, and decision model training. It supports 600+ text-only LLMs and 400+ multimodal LLMs through two primary training paths: **Swift Trainer** (powered by `Seq2SeqTrainer` [swift/trainers/seq2seq_trainer.py:26](), `SwiftMixin` [swift/trainers/mixin.py](), and HuggingFace TRL/Transformers) for standard single-node or multi-GPU training, and **Megatron-SWIFT** for large-scale distributed training with advanced 3D parallelism.

This page serves as an overview of the training architecture, core components, and training paradigms. For detailed technical information, refer to the child pages linked below.

## Architecture Overview

The training system is organized into a layered architecture:
1. **Entry Points Layer**: CLI commands (`swift sft`, `swift pt`, `swift rlhf`, `megatron sft`) and Python API functions.
2. **Arguments Layer**: Configuration classes (`SftArguments`, `RLHFArguments`, `MegatronArguments`, `TrainingArguments`) [swift/trainers/arguments.py:7-19]().
3. **Trainer Layer**: Core trainer implementations (`Seq2SeqTrainer`, `DPOTrainer` [swift/rlhf_trainers/dpo_trainer.py:49](), `PPOTrainer` [swift/rlhf_trainers/ppo_trainer.py:24](), `ScoringTrainer`, etc.) combining `SwiftMixin` [swift/trainers/mixin.py:68]() and `RLHFTrainerMixin` [swift/rlhf_trainers/rlhf_mixin.py:20]().
4. **Components Layer**: Model loading, template preprocessing (`Template`), dataset handling (`DataLoaderMixin`), and tuner integration.

### Dual Training Path Architecture

```mermaid
graph TB
    subgraph "CLI_Entry"["CLI Entry Points"]
        swift_sft["swift sft"]
        swift_pt["swift pt"]
        swift_rlhf["swift rlhf"]
        megatron_sft["megatron sft"]
    end
    
    subgraph "Arguments"["Arguments Configuration"]
        SftArguments["SftArguments"]
        RLHFArguments["RLHFArguments"]
        MegatronArguments["MegatronArguments"]
        TrainingArguments["TrainingArguments<br/>swift/trainers/arguments.py"]
    end
    
    subgraph "Swift_Path"["Swift Training Path"]
        Seq2SeqTrainer["Seq2SeqTrainer<br/>swift/trainers/seq2seq_trainer.py"]
        SwiftMixin["SwiftMixin<br/>swift/trainers/mixin.py"]
        HfTrainer["transformers.Trainer"]
    end
    
    subgraph "Megatron_Path"["Megatron Training Path"]
        MegatronTrainer["BaseMegatronTrainer<br/>swift/trainers/megatron/trainer.py"]
        GPTBridge["GPTBridge<br/>Weight Conversion"]
    end
    
    subgraph "RLHF_Path"["RLHF Training Path"]
        DPOTrainer["DPOTrainer<br/>swift/rlhf_trainers/dpo_trainer.py"]
        PPOTrainer["PPOTrainer<br/>swift/rlhf_trainers/ppo_trainer.py"]
        GRPOTrainer["GRPOTrainer"]
    end
    
    swift_sft --> SftArguments
    swift_pt --> SftArguments
    swift_rlhf --> RLHFArguments
    megatron_sft --> MegatronArguments
    
    SftArguments --> TrainingArguments
    RLHFArguments --> TrainingArguments
    MegatronArguments --> TrainingArguments
    
    TrainingArguments --> Seq2SeqTrainer
    TrainingArguments --> MegatronTrainer
    TrainingArguments --> DPOTrainer
    
    Seq2SeqTrainer --> SwiftMixin
    SwiftMixin --> HfTrainer
    
    RLHFArguments --> GRPOTrainer
    RLHFArguments --> PPOTrainer
```

Sources: [swift/trainers/mixin.py:68-70](), [swift/trainers/arguments.py:18-87](), [swift/trainers/seq2seq_trainer.py:26-38](), [swift/rlhf_trainers/dpo_trainer.py:49-55]()

---

## 4.1 Supervised Fine-Tuning (SFT)

For details, see [Supervised Fine-Tuning (SFT)](#4.1).

The SFT and pre-training pipeline handles instruction tuning and base model pre-training via `swift sft` and `swift pt`. Under the hood, `Seq2SeqTrainer` [swift/trainers/seq2seq_trainer.py:26]() extends HuggingFace's `Seq2SeqTrainer` with `SwiftMixin` [swift/trainers/mixin.py:68]() to support custom losses (such as per-token loss, loss scaling, and sequence parallel cross-entropy), model generation during evaluation (`predict_with_generate`), advanced optimizers (like Muon and GaLore), and flexible checkpointing with DLRover integration [swift/trainers/utils.py:35-50]().

Sources: [swift/trainers/seq2seq_trainer.py:26-140](), [swift/trainers/mixin.py:68-152](), [swift/trainers/utils.py:35-50]()

---

## 4.2 Parameter-Efficient Fine-Tuning (PEFT)

For details, see [Parameter-Efficient Fine-Tuning (PEFT)](#4.2).

`ms-swift` integrates an extensive catalog of tuner types to minimize memory overhead during training. Supported tuners include LoRA, QLoRA, LoRA-GA, FourierFt, BOFT, Vera, GaLore, LLaMAPro, Adapter, Prompt, Side, Part, ResTuning, SCETuning, and ReFT. These tuners are wrapped uniformly through the `SwiftModel` abstraction, allowing seamless adapter combination, weight merging, and multi-adapter serving.

Sources: [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:4-19]()

---

## 4.3 RLHF and Human Alignment

For details, see [RLHF and Human Alignment](#4.3).

Human preference alignment and reinforcement learning are consolidated under the `swift rlhf --rlhf_type` interface. All RLHF trainers inherit from `RLHFTrainerMixin` [swift/rlhf_trainers/rlhf_mixin.py:20]() which handles token log-probabilities, reference models, and sequence parallelism integration.

### 4.3.1 GRPO Training
Supports Group Relative Policy Optimization (GRPO) and variants (DAPO, GSPO, SAPO, CISPO, CHORD, RLOO, Reinforce++) with support for colocate and async vLLM generation modes, multi-turn scheduling, and pluggable rewards.

### 4.3.2 DPO, KTO, and Other Offline Methods
Includes offline preference optimization trainers such as `DPOTrainer` [swift/rlhf_trainers/dpo_trainer.py:49](), `KTOTrainer`, CPO, SimPO, and ORPO, supporting customizable loss types, label smoothing, and reference-free variants.

### 4.3.3 PPO and Online RL Methods
Implements online RL via `PPOTrainer` [swift/rlhf_trainers/ppo_trainer.py:24]() and Reward Model (RM) training with value heads (`value_head.safetensors`) [docs/source_en/Instruction/RLHF.md:51]().

### 4.3.4 Reward Functions and Reward Models
Provides built-in mathematical, formatting, and toolbench reward functions, ORM/AsyncORM reward function plugins, and generative reward model plugins (`rm_plugin`).

### 4.3.5 Knowledge Distillation (GKD)
Supports Generalized Knowledge Distillation (GKD) and self-distillation variants (OPSD, RLSD, SDAR) utilizing Jensen-Shannon Divergence (JSD) loss and teacher adapters.

Sources: [swift/rlhf_trainers/dpo_trainer.py:49-92](), [swift/rlhf_trainers/ppo_trainer.py:24-40](), [swift/rlhf_trainers/rlhf_mixin.py:20-60](), [docs/source_en/Instruction/RLHF.md:1-138]()

---

## 4.4 Distributed Training with Standard Frameworks

For details, see [Distributed Training with Standard Frameworks](#4.4).

For non-Megatron distributed setups, `ms-swift` supports PyTorch DDP, DeepSpeed ZeRO-2 / ZeRO-3 (including elastic configuration [swift/trainers/utils.py:53-84]() and universal checkpoint loading [swift/trainers/utils.py:59-65]()), FSDP / FSDP2, simple multi-GPU `device_map` sharding, and Ray-based distributed execution.

### 4.4.1 DeepSpeed and FSDP Integration
Configuration of DeepSpeed ZeRO configs, `zero_hpz_partition_size`, `deepspeed_autotp_size`, and FSDP memory-saving strategies.

### 4.4.2 Sequence Parallelism
Implements Ulysses and zigzag ring attention across CUDA and NPU backends via `swift/sequence_parallel`, supporting padding-free and packing modes with per-token loss.

### 4.4.3 Ray-Based Distributed Execution
Leverages Ray worker groups, Ray GRPO/GKD trainers, and `swift/ray` utilities for distributed scaling.

Sources: [swift/trainers/utils.py:53-124](), [swift/sequence_parallel/__init__.py]()

---

## 4.5 Megatron-SWIFT Large-Scale Training

For details, see [Megatron-SWIFT Large-Scale Training](#4.5).

The Megatron-SWIFT integration provides ultra-large-scale training capabilities leveraging NVIDIA Megatron-LM.

### 4.5.1 Megatron Parallelism Strategies
Supports Tensor Parallelism (TP), Pipeline Parallelism (PP), Sequence Parallelism (SP), Context Parallelism (CP), Data Parallelism (DP), Expert Parallelism (EP), and Virtual Pipeline Models (VPP) alongside distributed optimizers and ZeRO-1.

### 4.5.2 Megatron Model Architecture and GPTBridge
Bridges Hugging Face models and Megatron-Core (`mcore`) via `GPTBridge` weight mapping and model registries under `swift/megatron`.

### 4.5.3 Megatron Training and PEFT
Implements `BaseMegatronTrainer`, Megatron SFT/Pretrain arguments, and integration with Megatron LoRA and DPO/KTO/RM/GRPO trainers.

Sources: [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:4-19]()

---

## 4.6 Embedding and Reranker Training

For details, see [Embedding and Reranker Training](#4.6).

Supports embedding model training via `--task_type embedding` using `EmbeddingTrainer` [swift/trainers/__init__.py:10](), supporting InfoNCE, contrastive, and cosine loss functions, alongside reranker and generative reranker training (`RerankerTrainer`) [swift/trainers/__init__.py:12]() with custom ranking metrics.

Sources: [swift/trainers/__init__.py:10-12](), [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:17-19]()

---

## 4.7 Decision (Typed-Decision Scoring) Models

For details, see [Decision (Typed-Decision Scoring) Models](#4.7).

Provides the typed-decision scoring subsystem (`ScoringTrainer`) [swift/trainers/__init__.py:9]() featuring the `ScoringHead` family, decision preprocessors, prompt templates for scoring/choice tasks, proper scoring-rule losses, temperature calibration, and head persistence.

Sources: [swift/trainers/__init__.py:9]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Pre-training-and-Fine-tuning.md](docs/source/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source/Instruction/RLHF.md](docs/source/Instruction/RLHF.md)
- [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md](docs/source_en/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source_en/Instruction/RLHF.md](docs/source_en/Instruction/RLHF.md)
- [examples/train/cached_dataset/reranker.sh](examples/train/cached_dataset/reranker.sh)
- [examples/train/cached_dataset/seq_cls.sh](examples/train/cached_dataset/seq_cls.sh)
- [examples/train/reranker/train_generative_reranker.sh](examples/train/reranker/train_generative_reranker.sh)
- [examples/train/reranker/train_generative_reranker_listwise.sh](examples/train/reranker/train_generative_reranker_listwise.sh)
- [examples/train/sequence_parallel/sequence_parallel_emb.sh](examples/train/sequence_parallel/sequence_parallel_emb.sh)
- [examples/train/sequence_parallel/sequence_parallel_reranker.sh](examples/train/sequence_parallel/sequence_parallel_reranker.sh)
- [examples/train/sequence_parallel/sequence_parallel_seq_cls.sh](examples/train/sequence_parallel/sequence_parallel_seq_cls.sh)
- [swift/callbacks/perf_log.py](swift/callbacks/perf_log.py)
- [swift/optimizers/base.py](swift/optimizers/base.py)
- [swift/optimizers/galore/adafactor.py](swift/optimizers/galore/adafactor.py)
- [swift/optimizers/galore/adamw.py](swift/optimizers/galore/adamw.py)
- [swift/optimizers/galore/adamw8bit.py](swift/optimizers/galore/adamw8bit.py)
- [swift/optimizers/galore/galore_projector.py](swift/optimizers/galore/galore_projector.py)
- [swift/optimizers/lorap.py](swift/optimizers/lorap.py)
- [swift/optimizers/multimodal.py](swift/optimizers/multimodal.py)
- [swift/optimizers/muon.py](swift/optimizers/muon.py)
- [swift/optimizers/muonclip.py](swift/optimizers/muonclip.py)
- [swift/pipelines/train/sft.py](swift/pipelines/train/sft.py)
- [swift/rlhf_trainers/dpo_trainer.py](swift/rlhf_trainers/dpo_trainer.py)
- [swift/rlhf_trainers/kto_trainer.py](swift/rlhf_trainers/kto_trainer.py)
- [swift/rlhf_trainers/ppo_trainer.py](swift/rlhf_trainers/ppo_trainer.py)
- [swift/rlhf_trainers/rlhf_mixin.py](swift/rlhf_trainers/rlhf_mixin.py)
- [swift/template/register.py](swift/template/register.py)
- [swift/trainers/__init__.py](swift/trainers/__init__.py)
- [swift/trainers/reranker_trainer.py](swift/trainers/reranker_trainer.py)
- [swift/trainers/seq2seq_trainer.py](swift/trainers/seq2seq_trainer.py)
- [swift/trainers/trainer.py](swift/trainers/trainer.py)
- [swift/trainers/utils.py](swift/trainers/utils.py)
- [swift/utils/io_utils.py](swift/utils/io_utils.py)
- [tests/general/test_multimodal_optimizer.py](tests/general/test_multimodal_optimizer.py)
- [tests/general/test_muon_optimizer_args.py](tests/general/test_muon_optimizer_args.py)
- [tests/general/test_selective_log_softmax.py](tests/general/test_selective_log_softmax.py)
- [tests/test_align/test_dpo_exo_loss.py](tests/test_align/test_dpo_exo_loss.py)
- [tests/test_align/test_rlhf_loss.py](tests/test_align/test_rlhf_loss.py)
- [tests/train/test_galore_checkpoint.py](tests/train/test_galore_checkpoint.py)
- [tests/train/test_seq2seq_trainer_ddp.py](tests/train/test_seq2seq_trainer_ddp.py)
- [tests/train/test_trainer_partial_accumulation.py](tests/train/test_trainer_partial_accumulation.py)
- [tests/utils/test_dpo_discopop_loss.py](tests/utils/test_dpo_discopop_loss.py)
- [tests/utils/test_dpo_precompute.py](tests/utils/test_dpo_precompute.py)
- [tests/utils/test_flash_checkpoint_compat.py](tests/utils/test_flash_checkpoint_compat.py)
- [tests/utils/test_io_utils.py](tests/utils/test_io_utils.py)
- [tests/utils/test_seq_cls_sp_labels.py](tests/utils/test_seq_cls_sp_labels.py)

</details>



Supervised Fine-Tuning (SFT) and pre-training are the primary capabilities in MS-SWIFT for adapting pre-trained models to raw text corpora or specific instruction-following datasets. This page documents the training pipelines (`swift sft` and `swift pt`), `SftArguments`, the `Seq2SeqTrainer` loop, `SwiftMixin` hooks, checkpointing and resume mechanisms, evaluation strategies, generation-based evaluation (`predict_with_generate`), advanced optimizers (such as Muon and GaLore), and training callbacks.

For reinforcement learning from human feedback, see **RLHF and Human Alignment (4.3)**. For parameter-efficient fine-tuning, see **PEFT (4.2)**. For large-scale distributed training with Megatron, see **Megatron-SWIFT (4.5)**.

---

## 1. SwiftSft Pipeline Architecture and Arguments

The SFT training workflow is orchestrated by the `SwiftSft` class (`swift/pipelines/train/sft.py`), which handles model and processor initialization, sequence parallel configuration, template preparation, dataset loading, and dispatching to the trainer.

### Natural Language to Code Entity Space: Pipeline Execution

The following diagram maps high-level training concepts to their concrete code entities within the pipeline module:

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["Command Line Input / swift sft"]
        ModelLoad["Load Model & Tokenizer"]
        TemplatePrep["Apply Chat/Generative Template"]
        DatasetLoad["Load & Encode Dataset"]
        TrainLaunch["Launch Seq2SeqTrainer"]
    end

    subgraph "Code Entity Space [swift/pipelines/train/sft.py]"
        SwiftSftCls["SwiftSft.__init__"]
        PrepModel["SwiftSft._prepare_model_tokenizer"]
        PrepTemplate["SwiftSft._prepare_template"]
        PrepDataset["SwiftSft._prepare_dataset"]
        GetTrainer["TrainerFactory.get_trainer_cls"]
    end

    CLI --> SwiftSftCls
    ModelLoad --> PrepModel
    TemplatePrep --> PrepTemplate
    DatasetLoad --> PrepDataset
    TrainLaunch --> GetTrainer

    SwiftSftCls --> PrepModel
    PrepModel --> PrepTemplate
    PrepTemplate --> PrepDataset
    PrepDataset --> GetTrainer
```
**Sources:** [swift/pipelines/train/sft.py:22-126](), [swift/trainers/seq2seq_trainer.py:26-38]()

### Pre-training (`swift pt`) vs SFT (`swift sft`)
- **`swift sft`**: Defaults to conversational chat templates (`use_chat_template=True`), computing loss primarily on assistant response tokens.
- **`swift pt`**: Automatically uses generative templates instead of conversational templates (`use_chat_template=False`) and computes loss over the entire token sequence [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:33-36](). It leverages `LazyLLMDataset` to stream and handle massive raw-text corpora without loading everything into memory [swift/pipelines/train/sft.py:140-140]().

**Sources:** [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:33-36](), [swift/pipelines/train/sft.py:103-140]()

---

## 2. Seq2SeqTrainer Loop and SwiftMixin Hooks

MS-SWIFT extends the standard HuggingFace `HfSeq2SeqTrainer` via `Seq2SeqTrainer` [swift/trainers/seq2seq_trainer.py:26-38](), which inherits from `SwiftMixin` and `DataLoaderMixin`.

### Natural Language to Code Entity Space: Training Loop & Loss

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputPrep["Prepare Input Tensors & Device Mapping"]
        LossComp["Compute Token-Level Cross Entropy Loss"]
        EvalGen["Generate Responses During Evaluation"]
    end

    subgraph "Code Entity Space [swift/trainers/seq2seq_trainer.py]"
        PrepareInputs["Seq2SeqTrainer._prepare_inputs"]
        ComputeLoss["Seq2SeqTrainer.compute_loss"]
        PredStep["Seq2SeqTrainer.prediction_step"]
        InferEng["TransformersEngine.infer"]
    end

    InputPrep --> PrepareInputs
    LossComp --> ComputeLoss
    EvalGen --> PredStep
    PredStep --> InferEng
```
**Sources:** [swift/trainers/seq2seq_trainer.py:65-125]()

### Key Trainer Mechanics
1. **Loss Computation & Scaling**: `Seq2SeqTrainer.compute_loss` handles custom loss functions, routing coefficients for Mixture-of-Experts models (`router_aux_loss_coef`), and sequence parallel loss functions (`per_token_loss_func` / `per_token_loss_func_sp`) [swift/trainers/seq2seq_trainer.py:104-125]().
2. **Predict with Generate**: When `predict_with_generate=True`, `prediction_step` intercepts standard evaluation and uses `TransformersEngine` to generate model responses, logging them into a `predict.jsonl` file alongside ground-truth labels [swift/trainers/seq2seq_trainer.py:34-37](), [swift/trainers/seq2seq_trainer.py:73-102]().
3. **SwiftMixin Hooks**: `SwiftMixin` injects lifecycle hooks that manage adapter weights, state dict saving/loading for PEFT modules, and gradient checkpointing configuration.

**Sources:** [swift/trainers/seq2seq_trainer.py:26-125](), [swift/trainers/utils.py:19-21]()

---

## 3. Optimizers and Training Enhancements

In addition to standard optimizers like AdamW and AdamW 8-bit, ms-swift integrates memory-efficient and specialized optimizers:
- **Muon**: High-throughput momentum orthogonalized optimizer designed to accelerate matrix weight updates in large networks.
- **GaLore (Gradient Low-Rank Projection)**: Reduces optimizer memory footprint by projecting gradients into a low-rank subspace during training.
- **Liger Kernel**: Integrates optimized Triton kernels (`use_liger_kernel`) to lower GPU memory consumption during cross-entropy and RMSNorm computations.

**Sources:** [swift/optimizers/muon.py:1-1](), [swift/optimizers/galore/adamw.py:1-1](), [swift/trainers/seq2seq_trainer.py:138-140]()

---

## 4. Checkpointing, Resuming, and Callbacks

Checkpoint management goes beyond standard HuggingFace features to support large-scale and elastic distributed training:
- **Symlinks**: `update_last_checkpoint_symlink` maintains a relative `last-checkpoint` symlink inside the output directory using `os.replace` so readers never observe a broken link [swift/utils/io_utils.py:113-139]().
- **Flash Checkpoint**: Integrates with DLRover (`use_flash_ckpt`) to enable fast asynchronous checkpointing [swift/trainers/utils.py:35-50]().
- **Universal Loading**: DeepSpeed ZeRO-3 configurations enable `load_universal` to permit resuming across different hardware topologies [swift/trainers/utils.py:59-83]().
- **Callbacks**: Custom training callbacks monitor performance metrics, handle tensorboard logging, and track hardware resource utilization [swift/callbacks/perf_log.py:1-1]().

**Sources:** [swift/utils/io_utils.py:113-140](), [swift/trainers/utils.py:35-83](), [swift/callbacks/perf_log.py:1-1]()

---

## 5. Typical Configurations and Examples

### Multi-GPU with Sequence Parallelism
Recommended for long-context training where a single GPU cannot fit the full attention KV cache:
```bash
NPROC_PER_NODE=2 swift sft \
    --model Qwen/Qwen2-7B-Instruct \
    --dataset alpaca-zh \
    --sequence_parallel_size 2 \
    --max_length 32768
```
**Sources:** [swift/pipelines/train/sft.py:55-57](), [tests/train/test_sft.py:14-27]()

### Resuming Training from a Checkpoint
```bash
swift sft \
    --resume_from_checkpoint output/Qwen2-7B/v0-20240101-101010/checkpoint-100 \
    --load_data_args true
```
**Sources:** [tests/train/test_sft.py:43-45](), [swift/utils/io_utils.py:113-120]()

---

# Page: Parameter-Efficient Fine-Tuning (PEFT)

# Parameter-Efficient Fine-Tuning (PEFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/__init__.py](swift/__init__.py)
- [swift/model/models/nvidia.py](swift/model/models/nvidia.py)
- [swift/pipelines/train/tuner.py](swift/pipelines/train/tuner.py)
- [swift/template/templates/nvidia.py](swift/template/templates/nvidia.py)
- [swift/tuners/__init__.py](swift/tuners/__init__.py)
- [swift/tuners/adapter.py](swift/tuners/adapter.py)
- [swift/tuners/base.py](swift/tuners/base.py)
- [swift/tuners/llamapro.py](swift/tuners/llamapro.py)
- [swift/tuners/lora.py](swift/tuners/lora.py)
- [swift/tuners/lora_layers.py](swift/tuners/lora_layers.py)
- [swift/tuners/mapping.py](swift/tuners/mapping.py)
- [swift/tuners/part.py](swift/tuners/part.py)
- [swift/tuners/prompt.py](swift/tuners/prompt.py)
- [swift/tuners/reft.py](swift/tuners/reft.py)
- [swift/tuners/restuning.py](swift/tuners/restuning.py)
- [swift/tuners/scetuning/scetuning.py](swift/tuners/scetuning/scetuning.py)
- [swift/tuners/side.py](swift/tuners/side.py)
- [swift/tuners/utils.py](swift/tuners/utils.py)
- [tests/llm/test_ollama_export.py](tests/llm/test_ollama_export.py)

</details>



## Purpose and Scope

This document details the Parameter-Efficient Fine-Tuning (PEFT) subsystem in `ms-swift`. The framework provides the `SwiftModel` wrapper and a unified tuner architecture (`SwiftAdapter`, `SwiftConfig`, `SwiftOutput`) supporting diverse tuning methods: LoRA, QLoRA, LoRA-GA, FourierFt, BOFT, Vera, GaLore, LLaMAPro, Adapter, Prompt, Side, Part, ResTuning, SCETuning, and ReFT. 

This page covers the architectural design, layer implementations, activation mixing, multi-adapter management, memory offloading, and checkpointing semantics. For general SFT workflows, see [Supervised Fine-Tuning (SFT)](4.1). For large-scale Megatron PEFT integration, see [Megatron Training and PEFT](4.5.3).

---

## SwiftModel Architecture and Tuner Dispatch

The `SwiftModel` class (`[swift/tuners/base.py:31-113]()`) is the core PyTorch `nn.Module` wrapper responsible for managing parameter-efficient adapters. It wraps a base model and manages multiple named adapters via dictionaries, enabling dynamic activation, state loading, and forward method signature forwarding.

Title: "SwiftModel Internal Structure and Callbacks"
```mermaid
graph TB
    subgraph "SwiftModel Wrapper [swift/tuners/base.py]"
        SM["SwiftModel<br/>(nn.Module)"]
        BaseModel["base_model<br/>(Original or Tuned Model)"]
        Adapters["adapters: Dict[str, SwiftOutput]<br/>{adapter_name -> SwiftOutput}"]
        ActiveAdapters["active_adapters: Set[str]<br/>Currently active adapters"]
        ExtraKeys["extra_state_keys: List[str]<br/>Regex patterns for additional params"]
    end
    
    subgraph "SwiftOutput Structure [swift/tuners/utils.py]"
        SO["SwiftOutput"]
        Config["config: SwiftConfig<br/>Tuner configuration instance"]
        StateDictCb["state_dict_callback<br/>Extract tuner weights"]
        MarkTrainCb["mark_trainable_callback<br/>Mark adapter parameters trainable"]
        OptGroupCb["optimizer_group_callback<br/>Custom parameter grouping (e.g. LoRA+)"]
        LoadStateCb["load_state_dict_callback<br/>Pre-process weights on load"]
    end
    
    subgraph "Base Model & Tuner Interop"
        OrigModules["Original Base Modules"]
        TunedModules["Tuned Modules<br/>(LoraLayer, Adapter, Part, etc.)"]
        PluginFlag["plugin=True flag<br/>Identifies tuner submodules"]
    end
    
    SM --> BaseModel
    SM --> Adapters
    SM --> ActiveAdapters
    SM --> ExtraKeys
    
    Adapters --> SO
    SO --> Config
    SO --> StateDictCb
    SO --> MarkTrainCb
    SO --> OptGroupCb
    SO --> LoadStateCb
    
    BaseModel --> OrigModules
    BaseModel --> TunedModules
    TunedModules --> PluginFlag
```
Sources: `[swift/tuners/base.py:31-113]()`, `[swift/tuners/utils.py:112-147]()`

### Tuner Registry and Mappings
Tuners are registered and instantiated via the mapping defined in `swift/tuners/mapping.py`, tying configuration dataclasses to their respective `SwiftAdapter` implementations. The framework supports the following tuner types:

| Tuner Type | Implementation Class | Configuration Class | Key Hyperparameters / Notes |
|------------|---------------------|---------------------|---------------------------|
| **LoRA** | `LoRA` `[swift/tuners/lora.py:74-74]()` | `LoRAConfig` `[swift/tuners/lora.py:18-18]()` | `r`, `lora_alpha`, `target_modules`, `lora_dtype` |
| **QLoRA** | `LoRA` / BNB layers `[swift/tuners/lora_layers.py:75-148]()` | `LoRAConfig` | BitsAndBytes 4/8-bit base weights with LoRA |
| **Adapter** | `Adapter` `[swift/tuners/adapter.py]()` | `AdapterConfig` `[swift/tuners/adapter.py]()` | Bottleneck MLP layers (`adapter_length`) |
| **Prompt** | `Prompt` `[swift/tuners/prompt.py]()` | `PromptConfig` `[swift/tuners/prompt.py]()` | Learnable prompt prefix tokens |
| **Side** | `Side` `[swift/tuners/side.py]()` | `SideConfig` `[swift/tuners/side.py]()` | Parallel side network branch |
| **Part** | `Part` `[swift/tuners/part.py:32-32]()` | `PartConfig` `[swift/tuners/part.py:17-17]()` | Fine-tune subset of original parameters via deep copy |
| **LLaMAPro** | `LLaMAPro` `[swift/tuners/llamapro.py:43-43]()` | `LLaMAProConfig` `[swift/tuners/llamapro.py:16-16]()` | Insert new transformer blocks (`num_new_blocks`) |
| **SCETuning** | `SCETuning` `[swift/tuners/scetuning/scetuning.py:57-57]()` | `SCETuningConfig` `[swift/tuners/scetuning/scetuning.py:17-17]()` | Skip connection editing (`hint_modules`, `target_modules`) |
| **LongLoRA** | `LongLoRA` `[swift/tuners/longlora/longlora.py]()` | `LongLoRAConfig` `[swift/tuners/longlora/longlora.py]()` | S2-attention and trainable embedder/norm |
| **ReFT** | `Reft` `[swift/tuners/reft.py]()` | `ReftConfig` `[swift/tuners/reft.py]()` | Representation Fine-Tuning |
| **ResTuning** | `ResTuning` `[swift/tuners/restuning.py]()` | `ResTuningConfig` `[swift/tuners/restuning.py]()` | Residual tuning with bypass modules |
| **BOFT / OFT** | PeftTuner integration `[swift/tuners/peft.py:14-18]()` | `BOFTConfig` / `OFTConfig` `[swift/tuners/peft.py:14-18]()` | Butterfly Orthogonal Fine-tuning |
| **Vera** | PeftTuner integration `[swift/tuners/peft.py:14-18]()` | `VeraConfig` `[swift/tuners/peft.py:14-18]()` | Vector-based Random Matrix Adaptation |

Sources: `[swift/tuners/__init__.py:6-47]()`, `[swift/tuners/mapping.py]()`

---

## Supported Tuner Types and Configuration

### LoRA, QLoRA, and DoRA
The `LoRA` implementation (`[swift/tuners/lora.py:74-192]()`) extends HuggingFace PEFT with additional features like `lora_dtype`, LoRA+ optimizer parameter grouping (`lorap_lr_ratio`, `lorap_emb_lr`), and quantized layer dispatching (`Linear8bitLt`, `Linear4bit`) (`[swift/tuners/lora_layers.py:75-148]()`).

Title: "LoRA Layer Logic and Activation Flow"
```mermaid
graph TB
    subgraph "LoRA Configuration [swift/tuners/lora.py]"
        LC["LoRAConfig"]
        BaseParams["r, lora_alpha, target_modules"]
        CustomParams["lora_dtype, lorap_lr_ratio, lorap_emb_lr"]
    end
    
    subgraph "LoRA Layers [swift/tuners/lora_layers.py]"
        OrigLinear["Linear Base Layer / QLoRA 4bit/8bit"]
        LoraA["lora_A[adapter_name]"]
        LoraB["lora_B[adapter_name]"]
        Scaling["Scaling = alpha / r"]
    end
    
    subgraph "Activation Mixin [swift/tuners/utils.py]"
        AM["ActivationMixin"]
        ThreadDict["_thread_inf: Dict[tid, Dict[adapter, bool]]"]
    end
    
    LC --> BaseParams
    LC --> CustomParams
    
    OrigLinear --> LoraA
    OrigLinear --> LoraB
    LoraA --> AM
    LoraB --> AM
    AM --> ThreadDict
```
Sources: `[swift/tuners/lora.py:18-70]()`, `[swift/tuners/lora_layers.py:31-72]()`, `[swift/tuners/peft.py:41-83]()`

#### LoRA+ Parameter Grouping
LoRA+ assigns higher learning rates to `lora_B` matrices than `lora_A` matrices. The `optimizer_group_callback` in `LoRA` (`[swift/tuners/lora.py:91-150]()`) inspects model parameters and constructs distinct optimizer groups (`groupA`, `groupB`, `groupB_no_decay`, `embedding`) with independent learning rate scaling.

Sources: `[swift/tuners/lora.py:91-150]()`

---

### LLaMAPro
`LLaMAPro` (`[swift/tuners/llamapro.py:43-132]()`) adds new transformer blocks to pretrained models to enhance model capacity while preserving pretrained knowledge.

1. **Layer Splitting**: Computes `num_stride = num_hidden_layers // config.num_groups` (`[swift/tuners/llamapro.py:61-61]()`).
2. **Duplication**: Deep-copies selected layers (`[swift/tuners/llamapro.py:91-91]()`), marks submodules as plugins (`[swift/tuners/llamapro.py:92-92]()`), and updates layer attributes like `layer_idx` (`[swift/tuners/llamapro.py:143-147]()`).
3. **Trainability**: Marks only the newly inserted block parameters as trainable via `mark_trainable_callback` (`[swift/tuners/llamapro.py:120-127]()`).

Sources: `[swift/tuners/llamapro.py:16-132]()`

---

### Part Tuning
`Part` (`[swift/tuners/part.py:32-118]()`) freezes the base model and trains specific target modules matching a regex pattern (`[swift/tuners/part.py:22-25]()`).

- Instead of adding separate adapter matrices, it creates deep copies of matched modules prefixed with `_part_{adapter_name}` (`[swift/tuners/part.py:63-69]()`).
- Overrides the module forward pass (`[swift/tuners/part.py:47-61]()`) to dispatch execution to the active part copy when activated.

Sources: `[swift/tuners/part.py:17-118]()`

---

### SCETuning (SCEdit)
`SCETuning` (`[swift/tuners/scetuning/scetuning.py:57-146]()`) implements Skip Connection Editing for efficient image diffusion generation.

- Matches `hint_modules` and `target_modules` (`[swift/tuners/scetuning/scetuning.py:64-109]()`).
- Registers forward hooks (`[swift/tuners/scetuning/scetuning.py:74-84]`) to probe hidden states and inject edited skip connections through encoder/decoder tuner modes (`[swift/tuners/scetuning/scetuning.py:44-50]()`).

Sources: `[swift/tuners/scetuning/scetuning.py:16-146]()`

---

## Multi-Adapter Management and Dynamic Activation

`SwiftModel` supports simultaneous loading and dynamic switching of multiple adapters.

Title: "Multi-Adapter Activation and Thread-Safe Dispatch"
```mermaid
graph LR
    User["User API Call"] --> SM_AA["SwiftModel.activate_adapter()"]
    SM_AA --> SA_AA["SwiftAdapter.activate_adapter()"]
    SA_AA --> SetAdap["set_adapter() [swift/tuners/lora_layers.py]"]
    SetAdap --> Mixin["ActivationMixin.set_activation()"]
    SetAdap --> Mem["SwiftAdapter.save_memory()"]
```
Sources: `[swift/tuners/base.py:98-98]()`, `[swift/tuners/lora.py:159-166]()`, `[swift/tuners/lora_layers.py:41-57]()`

- **Activation State**: Each layer inherits from `ActivationMixin` (`[swift/tuners/utils.py:148-183]()`), maintaining thread-local activation dictionaries (`_thread_inf`) to support multi-threaded inference and training without cross-request adapter leaks.
- **Adapter Switching**: `set_adapter` (`[swift/tuners/lora_layers.py:41-57]()`) iterates over adapter layers, setting `requires_grad_(True)` for active adapters and `requires_grad_(False)` for inactive ones.

Sources: `[swift/tuners/base.py:51-122]()`, `[swift/tuners/utils.py:148-183]()`, `[swift/tuners/lora_layers.py:31-72]()`

---

## Memory Management and Offloading

To optimize GPU memory utilization when handling multiple adapters or large models:

- **CPU Offload**: Inactive adapters can be offloaded from GPU VRAM to CPU RAM via `SwiftAdapter.save_memory` (`[swift/tuners/lora_layers.py:58-67]()`).
- **Gradient Checkpointing Compatibility**: The `ActivationMixin` tracks thread identifiers (`threading.get_ident()`) (`[swift/tuners/utils.py:154-171]()`) to ensure correct activation masking during gradient checkpointing passes.

Sources: `[swift/tuners/lora_layers.py:41-67]()`, `[swift/tuners/utils.py:148-183]()`

---

## State Dict, Checkpointing, and PEFT Interoperability

`SwiftModel` provides robust serialization and deserialization mechanisms (`[swift/tuners/base.py:124-151]()`):

1. **State Dict Mapping**: When saving or loading, adapter parameter names are mapped appropriately (e.g., ensuring `lora_A.{adapter_name}` naming conventions) (`[swift/tuners/base.py:140-151]()`).
2. **Modules to Save**: If `modules_to_save` is specified in the configuration, full layers outside the tuner parameters are saved under adapter-specific subdirectories (`[swift/tuners/base.py:127-134]()`).
3. **Extra States**: Regex patterns defined in `extra_state_keys` are matched against model parameters to ensure auxiliary non-tuner weights (such as custom embeddings or norms) are included in the checkpoint (`[swift/tuners/base.py:106-109]()`).

Sources: `[swift/tuners/base.py:124-151]()`, `[swift/tuners/utils.py:30-147]()`

---

# Page: RLHF and Human Alignment

# RLHF and Human Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Distillation.md](docs/source/Instruction/Distillation.md)
- [docs/source_en/Instruction/Distillation.md](docs/source_en/Instruction/Distillation.md)
- [swift/arguments/deploy_args.py](swift/arguments/deploy_args.py)
- [swift/arguments/rlhf_args.py](swift/arguments/rlhf_args.py)
- [swift/pipelines/train/rlhf.py](swift/pipelines/train/rlhf.py)
- [swift/ray/megatron/gkd_trainer.py](swift/ray/megatron/gkd_trainer.py)
- [swift/ray/megatron/grpo_trainer.py](swift/ray/megatron/grpo_trainer.py)
- [swift/rl_core/advantage.py](swift/rl_core/advantage.py)
- [swift/rl_core/data.py](swift/rl_core/data.py)
- [swift/rlhf_trainers/args_mixin.py](swift/rlhf_trainers/args_mixin.py)
- [swift/rlhf_trainers/arguments.py](swift/rlhf_trainers/arguments.py)
- [swift/rlhf_trainers/gkd_helpers.py](swift/rlhf_trainers/gkd_helpers.py)
- [tests/test_align/test_mm_processor_align.py](tests/test_align/test_mm_processor_align.py)
- [tests/train/test_grpo_reward_metrics.py](tests/train/test_grpo_reward_metrics.py)
- [tests/utils/test_reward_metrics.py](tests/utils/test_reward_metrics.py)
- [tests/utils/test_rollout_values.py](tests/utils/test_rollout_values.py)
- [tests/utils/test_teacher_adapters.py](tests/utils/test_teacher_adapters.py)

</details>



This page provides a high-level overview of all Reinforcement Learning from Human Feedback (RLHF), preference optimization, and human alignment training methods available in `ms-swift`. All methods share a unified CLI interface under `swift rlhf` [swift/pipelines/train/rlhf.py:23-25](), driven by `RLHFArguments` and executed through the `SwiftRLHF` pipeline [swift/pipelines/train/rlhf.py:23-25]().

For detailed technical specifications, configuration options, and implementation specifics, refer to the following child pages:
- **[GRPO Training](#4.3.1)** — Covers GRPO and its variants (`dapo`, `gspo`, `sapo`, `cispo`, `chord`, `rloo`, `reinforce_plus_plus`), rollout integration (vLLM colocate vs. server modes), advantage computation, and multi-turn scheduling.
- **[DPO, KTO, and Other Offline Methods](#4.3.2)** — Covers offline preference optimization including `dpo`, `kto`, `cpo`, `simpo`, and `orpo`, their trainer classes, and required dataset fields.
- **[PPO and Online RL Methods](#4.3.3)** — Covers actor-critic PPO training, Reward Model (RM) training, and Value Model configuration.
- **[Reward Functions and Reward Models](#4.3.4)** — Covers ORM/AsyncORM reward function plugins, built-in math/format/toolbench rewards, and generative reward models (`rm_plugin`).
- **[Knowledge Distillation (GKD)](#4.3.5)** — Covers Generalized Knowledge Distillation (GKD) and self-distillation variants (`opsd`, `rlsd`, `sdar`), including JSD loss and teacher adapter handling.

Sources: [swift/pipelines/train/rlhf.py:23-25](), [swift/arguments/rlhf_args.py:1-150]()

---

## Method Taxonomy

`ms-swift` unifies human alignment and preference tuning under a single dispatcher command, `swift rlhf`, controlled by the `--rlhf_type` parameter [swift/pipelines/train/rlhf.py:23-25]().

| Category | `--rlhf_type` Values | Core Mechanism |
|---|---|---|
| **GRPO Family** | `grpo`, `dapo`, `gspo`, `sapo`, `cispo`, `chord`, `rloo`, `reinforce_plus_plus` | Group-relative policy optimization; evaluates multiple rollouts per prompt to compute relative advantages without a separate Value Model. |
| **Offline Preference** | `dpo`, `kto`, `cpo`, `simpo`, `orpo` | Optimizes policies directly from pre-collected preference pairs or binary feedback without online generation loops. |
| **Online RL** | `ppo` | Actor-critic reinforcement learning requiring separate policy, reference, reward, and value networks. |
| **Reward Models** | `rm` | Trains scalar reward heads (`seq_cls` task type) on pairwise preference datasets [swift/pipelines/train/rlhf.py:31-59](). |
| **Knowledge Distillation** | `gkd` | Transfers dense token-level distribution probabilities from a teacher model to a student via forward, reverse, or JSD divergence. |

Sources: [swift/pipelines/train/rlhf.py:23-158](), [swift/arguments/rlhf_args.py:1-133]()

---

## The `swift rlhf` Command and Configuration

All RLHF routines are instantiated via `SwiftRLHF`, which processes argument dataclasses including `RLHFArguments`, `RewardModelArguments`, `TeacherModelArguments`, and `PPOArguments` [swift/pipelines/train/rlhf.py:23-25]().

**Example: DPO Training Command**
```shell
swift rlhf \
    --rlhf_type dpo \
    --model Qwen/Qwen2.5-7B-Instruct \
    --dataset hjh0119/shareAI-Llama3-DPO-zh-en-emoji \
    --tuner_type lora \
    --output_dir output
```

**Example: GRPO Training with vLLM Colocate Mode**
```shell
swift rlhf \
    --rlhf_type grpo \
    --model Qwen/Qwen2.5-7B-Instruct \
    --use_vllm true \
    --vllm_mode colocate \
    --dataset AI-MO/NuminaMath-TIR \
    --num_generations 8 \
    --output_dir output
```

Sources: [swift/pipelines/train/rlhf.py:23-140](), [swift/arguments/rlhf_args.py:16-133]()

---

## Dispatch and Trainer Architecture

`SwiftRLHF` extends `SwiftSft` to handle the simultaneous loading of multiple auxiliary models (such as `ref_model`, `reward_model`, `value_model`, and `teacher_model`) depending on the selected `--rlhf_type` [swift/pipelines/train/rlhf.py:23-25]().

### Diagram: RLHF Model Loading and Dispatch
```mermaid
graph TD
    CLI["swift rlhf CLI"] --> Pipeline["SwiftRLHF (swift/pipelines/train/rlhf.py)"]
    Pipeline --> Args["RLHFArguments"]
    
    subgraph "Model Preparation (SwiftRLHF._prepare_model_tokenizer)"
        P["Policy Model (model)"]
        REF["Reference Model (ref_model)"]
        RM["Reward Model (reward_model)"]
        VM["Value / Teacher Model (value_model / teacher_model)"]
    end
    
    Args --> P
    Args --> REF
    Args --> RM
    Args --> VM

    Pipeline --> Dispatch{"rlhf_type"}
    
    Dispatch -- "grpo" --> GRPOTrainer["GRPOTrainer"]
    Dispatch -- "dpo/orpo/cpo" --> DPOTrainer["DPOTrainer"]
    Dispatch -- "ppo" --> PPOTrainer["PPOTrainer"]
    Dispatch -- "kto" --> KTOTrainer["KTOTrainer"]
    Dispatch -- "gkd" --> GKDTrainer["GKDTrainer"]

    DPOTrainer --> Mixin["RLHFTrainerMixin (swift/rlhf_trainers/rlhf_mixin.py)"]
    KTOTrainer --> Mixin
```
Sources: [swift/pipelines/train/rlhf.py:23-152](), [swift/rlhf_trainers/rlhf_mixin.py:20-60]()

---

## Advantage and Loss Computation

Preference and alignment trainers rely on shared utility mixins like `RLHFTrainerMixin` for per-token log-probability extraction (`get_per_token_logps`) and sequence-parallel loss reduction (`_packed_sequence_sum`) [swift/rlhf_trainers/rlhf_mixin.py:129-141](). Similarly, online rollout methods compute advantages through tensor operations in `compute_advantages` [swift/rl_core/advantage.py:20-40]().

### Diagram: Alignment Loss and Advantage Flow
```mermaid
graph LR
    Dataset["Dataset Rows / Rollout Samples"] --> Prep["Encoding & Tokenization (Template)"]
    Prep --> Forward["Model Forward / Logits"]
    Forward --> LogProbs["get_per_token_logps (rlhf_mixin.py)"]
    LogProbs --> Reduction{"padding_free / packed?"}
    Reduction -- "Yes" --> PackedSum["_packed_sequence_sum"]
    Reduction -- "No" --> StdSum["Standard Sum / Reduction"]
    PackedSum --> Loss["Objective Loss (DPO / KTO / GRPO / GKD)"]
    StdSum --> Loss
```
Sources: [swift/rlhf_trainers/rlhf_mixin.py:84-141](), [swift/rl_core/advantage.py:20-57]()

---

## Shared Infrastructure and Tuner Axes

All RLHF methods in `ms-swift` inherit the foundational capabilities of the SFT training stack:
- **Parameter-Efficient Fine-Tuning (PEFT)**: Full support for LoRA, QLoRA, and advanced tuners via the `Swift` wrapper [swift/pipelines/train/rlhf.py:13-16]().
- **Distributed Backends**: Native integration with DeepSpeed (ZeRO-2/3) and FSDP [swift/rlhf_trainers/rlhf_mixin.py:51-57]().
- **Sequence Parallelism**: Distributed long-context training via `sequence_parallel.prepare` across policy, reference, and teacher models [swift/pipelines/train/rlhf.py:108-111]().

Sources: [swift/pipelines/train/rlhf.py:13-16](), [swift/pipelines/train/rlhf.py:108-111](), [swift/rlhf_trainers/rlhf_mixin.py:51-57]()

---

# Page: GRPO Training

# GRPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/GRPO/AdvancedResearch/CHORD.md](docs/source/Instruction/GRPO/AdvancedResearch/CHORD.md)
- [docs/source/Instruction/GRPO/AdvancedResearch/GSPO.md](docs/source/Instruction/GRPO/AdvancedResearch/GSPO.md)
- [docs/source/Instruction/GRPO/AdvancedResearch/index.rst](docs/source/Instruction/GRPO/AdvancedResearch/index.rst)
- [docs/source/Instruction/GRPO/DeveloperGuide/loss_types.md](docs/source/Instruction/GRPO/DeveloperGuide/loss_types.md)
- [docs/source/Instruction/GRPO/DeveloperGuide/multi_turn.md](docs/source/Instruction/GRPO/DeveloperGuide/multi_turn.md)
- [docs/source/Instruction/GRPO/GetStarted/GRPO.md](docs/source/Instruction/GRPO/GetStarted/GRPO.md)
- [docs/source/Megatron-SWIFT/GRPO.md](docs/source/Megatron-SWIFT/GRPO.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/CHORD.md](docs/source_en/Instruction/GRPO/AdvancedResearch/CHORD.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/GSPO.md](docs/source_en/Instruction/GRPO/AdvancedResearch/GSPO.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/index.rst](docs/source_en/Instruction/GRPO/AdvancedResearch/index.rst)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/loss_types.md](docs/source_en/Instruction/GRPO/DeveloperGuide/loss_types.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md](docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md)
- [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md](docs/source_en/Instruction/GRPO/GetStarted/GRPO.md)
- [docs/source_en/Megatron-SWIFT/GRPO.md](docs/source_en/Megatron-SWIFT/GRPO.md)
- [examples/train/grpo/internal/chord.sh](examples/train/grpo/internal/chord.sh)
- [examples/train/grpo/internal/gspo.sh](examples/train/grpo/internal/gspo.sh)
- [examples/train/grpo/plugin/deepeyes/deepeyes_plugin.py](examples/train/grpo/plugin/deepeyes/deepeyes_plugin.py)
- [swift/megatron/trainers/gkd_trainer.py](swift/megatron/trainers/gkd_trainer.py)
- [swift/megatron/trainers/grpo_trainer.py](swift/megatron/trainers/grpo_trainer.py)
- [swift/megatron/trainers/rollout_mixin.py](swift/megatron/trainers/rollout_mixin.py)
- [swift/pipelines/infer/rollout.py](swift/pipelines/infer/rollout.py)
- [swift/rlhf_trainers/gkd_trainer.py](swift/rlhf_trainers/gkd_trainer.py)
- [swift/rlhf_trainers/grpo_trainer.py](swift/rlhf_trainers/grpo_trainer.py)
- [swift/rlhf_trainers/rollout_mixin.py](swift/rlhf_trainers/rollout_mixin.py)
- [swift/rlhf_trainers/utils.py](swift/rlhf_trainers/utils.py)
- [swift/rlhf_trainers/vllm_client.py](swift/rlhf_trainers/vllm_client.py)
- [swift/utils/import_utils.py](swift/utils/import_utils.py)
- [tests/train/test_vllm_weight_sync.py](tests/train/test_vllm_weight_sync.py)
- [tests/utils/test_import_utils.py](tests/utils/test_import_utils.py)

</details>



## Purpose and Scope

This page documents the implementation of GRPO (Group Relative Policy Optimization) and its variant algorithms (DAPO, GSPO, SAPO, CISPO, CHORD, RLOO, REINFORCE++) within `ms-swift`. It covers the training objective, the dual-backend trainer architecture (Transformers via `GRPOTrainer` and Megatron via `MegatronGRPOTrainer`), colocate versus asynchronous vLLM rollout deployment modes, advantage computation mechanics, multi-turn rollout scheduling via `MultiTurnScheduler`, key hyperparameters, reward function plugin integration, and logged training metrics.

Sources: [swift/rlhf_trainers/grpo_trainer.py:83-90](), [swift/megatron/trainers/grpo_trainer.py:39-44](), [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:1-22]()

---

## Algorithm Overview

GRPO eliminates the separate value model used in PPO by employing a group-level relative advantage baseline. For each prompt, `G` completions are sampled, and the advantage of each completion is computed by standardizing its reward against the group mean and standard deviation.

**GRPO Objective Function:**

$$\mathcal{J}_{GRPO}(\theta) = \mathbb{E}_{[q \sim P(Q), \{o_i\}_{i=1}^G \sim \pi_{\theta_{old}}]} \frac{1}{G} \sum_{i=1}^G \frac{1}{|o_i|} \sum_{t=1}^{|o_i|} \left\{ \min\left[\frac{\pi_\theta}{\pi_{\theta_{old}}} \hat{A}_{i,t}, \text{clip}\left(\frac{\pi_\theta}{\pi_{\theta_{old}}}, 1-\varepsilon, 1+\varepsilon\right) \hat{A}_{i,t}\right] - \beta \mathbb{D}_{KL}[\pi_\theta || \pi_{ref}] \right\}$$

**Advantage Function:**

$$\hat{A}_{i,t} = \frac{R_i - \text{mean}(\{R_j\}_{j=1}^G)}{\text{std}(\{R_j\}_{j=1}^G)}$$

**Training Loop Phases:**
1. **Rollout Generation** — Sample `G` completions per prompt using the current policy engine (`vLLM` or `Transformers`) [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:27-45]().
2. **Reward Scoring** — Score each completion via synchronous or asynchronous reward functions/models [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:46-60]().
3. **Advantage Computation** — Standardize rewards within the group to derive per-token advantages `\hat{A}_{i,t}` [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:61-73]().
4. **Policy Update** — Apply clipped surrogate objective with reference KL divergence penalty [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:74-106]().

Sources: [docs/source/Instruction/GRPO/GetStarted/GRPO.md:7-22](), [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:7-22]()

---

## Trainer Architecture & Code Mapping

The GRPO training subsystem bridges high-level reinforcement learning abstractions with concrete trainer classes across standard Hugging Face Transformers and Megatron-LM backends.

### Diagram: GRPO Trainer Class Hierarchy (Code Entity Space)
Title: "GRPO Trainer Class Hierarchy and Mixins"

```mermaid
graph TD
  HFGRPOTrainer["HFGRPOTrainer\n(trl.GRPOTrainer)"]
  SwiftMixin["SwiftMixin\n(swift/trainers/mixin.py)"]
  RolloutTrainerMixin["RolloutTrainerMixin\n(swift/rlhf_trainers/rollout_mixin.py)"]
  GRPOTrainer["GRPOTrainer\n(swift/rlhf_trainers/grpo_trainer.py)"]

  MegatronRLHFTrainer["MegatronRLHFTrainer\n(swift/megatron/trainers/rlhf_mixin.py)"]
  MegatronRolloutMixin["MegatronRolloutMixin\n(swift/megatron/trainers/rollout_mixin.py)"]
  MegatronGRPOTrainer["MegatronGRPOTrainer\n(swift/megatron/trainers/grpo_trainer.py)"]

  HFGRPOTrainer --> GRPOTrainer
  SwiftMixin --> GRPOTrainer
  RolloutTrainerMixin --> GRPOTrainer

  MegatronRLHFTrainer --> MegatronGRPOTrainer
  MegatronRolloutMixin --> MegatronGRPOTrainer
```

Sources: [swift/rlhf_trainers/grpo_trainer.py:83-90](), [swift/megatron/trainers/grpo_trainer.py:39-44](), [swift/rlhf_trainers/rollout_mixin.py:90-99]()

---

## Rollout Modes: Colocate vs Async vLLM

GRPO supports two rollout deployment modes managed by `--vllm_mode` [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:119-203]():

| Aspect | Colocate (Internal) Mode | Server (Async/External) Mode |
|---|---|---|
| `--vllm_mode` value | `colocate` | `server` |
| GPU Resource Allocation | Training and vLLM share the same physical GPUs | Dedicated inference worker processes/GPUs |
| Weight Synchronization | In-process weight copy/broadcast via `_move_model_to_vllm` | HTTP/NCCL weight push via `VLLMInferClient` [swift/rlhf_trainers/vllm_client.py:72-106]() |
| Startup Command | `--use_vllm true --vllm_mode colocate` | `swift rollout` + `--vllm_mode server` |
| LoRA Weight Sync | Supported via `--vllm_enable_lora true` | Supported via `--vllm_enable_lora true` |

### Colocate Mode Memory Optimization

To prevent Out-Of-Memory (OOM) errors when sharing GPUs between training and vLLM in colocate mode:
- `--vllm_gpu_memory_utilization` — Limits the fraction of GPU memory allocated to the vLLM KV cache [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:132-132]().
- `--sleep_level 1` — Puts the vLLM engine to sleep during the backpropagation phase to reclaim memory [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:134-139]().
- `--offload_optimizer true` / `--offload_model true` — Offloads optimizer states or model weights during inference [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:141-146]().
- `--vllm_tensor_parallel_size` — Configures tensor parallelism for vLLM [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:148-152]().

### Async Mode Rollout Pipeline Data Flow

### Diagram: Rollout and Scoring Pipeline (Code Entity Space)
Title: "Rollout Execution and Scoring Pipeline"

```mermaid
sequenceDiagram
  participant DataLoader as "DataLoader\n(get_train_dataloader)"
  participant Mixin as "RolloutTrainerMixin\n(_generate_and_score_completions)"
  participant Rollout as "RolloutTrainerMixin\n(_rollout_samples)"
  participant Client as "VLLMInferClient\n(vllm_client.py)"
  participant Engine as "vLLM Engine\n(RolloutInferRequest)"
  participant ORM as "Reward Functions\n(resolve_reward_funcs)"

  DataLoader->>Mixin: "inputs"
  Mixin->>Rollout: "_rollout_samples(inputs)"
  Rollout->>Client: "infer(infer_requests)"
  Client->>Engine: "POST /infer/"
  Engine-->>Client: "RolloutOutput (completions, logprobs)"
  Client-->>Rollout: "rollout responses"
  Rollout->>ORM: "score_completions(samples)"
  ORM-->>Mixin: "scored completions & advantages"
```

Sources: [swift/rlhf_trainers/rollout_mixin.py:123-156](), [swift/rlhf_trainers/grpo_trainer.py:113-117](), [swift/rlhf_trainers/vllm_client.py:142-168]()

---

## Advantage Computation and Algorithm Variants

`ms-swift` supports several advanced GRPO policy optimization algorithms through configuration flags in `GRPOConfig` and `MegatronArguments`:

| Variant | Algorithm Name | Key Parameters / Configuration | Source File Reference |
|---|---|---|---|
| **GRPO** | Group Relative Policy Optimization | `beta`, `num_generations` | [swift/megatron/trainers/grpo_trainer.py:76-78]() |
| **DAPO** | Dynamic Adaptive Policy Optimization | `dynamic_sample=True`, `max_resample_times`, `overlong_filter` | [swift/megatron/trainers/grpo_trainer.py:98-101]() |
| **SAPO** | Soft Adaptive Policy Optimization | `tau_pos`, `tau_neg` | [swift/megatron/trainers/grpo_trainer.py:85-87]() |
| **GSPO** | Group Sequence Preference Optimization | Custom sequence-level margin loss | `examples/train/grpo/internal/gspo.sh` |
| **CISPO** | Constrained Iterative Soft Policy Optimization | Window-normalized loss types (`cispo`) | [swift/rlhf_trainers/grpo_trainer.py:78-80]() |
| **CHORD** | Chain-of-Reasoning Distillation | `compute_chord_loss`, `chord_sft_dataset` | [swift/rlhf_trainers/grpo_trainer.py:58-59]() |
| **RLOO** | REINFORCE Leave-One-Out | `advantage_estimator='rloo'` | [swift/megatron/trainers/grpo_trainer.py:105-105]() |
| **REINFORCE++** | Improved REINFORCE baseline | `advantage_estimator='reinforce++'` | [swift/megatron/trainers/grpo_trainer.py:105-105]() |

Sources: [swift/megatron/trainers/grpo_trainer.py:75-115](), [swift/rlhf_trainers/grpo_trainer.py:78-81]()

---

## MultiTurnScheduler and Multi-Turn Training

For multi-turn conversational RLHF, the `MultiTurnScheduler` coordinates turn generation, environment interaction, and state transitions [swift/rollout/multi_turn.py:35-35]().

**Key Component Responsibilities:**
- `check_finished` — Inspects rollout stop criteria (e.g., maximum turns or termination tokens) [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md:75-96]().
- `step` — Advances dialogue state and builds subsequent `RolloutInferRequest` objects [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md:55-74]().
- `on_turn_end` — Invokes environment hooks (e.g., tool execution or code interpreter feedback) [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md:40-53]().

Sources: [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md:27-97](), [swift/rollout/multi_turn.py:35-35]()

---

## Key Hyperparameters

| Parameter | Default | Description |
|---|---|---|
| `num_generations` (`G`) | 8 | Number of completions sampled per input prompt [swift/megatron/trainers/grpo_trainer.py:76-76](). |
| `beta` | 0.04 | KL divergence penalty coefficient relative to the reference model [swift/megatron/trainers/grpo_trainer.py:78-78](). |
| `vllm_mode` | `colocate` | Rollout execution mode (`colocate` or `server`). |
| `max_completion_length` | None | Maximum token length allowed per generated completion [swift/megatron/trainers/rollout_mixin.py:137-137](). |
| `temperature` | 1.0 | Sampling temperature governing rollout diversity [swift/megatron/trainers/rollout_mixin.py:136-136](). |
| `epsilon` | 0.2 | Clipping parameter for PPO policy ratio bounds [swift/megatron/trainers/grpo_trainer.py:80-80](). |
| `advantage_estimator` | `group` | Advantage estimation method (`group`, `rloo`, `reinforce++`) [swift/megatron/trainers/grpo_trainer.py:105-105](). |

Sources: [swift/megatron/trainers/grpo_trainer.py:67-133](), [swift/megatron/trainers/rollout_mixin.py:126-152]()

---

## Reward Functions and External Plugins

Reward functions are managed through the `orms` registry and resolved via `--reward_funcs`.

- **`ORM`**: Synchronous base class where `__call__` accepts completions and dataset columns [examples/train/grpo/plugin/plugin.py:39-39]().
- **`AsyncORM`**: Asynchronous base class for network- or API-bound reward scoring [examples/train/grpo/plugin/plugin.py:14-14]().

### Custom External Plugins
Users can register custom reward logic via external Python files without altering core library code:
```python
from swift.rewards import ORM, orms

class CustomORM(ORM):
    def __call__(self, completions, target, **kwargs) -> List[float]:
        # Compute custom reward scores
        return [1.0 if c == target else 0.0 for c in completions]

orms['custom_reward'] = CustomORM
```

Sources: [examples/train/grpo/plugin/plugin.py:23-52](), [swift/rlhf_trainers/grpo_trainer.py:41-41]()

---

## Logged Metrics

During GRPO training, the trainer automatically tracks and logs the following metrics:

| Metric Name | Description |
|---|---|
| `completions/mean_length` | Average token length of generated completions [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:246-246](). |
| `reward/{func_name}/mean` | Mean reward value evaluated by specific reward function [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:250-250](). |
| `reward` | Combined weighted average reward across all functions [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:253-253](). |
| `reward_std` | Standard deviation of rewards within the rollout batch [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:254-254](). |
| `kl` | Computed KL divergence between active policy and reference model [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:255-255](). |

Sources: [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:246-255]()

---

# Page: DPO, KTO, and Other Offline Methods

# DPO, KTO, and Other Offline Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Pre-training-and-Fine-tuning.md](docs/source/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source/Instruction/RLHF.md](docs/source/Instruction/RLHF.md)
- [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md](docs/source_en/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source_en/Instruction/RLHF.md](docs/source_en/Instruction/RLHF.md)
- [swift/megatron/trainers/dpo_trainer.py](swift/megatron/trainers/dpo_trainer.py)
- [swift/megatron/trainers/kto_trainer.py](swift/megatron/trainers/kto_trainer.py)
- [swift/megatron/trainers/reward_trainer.py](swift/megatron/trainers/reward_trainer.py)
- [swift/megatron/trainers/trainer.py](swift/megatron/trainers/trainer.py)
- [swift/rlhf_trainers/dpo_trainer.py](swift/rlhf_trainers/dpo_trainer.py)
- [swift/rlhf_trainers/kto_trainer.py](swift/rlhf_trainers/kto_trainer.py)
- [swift/rlhf_trainers/ppo_trainer.py](swift/rlhf_trainers/ppo_trainer.py)
- [swift/rlhf_trainers/reward_trainer.py](swift/rlhf_trainers/reward_trainer.py)
- [swift/rlhf_trainers/rlhf_mixin.py](swift/rlhf_trainers/rlhf_mixin.py)
- [tests/general/test_selective_log_softmax.py](tests/general/test_selective_log_softmax.py)
- [tests/test_align/test_dpo_exo_loss.py](tests/test_align/test_dpo_exo_loss.py)
- [tests/test_align/test_rlhf_loss.py](tests/test_align/test_rlhf_loss.py)
- [tests/utils/test_dpo_discopop_loss.py](tests/utils/test_dpo_discopop_loss.py)
- [tests/utils/test_dpo_precompute.py](tests/utils/test_dpo_precompute.py)

</details>



This page documents offline preference optimization methods available in `ms-swift`: **DPO**, **KTO**, **CPO**, **SimPO**, and **ORPO**. These methods train directly from pre-collected preference datasets without requiring online model rollouts. For online RL methods (PPO, GRPO), refer to [docs/source_en/Instruction/RLHF.md:67]() and [docs/source_en/Instruction/RLHF.md:15](). For GKD, see [docs/source_en/Instruction/RLHF.md:9](). For dataset formatting, see [docs/source_en/Instruction/RLHF.md:5](). For PEFT adapter configuration, see [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:49]().

Sources: [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:49](), [docs/source_en/Instruction/RLHF.md:5]()

---

## Overview

All offline RLHF methods share a unified CLI entry point (`swift rlhf`) and argument structure, selected via `--rlhf_type`. They differ in their objective functions, required dataset formats, hyperparameters, and dispatched trainer classes.

`ms-swift` wraps Hugging Face TRL trainer implementations using `SwiftMixin` and `RLHFTrainerMixin` to handle template decoding, PEFT integration, distributed execution, and uniform configuration.

Sources: [swift/rlhf_trainers/rlhf_mixin.py:20-47](), [swift/rlhf_trainers/dpo_trainer.py:49]()

---

## Invocation and Trainer Dispatch

Offline methods are launched via `swift rlhf`. The `--rlhf_type` argument maps to specific trainer classes across standard PyTorch/DeepSpeed and Megatron execution paths.

| `--rlhf_type` | Method | Input Format | Standard Trainer | Megatron Trainer |
|---|---|---|---|---|
| `dpo` | Direct Preference Optimization | Chosen/Rejected pairs | `DPOTrainer` [swift/rlhf_trainers/dpo_trainer.py:49]() | `MegatronDPOTrainer` [swift/megatron/trainers/dpo_trainer.py:29]() |
| `kto` | Kahneman-Tversky Optimization | Single response + binary label | `KTOTrainer` [swift/rlhf_trainers/kto_trainer.py:10]() | `MegatronKTOTrainer` [swift/megatron/trainers/kto_trainer.py:38]() |
| `cpo` | Contrastive Preference Optimization | Chosen/Rejected pairs | `CPOTrainer` | — |
| `simpo` | Simple Preference Optimization | Chosen/Rejected pairs | `SimPOTrainer` | — |
| `orpo` | Odds Ratio Preference Optimization | Chosen/Rejected pairs | `ORPOTrainer` | — |

Sources: [swift/rlhf_trainers/dpo_trainer.py:49](), [swift/rlhf_trainers/kto_trainer.py:10](), [swift/megatron/trainers/dpo_trainer.py:29](), [swift/megatron/trainers/kto_trainer.py:38]()

---

## System Architecture: CLI to Code Entities

The following diagram maps natural language commands to codebase entities involved in offline RLHF processing.

**Diagram: Offline RLHF Dispatch and Code Sourcing**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CMD["swift rlhf --rlhf_type dpo"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PIPE["SwiftRLHF Pipeline\nswift/pipelines/train/rlhf.py"]
        MIXIN["RLHFTrainerMixin\nswift/rlhf_trainers/rlhf_mixin.py"]
        DPO_T["DPOTrainer\nswift/rlhf_trainers/dpo_trainer.py"]
        KTO_T["KTOTrainer\nswift/rlhf_trainers/kto_trainer.py"]
        MEG_DPO["MegatronDPOTrainer\nswift/megatron/trainers/dpo_trainer.py"]
        MEG_KTO["MegatronKTOTrainer\nswift/megatron/trainers/kto_trainer.py"]
    end

    CMD --> PIPE
    PIPE --> DPO_T
    PIPE --> KTO_T
    PIPE -- "Megatron Backend" --> MEG_DPO
    PIPE -- "Megatron Backend" --> MEG_KTO
    DPO_T --> MIXIN
    KTO_T --> MIXIN
```

Sources: [swift/rlhf_trainers/rlhf_mixin.py:20-22](), [swift/rlhf_trainers/dpo_trainer.py:49](), [swift/megatron/trainers/dpo_trainer.py:29](), [swift/megatron/trainers/kto_trainer.py:38]()

---

## Dataset Formats and Preprocessing

Dataset requirements vary based on the preference optimization objective:

### Paired Datasets (DPO, CPO, SimPO, ORPO)
Require chosen and rejected completions for each prompt ($x, y_w, y_l$). `RLHFTrainerMixin.concatenated_forward` processes chosen and rejected inputs in a single batched forward pass to maximize hardware utilization [swift/rlhf_trainers/rlhf_mixin.py:84-119](). For `ORPOTrainer`, labels pass through as `concatenated_input_ids` [swift/rlhf_trainers/rlhf_mixin.py:103-104]().

### KTO Datasets (Binary Labeled Responses)
KTO operates on individual responses with a binary label ($x, y, \text{label}$) indicating desirable (`true`) or undesirable (`false`) alignment [docs/source_en/Instruction/RLHF.md:10](). `KTOTrainer` and `MegatronKTOTrainer` split batches into chosen and rejected subsets based on the boolean label tensor [swift/rlhf_trainers/kto_trainer.py:63-68]().

Sources: [docs/source_en/Instruction/RLHF.md:8-11](), [swift/rlhf_trainers/rlhf_mixin.py:84-119](), [swift/rlhf_trainers/kto_trainer.py:63-68]()

---

## Implementation Details and Hyperparameters

### DPO (Direct Preference Optimization)
`DPOTrainer` computes implicit rewards by contrasting policy log-probabilities against a frozen reference model.
- **Reference Model**: `precompute_ref_log_probs=True` is disabled in `ms-swift`; reference log-probabilities are calculated dynamically during training [docs/source_en/Instruction/RLHF.md:23]().
- **Loss Types**: Configured via `--loss_type`, supporting `sigmoid`, `hinge`, `ipo`, `bco_pair`, `sppo_hard`, `nca_pair`, `apo_zero`, and `apo_down` [swift/rlhf_trainers/dpo_trainer.py:67-71]().
- **Hyperparameters**: `--beta` (KL penalty coefficient, default `0.1`), `--label_smoothing`, and `--rpo_alpha` (Relative Preference Optimization SFT loss mixing term) [docs/source_en/Instruction/RLHF.md:25-37]().

### KTO (Kahneman-Tversky Optimization)
`KTOTrainer` implements utility-weighted loss functions without requiring paired preference data.
- **Hyperparameters**: `--beta`, `--desirable_weight` ($\lambda_D$, default `1.0`), and `--undesirable_weight` ($\lambda_U$, default `1.0`) [docs/source_en/Instruction/RLHF.md:95-99]().
- **KL Calculation**: Controlled via `--calculate_KL` to determine divergence against the reference distribution [swift/rlhf_trainers/kto_trainer.py:35]().

Sources: [docs/source_en/Instruction/RLHF.md:23-37](), [docs/source_en/Instruction/RLHF.md:95-99](), [swift/rlhf_trainers/dpo_trainer.py:67-71](), [swift/rlhf_trainers/kto_trainer.py:31-36]()

---

## Training Pipeline and Reference Model Handling

Offline methods require coordinating an active policy model and a frozen reference model.

**Diagram: Policy and Reference Model Interaction Flow**

```mermaid
sequenceDiagram
    participant ActivePolicy as "PolicyModel\n(Active Weights)"
    participant FrozenRef as "ReferenceModel\n(Frozen Weights)"
    participant Mixin as "RLHFTrainerMixin\nswift/rlhf_trainers/rlhf_mixin.py"
    participant LossFn as "Loss Function\n(e.g., dpo_loss)"

    Mixin->>ActivePolicy: "concatenated_forward(chosen + rejected)"
    ActivePolicy-->>Mixin: "policy_logits"
    Mixin->>FrozenRef: "concatenated_forward(chosen + rejected)"
    FrozenRef-->>Mixin: "ref_logits"
    Mixin->>LossFn: "Compute logps & reward margins"
    LossFn-->>Mixin: "scalar_loss"
```

In standard backends, `RLHFTrainerMixin` prepares `ref_model` with DeepSpeed ZeRO partitioning or accelerator evaluation mode [swift/rlhf_trainers/rlhf_mixin.py:50-57](). In Megatron, `null_ref_context` manages reference weights during pipeline parallel forward passes [swift/megatron/trainers/dpo_trainer.py:84-85]().

Sources: [swift/rlhf_trainers/rlhf_mixin.py:50-57](), [swift/megatron/trainers/dpo_trainer.py:84-85]()

---

## Advanced Loss Utilities and Sequence Parallelism

### Per-Token Log-Probabilities
`RLHFTrainerMixin.get_per_token_logps` extracts token-level log probabilities. It integrates:
- **Sequence Parallelism**: Synchronization across parallel ranks via `GatherLoss` [swift/rlhf_trainers/rlhf_mixin.py:16]().
- **Padding Masks**: Disregarding pad tokens using `label_pad_token_id` (`-100`) [swift/rlhf_trainers/rlhf_mixin.py:44]().

### Padding-Free and Packed Training
When training with padding-free sequence packing, `_packed_sequence_sum` aggregates contiguous token statistics according to cumulative sequence lengths (`cu_seqlens`) without explicit padding tensors [swift/rlhf_trainers/rlhf_mixin.py:137-141]().

Sources: [swift/rlhf_trainers/rlhf_mixin.py:16](), [swift/rlhf_trainers/rlhf_mixin.py:44](), [swift/rlhf_trainers/rlhf_mixin.py:137-141]()

---

# Page: PPO and Online RL Methods

# PPO and Online RL Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Elastic.md](docs/source/BestPractices/Elastic.md)
- [docs/source/Instruction/Pre-training-and-Fine-tuning.md](docs/source/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source/Instruction/RLHF.md](docs/source/Instruction/RLHF.md)
- [docs/source_en/BestPractices/Elastic.md](docs/source_en/BestPractices/Elastic.md)
- [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md](docs/source_en/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source_en/Instruction/RLHF.md](docs/source_en/Instruction/RLHF.md)
- [examples/train/rlhf/ppo/full.sh](examples/train/rlhf/ppo/full.sh)
- [examples/train/rlhf/ppo/lora.sh](examples/train/rlhf/ppo/lora.sh)
- [swift/megatron/trainers/dpo_trainer.py](swift/megatron/trainers/dpo_trainer.py)
- [swift/megatron/trainers/kto_trainer.py](swift/megatron/trainers/kto_trainer.py)
- [swift/megatron/trainers/reward_trainer.py](swift/megatron/trainers/reward_trainer.py)
- [swift/megatron/trainers/trainer.py](swift/megatron/trainers/trainer.py)
- [swift/rlhf_trainers/dpo_trainer.py](swift/rlhf_trainers/dpo_trainer.py)
- [swift/rlhf_trainers/kto_trainer.py](swift/rlhf_trainers/kto_trainer.py)
- [swift/rlhf_trainers/ppo_trainer.py](swift/rlhf_trainers/ppo_trainer.py)
- [swift/rlhf_trainers/reward_trainer.py](swift/rlhf_trainers/reward_trainer.py)
- [swift/rlhf_trainers/rlhf_mixin.py](swift/rlhf_trainers/rlhf_mixin.py)
- [tests/general/test_selective_log_softmax.py](tests/general/test_selective_log_softmax.py)
- [tests/test_align/test_dpo_exo_loss.py](tests/test_align/test_dpo_exo_loss.py)
- [tests/test_align/test_rlhf_loss.py](tests/test_align/test_rlhf_loss.py)
- [tests/utils/test_dpo_discopop_loss.py](tests/utils/test_dpo_discopop_loss.py)
- [tests/utils/test_dpo_precompute.py](tests/utils/test_dpo_precompute.py)

</details>



## Purpose and Scope

This page documents **Proximal Policy Optimization (PPO)** training and **Reward Model (RM)** training within the `ms-swift` RLHF framework. These methods represent the "online" RL suite where a policy generates responses evaluated in real-time. Both are accessed via the `swift rlhf` command using `--rlhf_type ppo` or `--rlhf_type rm` [swift/pipelines/train/rlhf.py:23-25]().

PPO in `ms-swift` follows an actor-critic architecture where a policy model (actor) is optimized based on scores from a separate reward model. For group-based policy optimization (GRPO) using rule-based or external reward signals, see [4.3.1](). For offline methods like DPO, see [4.3.2]().

---

## System Architecture and Code Entities

The PPO and RM workflows are managed by the `SwiftRLHF` pipeline class, which handles model initialization, adapter preparation, and trainer dispatch [swift/pipelines/train/rlhf.py:23-25]().

### Code Entity Mapping

The following diagram bridges the user-facing CLI commands to the internal Python classes responsible for model orchestration and training loops.

**Diagram 1: CLI-to-Trainer Code Entity Mapping**
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language & CLI Space"]
        input_ppo["PPO CLI Command: swift rlhf --rlhf_type ppo"]
        input_rm["RM CLI Command: swift rlhf --rlhf_type rm"]
    end

    subgraph PipelineSpace ["Pipeline Orchestration (swift/pipelines/train/rlhf.py)"]
        SRLHF["SwiftRLHF"]
        PMT["_prepare_model_tokenizer"]
        PSM["_prepare_single_model"]
    end

    subgraph CodeEntitySpace ["Trainer Implementation Space (swift/rlhf_trainers/)"]
        PPOT["PPOTrainer (subclass of HFPPOTrainer in swift/rlhf_trainers/ppo_trainer.py)"]
        RT["RewardTrainer (in swift/rlhf_trainers/reward_trainer.py)"]
        MIXIN["RLHFTrainerMixin (in swift/rlhf_trainers/rlhf_mixin.py)"]
    end

    input_ppo & input_rm --> SRLHF
    SRLHF --> PMT
    PMT --> PSM
    
    PSM -- "task_type='seq_cls'" --> RT
    PMT -- "rlhf_type='ppo'" --> PPOT
    PPOT & RT -- "Inherits" --> MIXIN
```
Sources: [swift/pipelines/train/rlhf.py:23-25](), [swift/pipelines/train/rlhf.py:61-115](), [swift/rlhf_trainers/ppo_trainer.py:23](), [swift/rlhf_trainers/rlhf_mixin.py:20]()

---

## Reward Model (RM) Training

### Overview
Before PPO can be executed, a Reward Model provides the scalar feedback signal. The RM typically involves a sequence classification task with `num_labels=1` [swift/pipelines/train/rlhf.py:37-38](). The `SwiftRLHF` class automatically detects if a model is a reward model by checking for sequence classification architecture or task metadata [swift/pipelines/train/rlhf.py:49-59]().

### Data Flow for Online Rewards
In online RL (like GRPO or PPO), rewards can be computed using internal plugins or external deployments.

**Diagram 2: Reward Model and Plugin Data Flow**
```mermaid
graph LR
    subgraph PluginSpace ["In-Process Plugin Space (swift/rewards/rm_plugin.py)"]
        DefaultRM["DefaultRMPlugin (ORM)"]
        GenRM["GenRMPlugin (LLM-as-Judge)"]
    end

    subgraph ExternalServiceSpace ["External Service Space"]
        Deploy["swift deploy / vllm serve"]
        OpenAI["OpenAI Client API Call"]
    end

    subgraph TrainerLogicSpace ["Trainer Execution Space"]
        Input["Model Completions"]
        Score["Scalar Reward Output"]
    end

    Input --> DefaultRM & GenRM & OpenAI
    DefaultRM & GenRM & OpenAI --> Score
```
Sources: [swift/pipelines/train/rlhf.py:28-59](), [swift/rewards/rm_plugin.py:1-70](), [swift/megatron/trainers/reward_trainer.py:13-46]()

### Configuration
*   **Internal Plugin:** Uses `DefaultRMPlugin` for classification-head models or `GenRMPlugin` for generative models [swift/rewards/rm_plugin.py:20-70]().
*   **External Deployment:** Uses the OpenAI-compatible API to call a remote model service, reducing local VRAM requirements for large reward models [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:82-102]().

Sources: [swift/pipelines/train/rlhf.py:28-59](), [swift/rewards/rm_plugin.py:1-70](), [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:1-22]()

---

## PPO Training Implementation

### Overview
PPO training in `ms-swift` involves four logical models: the **Policy** (actor), the **Value Model** (critic), the **Reference Model**, and the **Reward Model** [swift/pipelines/train/rlhf.py:121-140](). The `PPOTrainer` class extends the TRL `PPOTrainer` while integrating `SwiftMixin` for PEFT support and memory optimizations [swift/rlhf_trainers/ppo_trainer.py:24]().

### Component Requirements and Constraints
*   **Model Compatibility:** PPO currently requires the policy model and reward model to share the same template and tokenizer [examples/train/rlhf/ppo/lora.sh:2]().
*   **Multimodal Support:** PPO is currently restricted to text-based LLMs; multimodal PPO is not supported [examples/train/rlhf/ppo/lora.sh:3]().
*   **Sequence Parallelism:** Supports sequence parallelism via `sequence_parallel.prepare` during model setup [swift/pipelines/train/rlhf.py:103-105]().

### Training Execution Examples

**1. LoRA PPO (Memory Efficient):**
Uses DeepSpeed ZeRO-2 to manage multiple models.
```bash
# Required: ~4 * 50GiB VRAM
nproc_per_node=4
PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True' \
CUDA_VISIBLE_DEVICES=0,1,2,3 \
NPROC_PER_NODE=$nproc_per_node \
swift rlhf \
    --rlhf_type ppo \
    --model LLM-Research/Meta-Llama-3.1-8B-Instruct \
    --reward_model 'AI-ModelScope/Skywork-Reward-Llama-3.1-8B-v0.2' \
    --tuner_type lora \
    --dataset 'AI-ModelScope/alpaca-gpt4-data-zh#20000' \
    --deepspeed zero2 \
    --response_length 512
```
Sources: [examples/train/rlhf/ppo/lora.sh:6-39]()

**2. Full Parameter PPO:**
Requires significantly more VRAM (~8 * 65GiB) and typically uses DeepSpeed ZeRO-3.
```bash
nproc_per_node=8
PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True' \
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
NPROC_PER_NODE=$nproc_per_node \
swift rlhf \
    --rlhf_type ppo \
    --model LLM-Research/Meta-Llama-3.1-8B-Instruct \
    --reward_model 'AI-ModelScope/Skywork-Reward-Llama-3.1-8B-v0.2' \
    --tuner_type full \
    --deepspeed zero3 \
    --learning_rate 1e-6
```
Sources: [examples/train/rlhf/ppo/full.sh:6-36]()

---

## Shared RLHF Infrastructure

The `RLHFTrainerMixin` provides common utilities for all RLHF methods, including PPO, DPO, and KTO.

### Key Shared Features:
*   **Log Probability Calculation:** `get_per_token_logps` provides a unified way to extract log probabilities from logits, supporting sequence parallelism [swift/rlhf_trainers/rlhf_mixin.py:16](), [tests/test_align/test_rlhf_loss.py:18-40]().
*   **Packed Sequence Support:** `_packed_sequence_sum` allows efficient processing of packed data without host-side sequence length reading [swift/rlhf_trainers/rlhf_mixin.py:137-141]().
*   **Model Preparation:** The `_prepare_single_model` method in `SwiftRLHF` handles downloading, adapter attachment, and deepspeed context management for the various RL components [swift/pipelines/train/rlhf.py:61-115]().

### Comparison with Offline Methods

| Feature | PPO (`ppo`) | DPO/KTO (`dpo`, `kto`) |
| :--- | :--- | :--- |
| **Data Requirement** | Prompts only (online rollout) | Preference pairs or labeled responses |
| **Model Setup** | Policy, Ref, Value, Reward [swift/pipelines/train/rlhf.py:121] | Policy, Ref [swift/rlhf_trainers/dpo_trainer.py:53] |
| **Trainer Class** | `PPOTrainer` [swift/rlhf_trainers/ppo_trainer.py:24] | `DPOTrainer` / `KTOTrainer` [swift/rlhf_trainers/dpo_trainer.py:49] |
| **Loss Type** | PPO Objective | Sigmoid, IPO, Hinge, etc. [swift/rlhf_trainers/dpo_trainer.py:67] |

Sources: [swift/rlhf_trainers/rlhf_mixin.py:20-141](), [swift/rlhf_trainers/dpo_trainer.py:49-152](), [swift/rlhf_trainers/kto_trainer.py:24-130]()

---

# Page: Reward Functions and Reward Models

# Reward Functions and Reward Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/GRPO/DeveloperGuide/gym_env.md](docs/source/Instruction/GRPO/DeveloperGuide/gym_env.md)
- [docs/source/Instruction/GRPO/DeveloperGuide/reward_function.md](docs/source/Instruction/GRPO/DeveloperGuide/reward_function.md)
- [docs/source/Instruction/GRPO/DeveloperGuide/reward_model.md](docs/source/Instruction/GRPO/DeveloperGuide/reward_model.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md](docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md](docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md](docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md)
- [examples/train/grpo/external/vllm_gym.sh](examples/train/grpo/external/vllm_gym.sh)
- [examples/train/grpo/internal/vllm_72b_4gpu.sh](examples/train/grpo/internal/vllm_72b_4gpu.sh)
- [examples/train/grpo/internal/vllm_lora_qwenvl72b.sh](examples/train/grpo/internal/vllm_lora_qwenvl72b.sh)
- [examples/train/grpo/internal/vllm_multi_turn.sh](examples/train/grpo/internal/vllm_multi_turn.sh)
- [examples/train/grpo/plugin/plugin.py](examples/train/grpo/plugin/plugin.py)
- [examples/train/grpo/plugin/run_external_reward_model.sh](examples/train/grpo/plugin/run_external_reward_model.sh)
- [swift/rewards/orm.py](swift/rewards/orm.py)
- [swift/rewards/rm_plugin.py](swift/rewards/rm_plugin.py)
- [swift/rollout/agent_loop.py](swift/rollout/agent_loop.py)
- [swift/rollout/multi_turn.py](swift/rollout/multi_turn.py)
- [tests/rollout/test_exact_token_io.py](tests/rollout/test_exact_token_io.py)
- [tests/utils/test_genrm_reward_scores.py](tests/utils/test_genrm_reward_scores.py)
- [tests/utils/test_math_orm_expressions.py](tests/utils/test_math_orm_expressions.py)
- [tests/utils/test_multiturn_length_rewards.py](tests/utils/test_multiturn_length_rewards.py)
- [tests/utils/test_rewards.py](tests/utils/test_rewards.py)
- [tests/utils/test_toolbench_reward.py](tests/utils/test_toolbench_reward.py)

</details>



## Purpose and Scope
This document details the reward architecture within the `modelscope/ms-swift` reinforcement learning framework (`swift/rewards`). It covers synchronous and asynchronous Outcome Reward Models (`ORM` and `AsyncORM`), built-in rule-based rewards (mathematical accuracy, output formatting, toolbench/ReAct parsing, and length-penalty functions like cosine and soft-overlong rewards), generative and discriminative reward model plugins (`rm_plugin`), and the mechanism for authoring custom reward functions via external plugins.

---

## 1. Outcome Reward Models (ORM) and AsyncORM Architecture

The core evaluation framework for reinforcement learning algorithms (such as GRPO) relies on outcome reward models that score generated text completions against dataset ground-truth columns. The base classes `ORM` and `AsyncORM` are defined in `[swift/rewards/orm.py:16-67]()`.

- **`ORM`**: Synchronous base class. Subclasses implement a synchronous `__call__(self, **kwargs) -> List[float]` method [[swift/rewards/orm.py:16-32]()]. Synchronous reward functions are executed sequentially by the trainer [].
- **`AsyncORM`**: Asynchronous base class designed for reward functions involving external I/O operations (such as HTTP API calls or database queries) [[swift/rewards/orm.py:34-60]()]. Async reward functions are executed concurrently using `asyncio.gather`, accelerating evaluation pipelines [].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        GRPOTrainer["score_completions"] --> CheckType{"Is AsyncORM?"}
        CheckType -- "No" --> SyncExec["ORM.__call__ (Sequential)"]
        CheckType -- "Yes" --> AsyncExec["AsyncORM.__call__ (asyncio.gather)"]
        SyncExec --> ReturnScores["List[float] Reward Scores"]
        AsyncExec --> ReturnScores
    end

    subsources ["Source Files"]
        S1["swift/rewards/orm.py:16-67"]
    end
```

Sources: `[swift/rewards/orm.py:16-67]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:48-82]()`

---

## 2. Built-In Reward Functions

`swift/rewards/orm.py` provides several standard rule-based and heuristics-driven reward functions used in reasoning and tool-calling models [[swift/rewards/orm.py:69-165]()]:

1. **`MathAccuracy`**: Evaluates mathematical equivalence using the `math_verify` and `latex2sympy2_extended` packages [[swift/rewards/orm.py:69-120]()]. It parses `<answer>` XML tags or falls back to robust regex extraction to compare student responses with solution ground truths.
2. **`Format` and `ReActFormat`**: Validates strict structural adherence to system formatting rules, checking for `<answer>...</answer>` tags or ReAct Action/Action Input syntax [[swift/rewards/orm.py:123-139]()].
3. **`CosineReward`**: Implements length-dependent reward shaping based on answer correctness [[swift/rewards/orm.py:141-165]()]. Correct answers receive a decreasing reward as length increases to deter verbosity, while incorrect answers receive an increasing reward with length to encourage deeper chain-of-thought exploration [].
4. **`SoftOverlong`**: Applies a linear punishment interval once generation length approaches the configured maximum ceiling limits [].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        InputCompletions["completions, solution, response_token_ids"] --> MathAcc["MathAccuracy.__call__"]
        InputCompletions --> FormatCheck["Format.__call__"]
        InputCompletions --> Cosine["CosineReward.__call__"]
        Cosine --> CosFn["CosineReward.cosfn"]
    end

    subsources ["Source Files"]
        S1["swift/rewards/orm.py:69-165"]
    end
```

Sources: `[swift/rewards/orm.py:69-165]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:83-147]()`, `[tests/utils/test_multiturn_length_rewards.py:14-55]()`

---

## 3. Reward Model Plugins (`rm_plugin`)

The `swift/rewards/rm_plugin.py` module integrates external reward models into the training loop, supporting both discriminative classification models with value heads and LLM-as-a-judge generative reward models [[swift/rewards/rm_plugin.py:1-142]()].

- **`DefaultRMPlugin`**: Wraps classification reward models possessing a value head (output dimension 1). It encodes text inputs via the template, processes them through the model under `torch.inference_mode()`, and extracts logits[:, 0] as scalar rewards [[swift/rewards/rm_plugin.py:21-40]()].
- **`GenRMPlugin`**: Implements a generative LLM-as-a-judge reward model utilizing `TransformersEngine` for batch inference [[swift/rewards/rm_plugin.py:42-93]] alongside regex-based score extraction (`extract_reward`) [[swift/rewards/rm_plugin.py:123-142]()].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        PluginCall["GenRMPlugin.__call__"] --> Prep["GenRMPlugin.prepare_rm_inputs"]
        Prep --> Engine["TransformersEngine.infer"]
        Engine --> Extract["GenRMPlugin.extract_reward"]
        Extract --> Tensor["torch.tensor (Shape: N,)"]
    end

    subsources ["Source Files"]
        S1["swift/rewards/rm_plugin.py:21-142"]
    end
```

Sources: `[swift/rewards/rm_plugin.py:21-142]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:7-79]()`

---

## 4. Writing Custom Rewards and External Plugins

Users can define custom synchronous or asynchronous reward functions and inject them into training via external plugin scripts and the `--external_plugins` CLI argument [[examples/train/grpo/plugin/plugin.py:23-35]] [].

- **Plugin Registration**: Custom classes inherit from `ORM` or `AsyncORM`, implement `__call__`, and populate the global `orms` registry dictionary [[examples/train/grpo/plugin/plugin.py:23-91]()].
- **Accessing State & Dataset Columns**: Reward methods can accept dataset columns (e.g., `solution`, `nums`) and training metadata (`trainer_state`) explicitly as keyword arguments or via `kwargs.get(...)` [].
- **External Model Deployment**: For large reward models (e.g., 72B parameters), models can be served independently using `swift deploy` or `vllm serve`, and queried via standard OpenAI client SDKs inside custom reward functions [[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:82-142]()].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CustomClass["CountdownORM(ORM)"] --> Register["orms['external_countdown'] = CountdownORM"]
        Register --> CLI["--external_plugins plugin.py --reward_funcs external_countdown"]
        CLI --> Trainer["GRPOTrainer execution loop"]
    end

    subsources ["Source Files"]
        S1["examples/train/grpo/plugin/plugin.py:1-92"]
        S2["docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:1-47"]
    end
```

Sources: `[examples/train/grpo/plugin/plugin.py:1-92]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:1-47]()`, `[docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:1-142]()`

---

# Page: Knowledge Distillation (GKD)

# Knowledge Distillation (GKD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Distillation.md](docs/source/Instruction/Distillation.md)
- [docs/source_en/Instruction/Distillation.md](docs/source_en/Instruction/Distillation.md)
- [swift/megatron/trainers/gkd_trainer.py](swift/megatron/trainers/gkd_trainer.py)
- [swift/megatron/trainers/grpo_trainer.py](swift/megatron/trainers/grpo_trainer.py)
- [swift/megatron/trainers/rollout_mixin.py](swift/megatron/trainers/rollout_mixin.py)
- [swift/pipelines/infer/rollout.py](swift/pipelines/infer/rollout.py)
- [swift/pipelines/train/rlhf.py](swift/pipelines/train/rlhf.py)
- [swift/ray/megatron/gkd_trainer.py](swift/ray/megatron/gkd_trainer.py)
- [swift/ray/megatron/grpo_trainer.py](swift/ray/megatron/grpo_trainer.py)
- [swift/rl_core/data.py](swift/rl_core/data.py)
- [swift/rlhf_trainers/gkd_helpers.py](swift/rlhf_trainers/gkd_helpers.py)
- [swift/rlhf_trainers/gkd_trainer.py](swift/rlhf_trainers/gkd_trainer.py)
- [swift/rlhf_trainers/grpo_trainer.py](swift/rlhf_trainers/grpo_trainer.py)
- [swift/rlhf_trainers/rollout_mixin.py](swift/rlhf_trainers/rollout_mixin.py)
- [swift/rlhf_trainers/utils.py](swift/rlhf_trainers/utils.py)
- [swift/rlhf_trainers/vllm_client.py](swift/rlhf_trainers/vllm_client.py)
- [swift/utils/import_utils.py](swift/utils/import_utils.py)
- [tests/train/test_vllm_weight_sync.py](tests/train/test_vllm_weight_sync.py)
- [tests/utils/test_import_utils.py](tests/utils/test_import_utils.py)
- [tests/utils/test_teacher_adapters.py](tests/utils/test_teacher_adapters.py)

</details>



This page covers **Generalized Knowledge Distillation (GKD)** and its self-distillation variants (including OPSD, RLSD, and SDAR) as implemented in `ms-swift`: their loss functions, teacher adapters, training modes, and how they differ from standard Supervised Fine-Tuning (SFT). GKD is accessible via `swift rlhf --rlhf_type gkd`. For an overview of all RLHF methods, see [4.3](). For GRPO-specific details, see [4.3.1]().

---

## 1. Overview and Scope

Standard SFT trains models on discrete ground-truth labels using cross-entropy loss, which punishes any deviation from the target token regardless of probability mass elsewhere [docs/source_en/Megatron-SWIFT/GKD.md:28-29](). In contrast, Knowledge Distillation (GKD) transfers soft probability distributions from a **teacher model** to a **student model** across the entire vocabulary at each token position [docs/source_en/Megatron-SWIFT/GKD.md:5-6](). 

`ms-swift` implements GKD via `GKDTrainer` (`[swift/rlhf_trainers/gkd_trainer.py:50-54]()`) and `MegatronGKDTrainer` (`[swift/megatron/trainers/gkd_trainer.py:32-35]()`), supporting:
- **Online (On-Policy) Generation**: Using `vLLM` rollout engines to have the student generate responses dynamically during training (`[swift/rlhf_trainers/gkd_trainer.py:73-74]()`, `[swift/megatron/trainers/gkd_trainer.py:63-64]()`).
- **Self-Distillation Variants**: OPSD (On-Policy Self-Distillation), RLSD (Reinforcement Learning Self-Distillation), and SDAR (Self-Distillation with Advantage Reweighting) (`[swift/rlhf_trainers/gkd_helpers.py:23-48]()`, `[swift/rl_core/advantage.py:42-44]()`).
- **Teacher Adapters**: Leveraging frozen teacher models, external API endpoints, or base models via adapter disabling (`[swift/megatron/trainers/gkd_trainer.py:44-46]()`, `[swift/rlhf_trainers/gkd_trainer.py:57-58]()`).

Sources: [swift/rlhf_trainers/gkd_trainer.py:50-54](), [swift/megatron/trainers/gkd_trainer.py:32-35](), [swift/rlhf_trainers/gkd_helpers.py:23-48]()

---

## 2. Loss Function and JSD Divergence

The core optimization objective in GKD is a generalized Jensen-Shannon Divergence (JSD) loss between student logits $P_S$ and teacher logits $P_T$, parameterized by the interpolation coefficient $\beta \in [0, 1]$ (`[swift/megatron/trainers/gkd_trainer.py:39-42]()`, `[swift/rlhf_trainers/gkd_loss.py:46-95]()`):

$$D_{\text{JSD}(\beta)}(P_T, P_S) = \beta \cdot \text{KL}(P_T \| M) + (1-\beta) \cdot \text{KL}(P_S \| M)$$

where the mixture distribution is $M = \beta \cdot P_T + (1-\beta) \cdot P_S$.

| $\beta$ Value | Divergence Type | Behavior & Focus |
|---|---|---|
| `0.0` | Forward KL | Mode-covering: student covers the full teacher distribution (`[docs/source_en/Megatron-SWIFT/GKD.md:28]()`) |
| `0.5` | Symmetric JSD | Balanced interpolation between mode-covering and mode-seeking (Default, `[docs/source_en/Megatron-SWIFT/GKD.md:29]()`) |
| `1.0` | Reverse KL | Mode-seeking: student concentrates on teacher's probability peaks (`[docs/source_en/Megatron-SWIFT/GKD.md:29]()`) |

When using local teachers, `ms-swift` integrates with `liger_kernel` via `LigerFusedLinearJSDLoss` for memory-efficient fused JSD computation (`[swift/rlhf_trainers/gkd_trainer.py:29-33]`, `[swift/rlhf_trainers/gkd_trainer.py:146-151]()`).

Sources: [swift/rlhf_trainers/gkd_loss.py:46-95](), [swift/megatron/trainers/gkd_trainer.py:39-42](), [swift/rlhf_trainers/gkd_trainer.py:29-33]()

---

## 3. Teacher Adapters and Self-Distillation

GKD supports multiple configurations for obtaining teacher distributions:

1. **Explicit Teacher Model**: A separate model loaded via `--teacher_model` with optional `--teacher_adapters` (`[swift/pipelines/train/rlhf.py:89-106]()`).
2. **External Teacher API**: Fetching top-$k$ logprobs from an external vLLM server via `build_teacher_requests` and `assemble_teacher_output` (`[swift/rlhf_trainers/gkd_helpers.py:83-140]()`).
3. **Self-Distillation**: Using the student model itself as a teacher. In Megatron and HF trainers, this is activated via `disable_adapter()` on the student model, avoiding the memory overhead of loading a second full model (`[swift/megatron/trainers/gkd_trainer.py:44-46]`, `[swift/pipelines/train/rlhf.py:126-145]()`).

Sources: [swift/pipelines/train/rlhf.py:89-145](), [swift/rlhf_trainers/gkd_helpers.py:83-140](), [swift/megatron/trainers/gkd_trainer.py:44-46]()

---

## 4. Self-Distillation Variants (OPSD, RLSD, SDAR)

In addition to standard token-level JSD distillation, `ms-swift` implements specialized self-distillation algorithms:

- **OPSD (On-Policy Self-Distillation)**: Encodes a privileged "teacher view" (`teacher_prompt` + shared on-policy response) separately from the student view (`[swift/rlhf_trainers/gkd_helpers.py:23-48]`, `[swift/rlhf_trainers/gkd_helpers.py:65-80]()`). The student generates tokens on-policy, but the teacher evaluates them under a more informative prompt context.
- **RLSD (Reinforcement Learning Self-Distillation)**: Applies reinforcement learning reweighting adjustments to distillation samples via `apply_rlsd_reweight` (`[swift/rl_core/advantage.py:42-44]()`).
- **SDAR (Self-Distillation with Advantage Reweighting)**: Computes specialized loss scaling using advantage estimates via `compute_sdar_loss` (`[swift/rl_core/advantage.py:42-44]()`).

Sources: [swift/rlhf_trainers/gkd_helpers.py:23-80](), [swift/rl_core/advantage.py:42-44]()

---

## 5. Data Flow and Training Modes

Training steps alternate between on-policy generation and dataset off-policy loading based on the probability parameter `lmbda` (`[swift/megatron/trainers/gkd_trainer.py:42]`, `[swift/megatron/trainers/gkd_trainer.py:133-157]()`):

```mermaid
flowchart TD
    A["_determine_data_source() (swift/megatron/trainers/gkd_trainer.py)"] --> B{"random() < lmbda?"}
    B -- "Yes" --> C{"use_vllm enabled?"}
    C -- "Yes" --> D["DataSource.STUDENT\n(On-Policy generation via vLLM)"]
    C -- "No" --> E["DataSource.DATASET\n(Fallback with warning)"]
    B -- "No" --> F["DataSource.DATASET\n(Off-Policy dataset responses)"]
```
Sources: [swift/megatron/trainers/gkd_trainer.py:133-157](), [swift/rlhf_trainers/gkd_loss.py:18-21]()

### Code Entity Association (Natural Language to Code Space)

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Prompt["User Prompt & Context"]
        Response["Student / Teacher Response"]
    end

    subgraph "Code Entity Space"
        Sample["GKDSample / OnPolicySample (swift/rl_core/data.py)"]
        Encoder["encode_gkd_samples (swift/rlhf_trainers/gkd_helpers.py)"]
        Trainer["GKDTrainer.compute_loss (swift/rlhf_trainers/gkd_trainer.py)"]
        Loss["gkd_loss (swift/rlhf_trainers/gkd_loss.py)"]
    end

    Prompt --> Sample
    Sample --> Encoder
    Encoder --> Trainer
    Trainer --> Loss
    Loss --> Response
```
Sources: [swift/rl_core/data.py:100-120](), [swift/rlhf_trainers/gkd_helpers.py:51-80](), [swift/rlhf_trainers/gkd_trainer.py:117-155](), [swift/rlhf_trainers/gkd_loss.py:46-50]()

---

## 6. Configuration Parameters

The GKD subsystem is configured via `RLHFArguments` (`[swift/arguments/rlhf_args.py:41-90]()`) and exposed through CLI flags under `swift rlhf --rlhf_type gkd`:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `--rlhf_type` | `str` | `gkd` | Must be set to `gkd` to launch distillation training (`[swift/pipelines/train/rlhf.py:24-25]()`). |
| `--teacher_model` | `str` | `None` | Path or model ID for the teacher model (`[swift/pipelines/train/rlhf.py:64-98]()`). |
| `--teacher_model_server` | `str` | `None` | External API URL for fetching teacher logprobs (`[swift/rlhf_trainers/gkd_trainer.py:57-58]()`). |
| `--beta` | `float` | `0.5` | JSD interpolation parameter $\beta$ (`[swift/megatron/trainers/gkd_trainer.py:40]()`). |
| `--lmbda` | `float` | `0.5` | On-policy sampling probability $\lambda$ (`[swift/megatron/trainers/gkd_trainer.py:42]()`). |
| `--temperature` | `float` | `0.9` | Temperature scaling factor for logits (`[swift/megatron/trainers/gkd_trainer.py:41]()`). |
| `--sft_alpha` | `float` | `0.0` | Weight coefficient for supplementary SFT loss (`[swift/megatron/trainers/gkd_trainer.py:47]()`). |
| `--gkd_logits_topk` | `int` | `None` | Restrict teacher logprobs to top-$k$ elements (`[swift/megatron/trainers/gkd_trainer.py:50]()`). |

Sources: [swift/arguments/rlhf_args.py:41-90](), [swift/pipelines/train/rlhf.py:24-98](), [swift/megatron/trainers/gkd_trainer.py:39-50]()

---

# Page: Distributed Training with Standard Frameworks

# Distributed Training with Standard Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json](examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json)
- [examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh](examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh)
- [swift/callbacks/activation_cpu_offload.py](swift/callbacks/activation_cpu_offload.py)
- [swift/model/fsdp.py](swift/model/fsdp.py)
- [swift/model/npu_patch/fsdp.py](swift/model/npu_patch/fsdp.py)
- [swift/utils/__init__.py](swift/utils/__init__.py)
- [swift/utils/torch_utils.py](swift/utils/torch_utils.py)
- [swift/utils/transformers_utils.py](swift/utils/transformers_utils.py)
- [swift/utils/utils.py](swift/utils/utils.py)
- [tests/models/test_qwen4_exp_fsdp.py](tests/models/test_qwen4_exp_fsdp.py)

</details>



## Purpose and Scope

This page covers the distributed training strategies available in the standard (non-Megatron) training path of `ms-swift`. This applies to commands like `swift sft`, `swift pt`, and `swift rlhf` backed by the `SwiftMixin` trainer class [tests/models/test_qwen4_exp_fsdp.py:60](). For Megatron-based large-scale parallelism (TP, PP, CP, EP), see [Megatron-SWIFT Large-Scale Training](#4.5). 

As a parent page, this section provides a high-level overview of available distributed backends—including Distributed Data Parallel (DDP), DeepSpeed ZeRO, FSDP/FSDP2, `device_map`, and Ray—and links to detailed child pages where appropriate.

Sources: [tests/models/test_qwen4_exp_fsdp.py:60]()

---

## Available Strategies at a Glance

`ms-swift` supports several distinct distributed training modes in the standard path. These strategies can often be composed, such as combining `device_map` with DDP or layering sequence parallelism on top of DeepSpeed.

| Strategy | Parallelism Kind | Primary Use Case | Key CLI / Config Argument |
|---|---|---|---|
| **DDP** | Data | Standard multi-GPU, single or multi-node | `NPROC_PER_NODE` env var [examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh:20-20]() |
| **DeepSpeed ZeRO2** | Data + optimizer state sharding | Reduce optimizer memory overhead | `--deepspeed zero2` |
| **DeepSpeed ZeRO3** | Data + full parameter sharding | Extremely large models | `--deepspeed zero3` |
| **FSDP / FSDP2** | Full sharding (HuggingFace-native) | Alternative to ZeRO3 | `--fsdp` [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json:3-3]() |
| **device_map** | Model (pipeline/tensor-like) | Models exceeding single-GPU VRAM | `--device_map auto` |
| **Sequence Parallelism** | Sequence dimension | Long-context training | `--sequence_parallel_size N` |

Sources: [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json:3-3](), [examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh:20-20]()

---

## System Architecture and Strategy Selection

The dispatch and initialization of distributed training depend on process configuration utilities in `swift.utils.env` and `swift.utils.torch_utils`, which initialize process groups [swift/utils/__init__.py:8-9]() and configure device bindings [swift/utils/torch_utils.py:169-178]().

**Diagram: Distributed Strategy Selection Flow**

```mermaid
flowchart TD
    A["CLI Entry / env vars"] --> B{"NPROC_PER_NODE > 1?"}
    B -- "No" --> C["Single process execution"]
    B -- "Yes" --> D["torchrun launch process group"]

    C --> E{"--device_map set?"}
    E -- "No" --> F["Single accelerator execution"]
    E -- "Yes (auto/json)" --> G["is_mp() == True\nDataLoaderDispatcher"]

    D --> H{"--deepspeed set?"}
    H -- "zero2/zero3/config" --> I["is_deepspeed_zero3_enabled\nDeepSpeed ZeRO Engine"]
    H -- "No" --> J{"--fsdp set?"}
    J -- "Yes" --> K["is_fsdp_enabled\nFSDP/FSDP2 Engine"]
    J -- "No" --> L{"--device_map set?"}
    L -- "Yes" --> M["is_mp_ddp() == True\nDataLoaderDispatcher\n+ DDP"]
    L -- "No" --> N["Pure DDP\nDataLoaderShard"]

    I --> O{"--sequence_parallel_size > 1?"}
    N --> O
    K --> O
    O -- "Yes" --> P["SequenceParallelDispatcher\nSequenceParallelSampler"]
    O -- "No" --> Q["Standard DataLoader path"]
```

Sources: [swift/utils/__init__.py:8-9](), [swift/utils/torch_utils.py:169-178]()

---

**Diagram: Code Entity Mapping for Distributed Training**

```mermaid
classDiagram
    class SwiftMixin {
        +template: Template
        +optimizer_callback: OptimizerCallback
        +_get_data_collator()
        +_fix_gradient_checkpointing()
    }

    class TrainArgumentsMixin {
        +ds3_gather_for_generation: bool
        +resume_only_model: bool
        +ddp_backend: str
        +ddp_timeout: int
        +per_device_train_batch_size: int
        +gradient_accumulation_steps: int
    }

    class FSDPParameterFilter {
        +model_parameters_storage: set
        +__call__(tensor)
        +update_model_parameters(model)
    }

    class CpuOffloadHookWithOffloadHandler {
        +offload_handler: OffloadHandler
        +__enter__()
        +__exit__()
    }

    SwiftMixin --> TrainArgumentsMixin : "reads arguments"
    FSDPParameterFilter --> SwiftMixin : "filters sharded parameters"
    CpuOffloadHookWithOffloadHandler --> SwiftMixin : "manages activation offload"
```

Sources: [tests/models/test_qwen4_exp_fsdp.py:60](), [swift/callbacks/activation_cpu_offload.py:46-61](), [swift/callbacks/activation_cpu_offload.py:77-110]()

---

## Core Distributed Backends

### Distributed Data Parallelism (DDP)
DDP replicates the model across all participating ranks, sharding the dataset across processes. Gradients are synchronized using PyTorch's native `distributed` communication primitives (`dist.barrier`, `dist.broadcast`) managed via utilities like `safe_ddp_context` [swift/utils/torch_utils.py:95-121]().

### DeepSpeed and FSDP Integration
For models too large to fit in a single GPU's memory under DDP, memory-reduction backends shard optimizer states, gradients, or model parameters.
* **DeepSpeed ZeRO**: Supports ZeRO-1, ZeRO-2, and ZeRO-3 stages via `--deepspeed`.
* **FSDP / FSDP2**: Fully Sharded Data Parallelism natively integrated through Accelerate and custom hooks (such as `_patched_fsdp2_load_full_state_dict` in `swift/model/fsdp.py` [swift/model/fsdp.py:12-41]() and NPU FSDP preparation patches [swift/model/npu_patch/fsdp.py:48-51]()).

For complete configuration details, see [DeepSpeed and FSDP Integration](#4.4.1).

Sources: [swift/utils/torch_utils.py:95-121](), [swift/model/fsdp.py:12-41](), [swift/model/npu_patch/fsdp.py:48-51]()

---

## Advanced Distributed Subsystems

### Sequence Parallelism
When training on exceptionally long sequences, sequence parallelism divides tensor activations along the sequence dimension across a process group. This integrates with custom sequence samplers and dispatchers.
* For details, see [Sequence Parallelism](#4.4.2).

### Ray-Based Distributed Execution
`ms-swift` provides Ray integration for elastic worker management, multi-node resource allocation, actor-based model workers (such as Megatron model workers), and Ray-backed RLHF trainers (like GRPO and GKD).
* For details, see [Ray-Based Distributed Execution](#4.4.3).

Sources: [swift/utils/__init__.py:7-9]()

---

# Page: DeepSpeed and FSDP Integration

# DeepSpeed and FSDP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Command-line-parameters.md](docs/source/Instruction/Command-line-parameters.md)
- [docs/source_en/Instruction/Command-line-parameters.md](docs/source_en/Instruction/Command-line-parameters.md)
- [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json](examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json)
- [examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh](examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh)
- [swift/callbacks/activation_cpu_offload.py](swift/callbacks/activation_cpu_offload.py)
- [swift/model/fsdp.py](swift/model/fsdp.py)
- [swift/model/npu_patch/fsdp.py](swift/model/npu_patch/fsdp.py)
- [swift/trainers/arguments.py](swift/trainers/arguments.py)
- [swift/trainers/mixin.py](swift/trainers/mixin.py)
- [swift/utils/transformers_utils.py](swift/utils/transformers_utils.py)
- [tests/models/test_qwen4_exp_fsdp.py](tests/models/test_qwen4_exp_fsdp.py)

</details>



This page covers how DeepSpeed ZeRO and PyTorch FSDP / FSDP2 are integrated into the ms-swift standard (non-Megatron) training stack (`swift sft`, `swift pt`, `swift rlhf`). It focuses on configuration, ms-swift-specific parameters, and behavior specific to these backends when combined with PEFT adapters, custom state-dict hooks (`swift/model/fsdp.py`), and activation CPU offloading (`swift/callbacks/activation_cpu_offload.py`).

For the broader context of distributed training options (DDP, device_map, Ray), see [4](). For sequence parallelism, see [4.4.2](). For Megatron-based large-scale parallelism, see [4.5]().

---

## Overview

ms-swift delegates distributed training to the HuggingFace `Trainer` and `Accelerator`, which interface with DeepSpeed and PyTorch FSDP. ms-swift enhances these paths with:
- Shorthand config aliases (`zero2`, `zero3`) for built-in DeepSpeed JSON configs.
- ZeRO-3 parameter consolidation fixes for PEFT/LoRA models during checkpointing [swift/trainers/mixin.py:518-546]().
- Custom FSDP2 state-dict patching for DTensors and ordinary buffer synchronization [swift/model/fsdp.py:8-41]().
- An activation CPU offload callback registered automatically when configured [swift/callbacks/activation_cpu_offload.py:77-111]().
- Hardware-specific FSDP / FSDP2 patches for Ascend NPU environments [swift/model/npu_patch/fsdp.py:14-69]().

Sources: [swift/trainers/mixin.py:30-31](), [swift/model/fsdp.py:8-41](), [swift/callbacks/activation_cpu_offload.py:77-111]()

---

## DeepSpeed Integration

### Enabling DeepSpeed

DeepSpeed is activated through the `--deepspeed` flag in the command-line interface or configuration dataclasses. It accepts:
- Shorthands: `zero2` or `zero3`.
- File paths: A custom DeepSpeed JSON configuration file.

**Example execution command:**
```shell
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
NPROC_PER_NODE=8 \
swift rlhf \
    --rlhf_type grpo \
    --model Qwen/Qwen3.5-2B \
    --dataset 'modelscope/gsm8k' \
    --tuner_type full \
    --deepspeed zero2 \
    --num_generations 8
```

Sources: [docs/source_en/Instruction/Command-line-parameters.md:31-32](), [swift/trainers/arguments.py:70-71]()

---

### ZeRO-2 vs ZeRO-3 and Advanced Parameters

- **ZeRO Stage 2**: Shards optimizer states and gradients across data-parallel ranks while retaining full model parameters on each rank. This is standard for LoRA and QLoRA fine-tuning.
- **ZeRO Stage 3**: Shards model parameters in addition to optimizer states and gradients, gathering them dynamically during forward/backward passes.

**ms-swift-specific DeepSpeed parameters** defined in `TrainArgumentsMixin` [swift/trainers/arguments.py:19-118]():
- `ds3_gather_for_generation`: Controls whether model parameters are gathered for generation during evaluation under ZeRO-3 (default: `True`) [swift/trainers/arguments.py:72-73]().
- `deepspeed_autotp_size`: Configures DeepSpeed AutoTP size [swift/trainers/arguments.py:117]().
- `zero_hpz_partition_size`: Specifies the secondary partition size for ZeRO-HPZ [swift/trainers/arguments.py:118]().

```mermaid
graph TD
    subgraph "DeepSpeed ZeRO Configuration Space"
        Z2["ZeRO-2: Shards Gradients & Optimizer States"]
        Z3["ZeRO-3: Shards Parameters, Gradients & Optimizer States"]
        HPZ["zero_hpz_partition_size"]
        AUTOTP["deepspeed_autotp_size"]
        GEN["ds3_gather_for_generation"]
    end

    Z3 --> HPZ
    Z3 --> AUTOTP
    Z3 --> GEN

    subgraph "Code Entities"
        TM["TrainArgumentsMixin\n(swift/trainers/arguments.py)"]
        SM["SwiftMixin\n(swift/trainers/mixin.py)"]
    end

    TM --> Z2
    TM --> Z3
    SM --> GEN
```
Sources: [swift/trainers/arguments.py:70-73](), [swift/trainers/arguments.py:116-118]()

---

### ZeRO-3 and PEFT/LoRA Consolidation

When training PEFT/LoRA models with ZeRO-3, base model parameters are frozen while adapter parameters are trainable. HuggingFace's ZeRO-3 state-dict consolidation routine uses an `exclude_frozen_parameters` flag. `SwiftMixin` patches this behavior to ensure adapter weights and frozen parameters are correctly consolidated without duplication or omissions [swift/trainers/mixin.py:518-546]().

Sources: [swift/trainers/mixin.py:518-546]()

---

## FSDP and FSDP2 Integration

### Enabling FSDP / FSDP2

PyTorch Fully Sharded Data Parallel (FSDP) and FSDP2 are configured via `--fsdp` and `--fsdp_config`. Setting `"fsdp_version": 2` inside the FSDP configuration triggers PyTorch FSDP2 via Accelerate [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json:1-16]().

**Example FSDP2 training script snippet:**
```bash
swift sft \
    --model "${MODEL}" \
    --tuner_type lora \
    --fsdp "full_shard auto_wrap" \
    --fsdp_config "./examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json"
```

Sources: [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json:1-16](), [examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh:1-54]()

---

### FSDP2 State Dict Loading (`swift/model/fsdp.py`)

FSDP2 introduces `DTensor` sharded representations. When loading full state dicts checkpointed from non-FSDP runs, ms-swift patches `accelerate.utils.fsdp_utils.fsdp2_load_full_state_dict` in `swift/model/fsdp.py` [swift/model/fsdp.py:8-41]() to separate `DTensor` parameter handling from ordinary non-sharded buffers.

```mermaid
flowchart TD
    subgraph "Code Space: swift/model/fsdp.py"
        API["_patched_fsdp2_load_full_state_dict()\n(swift/model/fsdp.py:12)"]
        HOOK1["filter_buffers()\n(swift/model/fsdp.py:19)"]
        HOOK2["restore_buffers()\n(swift/model/fsdp.py:31)"]
        ORIG["_original_fsdp2_load_full_state_dict()\n(accelerate.utils.fsdp_utils)"]
    end

    API --> HOOK1
    HOOK1 -->|"Broadcast ordinary buffers"| ORIG
    ORIG --> HOOK2
    HOOK2 -->|"Restore buffer state dict"| API
```

1. `filter_buffers` intercepts ordinary non-DTensor buffers during state dict loading [swift/model/fsdp.py:19-29]().
2. Rank 0 broadcasts ordinary tensor weights across distributed ranks [swift/model/fsdp.py:23-27]().
3. `restore_buffers` reinstates buffers into the module state dict before FSDP2 finalizes loading [swift/model/fsdp.py:31-35]().

Sources: [swift/model/fsdp.py:8-41]()

---

### FSDP Activation CPU Offload Callback

When `"activation_cpu_offload": true` is specified in `--fsdp_config`, `TrainArgumentsMixin` [swift/trainers/arguments.py:19-118]() automatically appends the `activation_cpu_offload` callback [swift/callbacks/activation_cpu_offload.py:77-111](). This utilizes `CpuOffloadHookWithOffloadHandler` and `OffloadHandler` to push saved activation tensors to host memory during forward passes and pop them back during backward computations.

Sources: [swift/trainers/arguments.py:232-234](), [swift/callbacks/activation_cpu_offload.py:77-111]()

---

### NPU-Specific FSDP Patches

For Ascend NPU hardware, ms-swift provides `swift/model/npu_patch/fsdp.py` [swift/model/npu_patch/fsdp.py:1-92]() which wraps FSDP2 preparation to cast parameters to `torch.float32` early when needed [swift/model/npu_patch/fsdp.py:14-43](), preventing dtype mismatch errors in Accelerate's flattening logic on NPU devices.

Sources: [swift/model/npu_patch/fsdp.py:14-69]()

---

## Argument and Class Relationships

The following diagram maps the training argument dataclasses and training mixins governing DeepSpeed and FSDP integration to their underlying files and classes:

```mermaid
classDiagram
    class TrainArgumentsMixin {
        +bool use_liger_kernel
        +bool ds3_gather_for_generation
        +int deepspeed_autotp_size
        +int zero_hpz_partition_size
    }
    class SftArguments {
        +str fsdp
        +dict fsdp_config
        +str deepspeed
    }
    class SwiftMixin {
        +_fix_zero3_gather_all_parameters()
        +_save_checkpoint()
    }
    class FsdpPatch {
        +_patched_fsdp2_load_full_state_dict()
    }

    SftArguments --|> TrainArgumentsMixin : inherits
    SwiftMixin --> TrainArgumentsMixin : reads args
    FsdpPatch --> SwiftMixin : patches state dict
```

Sources: [swift/trainers/arguments.py:19-118](), [swift/trainers/mixin.py:70-150](), [swift/model/fsdp.py:12-41]()

---

## Summary of Distributed Training Backends

| Backend | Sharding Granularity | PEFT / LoRA Support | Activation Offload | Key Source Files |
|---|---|---|---|---|
| **DeepSpeed ZeRO-2** | Gradients & Optimizer States | Fully Supported | Supported via DeepSpeed config | [swift/trainers/arguments.py]() |
| **DeepSpeed ZeRO-3** | Parameters, Gradients, Optimizer States | Supported via `SwiftMixin` fix | Supported via DeepSpeed config | [swift/trainers/mixin.py:518-546]() |
| **FSDP / FSDP2** | Parameters, Gradients, Optimizer States | Supported | Supported via `activation_cpu_offload` callback | [swift/model/fsdp.py](), [swift/callbacks/activation_cpu_offload.py]() |

Sources: [swift/trainers/mixin.py:518-546](), [swift/model/fsdp.py:8-41](), [swift/callbacks/activation_cpu_offload.py:77-111]()

---

# Page: Sequence Parallelism

# Sequence Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/megatron/rlhf/gkd/opsd.sh](examples/megatron/rlhf/gkd/opsd.sh)
- [examples/train/rlhf/opsd/opsd.sh](examples/train/rlhf/opsd/opsd.sh)
- [examples/train/rlhf/opsd/opsd_plugin.py](examples/train/rlhf/opsd/opsd_plugin.py)
- [examples/train/sequence_parallel/sequence_parallel_qwen3_5.sh](examples/train/sequence_parallel/sequence_parallel_qwen3_5.sh)
- [swift/dataloader/dispatcher.py](swift/dataloader/dispatcher.py)
- [swift/dataset/packing.py](swift/dataset/packing.py)
- [swift/megatron/trainers/vocab_parallel_utils.py](swift/megatron/trainers/vocab_parallel_utils.py)
- [swift/sequence_parallel/__init__.py](swift/sequence_parallel/__init__.py)
- [swift/sequence_parallel/ring_utils.py](swift/sequence_parallel/ring_utils.py)
- [swift/sequence_parallel/sequence_parallel.py](swift/sequence_parallel/sequence_parallel.py)
- [swift/sequence_parallel/ulysses.py](swift/sequence_parallel/ulysses.py)
- [swift/sequence_parallel/utils.py](swift/sequence_parallel/utils.py)
- [swift/sequence_parallel/zigzag_ring_attn.py](swift/sequence_parallel/zigzag_ring_attn.py)
- [swift/sequence_parallel/zigzag_ring_attn_npu.py](swift/sequence_parallel/zigzag_ring_attn_npu.py)
- [tests/general/test_packing_multiprocessing_context.py](tests/general/test_packing_multiprocessing_context.py)
- [tests/megatron/test_vocab_parallel_grad.py](tests/megatron/test_vocab_parallel_grad.py)
- [tests/sequence_parallel/test_moe_aux_loss.py](tests/sequence_parallel/test_moe_aux_loss.py)
- [tests/sequence_parallel/test_sp_loss_grad_parity.py](tests/sequence_parallel/test_sp_loss_grad_parity.py)
- [tests/sequence_parallel/test_zigzag_ring_attn.py](tests/sequence_parallel/test_zigzag_ring_attn.py)
- [tests/sequence_parallel/test_zigzag_ring_attn_cuda_e2e.py](tests/sequence_parallel/test_zigzag_ring_attn_cuda_e2e.py)
- [tests/sequence_parallel/test_zigzag_ring_attn_npu.py](tests/sequence_parallel/test_zigzag_ring_attn_npu.py)
- [tests/sequence_parallel/test_zigzag_ring_attn_npu_e2e.py](tests/sequence_parallel/test_zigzag_ring_attn_npu_e2e.py)
- [tests/test_align/test_template/test_spark.py](tests/test_align/test_template/test_spark.py)
- [tests/train/test_chunked_cross_entropy.py](tests/train/test_chunked_cross_entropy.py)
- [tests/train/test_sp_sampling_options.py](tests/train/test_sp_sampling_options.py)
- [tests/train/test_sp_token_stats.py](tests/train/test_sp_token_stats.py)

</details>



Sequence Parallelism is a distributed training optimization technique in `ms-swift` that splits long sequences across multiple GPUs to handle sequences that exceed single-GPU memory capacity. Unlike tensor parallelism (which splits model layers) or pipeline parallelism (which splits layer stages), sequence parallelism divides the sequence dimension itself across devices.

This page documents the sequence parallelism implementation in the standard training path. For large-scale distributed training with Megatron-SWIFT including context parallelism (CP), see [4.5.1]().

---

## Purpose and Scope

Sequence parallelism in `ms-swift` enables:
- **Long sequence training**: Process sequences longer than single-GPU memory limits by partitioning them.
- **Memory optimization**: Distribute activation memory across GPUs within a sequence parallel group.
- **Efficiency**: Seamlessly combine with **padding-free** training and **packing** to maximize GPU throughput.
- **Hybrid Parallelism**: Support for **DeepSpeed Ulysses** (All-to-All based) and **Ring Attention** (P2P based) mechanisms to scale context length across both CUDA and Ascend NPU hardware.

It is currently supported in standard training workflows including SFT (Supervised Fine-Tuning), PT (Pre-training), and RLHF (GRPO/DPO).

Sources: [swift/sequence_parallel/ulysses.py:95-147](), [swift/sequence_parallel/sequence_parallel.py:64-78](), [swift/trainers/seq2seq_trainer.py:104-106]()

---

## Architecture and Data Flow

The sequence parallelism implementation bridges the gap between high-level user arguments and low-level tensor operations via a specialized data loading and hook-based execution system.

### System Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space (User Config)"
        U1[""sequence_parallel_size""]
        U2[""packing""]
        U3[""padding_free""]
    end

    subgraph "Code Entity Space (Implementation)"
        Args["BaseArguments<br/>sequence_parallel_size"]
        SPClass["SequenceParallel Class<br/>(swift/sequence_parallel/sequence_parallel.py)"]
        
        subgraph "Data Layer"
            PackDS["PackingDataset<br/>(swift/dataset/packing.py)"]
            CalcGroup["calculate_matched_group<br/>(Binpacking strategy)"]
        end

        subgraph "Execution Layer"
            DistAttn["DistributedAttention<br/>(swift/sequence_parallel/ulysses.py)"]
            SeqAllToAll["_SeqAllToAll<br/>(Autograd All-to-All)"]
            ZigZag["zigzag_ring_flash_attn_varlen_func<br/>(Ring Attention impl)"]
            LossSP["per_token_loss_func_sp<br/>(swift/trainers/utils.py)"]
        end
    end

    U1 --> Args
    U2 --> PackDS
    U3 --> PackDS
    Args --> SPClass
    PackDS --> CalcGroup
    SPClass --> DistAttn
    DistAttn --> SeqAllToAll
    DistAttn --> ZigZag
    SPClass --> LossSP
```

**Diagram: Mapping User Concepts to Code Entities**

Sources: [swift/arguments/base_args/base_args.py:106-110](), [swift/sequence_parallel/sequence_parallel.py:64-78](), [swift/sequence_parallel/ulysses.py:74-93](), [swift/dataset/packing.py:87-103](), [swift/trainers/seq2seq_trainer.py:104-106]()

---

## Key Features

### 1. Packing and Padding-free Support
In multimodal training or long-text tasks, sequences vary in length. `ms-swift` uses `PackingDataset` to minimize wasted computation.

- **Packing**: Concatenates multiple short sequences into a single `packing_length` sequence. It uses a `binpack` strategy (best-fit-decreasing) or `sequential` strategy (next-fit) [swift/dataset/packing.py:53-84]().
- **Padding-free**: When `packing` is enabled, `padding_free` is automatically set to `True` [swift/dataset/packing.py:104-105](). This ensures the model processes only valid tokens, typically using `flash_attn` varlen kernels.
- **Multiprocessing**: Packing supports multi-process execution with configurable contexts (`spawn` vs `fork`) to avoid deadlocks when CUDA or `torch.distributed` is already initialized [swift/dataset/packing.py:16-33]().

Sources: [swift/dataset/packing.py:53-84](), [swift/dataset/packing.py:87-114](), [swift/arguments/base_args/base_args.py:106-110]()

### 2. Sequence Parallel Execution and Tensor Gathering
When `sequence_parallel_size > 1`, the training loop shards the sequence dimension across the sequence parallel (SP) group. To manage distributed unpadded tensors and loss computation, specialized autograd functions are provided in `swift/sequence_parallel/utils.py`.

- **`GatherTensor`**: Autograd-supported function that gathers sharded tensors across the sequence parallel group, handling positional offsets or padding when required [swift/sequence_parallel/utils.py:13-28]().
- **`GatherLoss`**: Gathers loss and label tensors from sequence groups during distributed evaluation or per-token loss calculations [swift/sequence_parallel/utils.py:30-63]().
- **Per-Token Loss**: Standard cross-entropy is replaced by distributed-aware loss functions to compute accurate token-level statistics across sharded sequences [swift/trainers/seq2seq_trainer.py:21]().

Sources: [swift/sequence_parallel/utils.py:13-63](), [swift/trainers/seq2seq_trainer.py:101-106]()

---

## Implementation Details

### Distributed Attention Mechanisms
The `DistributedAttention` module (found in `swift/sequence_parallel/ulysses.py`) wraps local attention to enable multi-GPU context scaling.

- **Ulysses Parallelism**: Uses `all_to_all_single` to redistribute the sequence dimension across the head dimension before local attention, and reverses the operation after [swift/sequence_parallel/ulysses.py:56-71]().
- **Ring Attention**: Integrates `zigzag_ring_flash_attn_varlen_func` which implements a P2P communication ring for Q, K, and V tensors under CUDA [swift/sequence_parallel/zigzag_ring_attn.py:165-189]().
- **NPU Optimization**: For Ascend NPU hardware, specialized kernels like `npu_fusion_attention` and `npu_fusion_attention_grad` are utilized within `swift/sequence_parallel/zigzag_ring_attn_npu.py` to maintain high performance [swift/sequence_parallel/zigzag_ring_attn_npu.py:112-147]().

### Data Flow and Autograd Architecture

```mermaid
graph TB
    subgraph "Execution Pipeline Space"
        Input["Token Inputs / Embeddings"] --> Prep["SequenceParallel.prepare_inputs()"]
        Prep --> DistAttn["DistributedAttention.forward()"]
        
        subgraph "Attention Sharding"
            DistAttn -->|Sp World Size > 1| Ulysses["_SeqAllToAll (Ulysses)"]
            DistAttn -->|Ring World Size > 1| Ring["zigzag_ring_flash_attn_varlen_func"]
        end
        
        Ulysses --> LocalAttn["Local Attention Computation"]
        Ring --> LocalAttn
        
        LocalAttn --> LossComp["Per-Token Loss Function"]
        LossComp --> Gather["GatherLoss / GatherTensor"]
        Gather --> Backprop["Backward Pass & Gradient Split"]
    end
```

**Diagram: Sequence Parallel Data Flow and Execution Pipeline**

Sources: [swift/sequence_parallel/ulysses.py:110-147](), [swift/sequence_parallel/utils.py:13-63](), [swift/sequence_parallel/sequence_parallel.py:64-78]()

### Masking and Position IDs
Sequence parallelism requires careful handling of causal masks and position IDs:
- **Mask Patcher**: `SequenceParallel` patches `transformers.masking_utils` to ensure that causal masks are correctly generated for the full global sequence even when local ranks only see shards [swift/sequence_parallel/sequence_parallel.py:85-151]().
- **Position IDs**: Real position IDs are managed to support `mrope` (multimodal RoPE) and other specialized embeddings that depend on the absolute position in the sequence [swift/sequence_parallel/sequence_parallel.py:81-83]().

Sources: [swift/sequence_parallel/sequence_parallel.py:81-151](), [swift/sequence_parallel/ulysses.py:123-137]()

---

## Configuration Summary

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `sequence_parallel_size` | `int` | `1` | Number of GPUs to split a single sequence across. |
| `packing` | `bool` | `False` | Whether to pack multiple sequences into one `max_length` buffer. |
| `packing_strategy` | `str` | `'binpack'` | Algorithm for packing: `binpack` or `sequential`. |
| `packing_num_proc` | `int` | `1` | Number of processes used for the packing stage. |
| `attn_impl` | `str` | `None` | Attention implementation; `flash_attn` is recommended for SP. |

Sources: [swift/arguments/base_args/base_args.py:106-110](), [swift/dataset/packing.py:90-103]()

---

# Page: Ray-Based Distributed Execution

# Ray-Based Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Distillation.md](docs/source/Instruction/Distillation.md)
- [docs/source/Instruction/Ray.md](docs/source/Instruction/Ray.md)
- [docs/source_en/Instruction/Distillation.md](docs/source_en/Instruction/Distillation.md)
- [docs/source_en/Instruction/Ray.md](docs/source_en/Instruction/Ray.md)
- [swift/arguments/sampling_args.py](swift/arguments/sampling_args.py)
- [swift/cli/sample.py](swift/cli/sample.py)
- [swift/cli/sft.py](swift/cli/sft.py)
- [swift/pipelines/sampling/base.py](swift/pipelines/sampling/base.py)
- [swift/pipelines/sampling/distill_sampler.py](swift/pipelines/sampling/distill_sampler.py)
- [swift/pipelines/sampling/utils.py](swift/pipelines/sampling/utils.py)
- [swift/pipelines/sampling/vanilla_sampler.py](swift/pipelines/sampling/vanilla_sampler.py)
- [swift/pipelines/train/rlhf.py](swift/pipelines/train/rlhf.py)
- [swift/ray/__init__.py](swift/ray/__init__.py)
- [swift/ray/megatron/gkd_trainer.py](swift/ray/megatron/gkd_trainer.py)
- [swift/ray/megatron/grpo_trainer.py](swift/ray/megatron/grpo_trainer.py)
- [swift/ray/megatron/model_worker.py](swift/ray/megatron/model_worker.py)
- [swift/rl_core/data.py](swift/rl_core/data.py)
- [swift/rlhf_trainers/gkd_helpers.py](swift/rlhf_trainers/gkd_helpers.py)
- [swift/utils/hf_config.py](swift/utils/hf_config.py)
- [tests/general/test_sampler_engine_kwargs.py](tests/general/test_sampler_engine_kwargs.py)
- [tests/utils/test_hf_config.py](tests/utils/test_hf_config.py)
- [tests/utils/test_teacher_adapters.py](tests/utils/test_teacher_adapters.py)

</details>



## Purpose and Scope
This document details the Ray-based distributed execution architecture in `ms-swift`, covering `swift/ray` and `swift/ray_utils`. It explains Ray worker abstractions, resource grouping, Megatron-specific model workers, distributed Ray-based reinforcement learning and distillation trainers (`GRPOTrainer`, `GKDTrainer`), and scaling pipelines for distributed sampling and data generation.

---

## 1. Ray Infrastructure and Worker Groups

The Ray integration in `ms-swift` leverages decorator-based actor and task management via `RayHelper` inside `swift/ray_utils`. Workers are partitioned into logical resource groups (`sampler`, `prm`, `orm`, `actor`, `learner`, etc.) to isolate distinct phases of data generation, reward scoring, and model training.

The `@RayHelper.worker` decorator registers classes as Ray remote actors, pinning them to specific hardware profiles and resource allocations configured via CLI arguments or environment variables [swift/pipelines/sampling/vanilla_sampler.py:26-27]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        RH["RayHelper"] -->|@RayHelper.worker| VS["VanillaSampler"]
        RH -->|@RayHelper.worker| DS["DistillSampler"]
        MMW["MegatronModelWorker"] -->|Wraps Model| TMW["TrainableModelWorker"]
        TMW -->|Extends| MMW
    end

    subgraph "Natural Language Space"
        VS -->|"Sampler Group"| SG["Inference Engine (vLLM / Transformers / Client)"]
        DS -->|"Sampler Group (API)"| OAI["OpenAIEngine"]
        TMW -->|"Learner Group"| MCORE["Megatron Core Training Step"]
    end
```
*Figure 1: Ray Worker Architecture mapping system roles to code entities.*

Sources: `swift/pipelines/sampling/vanilla_sampler.py:26-27()`, `swift/ray/megatron/model_worker.py:18-104()`

---

## 2. Megatron Model Workers

Distributed Ray execution for large-scale Megatron models relies on model worker abstractions defined in `swift/ray/megatron/model_worker.py`. These wrap Megatron model instances to support lifecycle operations, weight synchronization, and CPU offloading.

### MegatronModelWorker
`MegatronModelWorker` wraps a single Megatron model in an inference-only context [swift/ray/megatron/model_worker.py:18-31](). It provides two creation paths:
1. `__init__(args, models, bridge)`: Wraps models initialized in the current process (such as reference models created during pipeline setup).
2. `from_pretrained(args, model_dir)`: Loads an inference-only model (e.g., a reference model or a colocated teacher with distinct weights) independently from disk [swift/ray/megatron/model_worker.py:34-50]().

Key methods include `compute_per_token_logps` which interfaces with Megatron utility routines [swift/ray/megatron/model_worker.py:52-59](), and context-managed offloading (`offload_to_cpu`, `reload_to_gpu`, and `loaded_context`) to manage memory overhead during multi-model execution [swift/ray/megatron/model_worker.py:61-85]().

### TrainableModelWorker
`TrainableModelWorker` inherits from `MegatronModelWorker` and manages active training tasks by wrapping a lifecycle trainer (`_LifecycleTrainer`) [swift/ray/megatron/model_worker.py:87-100](). It exposes optimizer management, step execution via `run_train_step`, and gradient-aware memory offloading for optimizers and model parameters [swift/ray/megatron/model_worker.py:101-129]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        MMW["MegatronModelWorker"] -->|from_pretrained| IC["Inference / Ref Model"]
        MMW -->|compute_per_token_logps| PL["Compute Logprobs"]
        TMW["TrainableModelWorker"] -->|Inherits| MMW
        TMW -->|run_train_step| TS["Optimizer Train Step"]
        TMW -->|offload_to_cpu| OC["Offload Optimizer & Weights"]
    end
```
*Figure 2: Megatron Model Worker lifecycle management.*

Sources: `swift/ray/megatron/model_worker.py:18-130()`

---

## 3. Ray-Based RLHF and Distillation Trainers

Driver-side trainers coordinate distributed worker groups to execute Ray-based reinforcement learning and knowledge distillation pipelines.

### GRPOTrainer (`swift/ray/megatron/grpo_trainer.py`)
The Ray-backed `GRPOTrainer` inherits from `BaseRayTrainer` [swift/ray/megatron/grpo_trainer.py:32-33]() and orchestrates asynchronous or colocated rollouts, advantage estimation, and policy updates.
* **State Preparation**: Configures generation counts (`num_generations`), advantage estimators, reward scaling, and multi-teacher infrastructure [swift/ray/megatron/grpo_trainer.py:35-66]().
* **Multi-Turn Scheduling**: Integrates driver-side multi-turn schedulers (`MultiTurnScheduler`) to support interactive rollouts and gym environments [swift/ray/megatron/grpo_trainer.py:86-120]().
* **Reward Functions**: Resolves and aggregates reward functions alongside optional gym-environment rewards [swift/ray/megatron/grpo_trainer.py:121-135]().

### GKDTrainer (`swift/ray/megatron/gkd_trainer.py`)
The Ray-backed `GKDTrainer` implements generalized knowledge distillation (GKD) on top of Ray worker groups [swift/ray/megatron/gkd_trainer.py:25]().
* **On-Policy/Off-Policy Scheduling**: Controls the distillation schedule probability (`lmbda`) to alternate between student on-policy generation and dataset-driven off-policy distillation [swift/ray/megatron/gkd_trainer.py:31-36]() and [swift/ray/megatron/gkd_trainer.py:98-118]().
* **Colocated Teacher Sync**: Initializes colocated teacher models across workers when explicit teacher model directories are supplied [swift/ray/megatron/gkd_trainer.py:93-96]().

Sources: `swift/ray/megatron/grpo_trainer.py:32-135()`, `swift/ray/megatron/gkd_trainer.py:25-118()`

---

## 4. Ray Sampling and Data Generation Pipelines

`ms-swift` implements distributed sampling architectures for rollout collection and dataset distillation using `VanillaSampler` and `DistillSampler` [swift/pipelines/sampling/vanilla_sampler.py:26-27](), [swift/pipelines/sampling/distill_sampler.py:70-71]().

### VanillaSampler
Decorated with `@RayHelper.worker(group=['sampler', 'prm', 'orm'])`, `VanillaSampler` initializes local inference engines (`TransformersEngine`, `VllmEngine`, or `LmdeployEngine`) to generate completions across partitioned data segments [swift/pipelines/sampling/vanilla_sampler.py:26-55](). It handles message caching (`read_cache`), row normalization, and parallel inference execution (`generate`) [swift/pipelines/sampling/vanilla_sampler.py:59-168]().

### DistillSampler
`DistillSampler` inherits from `VanillaSampler` and targets client-server API endpoints (such as DashScope or OpenAI-compatible servers) using `OpenAIEngine` [swift/pipelines/sampling/distill_sampler.py:12-83](). It bypasses local model weight loading while preserving asynchronous batch distribution and response parsing [swift/pipelines/sampling/distill_sampler.py:84-155]().

Sources: `swift/pipelines/sampling/vanilla_sampler.py:26-172()`, `swift/pipelines/sampling/distill_sampler.py:12-156()`

---

## 5. Recipes and Execution Patterns

The `examples/ray` directory contains execution scripts and configuration recipes demonstrating Ray-based distributed training, rollout generation, and reward modeling. These recipes establish the environment variables, Ray cluster initializations, and argument payloads required to spin up multi-node or multi-GPU training jobs for GRPO, GKD, and large-scale Megatron workflows.

Sources: `swift/pipelines/sampling/vanilla_sampler.py:1-20()`, `swift/ray/megatron/grpo_trainer.py:1-35()`

---

# Page: Megatron-SWIFT Large-Scale Training

# Megatron-SWIFT Large-Scale Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source/Megatron-SWIFT/LoRA-Training.md](docs/source/Megatron-SWIFT/LoRA-Training.md)
- [docs/source/Megatron-SWIFT/Mcore-Bridge.md](docs/source/Megatron-SWIFT/Mcore-Bridge.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/LoRA-Training.md](docs/source_en/Megatron-SWIFT/LoRA-Training.md)
- [docs/source_en/Megatron-SWIFT/Mcore-Bridge.md](docs/source_en/Megatron-SWIFT/Mcore-Bridge.md)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/convert.py](swift/megatron/convert.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/pipelines/export/export.py](swift/megatron/pipelines/export/export.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/tuners/peft.py](swift/tuners/peft.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)

</details>



## Purpose and Scope

Megatron-SWIFT integrates NVIDIA Megatron-LM and Megatron-Core into the `ms-swift` framework to provide industrial-scale distributed training for large language models and multimodal architectures. It coordinates model parallelism, distributed optimizers, and specialized memory optimizations across clusters. 

For deep technical details, this page acts as an overview pointing to child pages:
- Parallelism dimensions, ZeRO-1, and checkpoint formats: see [Megatron Parallelism Strategies](#4.5.1).
- Model architecture mappings, registries, and the `mcore-bridge`: see [Megatron Model Architecture and GPTBridge](#4.5.2).
- Training loop implementation, PEFT/LoRA, and RLHF trainers: see [Megatron Training and PEFT](#4.5.3).

Sources: [swift/megatron/trainers/base.py:50-98](), [swift/megatron/arguments/megatron_args.py:22-125]()

---

## 1. Overview and Core Integration Architecture

The Megatron-SWIFT integration bridges SWIFT's high-level API and data pipelines with Megatron-Core's underlying tensor, pipeline, sequence, context, and expert parallel primitives [swift/megatron/trainers/base.py:12-23](). Initialization is managed via `initialize_megatron` [swift/megatron/utils/megatron_lm_utils.py:94-106](), while training loops are orchestrated through `BaseMegatronTrainer` [swift/megatron/trainers/base.py:50-98]() and specialized subclasses like `MegatronRLHFTrainer` [swift/megatron/trainers/rlhf_mixin.py:17-46]().

Title: Megatron-SWIFT System Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        SFT["Supervised Fine-Tuning"]
        RLHF["Reinforcement Learning"]
        MoE["Mixture of Experts Training"]
    end

    subgraph "Code Entity Space"
        Trainer["BaseMegatronTrainer<br/>swift/megatron/trainers/base.py"]
        RlTrainer["MegatronRLHFTrainer<br/>swift/megatron/trainers/rlhf_mixin.py"]
        InitMg["initialize_megatron()<br/>swift/megatron/utils/megatron_lm_utils.py"]
        Bridge["GPTBridge<br/>mcore_bridge.GPTBridge"]
    end

    SFT --> Trainer
    RLHF --> RlTrainer
    MoE --> Bridge
    Trainer --> InitMg
    RlTrainer --> InitMg
```

Sources: [swift/megatron/trainers/base.py:50-98](), [swift/megatron/trainers/rlhf_mixin.py:17-46](), [swift/megatron/utils/megatron_lm_utils.py:94-106]()

---

## 2. The Two Workflow Paths: HF↔mcore vs. mcore-bridge

Megatron-SWIFT supports two distinct workflows for managing model checkpoints and architectures:

1. **Traditional Workflow (`HF ↔ Mcore`)**: Requires explicit pre-conversion of HuggingFace weights into Megatron-Core format via `convert_hf2mcore` [swift/megatron/convert.py:33-70]() before training, and post-conversion back via `convert_mcore2hf` [swift/megatron/convert.py:72-125]() for standard inference.
2. **mcore-bridge Workflow (Recommended)**: Dynamically bridges HuggingFace model architectures to Megatron-Core model structures at runtime [swift/megatron/init.py:149-152](). This eliminates intermediate disk storage overhead and enables direct training using standard HuggingFace model identifiers via `--model` [swift/megatron/arguments/megatron_args.py:14-18]().

For details on weight mapping and registry mechanics, see [Megatron Model Architecture and GPTBridge](#4.5.2).

Sources: [swift/megatron/convert.py:33-125](), [swift/megatron/init.py:149-152](), [swift/megatron/arguments/megatron_args.py:14-18]()

---

## 3. Megatron Parallelism Strategies

Megatron-SWIFT enables scaling across multiple physical and logical axes. Parallelism parameters are validated during preflight checks [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:5-16]() and initialized via `_initialize_mpu` [swift/megatron/utils/megatron_lm_utils.py:66-92]().

Title: Parallelism Dimensions and Code Mappings

```mermaid
graph TD
    subgraph "Parallelism Strategy (Natural Language)"
        TP["Tensor Parallelism"]
        PP["Pipeline Parallelism"]
        CP["Context Parallelism"]
        EP["Expert Parallelism"]
    end

    subgraph "Megatron Core Entity Space"
        TPArg["tensor_model_parallel_size<br/>swift/megatron/utils/megatron_lm_utils.py"]
        PPArg["pipeline_model_parallel_size<br/>swift/megatron/utils/megatron_lm_utils.py"]
        CPArg["context_parallel_size<br/>swift/megatron/utils/megatron_lm_utils.py"]
        EPArg["expert_model_parallel_size<br/>swift/megatron/utils/megatron_lm_utils.py"]
    end

    TP --> TPArg
    PP --> PPArg
    CP --> CPArg
    EP --> EPArg
```

For complete coverage of TP, PP, SP, CP, DP, ETP, EP, VPP, distributed optimizer/ZeRO-1 settings, and Megatron-FSDP, see [Megatron Parallelism Strategies](#4.5.1).

Sources: [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:5-16](), [swift/megatron/utils/megatron_lm_utils.py:66-92]()

---

## 4. Megatron Model Architecture and GPTBridge

Model architectures are instantiated via model registries and adapted using `GPTBridge` [swift/megatron/init.py:149-152](). The bridge handles sharding, tensor alignment across parallel ranks, and parameter mapping.

For information on supported model families, weight mapping utilities (`swift/megatron/model`), and the `mcore-bridge` path, see [Megatron Model Architecture and GPTBridge](#4.5.2).

Sources: [swift/megatron/init.py:149-152](), [swift/megatron/convert.py:33-57]()

---

## 5. Megatron Training, PEFT, and CLI Commands

Training is driven by command-line interfaces (`megatron sft`, `megatron pt`, `megatron rlhf`) backed by argument classes such as `MegatronArguments` [swift/megatron/convert.py:46-51]() and trainer classes like `BaseMegatronTrainer` [swift/megatron/trainers/base.py:50-98]() and `MegatronRLHFTrainer` [swift/megatron/trainers/rlhf_mixin.py:17-46](). Parameter-efficient fine-tuning (PEFT) supports sharded LoRA structures via `prepare_adapter` [swift/megatron/utils/utils.py:154-175]().

For detailed documentation on the training loop, evaluation callbacks, LoRA configuration, and DPO/KTO/RM/GRPO trainers, see [Megatron Training and PEFT](#4.5.3).

Sources: [swift/megatron/trainers/base.py:50-98](), [swift/megatron/trainers/rlhf_mixin.py:17-46](), [swift/megatron/utils/utils.py:154-175](), [swift/megatron/convert.py:46-51]()

---

# Page: Megatron Parallelism Strategies

# Megatron Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_fsdp_checkpoint.py](swift/megatron/utils/megatron_fsdp_checkpoint.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/model/npu_patch/megatron_checkpoint.py](swift/model/npu_patch/megatron_checkpoint.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)

</details>



This page documents the parallelism dimensions, memory optimization mechanisms, distributed backends, and checkpoint management strategies integrated within the Megatron-SWIFT framework. It covers Tensor Parallelism (TP), Pipeline Parallelism (PP), Sequence Parallelism (SP), Context Parallelism (CP), Data Parallelism (DP), Expert Parallelism (EP), Expert Tensor Parallelism (ETP), Virtual Pipeline Parallelism (VPP), distributed optimizer (ZeRO-1), Megatron-FSDP, and asynchronous checkpointing workflows.

Sources: [swift/megatron/trainers/base.py:1-46](), [swift/megatron/utils/megatron_lm_utils.py:1-47]()

---

## Overview of Parallelism Dimensions

Megatron-SWIFT leverages `megatron-core` and `mcore-bridge` to orchestrate multi-dimensional parallelism [requirements/megatron.txt:1-2](). These dimensions can be combined to distribute massive language and multimodal models across multiple nodes and GPUs.

Title: ParallelismDimensionsAndMemoryOptimizations
```mermaid
graph TD
    subgraph "ParallelismDimensions"
        TP["TensorParallel_TP<br/>tensor_model_parallel_size"]
        PP["PipelineParallel_PP<br/>pipeline_model_parallel_size"]
        CP["ContextParallel_CP<br/>context_parallel_size"]
        DP["DataParallel_DP<br/>world_size_div_TP_PP_CP"]
        EP["ExpertParallel_EP<br/>expert_model_parallel_size"]
        ETP["ExpertTensorParallel_ETP<br/>expert_tensor_parallel_size"]
    end

    subgraph "MemoryOptimizations"
        SP["SequenceParallel_SP<br/>sequence_parallel:bool"]
        ZeRO1["DistributedOptimizer_ZeRO1<br/>use_distributed_optimizer:bool"]
        VPP["VirtualPipeline_VPP<br/>virtual_pipeline_model_parallel_size"]
        PAO["PrecisionAwareOptimizer<br/>use_precision_aware_optimizer:bool"]
    end

    TP --- SP
    PP --- VPP
    DP --- ZeRO1
    EP --- ETP
    ZeRO1 --- PAO
    
    DataIn["InputData"] --> DP
    ModelWeights["ModelWeights"] --> TP
    ModelWeights --> PP
    ModelWeights --> EP
    LongSeq["LongSequences"] --> CP
```

**Global Batch Size and World Size Calculation:**
The global batch size is calculated as:
`global_batch_size = micro_batch_size * data_parallel_size * gradient_accumulation_steps` [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:20]().
Here, the Data Parallelism size is derived from the total GPU count and model parallelism dimensions:
`Data Parallelism size (DP) = Total number of GPUs / (TP × PP × CP)` [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:21]().

Sources: [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:17-21](), [swift/megatron/utils/megatron_lm_utils.py:66-92]()

---

## Parallelism Implementation Details

### 1. Tensor Parallelism (TP) & Sequence Parallelism (SP)
Tensor Parallelism shards individual weight matrices (such as attention projections and MLP layers) across multiple GPUs within a tensor-parallel group. Sequence Parallelism extends TP by sharding activation tensors along the sequence dimension during non-tensor-parallel regions (e.g., LayerNorm and dropout) to reduce peak memory.

- **Initialization**: Communicators are initialized via `initialize_tp_communicators` when TP overlap is enabled [swift/megatron/trainers/base.py:75-76]().
- **Padding-Free Integration**: SP operates natively alongside `padding_free` sharding, ensuring efficient sequence packing without redundant padding tokens [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:78-80]().

### 2. Pipeline Parallelism (PP) & Virtual Pipeline (VPP)
Pipeline Parallelism divides sequential model layers across a pipeline of GPUs. To reduce pipeline bubble overhead, Megatron-SWIFT supports Virtual Pipeline Parallelism (VPP) via `virtual_pipeline_model_parallel_size`, interleaving multiple layer chunks per physical device.

- **Data Slicing**: `get_batch_on_this_pp_rank` slices `labels` and `loss_scale` so that non-terminal pipeline stages receive `None` for supervision targets [swift/megatron/trainers/utils.py:20-34]().
- **Stage Validation**: The training loop relies on `mpu.is_pipeline_last_stage` (with `vp_stage` support) to govern loss computation and output gathering [swift/megatron/trainers/utils.py:28]().

### 3. Context Parallelism (CP)
Context Parallelism shards extremely long input sequences across a context-parallel process group, distributing attention computation memory overhead.

- **Batch Sharding**: `get_batch_on_this_cp_rank` extracts the sequence slice assigned to the current context parallel rank [swift/megatron/utils/convert_utils.py:17]().
- **Tensor Reconstruction**: `reconstruct_tensor_cp` gathers sharded outputs across CP ranks during operations requiring full sequence views, such as token logprobability calculations in RLHF [swift/megatron/trainers/rlhf_mixin.py:80-83]().

### 4. Expert Parallelism (EP) & Expert Tensor Parallelism (ETP)
For Mixture-of-Experts (MoE) architectures, EP distributes individual expert FFNs across an expert parallel group, while ETP shards individual expert weights further across tensor parallel ranks.

- **Process Group Setup**: Initialized through `mpu.initialize_model_parallel` with `expert_model_parallel_size` and `expert_tensor_parallel_size` [swift/megatron/utils/megatron_lm_utils.py:79-87]().
- **Auxiliary Metrics**: MoE load balancing metrics (e.g., `load_balancing_loss`) are tracked via `track_moe_metrics` during execution [swift/megatron/trainers/base.py:20]().

Sources: [swift/megatron/trainers/base.py:20](), [swift/megatron/trainers/base.py:75-76](), [swift/megatron/trainers/utils.py:20-34](), [swift/megatron/utils/megatron_lm_utils.py:79-87](), [swift/megatron/trainers/rlhf_mixin.py:80-83]()

---

## Distributed Optimizer and ZeRO-1 Optimization

Megatron-SWIFT integrates Megatron's distributed optimizer (analogous to ZeRO-1), sharding Adam/optimizer states across the Data Parallel (DP) group to eliminate redundancy.

- **Optimizer Construction**: `BaseMegatronTrainer` calls `get_megatron_optimizer` utilizing `OptimizerConfig` [swift/megatron/trainers/base.py:16]().
- **CPU Offloading**: Optimizer states can be offloaded to host memory using `--optimizer_cpu_offload` and `--optimizer_offload_fraction` [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:50-52]().
- **Precision-Aware Optimization**: Using `--use_precision_aware_optimizer`, optimizer states and master parameters can be stored in lower-precision formats (such as FP16 or FP8) via TransformerEngine integration [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:54-58]().

Sources: [swift/megatron/trainers/base.py:16-17](), [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:49-58]()

---

## Megatron-FSDP Integration

In addition to Megatron's native DistributedDataParallel (`DDP`), Megatron-SWIFT supports Megatron-FSDP (`megatron_FSDP`) [swift/megatron/trainers/base.py:13-14]().

- **Fully Sharded Data Parallel**: `megatron_FSDP` shards parameters, gradients, and optimizer states across data-parallel ranks within megatron's core architecture.
- **State Dict Generation**: When saving checkpoints with FSDP DTensors, `_generate_state_dict` wraps the state dictionary mapping through `fsdp_checkpoint` utilities [swift/megatron/utils/megatron_lm_utils.py:153-157](). Note that virtual pipeline parallelism with FSDP DTensor checkpointing enforces single-chunk constraints [swift/megatron/utils/megatron_lm_utils.py:154-157]().

Sources: [swift/megatron/trainers/base.py:13-14](), [swift/megatron/utils/megatron_lm_utils.py:22](), [swift/megatron/utils/megatron_lm_utils.py:153-157]()

---

## Checkpoint Storage Formats and Async Checkpointing

Megatron-SWIFT utilizes distributed checkpointing (`megatron.core.dist_checkpointing`) for saving and restoring model weights, optimizer states, and RNG states.

- **Native Mcore Checkpoints**: Saved via `save_mcore_checkpoint` and loaded via `load_mcore_checkpoint`, supporting both full model weights and adapter weights (`mcore_model`, `mcore_adapter`) [swift/megatron/trainers/base.py:103-108](), [swift/megatron/utils/megatron_lm_utils.py:6]().
- **Asynchronous Checkpointing**: Background workers are initialized via `init_persistent_async_worker()` and finalized via `maybe_finalize_async_save()` to overlap checkpoint serialization I/O with training steps [swift/megatron/trainers/base.py:96-97](), [swift/megatron/utils/megatron_lm_utils.py:35]().
- **Fast Reader Acceleration**: `_patch_torch_FileSystemReader` patches PyTorch's `FileSystemReader.read_data` with a `ThreadPoolExecutor` (`MCORE_READER_MAX_WORKERS`) and a progress bar to accelerate distributed checkpoint loading [swift/megatron/init.py:36-83]().

Sources: [swift/megatron/trainers/base.py:96-110](), [swift/megatron/init.py:36-83](), [swift/megatron/utils/megatron_lm_utils.py:6](), [swift/megatron/utils/megatron_lm_utils.py:35]()

---

## Code-to-System Mapping

The following diagrams bridge high-level parallelism and checkpointing concepts to their underlying code entities in `ms-swift`.

Title: BaseMegatronTrainerInitializationAndParallelismSetup
```mermaid
sequenceDiagram
    participant Trainer as "BaseMegatronTrainer"
    participant Args as "MegatronSftArguments"
    participant MPU as "megatron.core.mpu"
    participant Utils as "swift.megatron.utils.megatron_lm_utils"
    participant Init as "swift.megatron.init"

    Trainer->>Args: "Inspect TP, PP, CP, EP, ETP"
    Trainer->>Utils: "initialize_megatron(args)"
    Utils->>MPU: "initialize_model_parallel(TP, PP, VPP, CP, EP, ETP)"
    Note over MPU: "Builds ProcessGroups across ranks"
    Trainer->>Trainer: "prepare_model()"
    Trainer->>Utils: "wrap_model(mcore_model)"
    Note over Utils: "Wraps in DDP or megatron_FSDP"
    Trainer->>Trainer: "get_optimizer_and_scheduler()"
    Note over Trainer: "Builds distributed optimizer via get_megatron_optimizer"
    Trainer->>Init: "_load_checkpoint()"
    Note over Init: "Restores via load_mcore_checkpoint & FileSystemReader"
```

Sources: [swift/megatron/trainers/base.py:52-79](), [swift/megatron/utils/megatron_lm_utils.py:66-92](), [swift/megatron/init.py:36-83]()

Title: CheckpointStorageAndAsyncWorkflow
```mermaid
graph TD
    subgraph "TrainingLoop"
        Step["TrainingStep"] --> SaveCheck["save_mcore_checkpoint"]
    end

    subgraph "CheckpointDispatch"
        SaveCheck --> SyncSave["SynchronousSave"]
        SaveCheck --> AsyncWorker["init_persistent_async_worker"]
    end

    subgraph "LoadingAndRecovery"
        LoadCheck["load_mcore_checkpoint"] --> PatchReader["_patch_torch_FileSystemReader"]
        PatchReader --> ThreadPool["ThreadPoolExecutor_MCORE_READER_MAX_WORKERS"]
        ThreadPool --> FSDPCheck["_generate_state_dict / fsdp_checkpoint"]
    end

    AsyncWorker --> FinalizeSave["maybe_finalize_async_save"]
```

Sources: [swift/megatron/trainers/base.py:96-110](), [swift/megatron/init.py:36-83](), [swift/megatron/utils/megatron_lm_utils.py:33-46](), [swift/megatron/utils/megatron_lm_utils.py:153-157]()

---

# Page: Megatron Model Architecture and GPTBridge

# Megatron Model Architecture and GPTBridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source/Megatron-SWIFT/LoRA-Training.md](docs/source/Megatron-SWIFT/LoRA-Training.md)
- [docs/source/Megatron-SWIFT/Mcore-Bridge.md](docs/source/Megatron-SWIFT/Mcore-Bridge.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/LoRA-Training.md](docs/source_en/Megatron-SWIFT/LoRA-Training.md)
- [docs/source_en/Megatron-SWIFT/Mcore-Bridge.md](docs/source_en/Megatron-SWIFT/Mcore-Bridge.md)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/convert.py](swift/megatron/convert.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/model/utils.py](swift/megatron/model/utils.py)
- [swift/megatron/pipelines/export/export.py](swift/megatron/pipelines/export/export.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/tuners/peft.py](swift/tuners/peft.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)
- [tests/megatron/test_megatron_model_utils.py](tests/megatron/test_megatron_model_utils.py)

</details>



This page covers the weight-mapping infrastructure that connects HuggingFace (HF) model checkpoints to Megatron-Core (mcore) model instances. It documents the `GPTBridge` class, the Megatron model registries, supported model families, `swift/megatron/model` utilities, and the mcore-bridge execution path.

For the general Megatron-SWIFT overview and prerequisites, see [4.5](). For parallelism strategy details (TP, PP, SP, EP, etc.), see [4.5.1](). For the training loop, checkpointing, and LoRA in Megatron, see [4.5.3]().

---

## Model Type Registries and Supported Families

All Megatron-capable model variants are identified by string constants managed via `mcore_bridge`. The registries distinguish between pure language models (LLM) and multimodal variants (MLLM).

| Registry Class / Function | Role | Code Reference |
|---|---|---|
| `get_mcore_model_type` | Resolves model type strings to core model classifications. | [swift/megatron/arguments/megatron_args.py:7-7]() |
| `get_model_meta` | Retrieves metadata descriptors for model families. | [swift/megatron/arguments/megatron_args.py:7-7]() |
| `MEGATRON_MODEL_META` | Dictionary mapping mcore model types to `MegatronModelMeta`. | [swift/megatron/model/utils.py:39-40]() |

Models that follow standard GPT architecture (e.g., Qwen2, LLaMA, DeepSeek dense) use the `gpt` type. Structural deviations, such as GatedDeltaNet or specialized routing, use dedicated model types to trigger custom instantiation paths in `get_mcore_model` [swift/megatron/trainers/base.py:31-31]().

**Diagram: Registry Lookup Path (Natural Language Space to Code Entity Space)**

```mermaid
flowchart TD
  subgraph NLSpace["Natural Language & CLI Input"]
    A["Model Family Name / CLI Flag"] --> B["Model Type String Identifier"]
  end
  subgraph CodeSpace["Code Entity Space"]
    B --> C["get_mcore_model_type(model_type)\nswift/megatron/arguments/megatron_args.py:7-7()"]
    C --> D["MEGATRON_MODEL_META\nswift/megatron/model/utils.py"]
    D --> E["MegatronModelMeta\nswift/megatron/arguments/megatron_args.py:7-7()"]
    E --> F["bridge_cls (GPTBridge)\nmcore_bridge.model"]
  end
```

Sources: [swift/megatron/arguments/megatron_args.py:7-9](), [swift/megatron/model/utils.py:39-40]()

---

## GPTBridge and the mcore-bridge Path

`GPTBridge` is the central class responsible for bidirectional translation of model weights between HF safetensor format and mcore distributed tensor format. It handles structural re-mapping without requiring an explicit intermediate disk save when using the **mcore-bridge** path.

- **HF → mcore**: Executed during `convert_hf2mcore` and at training initialization when loading pretrained weights into distributed mcore models [swift/megatron/convert.py:33-56]().
- **mcore → HF**: Executed during `convert_mcore2hf` to export distributed mcore checkpoints back to HuggingFace format [swift/megatron/convert.py:72-106]().

**Diagram: Conversion Flows and Execution Entities**

```mermaid
flowchart TD
  subgraph Workflows["Workflow / CLI Space"]
    HFIn["HF Safetensors Directory"]
    McoreIn["In-Memory Megatron Model"]
    DiskCp["Distributed mcore Checkpoint"]
    HFOut["Exported HF Directory"]
  end

  subgraph CodeEntities["Code Functions and Methods"]
    HFIn -->|"convert_hf2mcore()\nswift/megatron/convert.py:33-70()"| C1["get_mcore_model()\nswift/megatron/convert.py:53-53()"]
    C1 --> C2["GPTBridge.load_weights()\nswift/megatron/convert.py:55-56()"]
    C2 --> McoreIn
    McoreIn -->|"save_mcore_checkpoint()\nswift/megatron/convert.py:66-66()"| DiskCp
    DiskCp -->|"load_mcore_checkpoint()\nswift/megatron/convert.py:96-96()"| McoreIn
    McoreIn -->|"GPTBridge.save_weights()\nswift/megatron/convert.py:104-106()"| HFOut
  end
```

Sources: [swift/megatron/convert.py:33-125](), [swift/megatron/init.py:148-172](), [swift/megatron/utils/megatron_lm_utils.py:138-156]()

---

## Weight Mapping and Transformations

The `GPTBridge` manages structural layout differences between HF and mcore representations:

1. **Attention Projections**: HF models maintain separate `q_proj`, `k_proj`, and `v_proj` weights, whereas Megatron-Core expects a concatenated `linear_qkv` weight matrix. The bridge interleaves and concatenates these tensors during loading.
2. **MLP Projections**: HF gate and up projections (`gate_proj`, `up_proj`) are merged into the mcore `linear_fc1` layer.
3. **Tensor Parallelism (TP) Sharding**: Weights are sliced along specific dimensions depending on parallelism requirements:
   - **ColumnParallel (dim=0)**: QKV projections, MLP gate/up projections, and `VocabParallelEmbedding` [swift/megatron/utils/convert_utils.py:11-13]().
   - **RowParallel (dim=1)**: Attention output projections (`linear_proj`) and MLP down projections (`linear_fc2`).
4. **Mixture-of-Experts (MoE)**: Expert weights are partitioned across the Expert Parallel (EP) tensor axes.

Sources: [swift/megatron/trainers/utils.py:100-108](), [swift/megatron/utils/convert_utils.py:11-13]()

---

## `swift/megatron/model` Utilities and Configuration

The `swift/megatron/model` submodule and associated utilities provide helpers for building, wrapping, and inspecting mcore models.

- **`get_mcore_model`**: Instantiates model chunks according to parallel ranks and configurations [swift/megatron/convert.py:53-53]().
- **`prepare_mcore_model`**: Wraps models for PEFT/LoRA training or merges adapters [swift/megatron/convert.py:98-101]().
- **`find_all_linears` / `find_embedding` / `find_router`**: Utility functions in `swift/megatron/utils/utils.py` that locate specific module instances within mcore hierarchies for LoRA target matching [swift/megatron/utils/utils.py:30-46]().
- **`get_target_modules`**: Resolves regular expressions for target layers when applying parameter-efficient fine-tuning [swift/megatron/utils/utils.py:107-141]().

Sources: [swift/megatron/convert.py:53-101](), [swift/megatron/utils/utils.py:30-141]()

---

# Page: Megatron Training and PEFT

# Megatron Training and PEFT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source/Megatron-SWIFT/LoRA-Training.md](docs/source/Megatron-SWIFT/LoRA-Training.md)
- [docs/source/Megatron-SWIFT/Mcore-Bridge.md](docs/source/Megatron-SWIFT/Mcore-Bridge.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/LoRA-Training.md](docs/source_en/Megatron-SWIFT/LoRA-Training.md)
- [docs/source_en/Megatron-SWIFT/Mcore-Bridge.md](docs/source_en/Megatron-SWIFT/Mcore-Bridge.md)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/convert.py](swift/megatron/convert.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/pipelines/export/export.py](swift/megatron/pipelines/export/export.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/dpo_trainer.py](swift/megatron/trainers/dpo_trainer.py)
- [swift/megatron/trainers/kto_trainer.py](swift/megatron/trainers/kto_trainer.py)
- [swift/megatron/trainers/reward_trainer.py](swift/megatron/trainers/reward_trainer.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/trainer.py](swift/megatron/trainers/trainer.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/rlhf_trainers/reward_trainer.py](swift/rlhf_trainers/reward_trainer.py)
- [swift/tuners/peft.py](swift/tuners/peft.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)

</details>



This page documents the training execution layer and Parameter-Efficient Fine-Tuning (PEFT) integration within the Megatron-SWIFT framework. It covers `BaseMegatronTrainer` (covering the training loop, evaluation, checkpointing, and callbacks), LoRA integration via `LoraParallelLinear`, configuration argument dataclasses (`MegatronArguments`, `MegatronSftArguments`, `MegatronPretrainArguments`), and the suite of Megatron RLHF and alignment trainers including DPO, KTO, RM, and GRPO.

---

## BaseMegatronTrainer

`BaseMegatronTrainer` serves as the abstract base class for all Megatron-backed training pipelines in ms-swift. It interacts directly with megatron-core primitives (`forward_backward_func`, `get_megatron_optimizer`, `mpu`) rather than subclassing HuggingFace `Trainer`.

### Class Hierarchy

The diagram below maps the training architecture classes in code to their conceptual hierarchy.

Title: Megatron Trainer Class Hierarchy

```mermaid
classDiagram
    class BaseMegatronTrainer {
        <<ABC>>
        +__init__(args, template)
        +prepare_model()
        +train()
        +train_step(train_data_iterator)
        +evaluate(val_data_iterator)
        +save_checkpoint()
        +call_event(event, kwargs)
        #forward_step()*
    }
    class MegatronRLHFTrainer {
        +ref_models: List
        +_load_checkpoint()
        +null_ref_context()
        +get_logps()
        +compute_per_token_logps()
    }
    class MegatronGRPOTrainer {
        +vllm_client: VllmClient
        +_replace_data_iterator()
        +_generate_and_score_completions()
    }
    class MegatronGKDTrainer {
        +lmbda: float
        +temperature: float
        +_load_teacher_model()
    }
    BaseMegatronTrainer <|-- MegatronRLHFTrainer
    MegatronRLHFTrainer <|-- MegatronGRPOTrainer
    MegatronRLHFTrainer <|-- MegatronGKDTrainer
```

Sources: [swift/megatron/trainers/base.py:50-116](), [swift/megatron/trainers/rlhf_mixin.py:17-104]()

### Initialization Sequence

The `__init__` method of `BaseMegatronTrainer` initializes the training runtime [swift/megatron/trainers/base.py:52-98]():
1. **Model Preparation**: Calls `prepare_model()` to load the model via `get_mcore_model`, attach adapters, and wrap with distributed modules.
2. **Template Sync**: Validates and synchronizes `template.padding_free` with `args.padding_free` [swift/megatron/trainers/base.py:61-66]().
3. **Optimizer & Scheduler**: Instantiates optimizer and parameter scheduler via `get_optimizer_and_scheduler()` [swift/megatron/trainers/base.py:67]().
4. **State & Embeddings**: Initializes `TrainerState` and populates special token embeddings if `new_special_tokens` or `task_type == 'seq_cls'` [swift/megatron/trainers/base.py:70-74]().
5. **Checkpoints & Callbacks**: Loads checkpoints via `_load_checkpoint()` and registers callback instances from `megatron_callbacks_map` [swift/megatron/trainers/base.py:78-94]().

### Training Loop and Execution Flow

The training loop iterates over steps, managing forward-backward passes, optimizer steps, logging, and evaluation.

Title: Megatron Training Loop Control Flow

```mermaid
flowchart TD
    Start["BaseMegatronTrainer.train()"] --> SetTrain["Set models to train mode"]
    SetTrain --> BeginEvent["call_event('on_train_begin')"]
    BeginEvent --> IterCheck{"state.iteration < train_iters?"}
    IterCheck -->|"Yes"| StepBegin["call_event('on_step_begin')"]
    StepBegin --> AsyncSave["maybe_finalize_async_save(blocking=False)"]
    AsyncSave --> TrainStep["train_step(train_data_iterator)"]
    TrainStep --> StepEnd["state.iteration += 1, call_event('on_step_end')"]
    StepEnd --> LogCheck{"state.should_log?"}
    LogCheck -->|"Yes"| DoLog["on_log(logs)"]
    LogCheck -->|"No"| EvalCheck{"state.should_eval?"}
    DoLog --> EvalCheck
    EvalCheck -->|"Yes"| DoEval["evaluate(val_data_iterator)"]
    EvalCheck -->|"No"| SaveCheck{"state.should_save?"}
    DoEval --> SaveCheck
    SaveCheck -->|"Yes"| DoSave["save_checkpoint()"]
    SaveCheck -->|"No"| IterCheck
    DoSave --> IterCheck
    IterCheck -->|"No"| EndEvent["call_event('on_train_end')"]
    EndEvent --> Terminate["maybe_finalize_async_save(blocking=True, terminate=True)"]
```

Sources: [swift/megatron/trainers/base.py:503-611]()

#### train_step() Implementation

During `train_step`, gradient buffers are zeroed, `forward_backward_func` executes micro-batches across pipeline parallel stages, and the Megatron optimizer steps [swift/megatron/trainers/base.py:763-787]():
- `m.zero_grad_buffer()` for each model chunk [swift/megatron/trainers/base.py:765]().
- `optimizer.zero_grad()` [swift/megatron/trainers/base.py:766]().
- Execution of `get_forward_backward_func()` [swift/megatron/trainers/base.py:768-774]().
- `optimizer.step()` returning `update_successful` and `grad_norm` [swift/megatron/trainers/base.py:777]().

---

## LoRA in Megatron

Parameter-efficient fine-tuning via LoRA in Megatron replaces standard linear layers with `LoraParallelLinear` [swift/megatron/utils/utils.py:154-175]().

### Preparation and Target Modules

`prepare_adapter` resolves target linear modules (including multi-modal visual towers, language model layers, and embeddings) and applies `LoraConfig` via the `Swift` runtime wrapper [swift/megatron/utils/utils.py:107-175]().

| Argument | Type | Description |
| :--- | :--- | :--- |
| `lora_rank` | `int` | Rank ($r$) of LoRA update matrices [swift/megatron/utils/utils.py:158]() |
| `lora_alpha` | `float` | Scaling factor for LoRA activations [swift/megatron/utils/utils.py:160]() |
| `target_modules` | `Union[str, List[str]]` | Regex or list identifying target linear layers [swift/megatron/utils/utils.py:107]() |
| `modules_to_save` | `List[str]` | Non-adapter modules to keep trainable (e.g. embeddings) [swift/megatron/utils/utils.py:144]() |

Sources: [swift/megatron/utils/utils.py:154-175]()

---

## Megatron Arguments

Megatron training and PEFT configurations are managed through dedicated argument classes that inherit from base Transformers and Swift arguments.

### Key Parameter Reference

| Argument Class | Parameter Name | Default | Description |
| :--- | :--- | :--- | :--- |
| `MegatronArguments` | `tensor_model_parallel_size` (TP) | `1` | Tensor parallel size across GPUs [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9]() |
| `MegatronArguments` | `pipeline_model_parallel_size` (PP) | `1` | Pipeline parallel size [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9]() |
| `MegatronSftArguments` | `micro_batch_size` | `1` | Batch size per data-parallel rank [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:19]() |
| `MegatronSftArguments` | `global_batch_size` | `16` | Total batch size across DP ranks [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:20]() |
| `MegatronSftArguments` | `recompute_granularity` | `'selective'` | Activation recomputation granularity (`'full'`, `'selective'`, `'none'`) [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:22]() |
| `MegatronSftArguments` | `padding_free` | `True` | Flatten sequences to eliminate padding tokens (THD format) [docs/source/Megatron-SWIFT/Command-line-parameters.md:78]() |

Sources: [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:1-52](), [docs/source/Megatron-SWIFT/Command-line-parameters.md:1-82]()

---

## Megatron RLHF and Alignment Trainers

Megatron-SWIFT supports offline and online alignment algorithms through specialized trainers inheriting from `MegatronRLHFTrainer` [swift/megatron/trainers/rlhf_mixin.py:17-19]().

### MegatronRLHFTrainer and Reference Models

`MegatronRLHFTrainer` extends `BaseMegatronTrainer` by initializing and managing reference models or reference adapters (`mcore_ref_model`, `mcore_ref_adapter`) used in divergence penalties (e.g., KL divergence in DPO and GRPO) [swift/megatron/trainers/rlhf_mixin.py:17-46](). It provides `null_ref_context()` to temporarily disable adapters or evaluate against reference weights [swift/megatron/trainers/rlhf_mixin.py:53-72]().

### MegatronGRPOTrainer

`MegatronGRPOTrainer` implements Group Relative Policy Optimization (GRPO) at scale using Megatron models and vLLM rollouts [swift/megatron/trainers/grpo_trainer.py:44-50]().

- **Rollout Generation**: Intercepts the training iterator (`_replace_data_iterator`) at specified intervals to generate completions via vLLM (in colocate or server mode) [swift/megatron/trainers/grpo_trainer.py:238-441]().
- **Reward Scoring**: Evaluates generated completions using configured reward plugins (`reward_funcs`) [swift/megatron/trainers/grpo_trainer.py:100-150]().
- **Advantage Normalization**: Computes group-relative advantages across generated rollouts per prompt.

Sources: [swift/megatron/trainers/rlhf_mixin.py:17-104](), [swift/megatron/trainers/grpo_trainer.py:44-450]()

---

Sources:
- `swift/megatron/trainers/base.py`
- `swift/megatron/trainers/rlhf_mixin.py`
- `swift/megatron/utils/utils.py`
- `swift/megatron/arguments/megatron_args.py`
- `docs/source_en/Megatron-SWIFT/Command-line-parameters.md`
- `docs/source/Megatron-SWIFT/Command-line-parameters.md`

---

# Page: Embedding and Reranker Training

# Embedding and Reranker Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Embedding.md](docs/source/BestPractices/Embedding.md)
- [docs/source/BestPractices/Reranker.md](docs/source/BestPractices/Reranker.md)
- [docs/source_en/BestPractices/Embedding.md](docs/source_en/BestPractices/Embedding.md)
- [docs/source_en/BestPractices/Reranker.md](docs/source_en/BestPractices/Reranker.md)
- [examples/infer/demo_embedding.py](examples/infer/demo_embedding.py)
- [examples/infer/demo_reranker.py](examples/infer/demo_reranker.py)
- [examples/train/embedding/qwen3/infer.py](examples/train/embedding/qwen3/infer.py)
- [requirements/tests.txt](requirements/tests.txt)
- [swift/loss/embedding.py](swift/loss/embedding.py)
- [swift/megatron/trainers/embedding_trainer.py](swift/megatron/trainers/embedding_trainer.py)
- [swift/megatron/trainers/reranker_trainer.py](swift/megatron/trainers/reranker_trainer.py)
- [swift/metrics/acc.py](swift/metrics/acc.py)
- [swift/metrics/embedding.py](swift/metrics/embedding.py)
- [swift/metrics/reranker.py](swift/metrics/reranker.py)
- [tests/llm/test_custom.py](tests/llm/test_custom.py)
- [tests/megatron/test_infonce_ddp_e2e.py](tests/megatron/test_infonce_ddp_e2e.py)
- [tests/megatron/test_infonce_loss.py](tests/megatron/test_infonce_loss.py)
- [tests/train/test_embedding_loss.py](tests/train/test_embedding_loss.py)
- [tests/train/test_infonce_ddp_loss.py](tests/train/test_infonce_ddp_loss.py)
- [tests/utils/test_acc_metrics.py](tests/utils/test_acc_metrics.py)
- [tests/utils/test_check_json_format.py](tests/utils/test_check_json_format.py)
- [tests/utils/test_embedding_metrics.py](tests/utils/test_embedding_metrics.py)
- [tests/utils/test_embedding_metrics_dp.py](tests/utils/test_embedding_metrics_dp.py)
- [tests/utils/test_reranker_metrics.py](tests/utils/test_reranker_metrics.py)

</details>



## Purpose and Scope

This document covers training embedding models and reranker models using MS-SWIFT. Embedding models convert text and multimodal inputs into dense vector representations for semantic similarity and retrieval tasks, while reranker models score or rank input pairs for relevance tasks.

**Key capabilities:**
- Support for text-only and multimodal embedding models (`modernbert`, `gte`, `gme`, `qwen3-embedding`, `qwen3-vl-embedding`, `uembed`) [docs/source_en/BestPractices/Embedding.md:3-23]().
- Multiple loss functions: `cosine_similarity`, `contrastive`, `online_contrastive`, and `infonce` [docs/source_en/BestPractices/Embedding.md:44-49](), implemented in [swift/loss/embedding.py:45-157]().
- Support for both **Classification Rerankers** (Sequence Classification) and **Generative Rerankers** (Causal LM) [docs/source_en/BestPractices/Reranker.md:19-35]().
- Specialized evaluation metrics including Pearson/Spearman correlation for paired embeddings (`PairedMetrics`), InfoNCE metrics (`InfonceMetrics`) [swift/metrics/embedding.py:39-147](), and MRR/NDCG metrics for rerankers (`RerankerMetrics`) [swift/metrics/reranker.py:13-155]().

Sources: [docs/source_en/BestPractices/Embedding.md:1-111](), [docs/source_en/BestPractices/Reranker.md:1-66](), [swift/loss/embedding.py:1-157](), [swift/metrics/embedding.py:1-147](), [swift/metrics/reranker.py:1-155]()

## System Architecture

The embedding and reranker training logic integrates into the trainer infrastructure, supporting both standard Hugging Face loops via `SwiftMixin` [swift/trainers/mixin.py:60-132]() and large-scale distributed training via `MegatronEmbeddingTrainer` [swift/megatron/trainers/embedding_trainer.py:16-65]() and `MegatronRerankerTrainer` [swift/megatron/trainers/reranker_trainer.py:17-75]().

Title: Embedding and Reranker Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        UserQuery[""messages: Query/Anchor""]
        PosDoc[""positive_messages: Relevant Doc""]
        NegDoc[""negative_messages: Irrelevant Doc""]
        Label[""label: Similarity Score/Binary""]
    end

    subgraph "Code Entity Space (Implementation)"
        Trainer[""SwiftMixin (swift/trainers/mixin.py)""]
        MegatronEmbed[""MegatronEmbeddingTrainer (swift/megatron/trainers/embedding_trainer.py)""]
        MegatronRerank[""MegatronRerankerTrainer (swift/megatron/trainers/reranker_trainer.py)""]
        LossMap[""loss_map (swift/loss/embedding.py)""]
        MetricsMap[""eval_metrics_map (swift/metrics/embedding.py)""]
    end

    UserQuery --> Trainer
    PosDoc --> Trainer
    NegDoc --> Trainer
    Label --> LossMap
    
    Trainer -- "task_type: embedding/reranker" --> LossMap
    MegatronEmbed -- "loss_func()" --> LossMap
    MegatronRerank -- "loss_func()" --> LossMap
    LossMap -- "Computes Loss" --> Trainer
    MegatronEmbed -- "eval_metrics.update()" --> MetricsMap
    MegatronRerank -- "eval_metrics.update()" --> MetricsMap
```

Sources: [swift/trainers/mixin.py:60-132](), [swift/megatron/trainers/embedding_trainer.py:16-65](), [swift/megatron/trainers/reranker_trainer.py:17-75](), [swift/loss/embedding.py:45-157](), [swift/metrics/embedding.py:39-147]()

## Supported Models

MS-SWIFT supports a variety of embedding and reranker model families.

| Model Family | Task Category | Type | Model IDs (Examples) |
|--------------|---------------|------|----------------------|
| **modernbert** | Embedding/Reranker | Text | `iic/gte-modernbert-base` [docs/source_en/BestPractices/Embedding.md:6](), [docs/source_en/BestPractices/Reranker.md:6]() |
| **gte** | Embedding | Text | `iic/gte_Qwen2-7B-instruct` [docs/source_en/BestPractices/Embedding.md:9]() |
| **gme** | Embedding | Multimodal | `iic/gme-Qwen2-VL-7B-Instruct` [docs/source_en/BestPractices/Embedding.md:12]() |
| **qwen3-embedding**| Embedding | Text | `Qwen/Qwen3-Embedding-4B` [docs/source_en/BestPractices/Embedding.md:15]() |
| **qwen3-vl-emb** | Embedding | Multimodal | `Qwen/Qwen3-VL-Embedding-8B` [docs/source_en/BestPractices/Embedding.md:19]() |
| **uembed** | Embedding | Text | `iic/UEmbed-9B` [docs/source_en/BestPractices/Embedding.md:23]() |
| **qwen3-reranker** | Reranker | Text | `Qwen/Qwen3-Reranker-4B` [docs/source_en/BestPractices/Reranker.md:9]() |
| **qwen3-vl-rerank**| Reranker | Multimodal | `Qwen/Qwen3-VL-Reranker-8B` [docs/source_en/BestPractices/Reranker.md:13]() |

**Custom Integration:** Developers can integrate custom models by ensuring the `forward` output returns a dictionary or object with a `last_hidden_state` key containing the embedding tensor [docs/source_en/BestPractices/Embedding.md:25-31](). MS-SWIFT adds a normalization layer at the end of the forward pass for all supported embedding models [docs/source_en/BestPractices/Embedding.md:40-41](). Setting `--task_type embedding` converts any model into an embedding model [docs/source_en/BestPractices/Embedding.md:33-36]().

Sources: [docs/source_en/BestPractices/Embedding.md:3-41](), [docs/source_en/BestPractices/Reranker.md:3-14]()

## Loss Functions

### Embedding Loss Functions
The choice of loss function depends on the dataset format and training objective, implemented in [swift/loss/embedding.py]().

| Loss Type | Class Name | Description | Labels Required |
|-----------|------------|-------------|-----------------|
| `cosine_similarity` | `CosineSimilarityLoss` [swift/loss/embedding.py:45-53]() | Calculates cosine similarity between sentence pairs and fits via MSE [docs/source_en/BestPractices/Embedding.md:46](). | Continuous `[0, 1]` [docs/source_en/BestPractices/Embedding.md:68-71]() |
| `contrastive` | `ContrastiveLoss` [swift/loss/embedding.py:56-65]() | Contrastive learning with adjustable margin [docs/source_en/BestPractices/Embedding.md:47](). | Binary `{0, 1}` [docs/source_en/BestPractices/Embedding.md:47]() |
| `online_contrastive` | `OnlineContrastiveLoss` [swift/loss/embedding.py:68-85]() | Contrastive loss mining hard negatives and positives [docs/source_en/BestPractices/Embedding.md:48](). | Binary `{0, 1}` [docs/source_en/BestPractices/Embedding.md:48]() |
| `infonce` | `InfonceLoss` [swift/loss/embedding.py:113-157]() | Computes pairwise cosine similarities across batch/group rows, maximizing positive row similarity [docs/source_en/BestPractices/Embedding.md:49](). | None [docs/source_en/BestPractices/Embedding.md:49]() |

**InfoNCE Configuration (Environment Variables):**
- `INFONCE_TEMPERATURE`: Temperature parameter (default `0.1`) [swift/loss/embedding.py:116]().
- `INFONCE_USE_BATCH`: Use batch elements as in-batch negatives (default `True`) [swift/loss/embedding.py:118]().
- `INFONCE_HARD_NEGATIVES`: Number of hard negative prompts kept per sample [swift/loss/embedding.py:119]().
- `INFONCE_MASK_FAKE_NEGATIVE`: Mask fake negatives using margin (default `False`) [swift/loss/embedding.py:121]().
- `INFONCE_FAKE_NEG_MARGIN`: Margin for fake negative masking (default `0.1`) [swift/loss/embedding.py:122]().
- `INFONCE_INCLUDE_QQ` / `INFONCE_INCLUDE_DD`: Include query-query or document-document similarity components in the denominator [swift/loss/embedding.py:125-126]().

Sources: [docs/source_en/BestPractices/Embedding.md:44-51](), [swift/loss/embedding.py:45-157]()

### Reranker Loss Functions
Reranker training supports pointwise and listwise approaches:
1. **Pointwise Loss:** Binary cross-entropy processing each query-document pair independently [docs/source_en/BestPractices/Reranker.md:41-44](). Uses `GENERATIVE_RERANKER_POSITIVE_TOKEN` (default `"yes"`) and `GENERATIVE_RERANKER_NEGATIVE_TOKEN` (default `"no"`) for generative rerankers [docs/source_en/BestPractices/Reranker.md:48-49]().
2. **Listwise Loss:** Multi-class cross-entropy over a group (1 positive + $N$ negatives) [docs/source_en/BestPractices/Reranker.md:51-55](). Controlled via `LISTWISE_RERANKER_TEMPERATURE` (default `1.0`) and `LISTWISE_RERANKER_MIN_GROUP_SIZE` (default `2`) [docs/source_en/BestPractices/Reranker.md:59-60]().

Sources: [docs/source_en/BestPractices/Reranker.md:36-61]()

## Dataset Formats and Data Flow

Title: Data Expansion and Loss Computation Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space (Input Data)"
        RawAnchor[""messages (Anchor/Query)""]
        RawPos[""positive_messages (Positive Docs)""]
        RawNeg[""negative_messages (Negative Docs)""]
    end

    subgraph "Code Entity Space (Implementation)"
        Parser[""_parse_pair_sentence() / _parse_multi_negative_sentences() (swift/loss/embedding.py)""]
        LossFn[""CosineSimilarityLoss / InfonceLoss / ContrastiveLoss""]
        MetricCompute[""PairedMetrics / InfonceMetrics / RerankerMetrics (swift/metrics/)""]
    end

    RawAnchor --> Parser
    RawPos --> Parser
    RawNeg --> Parser
    Parser -- "Parsed Embeddings / Logits" --> LossFn
    LossFn -- "Scalar Loss Tensor" --> Backward[""Model Backward Pass""]
    LossFn -. "Evaluation Phase" .-> MetricCompute
```

Sources: [swift/loss/embedding.py:27-111](), [swift/metrics/embedding.py:39-147](), [swift/metrics/reranker.py:13-155]()

**Field Alignment & Expansion Rules:**
- `images` length equals the number of `<image>` tags in `messages` [docs/source_en/BestPractices/Embedding.md:58]().
- `positive_images` and `negative_images` are list-of-lists aligning item-by-item with `positive_messages` and `negative_messages` [docs/source_en/BestPractices/Embedding.md:58-60]().
- For rerankers, `MAX_POSITIVE_SAMPLES` (default 1) and `MAX_NEGATIVE_SAMPLES` (default 7) expand each record into multiple pairs/groups, increasing the effective batch size to `per_device_train_batch_size` × `MAX_POSITIVE_SAMPLES` × (1 + `MAX_NEGATIVE_SAMPLES`) [docs/source_en/BestPractices/Reranker.md:83-88]().

Sources: [docs/source_en/BestPractices/Embedding.md:55-63](), [docs/source_en/BestPractices/Reranker.md:70-89]()

## Embedding and Reranker Metrics

Evaluation metrics are computed through dedicated metric classes in `swift/metrics/`:

- **`PairedMetrics` (`swift/metrics/embedding.py`)**: Computes Pearson and Spearman correlation coefficients across cosine, euclidean, manhattan, and dot-product distance metrics against continuous labels [swift/metrics/embedding.py:39-81]().
- **`InfonceMetrics` (`swift/metrics/embedding.py`)**: Computes similarity matrices and margins between positive and negative samples [swift/metrics/embedding.py:84-147]().
- **`RerankerMetrics` (`swift/metrics/reranker.py`)**: Groups logits and labels by query boundaries (positive sample start) and computes **MRR** and **NDCG** scores across valid query groups [swift/metrics/reranker.py:13-155]().

Sources: [swift/metrics/embedding.py:39-147](), [swift/metrics/reranker.py:13-155]()

## Megatron Integration

For large-scale distributed training, MS-SWIFT provides specialized Megatron trainers:
- **`MegatronEmbeddingTrainer` (`swift/megatron/trainers/embedding_trainer.py`)**: Inherits from `BaseMegatronTrainer` [swift/megatron/trainers/embedding_trainer.py:16](). Handles embedding extraction, evaluation metric updates, and Matryoshka Representation Learning (`mrl_dims`) loss aggregation [swift/megatron/trainers/embedding_trainer.py:32-49]().
- **`MegatronRerankerTrainer` (`swift/megatron/trainers/reranker_trainer.py`)**: Extracts classification logits or generative output tokens, evaluates listwise/pointwise reranker accuracy, and integrates with `RerankerMetrics` [swift/megatron/trainers/reranker_trainer.py:17-56]().

Sources: [swift/megatron/trainers/embedding_trainer.py:16-65](), [swift/megatron/trainers/reranker_trainer.py:17-75]()

---

# Page: Decision (Typed-Decision Scoring) Models

# Decision (Typed-Decision Scoring) Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Decision.md](docs/source/BestPractices/Decision.md)
- [docs/source_en/BestPractices/Decision.md](docs/source_en/BestPractices/Decision.md)
- [examples/train/decision/dataset.py](examples/train/decision/dataset.py)
- [examples/train/decision/omnijev.sh](examples/train/decision/omnijev.sh)
- [swift/dataset/preprocessor/__init__.py](swift/dataset/preprocessor/__init__.py)
- [swift/dataset/preprocessor/decision.py](swift/dataset/preprocessor/decision.py)
- [swift/model/decision_branch.py](swift/model/decision_branch.py)
- [swift/model/decision_head.py](swift/model/decision_head.py)
- [swift/model/models/decision.py](swift/model/models/decision.py)
- [swift/model/omnijev_media.py](swift/model/omnijev_media.py)
- [swift/template/templates/decision.py](swift/template/templates/decision.py)
- [tests/train/test_laya_decision.py](tests/train/test_laya_decision.py)

</details>



## Purpose and Scope
This page documents the typed-decision (System-1) scoring subsystem in `ms-swift`, accessed via `--task_type decision` [docs/source_en/BestPractices/Decision.md:3-3](). Unlike generative models that produce free-form token streams, decision models perform a single forward pass over a structured record containing a state and one or more questions, outputting per-option logits evaluated over each question's own option set [docs/source_en/BestPractices/Decision.md:3-5](). This subsystem covers preprocessors, prompt templates, model loaders, the `ScoringHead` family, proper scoring-rule losses, branch-caching for efficiency, temperature calibration, and head persistence.

---

## 1. Subsystem Architecture & Data Flow

The decision pipeline transforms raw dataset entries into ragged option logits and computes proper scoring rules. The pipeline traverses preprocessing, template encoding, model dispatch, scoring head execution, and loss calculation.

```mermaid
graph TD
    subcode["Code Entity Space"]
        RP["RowPreprocessor / Dataset Preprocessor\n(swift/dataset/preprocessor/decision.py)"]
        DT["DecisionTemplate / JevTemplate\n(swift/template/templates/decision.py)"]
        SM["ScoringModelLoader\n(swift/model/models/decision.py)"]
        SH["ScoringHead & Variants\n(swift/model/decision_head.py)"]
        SL["ScoringLoss\n(swift/loss/decision.py)"]
    end

    RawData["Raw Dataset Row"] --> RP
    RP -->|"messages / decision_meta"| DT
    DT -->|"input_ids / decision_meta"| SM
    SM -->|"hidden_states / lm_logits"| SH
    SH -->|"ScoringOutput (padded logits, option_mask)"| SL
    SL -->|"Proper Scoring Rule Loss"| TrainLoop["Seq2SeqTrainer / ScoringTrainer"]

    subcode -->|"Bridges data and control flow"| Subsystem
    style RawData fill:#fff,stroke:#333,stroke-width:2px
    style TrainLoop fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [swift/dataset/preprocessor/decision.py:1-22](), [swift/template/templates/decision.py:30-128](), [swift/model/models/decision.py:28-64](), [swift/model/decision_head.py:1-52]()*

---

## 2. Question Kinds and Prompt Formats

Every decision record flattens its questions into a total of $total\_q$ rows [swift/model/decision_head.py:2-6](). Each question belongs to one of three standard kinds (`QUESTION_TYPES`):

1. `noul`: Boolean or binary propositions (`false`/`true` or `yes`/`no`), where $K_q = 2$ [swift/model/decision_head.py:40](), [swift/model/decision_head.py:114-124]().
2. `choice`: Multiple-choice questions with a variable number of options ($K_q = n$), indexed alphabetically (`A)`, `B)`, etc.) [swift/template/templates/decision.py:27-62]().
3. `score`: Ordered rating or scoring scales with a fixed number of levels ($K_q = L$) [swift/model/decision_head.py:40](), [swift/model/decision_head.py:117]().

The base layout rendered by `DecisionTemplate` follows a strict text contract [swift/template/templates/decision.py:30-63]():
```text
[kind] {kind}
[state] {state}
[question] {question}
[options]
{option lines}
[decision]:
```

*Sources: [swift/model/decision_head.py:40](), [swift/template/templates/decision.py:30-63](), [swift/dataset/preprocessor/decision.py:2-18]()*

---

## 3. ScoringHead Family and Variants

The abstract base class `ScoringHead` converts base-model representations into per-option logits [swift/model/decision_head.py:140-153](). Because different architectures extract signals differently, multiple head implementations exist:

```mermaid
graph TD
    BaseHead["ScoringHead (Base)\n(swift/model/decision_head.py)"] --> JEV["JevVerbalizerHead\n(Verbalizer lm_head logits)"]
    BaseHead --> Clef["ClefJointSchemaHead\n(Joint schema span pooling)"]
    BaseHead --> Omni["OmniJevHead\n(FiLM + ordinal regression + new tokens)"]
    BaseHead --> Kev["KevPointerHead\n(Pointer head in FP32)"]
    BaseHead --> Thx["Thx02ReadoutHead\n(Linear readout over 255 answer codes)"]
    BaseHead --> Laya["LayaHead\n(ModernBERT bidirectional marker readout)"]
    BaseHead --> StartLux["StartLuxLetterHead\n(Letter token readout)"]
    BaseHead --> H2O["H2OReadoutHead\n(Fixed 255xhidden label rows)"]

    subcode["Code Entity Space"]
        BaseHead
        JEV
        Clef
        Omni
        Kev
        Thx
        Laya
        StartLux
        H2O
    end

    style BaseHead fill:#fff,stroke:#333,stroke-width:2px
```

* `JevVerbalizerHead`: Reads `lm_logits` at specific verbalizer token columns of the final sequence position [swift/model/decision_head.py:145-147]().
* `ClefJointSchemaHead`: Pools hidden states over question and option token spans using a joint schema decoder [swift/model/decision_head.py:147-148]().
* `OmniJevHead`: Applies Feature-wise Linear Modulation (FiLM) and MLPs over pooled hidden states with an auxiliary ordinal regression head [swift/model/decision_head.py:148-150]().
* `KevPointerHead`: Operates as a standalone pointer head maintained in FP32 precision [docs/source_en/BestPractices/Decision.md:40]().
* `LayaHead`: Used with bidirectional ModernBERT encoders, reading representations via special mask markers (`laya_markers`) [tests/train/test_laya_decision.py:64-70]().

*Sources: [swift/model/decision_head.py:140-153](), [tests/train/test_laya_decision.py:91-118]()*

---

## 4. Loss Functions & Proper Scoring Rules

All decision losses are proper scoring rules computed over each question's own option set [docs/source_en/BestPractices/Decision.md:52-54](). 

### Shared Term: Masked Soft Cross-Entropy
All model losses share the masked soft cross-entropy (`log_score`) base term [docs/source_en/BestPractices/Decision.md:65-74]():

$$\mathcal{L}_{\mathrm{CE}} = \frac{1}{|Q|} \sum_{q \in Q} \left( -\sum_{k=1}^{K_q} t_q^{(k)} \log p_q^{(k)} \right)$$

where $p_q = \mathrm{softmax}(z_q)$ is computed using FP32 masked `log_softmax` over real options only (`option_mask`) [swift/model/decision_head.py:75-78](), [docs/source_en/BestPractices/Decision.md:73]().

### Loss Variants
* `distill_rps`: Combines soft-label distillation cross-entropy with a Ranked Probability Score (RPS) penalty on `score` questions ($\lambda_r = 0.5$) [docs/source_en/BestPractices/Decision.md:77-85]():
  $$\mathcal{L} = \mathcal{L}_{\mathrm{CE}} + \lambda_r \cdot \mathcal{L}_{\mathrm{RPS}}^{\mathrm{score}}$$
* `smooth_brier`: Combines label-smoothed CE ($\varepsilon = 0.1$) with a Brier score penalty across all question types ($\lambda_b = 1.0$) [docs/source_en/BestPractices/Decision.md:86-93]().
* `ce_rps`: Combines plain log-score cross-entropy with unnormalized RPS for ordinal scoring [docs/source_en/BestPractices/Decision.md:95-124]().
* `scoring`: Pure masked soft cross-entropy without additional calibration terms [docs/source_en/BestPractices/Decision.md:125-131]().

*Sources: [swift/model/decision_head.py:75-78](), [docs/source_en/BestPractices/Decision.md:52-132]()*

---

## 5. Branch-Cache and Optimization

To handle multi-question and multi-option records efficiently without redundant prompt computation, `swift/model/decision_branch.py` implements branch-caching primitives:

* **Option-Level Branching (OmniJev)**: A single encoded single-question sequence is cut at forward time into a shared state prefix plus $K$ option-block rows using `branch_forward` / `branch_questions` [swift/model/decision_branch.py:4-7]().
* **Question-Level Branching (Kev)**: Batch rows sharing an exact state prefix are grouped. The state prefix is forwarded once, and each question's branch rides the expanded KV/recurrent cache (`expand_cache`) [swift/model/decision_branch.py:7-9](), [swift/model/decision_branch.py:31-43]().
* **Gradient Checkpointing Control**: `grad_ckpt_disabled` temporarily disables gradient checkpointing during prefix forwarding, as HuggingFace models force `use_cache=False` when gradient checkpointing is active [swift/model/decision_branch.py:46-59]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        BC["expand_cache()\n(swift/model/decision_branch.py)"]
        GCD["grad_ckpt_disabled()\n(swift/model/decision_branch.py)"]
        BF["branch_forward()\n(swift/model/decision_branch.py)"]
    end

    InputState["State Prefix Tokens"] --> GCD
    GCD -->|"Forward Once"| Backbone["Base Backbone Model"]
    Backbone -->|"Past Key Values / Recurrent States"| BC
    BC -->|"Repeated K times"| BF
    BF -->|"Ragged Option Rows"| Head["ScoringHead"]

    subcode -->|"Optimizes batch execution"| DecisionExecution
    style InputState fill:#fff,stroke:#333,stroke-width:2px
    style Head fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [swift/model/decision_branch.py:1-60]()*

---

## 6. Temperature Calibration and Head Persistence

### Temperature Calibration
The `temperature_calibration` callback executes post-training temperature scaling on the validation set before final model saving [docs/source_en/BestPractices/Decision.md:144-146](). It optimizes per-kind or per-bucket temperature parameters to align predicted confidence with empirical accuracy [tests/train/test_laya_decision.py:119-165]().

### Head Persistence
When a decision model is loaded or saved, `maybe_load_trained_scoring_head` checks for trained head artifacts [swift/model/decision_head.py:93-112]():
* **LoRA Checkpoints**: Loads weights directly from `scoring_head.safetensors` or `head.pt` in the adapter directory [swift/model/decision_head.py:96-97]().
* **Full-Finetune Checkpoints**: Extracts head parameters embedded within the primary model weight files when configuration metadata (`decision_head.json`, `head_meta.json`) is present [swift/model/decision_head.py:98-100]().

*Sources: [swift/model/decision_head.py:93-112](), [tests/train/test_laya_decision.py:119-165](), [docs/source_en/BestPractices/Decision.md:144-146]*

---

# Page: Inference and Deployment

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Qwen3-Best-Practice.md](docs/source/BestPractices/Qwen3-Best-Practice.md)
- [docs/source/Customization/Custom-model.md](docs/source/Customization/Custom-model.md)
- [docs/source/Instruction/Inference-and-deployment.md](docs/source/Instruction/Inference-and-deployment.md)
- [docs/source_en/BestPractices/Qwen3-Best-Practice.md](docs/source_en/BestPractices/Qwen3-Best-Practice.md)
- [docs/source_en/Instruction/Inference-and-deployment.md](docs/source_en/Instruction/Inference-and-deployment.md)
- [swift/infer_engine/grpo_vllm_engine.py](swift/infer_engine/grpo_vllm_engine.py)
- [swift/infer_engine/infer_engine.py](swift/infer_engine/infer_engine.py)
- [swift/infer_engine/lmdeploy_engine.py](swift/infer_engine/lmdeploy_engine.py)
- [swift/infer_engine/sglang_engine.py](swift/infer_engine/sglang_engine.py)
- [swift/infer_engine/transformers_engine.py](swift/infer_engine/transformers_engine.py)
- [swift/infer_engine/vllm_engine.py](swift/infer_engine/vllm_engine.py)
- [tests/infer/test_prompt_usage.py](tests/infer/test_prompt_usage.py)
- [tests/infer/test_transformers_adapter_cache.py](tests/infer/test_transformers_adapter_cache.py)
- [tests/infer/test_transformers_worker.py](tests/infer/test_transformers_worker.py)

</details>



This page provides a high-level overview of the inference and deployment subsystem in `ms-swift`, covering available backend engines, command-line and programmatic inference workflows, serving architectures, rollout servers for RLHF, and sampling tools for data generation. Inference refers to using trained models to generate predictions, while deployment encompasses making models accessible for production use through OpenAI-compatible APIs or interactive web/CLI apps.

This is a parent page. For technical details, see the following child pages:
- [Inference Engines](#5.1) — Document the four backends (`TransformersEngine`, `VllmEngine`, `SglangEngine`, `LmdeployEngine`), selection via `--infer_backend`, capability matrix, `InferRequest`/`RequestConfig`, protocol definitions, adapter caching, and streaming.
- [Deployment and Serving](#5.2) — Document `swift deploy`: OpenAI-compatible endpoints, multi-adapter serving, TP/PP for serving, streaming, client examples, and `swift app` interactive mode.
- [RLHF Rollout Server](#5.3) — Document `swift rollout`, `SwiftRolloutDeploy`, `VLLMClient`, external (async) vLLM server mode, colocate mode and weight sync, agent loop / gym environments, and `RolloutTrainerMixin`.
- [Sampling and Data Generation](#5.4) — Document `swift sample`: `VanillaSampler`, `DistillSampler`, `SamplingArguments`, MCTS/rejection-sampling style workflows, and the `examples/sampler` recipes used for RFT and distillation data.

---

## 1. Overview of Inference Engines

The ms-swift inference subsystem relies on a unified `InferEngine` abstraction [swift/infer_engine/infer_engine.py:21-35]() that standardizes interaction across different underlying acceleration backends. Users can select a backend using the `--infer_backend` argument.

### Backend Capability Matrix

| Inference Acceleration Engine | OpenAI API | Multimodal | Quantized Model | Multiple LoRAs | QLoRA | Batch Inference | Parallel Techniques |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `transformers` | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/deploy/client/llm/chat/openai_client.py) | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/app/mllm.sh) | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/infer/demo_lora.py) | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/infer/transformers/batch_ddp.sh) | DDP/device_map |
| `vllm` | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/infer/vllm/mllm_tp.sh) | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/deploy/lora/server.sh) | ❌ | ✅ | TP/PP/DP |
| `sglang` | ✅ | ❌ | ✅ | ❌ | ❌ | ✅ | TP/PP/DP/EP |
| `lmdeploy` | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/infer/lmdeploy/mllm_tp.sh) | ✅ | ❌ | ❌ | ✅ | TP/DP |

Sources: [docs/source_en/Instruction/Inference-and-deployment.md:5-10]()

### Inference Engine Control Flow

The diagram below bridges natural language user inputs and configuration objects to the concrete inference engine classes.

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        User_Query["Query: 'who are you?'"]
        User_Images["Images/Videos/Audios"]
        User_Config["RequestConfig Parameters"]
    end

    subgraph "Code Entity Space: Protocol (swift/infer_engine/protocol.py)"
        IR["InferRequest(messages, images, ...)"]
        RC["RequestConfig(max_tokens, temperature, ...)"]
    end

    subgraph "Code Entity Space: Engines (swift/infer_engine/)"
        Base["InferEngine (swift/infer_engine/infer_engine.py)"]
        TE["TransformersEngine (swift/infer_engine/transformers_engine.py)"]
        VE["VllmEngine (swift/infer_engine/vllm_engine.py)"]
        SE["SglangEngine (swift/infer_engine/sglang_engine.py)"]
        LE["LmdeployEngine (swift/infer_engine/lmdeploy_engine.py)"]
    end

    User_Query --> IR
    User_Images --> IR
    User_Config --> RC

    IR --> Base
    RC --> Base

    Base --> TE
    Base --> VE
    Base --> SE
    Base --> LE

    TE -- "uses" --> TransformersGen["transformers.GenerationConfig"]
    VE -- "uses" --> VllmSampling["vllm.SamplingParams"]
```

Sources: [swift/infer_engine/protocol.py:45-210](), [swift/infer_engine/infer_engine.py:21-35](), [swift/infer_engine/transformers_engine.py:51-76](), [swift/infer_engine/vllm_engine.py:121-166](), [swift/infer_engine/sglang_engine.py:27-60](), [swift/infer_engine/lmdeploy_engine.py:39-60]()

For comprehensive details on configuring engines, protocol definitions, adapter caching, and streaming semantics, see [Inference Engines](#5.1).

---

## 2. Deployment and Serving Architecture

Deployment bridges local inference engines with production-grade serving infrastructure using `swift deploy` and `swift app`. 

### Deployment Workflow Architecture

```mermaid
graph TD
    subgraph "Client Interface Space"
        Client["OpenAI Client / Chat UI / cURL"]
    end

    subgraph "Code Entity Space: Server & Protocol (swift/deploy/)"
        FastAPIApp["FastAPI App / swift deploy CLI"]
        OpenAIEndpoints["OpenAI-Compatible Endpoints (/v1/chat/completions, /v1/models)"]
    end

    subgraph "Code Entity Space: Engine Backends"
        EngineInstance["InferEngine (TransformersEngine / VllmEngine / SglangEngine)"]
    end

    Client -- "HTTP / JSON" --> FastAPIApp
    FastAPIApp --> OpenAIEndpoints
    OpenAIEndpoints -- "Internal Async Call" --> EngineInstance
```

Sources: [swift/infer_engine/protocol.py:25-32](), [docs/source_en/Instruction/Inference-and-deployment.md:14-18]()

For details on launching API servers, multi-adapter serving, tensor/pipeline parallelism for serving, and interactive web/app modes, see [Deployment and Serving](#5.2).

---

## 3. RLHF Rollout Server

Reinforcement Learning from Human Feedback (such as GRPO training) requires high-throughput rollout generation. The framework supports specialized rollout engines and server integrations under `swift rollout`.

### RLHF Rollout Architecture

```mermaid
graph LR
    subgraph "Training Framework"
        Trainer["RolloutTrainerMixin / GRPO Trainer"]
    end

    subgraph "Rollout Engine Space"
        GRPOEngine["GRPOVllmEngine (swift/infer_engine/grpo_vllm_engine.py)"]
        VClient["VLLMClient / SwiftRolloutDeploy"]
    end

    Trainer -- "Dispatches Rollout Request" --> GRPOEngine
    Trainer -- "Async RPC / HTTP" --> VClient
    GRPOEngine -- "RolloutOutput" --> Trainer
    VClient -- "External Generation" --> Trainer
```

Sources: [swift/infer_engine/grpo_vllm_engine.py:25-96](), [swift/infer_engine/protocol.py:128-158]()

For details on `swift rollout`, `SwiftRolloutDeploy`, colocate vs. asynchronous vLLM server modes, and weight synchronization, see [RLHF Rollout Server](#5.3).

---

## 4. Sampling and Data Generation

For constructing Supervised Fine-Tuning (SFT) datasets, data distillation, and RFT workflows, ms-swift provides `swift sample`. This tool wraps inference engines to batch-process datasets, generating reasoning traces or distilled outputs.

For details on `VanillaSampler`, `DistillSampler`, `SamplingArguments`, and rejection-sampling pipelines, see [Sampling and Data Generation](#5.4).

Sources: [docs/source_en/BestPractices/Qwen3-Best-Practice.md:118-132]()

---

# Page: Inference Engines

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/infer/demo_lora.py](examples/infer/demo_lora.py)
- [examples/models/gemma4/diffusion_gemma.sh](examples/models/gemma4/diffusion_gemma.sh)
- [examples/notebook/qwen2_5-self-cognition/infer.ipynb](examples/notebook/qwen2_5-self-cognition/infer.ipynb)
- [examples/notebook/qwen2vl-ocr/infer.ipynb](examples/notebook/qwen2vl-ocr/infer.ipynb)
- [examples/train/grpo/internal/qlora.sh](examples/train/grpo/internal/qlora.sh)
- [swift/arguments/tuner_args.py](swift/arguments/tuner_args.py)
- [swift/infer_engine/grpo_vllm_engine.py](swift/infer_engine/grpo_vllm_engine.py)
- [swift/infer_engine/infer_engine.py](swift/infer_engine/infer_engine.py)
- [swift/infer_engine/lmdeploy_engine.py](swift/infer_engine/lmdeploy_engine.py)
- [swift/infer_engine/protocol.py](swift/infer_engine/protocol.py)
- [swift/infer_engine/sglang_engine.py](swift/infer_engine/sglang_engine.py)
- [swift/infer_engine/transformers_engine.py](swift/infer_engine/transformers_engine.py)
- [swift/infer_engine/utils.py](swift/infer_engine/utils.py)
- [swift/infer_engine/vllm_engine.py](swift/infer_engine/vllm_engine.py)
- [swift/template/templates/microsoft.py](swift/template/templates/microsoft.py)
- [tests/deploy/test_dataset.py](tests/deploy/test_dataset.py)
- [tests/deploy/test_logprobs.py](tests/deploy/test_logprobs.py)
- [tests/general/test_protocol_tool_choice.py](tests/general/test_protocol_tool_choice.py)
- [tests/infer/test_infer.py](tests/infer/test_infer.py)
- [tests/infer/test_logprobs.py](tests/infer/test_logprobs.py)
- [tests/infer/test_mllm.py](tests/infer/test_mllm.py)
- [tests/infer/test_prompt_usage.py](tests/infer/test_prompt_usage.py)
- [tests/infer/test_transformers_adapter_cache.py](tests/infer/test_transformers_adapter_cache.py)
- [tests/infer/test_transformers_worker.py](tests/infer/test_transformers_worker.py)
- [tests/megatron/test_opsd.py](tests/megatron/test_opsd.py)
- [tests/test_align/test_template/test_gene.py](tests/test_align/test_template/test_gene.py)
- [tests/train/test_opsd.py](tests/train/test_opsd.py)

</details>



This page documents the four inference backends in `ms-swift`: `TransformersEngine`, `VllmEngine`, `SglangEngine`, and `LmdeployEngine`. All backends share a common `InferRequest` / `RequestConfig` API defined in `swift/infer_engine/protocol.py` and produce OpenAI-compatible responses. The backend is selected at runtime via `--infer_backend`.

## Overview and Engine Architecture

The inference engine subsystem provides a unified interface for model interaction, abstracting native PyTorch, vLLM, SGLang, and LMDeploy backends under `InferEngine`.

**Diagram: Natural Language Inference Request to Code Entities**
```mermaid
graph TD
    A["NaturalLanguagePrompt"] -->|ParsedInto| B["InferRequest(swift/infer_engine/protocol.py)"]
    B -->|DispatchedToBackend| C{"SelectInferBackend"}
    C -->|"--infer_backend transformers"| D["TransformersEngine(swift/infer_engine/transformers_engine.py)"]
    C -->|"--infer_backend vllm"| E["VllmEngine(swift/infer_engine/vllm_engine.py)"]
    C -->|"--infer_backend sglang"| F["SglangEngine(swift/infer_engine/sglang_engine.py)"]
    C -->|"--infer_backend lmdeploy"| G["LmdeployEngine(swift/infer_engine/lmdeploy_engine.py)"]
```
Sources: [swift/infer_engine/infer_engine.py:21-22](), [swift/infer_engine/protocol.py:45-94](), [swift/infer_engine/transformers_engine.py:51-51](), [swift/infer_engine/vllm_engine.py:121-121](), [swift/infer_engine/sglang_engine.py:27-27](), [swift/infer_engine/lmdeploy_engine.py:38-38]()

**Engine Class Hierarchy**
```mermaid
graph TD
    Base["BaseInferEngine(swift/infer_engine/base.py)"] --> IE["InferEngine(swift/infer_engine/infer_engine.py)"]
    IE --> TE["TransformersEngine(swift/infer_engine/transformers_engine.py)"]
    IE --> VE["VllmEngine(swift/infer_engine/vllm_engine.py)"]
    IE --> SE["SglangEngine(swift/infer_engine/sglang_engine.py)"]
    IE --> LE["LmdeployEngine(swift/infer_engine/lmdeploy_engine.py)"]
    VE --> GVE["GRPOVllmEngine(swift/infer_engine/grpo_vllm_engine.py)"]
```
Sources: [swift/infer_engine/infer_engine.py:21-22](), [swift/infer_engine/transformers_engine.py:51-51](), [swift/infer_engine/vllm_engine.py:121-121](), [swift/infer_engine/sglang_engine.py:27-27](), [swift/infer_engine/lmdeploy_engine.py:38-38](), [swift/infer_engine/grpo_vllm_engine.py:25-25]()

| Backend Name (`--infer_backend`) | Engine Class | Implementation File |
|---|---|---|
| `transformers` | `TransformersEngine` | [swift/infer_engine/transformers_engine.py:50-50]() |
| `vllm` | `VllmEngine` | [swift/infer_engine/vllm_engine.py:121-121]() |
| `sglang` | `SglangEngine` | [swift/infer_engine/sglang_engine.py:27-27]() |
| `lmdeploy` | `LmdeployEngine` | [swift/infer_engine/lmdeploy_engine.py:38-38]() |

Sources: [swift/infer_engine/infer_engine.py:21-22](), [swift/infer_engine/transformers_engine.py:50-50](), [swift/infer_engine/vllm_engine.py:121-121](), [swift/infer_engine/sglang_engine.py:27-27](), [swift/infer_engine/lmdeploy_engine.py:38-38]()

## InferRequest and RequestConfig Protocol Definitions

All backends consume uniform protocol classes defined in `swift/infer_engine/protocol.py`.

### InferRequest
`InferRequest` represents a single inference task, supporting text and multimodal inputs [swift/infer_engine/protocol.py:45-85]().

| Field | Type | Description |
|---|---|---|
| `messages` | `Messages` | Conversation history containing `role` and `content`. |
| `images` | `List[Union[str, Image.Image]]` | Optional image URLs, paths, base64 strings, or PIL objects. |
| `audios` | `List[str]` | Optional audio paths or URLs. |
| `videos` | `List[str]` | Optional video paths or URLs. |
| `tools` | `Optional[List[Tool]]` | Optional tool definitions for agentic tasks. |
| `chat_template_kwargs` | `Dict[str, Any]` | Additional keyword arguments for template formatting. |

Sources: [swift/infer_engine/protocol.py:45-95]()

### RequestConfig
`RequestConfig` defines generation hyperparameters. Note that default values for `temperature`, `top_k`, and `top_p` may differ from standard OpenAI defaults to align with model-specific `generation_config.json` [swift/infer_engine/protocol.py:183-195]().

| Field | Type | Default | Description |
|---|---|---|---|
| `max_tokens` | `int` | `None` | Maximum tokens to generate. |
| `temperature` | `float` | `None` | Sampling temperature. |
| `top_p` | `float` | `None` | Nucleus sampling probability. |
| `top_k` | `int` | `None` | Top-k sampling parameter. |
| `repetition_penalty` | `float` | `None` | Penalty for token repetition. |
| `stop` | `List[str]` | `[]` | Custom stop words or sequences. |
| `stream` | `bool` | `False` | Whether to stream output tokens. |

Sources: [swift/infer_engine/protocol.py:181-210]()

## Capabilities Matrix

| Capability | `transformers` | `vllm` | `sglang` | `lmdeploy` |
|---|---|---|---|---|
| Streaming | ✅ | ✅ | ✅ | ✅ |
| Batching | ✅ (via Queue & Thread) | ✅ (Continuous Batching) | ✅ | ✅ |
| Multimodal | ✅ (Img/Vid/Aud) | ✅ (Img/Vid/Aud) | ❌ | ✅ (Img only) |
| Quantization | ✅ (BNB/HQQ) | ✅ (AWQ/GPTQ) | ✅ | ✅ (AWQ) |
| Multi-LoRA / Adapter Caching | ✅ (`Swift` tuner / `AdapterRequest`) | ✅ (`LoRARequest`) | ❌ | ❌ |
| Parallelism | device_map / DDP | TP / PP / DP | TP / PP / DP / EP | TP / DP |

Sources: [swift/infer_engine/transformers_engine.py:52-125](), [swift/infer_engine/vllm_engine.py:121-175](), [swift/infer_engine/sglang_engine.py:27-148](), [swift/infer_engine/lmdeploy_engine.py:38-115]()

## Engine Implementations

### TransformersEngine
`TransformersEngine` (`swift/infer_engine/transformers_engine.py`) uses Hugging Face `transformers` and the `Swift` tuner library for dynamic multi-LoRA switching and batched execution.
- Background worker thread (`_infer_worker`) fetches tasks from `self._queue` [swift/infer_engine/transformers_engine.py:121-144]().
- Batches requests sharing equivalent `RequestConfig` and `AdapterRequest` options [swift/infer_engine/transformers_engine.py:146-165]().

**Diagram: Natural Language Prompt to Transformers Generation Code Execution**
```mermaid
graph TD
    A["NaturalLanguageUserPrompt"] -->|Encapsulated| B["InferRequest(swift/infer_engine/protocol.py)"]
    B -->|PushedToQueue| C["Queue._queue(swift/infer_engine/transformers_engine.py)"]
    C -->|ProcessedByWorker| D["TransformersEngine._infer_worker(swift/infer_engine/transformers_engine.py)"]
    D -->|CallsModel| E["Model.generate(transformers)"]
    E -->|YieldsResponse| F["ChatCompletionResponse(swift/infer_engine/protocol.py)"]
```
Sources: [swift/infer_engine/transformers_engine.py:120-180](), [swift/infer_engine/protocol.py:45-94]()

### VllmEngine and GRPOVllmEngine
`VllmEngine` (`swift/infer_engine/vllm_engine.py`) wraps vLLM (`AsyncLLMEngine` or `LLMEngine`), supporting prefix caching, multi-LoRA (`LoRARequest`), and quantization [swift/infer_engine/vllm_engine.py:121-175]().
`GRPOVllmEngine` (`swift/infer_engine/grpo_vllm_engine.py`) extends `VllmEngine` specifically for RLHF rollouts, handling weight synchronization and LoRA loading during training [swift/infer_engine/grpo_vllm_engine.py:25-54]().

Sources: [swift/infer_engine/vllm_engine.py:121-175](), [swift/infer_engine/grpo_vllm_engine.py:25-54]()

### SglangEngine
`SglangEngine` (`swift/infer_engine/sglang_engine.py`) integrates the SGLang runtime (`sgl.Engine`) with `ServerArgs` supporting tensor parallelism, pipeline parallelism, data parallelism, expert parallelism (`ep_size`), and speculative decoding [swift/infer_engine/sglang_engine.py:27-148]().

Sources: [swift/infer_engine/sglang_engine.py:27-148]()

### LmdeployEngine
`LmdeployEngine` (`swift/infer_engine/lmdeploy_engine.py`) uses LMDeploy's TurboMind or PyTorch engine backend via `pipeline(...)`, configuring session lengths, cache memory fraction, and KV cache quantization policies [swift/infer_engine/lmdeploy_engine.py:38-144]().

Sources: [swift/infer_engine/lmdeploy_engine.py:38-144]()

## Adapter Caching and Multi-LoRA

- **TransformersEngine**: Supports multiple unmerged LoRA adapters dynamically via `_add_adapter` and `AdapterRequest` (`swift/infer_engine/utils.py`) [swift/infer_engine/transformers_engine.py:114-118]().
- **VllmEngine**: Supports dynamic LoRA serving through vLLM's `LoRARequest` when `enable_lora=True` [swift/infer_engine/vllm_engine.py:154-156](), [swift/infer_engine/grpo_vllm_engine.py:27-33]().

Sources: [swift/infer_engine/transformers_engine.py:114-118](), [swift/infer_engine/vllm_engine.py:154-156](), [swift/infer_engine/utils.py:22-26]()

## Streaming and Streamer Utilities

- **Async to Sync Bridge**: `InferEngine.async_iter_to_iter` bridges asynchronous generator streams from backend engines into synchronous Python iterators using an internal queue and daemon thread [swift/infer_engine/infer_engine.py:96-121]().
- **Text Streamer**: `InferStreamer` (`swift/infer_engine/utils.py`) handles heuristic text streaming, aligning blank suffixes and caching CJK characters or incomplete words to ensure smooth real-time rendering [swift/infer_engine/utils.py:42-93]().

Sources: [swift/infer_engine/infer_engine.py:96-121](), [swift/infer_engine/utils.py:42-93]()

---

# Page: Deployment and Serving

# Deployment and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Qwen3-Best-Practice.md](docs/source/BestPractices/Qwen3-Best-Practice.md)
- [docs/source/Customization/Custom-model.md](docs/source/Customization/Custom-model.md)
- [docs/source/Instruction/Inference-and-deployment.md](docs/source/Instruction/Inference-and-deployment.md)
- [docs/source_en/BestPractices/Qwen3-Best-Practice.md](docs/source_en/BestPractices/Qwen3-Best-Practice.md)
- [docs/source_en/Instruction/Inference-and-deployment.md](docs/source_en/Instruction/Inference-and-deployment.md)
- [examples/deploy/client/llm/chat/openai_client.py](examples/deploy/client/llm/chat/openai_client.py)
- [examples/deploy/client/llm/chat/swift_client.py](examples/deploy/client/llm/chat/swift_client.py)
- [examples/deploy/client/mllm/openai_client.py](examples/deploy/client/mllm/openai_client.py)
- [examples/deploy/client/mllm/swift_client.py](examples/deploy/client/mllm/swift_client.py)
- [examples/infer/demo.py](examples/infer/demo.py)
- [examples/infer/demo_agent.py](examples/infer/demo_agent.py)
- [examples/infer/demo_mllm.py](examples/infer/demo_mllm.py)
- [examples/train/agent/deepseek_r1.sh](examples/train/agent/deepseek_r1.sh)
- [examples/train/agent/loss_scale/infer_lora.py](examples/train/agent/loss_scale/infer_lora.py)
- [swift/pipelines/infer/deploy.py](swift/pipelines/infer/deploy.py)
- [swift/template/vision_utils.py](swift/template/vision_utils.py)
- [swift/utils/media_utils.py](swift/utils/media_utils.py)
- [swift/utils/url_utils.py](swift/utils/url_utils.py)
- [tests/deploy/test_deploy.py](tests/deploy/test_deploy.py)
- [tests/deploy/test_rollout_auth_comprehensive.py](tests/deploy/test_rollout_auth_comprehensive.py)
- [tests/general/test_load_image_transparency.py](tests/general/test_load_image_transparency.py)
- [tests/general/test_media_path.py](tests/general/test_media_path.py)
- [tests/general/test_minicpmo_template.py](tests/general/test_minicpmo_template.py)
- [tests/utils/test_url_utils.py](tests/utils/test_url_utils.py)

</details>



This page documents the deployment and serving infrastructure for production model inference within the `ms-swift` framework. The system provides an OpenAI-compatible REST API server that supports multiple inference backends, multi-adapter management, tensor/pipeline parallelism, and performance monitoring.

**Scope**: This page covers the `swift deploy` command and the `SwiftDeploy` class (`[swift/pipelines/infer/deploy.py:35]()-[]()`), which facilitate creating a FastAPI-based HTTP server for model serving. For information about the underlying inference engines, see [Inference Engines](#5.1). For RLHF-specific rollout serving, see [RLHF Rollout Server](#5.3).

## Deployment Architecture

The deployment system wraps inference engines in a FastAPI server (`[swift/pipelines/infer/deploy.py:85]()-[]()`) that provides OpenAI-compatible endpoints (`[swift/pipelines/infer/deploy.py:53]()-[]()`). The architecture supports multiple concurrent requests, optional API key authentication (`[swift/pipelines/infer/deploy.py:68]()-[]()`), and comprehensive monitoring via `InferStats` (`[swift/pipelines/infer/deploy.py:84]()-[]()`).

Title: Deployment System Architecture
```mermaid
graph TB
    subgraph "Client_Layer"["Client Layer"]
        Client["HTTP Client / swift app"]
    end
    
    subgraph "API_Server"["API Server (SwiftDeploy)"]
        FastAPI["FastAPI(lifespan=self.lifespan)"]
        AuthMiddleware["_check_api_key"]
        RequestHandler["_register_app handlers"]
    end
    
    subgraph "Protocol_Layer"["Protocol Layer (swift/infer_engine/protocol.py)"]
        ChatCompletionRequest["ChatCompletionRequest"]
        CompletionRequest["CompletionRequest"]
        EmbeddingRequest["EmbeddingRequest"]
        ResponseFormatter["_post_process"]
    end
    
    subgraph "Inference_Layer"["Inference Layer"]
        InferEngine["InferEngine (Transformers/vLLM/SGLang/LMDeploy)"]
        AdapterManager["AdapterRequest Mapping"]
        MetricsCollector["InferStats Collector"]
    end
    
    subgraph "Model_Layer"["Model Layer"]
        Model["Model + Tokenizer"]
        LoRAAdapters["LoRA Adapters"]
    end
    
    Client -->|"POST /v1/chat/completions"| FastAPI
    Client -->|"POST /v1/completions"| FastAPI
    Client -->|"POST /v1/embeddings"| FastAPI
    Client -->|"GET /health"| FastAPI
    
    FastAPI --> AuthMiddleware
    AuthMiddleware --> RequestHandler
    RequestHandler --> ChatCompletionRequest
    RequestHandler --> CompletionRequest
    RequestHandler --> EmbeddingRequest
    
    ChatCompletionRequest --> InferEngine
    CompletionRequest --> InferEngine
    EmbeddingRequest --> InferEngine
    
    InferEngine --> AdapterManager
    InferEngine --> MetricsCollector
    InferEngine --> Model
    AdapterManager --> LoRAAdapters
    
    InferEngine --> ResponseFormatter
    ResponseFormatter --> Client
```
**Sources**: [swift/pipelines/infer/deploy.py:28-63](), [swift/infer_engine/protocol.py:19-21](), [docs/source_en/Instruction/Inference-and-deployment.md:1-11]()

## Deployment Configuration

Deployment is configured via `DeployArguments` (`[swift/pipelines/infer/deploy.py:36]()-[]()`), which inherits from `InferArguments`. It introduces parameters for network binding, security, and serving-specific engine behaviors.

### DeployArguments Key Parameters
- `host` and `port`: Network binding for the FastAPI server.
- `api_key`: Optional authentication token checked via `_check_api_key` (`[swift/pipelines/infer/deploy.py:141]()-[]()`).
- `served_model_name`: Alias for the model in the OpenAI API, used in `_get_model_list` (`[swift/pipelines/infer/deploy.py:112]()-[]()`).
- `vllm_data_parallel_size`: Enables data parallelism specifically for vLLM deployment (`[swift/pipelines/infer/deploy.py:43]()-[]()`).
- `log_interval`: Frequency for computing and logging inference statistics via `_log_stats_hook` (`[swift/pipelines/infer/deploy.py:89]()-[]()`).

**Sources**: [swift/pipelines/infer/deploy.py:17-44](), [swift/pipelines/infer/deploy.py:65-87]()

## Server Initialization and Lifecycle

The `SwiftDeploy` class manages the server lifecycle, including health checks and background monitoring tasks.

Title: Swift Serving Initialization Flow
```mermaid
graph LR
    DeployArgs["DeployArguments"] --> SwiftDeploy["SwiftDeploy (FastAPI App)"]
    SwiftDeploy --> get_infer_engine["SwiftDeploy.get_infer_engine()"]
    get_infer_engine --> InferEngine["TransformersEngine / VllmEngine / SGLangEngine"]
    SwiftDeploy --> register["_register_app()"]
    register --> Routes["/v1/chat/completions, /health, /infer/"]
    SwiftDeploy --> Lifespan["lifespan() context"]
    Lifespan --> StatsHook["_log_stats_hook (Background Thread)"]
```

The server implements a `lifespan` handler (`[swift/pipelines/infer/deploy.py:101]()-[]()`) that starts a daemon thread for performance logging if `log_interval > 0` (`[swift/pipelines/infer/deploy.py:103]()-[]()`). It also provides SageMaker compatible endpoints like `/ping` (`[swift/pipelines/infer/deploy.py:126]()-[]()`).

**Sources**: [swift/pipelines/infer/deploy.py:40-63](), [swift/pipelines/infer/deploy.py:80-111](), [swift/pipelines/infer/deploy.py:119-128]()

## Multi-Adapter Serving

Swift supports serving multiple LoRA adapters concurrently using a single base model instance or engine.

1. **Mapping**: The server maintains an `adapter_mapping` to identify which adapter path corresponds to a requested model ID (`[swift/pipelines/infer/deploy.py:115]()-[]()`).
2. **Engine Selection**: In `TransformersEngine`, adapters can be pre-loaded and switched dynamically.
3. **vLLM Integration**: For `VllmEngine`, LoRA is enabled via framework-specific options and `AdapterRequest` objects (`[swift/infer_engine/__init__.py]()`).
4. **Dynamic Requests**: Requests to `/v1/chat/completions` (`[swift/pipelines/infer/deploy.py:59]()-[]()`) include a `model` field which the server validates against available models/adapters (`[swift/pipelines/infer/deploy.py:135]()-[]()`).

**Sources**: [swift/pipelines/infer/deploy.py:112-117](), [swift/pipelines/infer/deploy.py:135-140]()

## Parallelism and Backend Capabilities

Serving large-scale models requires distributed inference. Swift leverages the underlying engines' parallel capabilities, configured through `InferArguments`.

| Backend | Parallelism Supported | Key Features |
|---------|-----------------------|--------------|
| **transformers** | DDP / device_map | Multimodal, Quantized, Multiple LoRAs [docs/source_en/Instruction/Inference-and-deployment.md:7]() |
| **vllm** | TP / PP / DP | High throughput, Batch Inference, OpenAI API [docs/source_en/Instruction/Inference-and-deployment.md:8]() |
| **sglang** | TP / PP / DP / EP | Specialized parallel techniques [docs/source_en/Instruction/Inference-and-deployment.md:9]() |
| **lmdeploy** | TP / DP | Optimized for InternLM and others [docs/source_en/Instruction/Inference-and-deployment.md:10]() |

For `vllm` specifically, `SwiftDeploy` automatically configures `data_parallel_size` when multiple GPUs are available for serving (`[swift/pipelines/infer/deploy.py:43]()-[]()`).

**Sources**: [docs/source_en/Instruction/Inference-and-deployment.md:5-10](), [swift/pipelines/infer/deploy.py:40-52]()

## Implementation Detail: Streaming and Post-Processing

### Streaming Responses
Streaming is handled via `StreamingResponse` in FastAPI (`[swift/pipelines/infer/deploy.py:18]()-[]()`). Response chunk processors manage delta tokens, reasoning content, and tool calls.

### Multimodal Handling
The server materializes inbound media urls/paths safely via utility wrappers like `SafeUrlFetcher` and converts outputs to guarantee web client compatibility (`[swift/pipelines/infer/deploy.py:165]()-[]()`, `[tests/deploy/test_deploy.py:37]()-[]()`).

### Performance Monitoring
`InferStats` computes metrics like tokens per second and latency, which are logged at intervals defined by the user (`[swift/pipelines/infer/deploy.py:84]()-[]()`, `[swift/pipelines/infer/deploy.py:89]()-[]()`).

**Sources**: [swift/pipelines/infer/deploy.py:17-18](), [swift/pipelines/infer/deploy.py:84-111](), [swift/pipelines/infer/deploy.py:165-166](), [tests/deploy/test_deploy.py:37-64]()

## Interactive Mode: swift app

The `swift app` command provides a Gradio-based web interface for interactive testing. While `swift deploy` is intended for headless API serving, `swift app` allows:
- **Visual Interaction**: Direct upload of multimodal assets and rendering of chat history (`[docs/source_en/Instruction/Inference-and-deployment.md:66]()-[]()`).
- **Interactive Commands**: Support for special terminal-like commands such as `clear`, `reset-system`, and `multi-line` mode (`[docs/source_en/Instruction/Inference-and-deployment.md:43]()-[]()`).
- **Thinking Models**: Specialized support for models like Qwen3 with reasoning (`<think>`) blocks, including options to skip thinking via `/no_think` (`[docs/source_en/BestPractices/Qwen3-Best-Practice.md:8]()-[]()`).

**Sources**: [docs/source_en/Instruction/Inference-and-deployment.md:43-50](), [docs/source_en/Instruction/Inference-and-deployment.md:97](), [docs/source_en/BestPractices/Qwen3-Best-Practice.md:8-58]()

---

# Page: RLHF Rollout Server

# RLHF Rollout Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/GRPO/DeveloperGuide/gym_env.md](docs/source/Instruction/GRPO/DeveloperGuide/gym_env.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md](docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md)
- [examples/train/grpo/external/vllm_gym.sh](examples/train/grpo/external/vllm_gym.sh)
- [swift/megatron/trainers/gkd_trainer.py](swift/megatron/trainers/gkd_trainer.py)
- [swift/megatron/trainers/grpo_trainer.py](swift/megatron/trainers/grpo_trainer.py)
- [swift/megatron/trainers/rollout_mixin.py](swift/megatron/trainers/rollout_mixin.py)
- [swift/pipelines/infer/rollout.py](swift/pipelines/infer/rollout.py)
- [swift/rlhf_trainers/gkd_trainer.py](swift/rlhf_trainers/gkd_trainer.py)
- [swift/rlhf_trainers/grpo_trainer.py](swift/rlhf_trainers/grpo_trainer.py)
- [swift/rlhf_trainers/rollout_mixin.py](swift/rlhf_trainers/rollout_mixin.py)
- [swift/rlhf_trainers/utils.py](swift/rlhf_trainers/utils.py)
- [swift/rlhf_trainers/vllm_client.py](swift/rlhf_trainers/vllm_client.py)
- [swift/rollout/agent_loop.py](swift/rollout/agent_loop.py)
- [swift/rollout/multi_turn.py](swift/rollout/multi_turn.py)
- [swift/utils/import_utils.py](swift/utils/import_utils.py)
- [tests/rollout/test_exact_token_io.py](tests/rollout/test_exact_token_io.py)
- [tests/train/test_vllm_weight_sync.py](tests/train/test_vllm_weight_sync.py)
- [tests/utils/test_import_utils.py](tests/utils/test_import_utils.py)

</details>



## Purpose and Scope

The RLHF Rollout Server provides high-performance text generation infrastructure in `ms-swift` using vLLM to support online RLHF training algorithms such as GRPO and GKD. This page documents the core components responsible for policy rollouts, including the `swift rollout` pipeline [swift/pipelines/infer/rollout.py:73-87](), `VLLMInferClient` [swift/rlhf_trainers/vllm_client.py:72-105](), asynchronous external vLLM server modes, colocate mode with weight synchronization, multi-turn agent loops, gym environments, and the `RolloutTrainerMixin` [swift/rlhf_trainers/rollout_mixin.py:91-100]().

---

## Architecture and System Components

The rollout subsystem bridges the training loop and the inference engine. During training, policy models must generate completions across rollout steps, which requires rapid weight synchronization between the training optimizer and the vLLM worker processes.

### Rollout Infrastructure Architecture

The following diagram maps high-level system concepts (Natural Language Space) to their corresponding code entities in the codebase (Code Entity Space).

```mermaid
graph TB
    subgraph "Training Process Space"
        Trainer["RolloutTrainerMixin\n(swift/rlhf_trainers/rollout_mixin.py)"]
        MegatronTrainer["MegatronGRPOTrainer\n(swift/megatron/trainers/grpo_trainer.py)"]
        Callback["AsyncGenerateCallback\n(swift/rlhf_trainers/rollout_mixin.py)"]
    end
    
    subgraph "Client Interface Space"
        Client["VLLMInferClient\n(swift/rlhf_trainers/vllm_client.py)"]
    end

    subgraph "Rollout Server Space"
        Server["swift rollout / swift/pipelines/infer/rollout.py"]
        SyncWorker["WeightSyncWorkerExtension\n(swift/pipelines/infer/rollout.py)"]
        StatelessPG["StatelessProcessGroup\n(vLLM distributed)"]
    end

    subgraph "Multi-Turn & Agent Space"
        MTS["MultiTurnScheduler\n(swift/rollout/multi_turn.py)"]
        GymEnv["Env / GYMScheduler\n(docs/Instruction/GRPO/DeveloperGuide/gym_env.md)"]
    end

    Trainer --> Client
    MegatronTrainer --> Client
    Client -- "REST + NCCL" --> SyncWorker
    SyncWorker --> StatelessPG
    StatelessPG --> Server
    Trainer --> Callback
    Callback --> MTS
    MTS --> GymEnv
```

**Sources:**
- [swift/rlhf_trainers/rollout_mixin.py:66-100]()
- [swift/megatron/trainers/grpo_trainer.py:39-48]()
- [swift/rlhf_trainers/vllm_client.py:72-105]()
- [swift/pipelines/infer/rollout.py:73-121]()
- [swift/rollout/multi_turn.py:22-34]()
- [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md:10-43]()

---

## Trainer Integration: `RolloutTrainerMixin`

The `RolloutTrainerMixin` [swift/rlhf_trainers/rollout_mixin.py:91-100]() acts as a shared mixin for Hugging Face-based RLHF trainers (such as `GRPOTrainer` [swift/rlhf_trainers/grpo_trainer.py:83-86]() and `GKDTrainer` [swift/rlhf_trainers/gkd_trainer.py:50-52]()) to unify rollout generation and scoring.

### The Unified Rollout Pipeline

`_generate_and_score_completions` [swift/rlhf_trainers/rollout_mixin.py:124-146]() defines the execution pipeline:
1. `_rollout_samples` [swift/rlhf_trainers/rollout_mixin.py:148-150](): Converts raw rows into policy samples via the generation engine.
2. `_score_completions`: Attaches algorithm-specific signals (e.g., rewards for GRPO).
3. `_prepare_batch_inputs`: Encodes and collates samples into micro-batch dictionaries.
4. `_postprocess_batch`: Computes batch-level training signals (advantages or teacher logprobs).
5. `_log_rollout`: Logs prompts, completions, and performance metrics.

**Sources:**
- [swift/rlhf_trainers/rollout_mixin.py:91-146]()
- [swift/rlhf_trainers/grpo_trainer.py:83-86]()
- [swift/rlhf_trainers/gkd_trainer.py:50-52]()

---

## Operating Modes and Weight Synchronization

### 1. Colocate Mode
In colocate mode, the training model and the vLLM inference engine share the same GPU instances.
* **Weight Synchronization:** Weights are copied directly in memory or broadcast via local tensor operations [swift/rlhf_trainers/rollout_mixin.py:313-320]().
* **Memory Management:** Employs `aggressive_empty_cache()` to free VRAM between training steps and inference passes [swift/rlhf_trainers/rollout_mixin.py:39-40]().

### 2. External (Async) vLLM Server Mode
Launched via the `swift rollout` command [swift/pipelines/infer/rollout.py:73-87](), this mode decouples the rollout engine from the trainer process.
* **`VLLMInferClient`:** Manages HTTP connections and load balancing across rollout server shards [swift/rlhf_trainers/vllm_client.py:72-105]().
* **`WeightSyncWorkerExtension`:** Operates inside the vLLM worker process to capture weight update requests and reload model parameters [swift/pipelines/infer/rollout.py:113-167]().
* **Process Communication:** Utilizes a `StatelessProcessGroup` combined with PyNccl/PyHccl communicators for high-throughput weight broadcasting [swift/pipelines/infer/rollout.py:123-164]().
* **IPv6 Support:** Includes monkey-patches for vLLM socket creation to support IPv6 host binding [swift/rlhf_trainers/utils.py:142-192]().

### Weight Synchronization Utilities

| Class or Function | File Location and Role |
|-------------------|------------------------|
| `UpdateWeightsRequest` | [swift/infer_engine/protocol.py:41-43]() — Data contract for updating weights in vLLM workers. |
| `broadcast_tensor_for_vllm_weight_sync` | [swift/rlhf_trainers/utils.py:51-58]() — Broadcasts weight tensors from rank 0 to vLLM ranks via NCCL/HCCL. |
| `TensorLoRARequest` | [swift/rlhf_trainers/utils.py:64-77]() — Extends vLLM `LoRARequest` to carry in-memory PEFT tensors. |
| `patch_vllm_load_adapter` | [swift/rlhf_trainers/utils.py:45-47]() — Patches vLLM to load adapters directly from memory buffers. |

**Sources:**
- [swift/pipelines/infer/rollout.py:73-167]()
- [swift/rlhf_trainers/vllm_client.py:72-141]()
- [swift/rlhf_trainers/utils.py:45-77, 142-192]()
- [swift/rlhf_trainers/rollout_mixin.py:39-53]()

---

## Agent Loops and Gym Environments

For multi-turn interactive tasks (such as ReAct agents or reinforcement learning gym environments), `ms-swift` abstracts the rollout loop using `MultiTurnScheduler` [swift/rollout/multi_turn.py:22-34]() and the `Env` interface [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md:10-43]().

### Gym Environment Interface

```mermaid
graph LR
    Trainer["RolloutTrainerMixin"] --> MTS["MultiTurnScheduler\n(swift/rollout/multi_turn.py)"]
    MTS --> EnvReset["Env.reset()\n(docs/Instruction/GRPO/DeveloperGuide/gym_env.md)"]
    EnvReset --> Rollout["vLLM / Rollout Engine"]
    Rollout --> EnvStep["Env.step()\n(docs/Instruction/GRPO/DeveloperGuide/gym_env.md)"]
    EnvStep --> Check{"Done?"}
    Check -- No --> Rollout
    Check -- Yes --> Complete["Trajectory Complete"]
```

### Key Classes
* `Env` (Abstract Base Class): Defines `reset`, `step`, and `close` asynchronous hooks for environment interaction [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md:10-43]().
* `GYMScheduler`: Implements `MultiTurnScheduler` hooks (`on_trajectory_start` and `on_turn_end`) to drive gymnasium-style environment rollouts without requiring a separate reward model [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md:53-89]().

**Sources:**
- [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md:10-123]()
- [swift/rollout/multi_turn.py:22-34]()

---

# Page: Sampling and Data Generation

# Sampling and Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Ray.md](docs/source/Instruction/Ray.md)
- [docs/source_en/Instruction/Ray.md](docs/source_en/Instruction/Ray.md)
- [swift/arguments/sampling_args.py](swift/arguments/sampling_args.py)
- [swift/cli/sample.py](swift/cli/sample.py)
- [swift/cli/sft.py](swift/cli/sft.py)
- [swift/pipelines/sampling/base.py](swift/pipelines/sampling/base.py)
- [swift/pipelines/sampling/distill_sampler.py](swift/pipelines/sampling/distill_sampler.py)
- [swift/pipelines/sampling/utils.py](swift/pipelines/sampling/utils.py)
- [swift/pipelines/sampling/vanilla_sampler.py](swift/pipelines/sampling/vanilla_sampler.py)
- [swift/ray/__init__.py](swift/ray/__init__.py)
- [tests/general/test_sampler_engine_kwargs.py](tests/general/test_sampler_engine_kwargs.py)

</details>



This page documents the sampling and data generation subsystem of `ms-swift`, located under `swift/pipelines/sampling/` and controlled via `SamplingArguments` [swift/arguments/sampling_args.py:15](). This subsystem drives rejection-sampling style pipelines, Reinforcement Learning from Fine-Tuning (RFT) dataset generation, knowledge distillation data collection, and reward model verification (PRM/ORM scoring).

---

## 1. Overview and Architecture

The sampling pipeline coordinates model generation engines (`transformers`, `vllm`, `lmdeploy`, or external `client`), Process Reward Models (PRM), and Outcome Reward Models (ORM), optionally scaling across a distributed Ray cluster using `@RayHelper.worker` annotations [swift/pipelines/sampling/vanilla_sampler.py:26]().

### Component Relationship

```mermaid
graph TD
    A["SamplingArguments\nswift/arguments/sampling_args.py"] --> B["Sampler Base Class\nswift/pipelines/sampling/base.py"]
    B --> C["VanillaSampler\nswift/pipelines/sampling/vanilla_sampler.py"]
    B --> D["DistillSampler\nswift/pipelines/sampling/distill_sampler.py"]
    
    C -->|Engine Selection| E["TransformersEngine / VllmEngine / LmdeployEngine"]
    D -->|Engine Selection| F["OpenAIEngine (OpenAI API / DashScope)"]
    
    C -->|Reward Scoring| G["PRM Models (prms registry)"]
    C -->|Reward Scoring| H["ORM Models (orms registry)"]
    
    C --> I["Output JSONL Dataset\n(RFT / Distillation)"]
    D --> I

    subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
    G
    H
    end
```
*Sources: [swift/arguments/sampling_args.py:15](), [swift/pipelines/sampling/base.py:12](), [swift/pipelines/sampling/vanilla_sampler.py:26](), [swift/pipelines/sampling/distill_sampler.py:70]() *

---

## 2. Core Classes and Modules

### `SamplingArguments`
`SamplingArguments` [swift/arguments/sampling_args.py:15]() configures execution settings such as `sampler_type` (`'sample'` or `'distill'`), `sampler_engine` (`'transformers'`, `'vllm'`, `'lmdeploy'`, `'client'`, `'no'`), generation hyperparameters (`temperature`, `top_k`, `top_p`, `num_return_sequences`), reward filters (`prm_model`, `orm_model`, `prm_threshold`, `easy_query_threshold`), and caching/resuming mechanisms (`cache_files`).

### `Sampler` Base Class
Defined in `swift/pipelines/sampling/base.py` [swift/pipelines/sampling/base.py:12](), `Sampler` initializes the model tokenizer, processing templates (`self.template.set_mode('train')`), and reward evaluators.

### `VanillaSampler`
Defined in `swift/pipelines/sampling/vanilla_sampler.py` [swift/pipelines/sampling/vanilla_sampler.py:26](), `VanillaSampler` inherits from `Sampler` and implements local inference generation using supported inference engines. It supports cache-file lookup via MD5 hashing of dataset rows (`get_messages_md5`) [swift/pipelines/sampling/utils.py:15]() to support two-step sampling workflows without re-running generation.

### `DistillSampler`
Defined in `swift/pipelines/sampling/distill_sampler.py` [swift/pipelines/sampling/distill_sampler.py:70](), `DistillSampler` extends `VanillaSampler` to leverage external teacher APIs (such as OpenAI or DashScope-compatible endpoints) via `OpenAIEngine`. It parses reasoning blocks (``) and answer blocks (`<answer>...</answer>`) from reasoning-capable models [swift/pipelines/sampling/distill_sampler.py:62]().

---

## 3. Data Flow and Workflow

```mermaid
sequenceDiagram
    participant CLI as swift sample / sample.py
    participant S as VanillaSampler / DistillSampler
    participant IE as InferEngine / OpenAIEngine
    participant RM as PRM / ORM Evaluators
    participant Out as Output JSONL

    CLI->>S: Initialize with SamplingArguments
    S->>S: read_cache() / Load existing cache_files
    S->>S: convert_data_to_rows() (apply system prompt & validate mm assets)
    
    loop For each batch / shard
        S->>IE: infer(infer_requests, request_config)
        IE-->>S: Generated choices (num_return_sequences)
        
        alt PRM / ORM Validation Enabled
            S->>RM: get_orm_score() / get_prm_score()
            RM-->>S: Rewards & Threshold Masks
        end
        
        S->>Out: Append filtered responses & scores
    end
```
*Sources: [swift/pipelines/sampling/vanilla_sampler.py:31](), [swift/pipelines/sampling/distill_sampler.py:77](), [swift/pipelines/sampling/utils.py:22]()*

---

## 4. Two-Step Sampling & Caching Strategy

To prevent Out-Of-Memory (OOM) errors when running large generation models alongside heavy reward models, `ms-swift` supports a two-step sampling workflow configured via `cache_files` [swift/arguments/sampling_args.py:51]():

1. **Step 1 (Generation)**: Set `prm_model` and `orm_model` to `None`. Run generation across the dataset and save all generated candidate sequences to an output `.jsonl` file.
2. **Step 2 (Evaluation)**: Set `sampler_engine` to `'no'` and pass the output file from Step 1 into `--cache_files`. Supply `--prm_model` or `--orm_model` to score and filter the cached generations.

Cache lookup keys are computed using MD5 message hashing over normalized row contents [swift/pipelines/sampling/utils.py:15]():

```python
def get_messages_md5(row: Dict[str, Any]):
    row = copy(row)
    row.pop('choices', None)
    serialized = json.dumps(row, sort_keys=True)
    return hashlib.md5(serialized.encode('utf-8')).hexdigest()
```
*Sources: [swift/pipelines/sampling/utils.py:15-19]()*

---

## 5. Ray Distributed Integration

Sampling pipelines can be distributed across a Ray cluster by decorating workers with `@RayHelper.worker(group=['sampler', 'prm', 'orm'])` [swift/pipelines/sampling/vanilla_sampler.py:26](). 

```mermaid
graph LR
    subgraph "Ray Cluster Execution"
    A["Sampler Worker Group\n(VanillaSampler / DistillSampler)"] -->|Dispatch Slices| B["vLLM / Transformers Engine"]
    A -->|Dispatch Slices| C["PRM Model Group"]
    A -->|Dispatch Slices| D["ORM Model Group"]
    end
```
*Sources: [swift/pipelines/sampling/vanilla_sampler.py:26](), [docs/source/Instruction/Ray.md:100]() *

---

Sources:
- [swift/pipelines/sampling/vanilla_sampler.py]()
- [swift/pipelines/sampling/distill_sampler.py]()
- [swift/arguments/sampling_args.py]()
- [swift/pipelines/sampling/base.py]()
- [swift/pipelines/sampling/utils.py]()
- [docs/source/Instruction/Ray.md]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/arguments/base_args/data_args.py](swift/arguments/base_args/data_args.py)
- [swift/arguments/base_args/model_args.py](swift/arguments/base_args/model_args.py)
- [swift/dataset/__init__.py](swift/dataset/__init__.py)
- [swift/dataset/loader.py](swift/dataset/loader.py)
- [swift/dataset/preprocessor/core.py](swift/dataset/preprocessor/core.py)
- [tests/general/test_data_preprocess.py](tests/general/test_data_preprocess.py)
- [tests/general/test_dataset_cache_safety.py](tests/general/test_dataset_cache_safety.py)
- [tests/general/test_dataset_routing_tag.py](tests/general/test_dataset_routing_tag.py)
- [tests/general/test_dataset_source.py](tests/general/test_dataset_source.py)
- [tests/general/test_serialized_messages.py](tests/general/test_serialized_messages.py)
- [tests/utils/test_tool_response_name.py](tests/utils/test_tool_response_name.py)

</details>



This page provides a high-level overview of dataset loading, preprocessing, packing, and the standard dataset format used throughout `ms-swift`. The data handling subsystem bridges raw datasets from HuggingFace, ModelScope, or local storage into tokenized tensors consumable by training loops, evaluation engines, and inference pipelines.

For detailed technical documentation, please refer to the child pages:
- [Dataset Loading and Preprocessing](#6.1) — Covers `load_dataset`, `DATASET_MAPPING` registry, `AutoPreprocessor`, streaming, retries, and caching.
- [Custom Datasets and Formats](#6.2) — Covers integration methods (`--dataset`, `dataset_info.json`, `register_dataset`), standard formats, and `DatasetMeta`/`SubsetDataset`.
- [Packing, Padding-Free, and Cached Datasets](#6.3) — Covers `swift/dataset/packing.py`, multiprocessing packing, padding-free encoding, streaming packing, and cached datasets.

---

## System Architecture and Big Picture

The data pipeline transforms raw inputs through discrete stages handled by core code components: the dataset loader (`DatasetLoader`), the row preprocessor hierarchy (`AutoPreprocessor`), and the encoder (`EncodePreprocessor`).

### Pipeline Component Mapping

The following diagram maps high-level data processing concepts to their concrete code entities (`swift/dataset/loader.py`, `swift/dataset/preprocessor/core.py`, and `swift/dataset/utils.py`).

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        A["RawDatasetSources"]
        B["DatasetRegistry"]
        C["FormatPreprocessing"]
        D["TokenizationAndEncoding"]
    end

    subgraph "CodeEntitySpace"
        E["load_dataset() in swift/dataset/loader.py"]
        F["DATASET_MAPPING and register_dataset() in swift/dataset/register.py"]
        G["AutoPreprocessor and RowPreprocessor in swift/dataset/preprocessor/core.py"]
        H["EncodePreprocessor in swift/dataset/utils.py"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [swift/dataset/loader.py:8-18](), [swift/dataset/preprocessor/core.py:27-58](), [swift/dataset/utils.py:13-14]()

---

## 6.1 Dataset Loading and Preprocessing

The dataset loading and preprocessing subsystem handles the ingestion of diverse datasets from remote hubs or local paths, robust retry logic under distributed training environments (`safe_ddp_context`), format auto-detection, and parallel map caching. 

`DatasetLoader` processes dataset subsets, applies schema column mapping via `RowPreprocessor.safe_rename_columns`, and manages multi-process execution (`dataset_num_proc`). For detailed documentation on `load_dataset`, `DATASET_MAPPING`, `AutoPreprocessor`, streaming datasets, error handling, and caching mechanisms, see [Dataset Loading and Preprocessing](#6.1).

Sources: [swift/dataset/loader.py:23-142](), [swift/dataset/preprocessor/core.py:27-75]()

---

## 6.2 Custom Datasets and Formats

`ms-swift` supports flexible integration of custom datasets via three primary methods: CLI arguments (`--dataset`), static registration dictionaries (`dataset_info.json`), and programmatic registration via `register_dataset()`. 

The subsystem normalizes diverse input structures into a unified standard schema containing keys such as `messages`, `rejected_response`, `label`, `images`, `videos`, `audios`, `tools`, and `objects`. For comprehensive specifications of supported data formats (Alpaca, messages, RLHF pairs, GRPO prompt-only, multimodal, grounding, tool-call agent tasks) and metadata classes like `DatasetMeta` and `SubsetDataset`, see [Custom Datasets and Formats](#6.2).

Sources: [swift/dataset/preprocessor/core.py:27-51](), [swift/arguments/base_args/data_args.py:12-85](), [swift/dataset/register.py:11-12]()

---

## 6.3 Packing, Padding-Free, and Cached Datasets

To maximize training efficiency and GPU utilization, `ms-swift` provides advanced dataset optimization tools located in `swift/dataset/packing.py`. These modules concatenate multiple short sequences into fixed-length blocks up to `max_length`, implement padding-free encoding schemas, support streaming packing, and allow exporting tokenized datasets to disk (`cached_dataset`) to bypass redundant runtime tokenization overhead.

For detailed mechanics on packing strategies, multiprocessing contexts, padding-free attention layouts, and cached dataset export/reuse workflows, see [Packing, Padding-Free, and Cached Datasets](#6.3).

Sources: [swift/dataset/packing.py:1-10](), [swift/arguments/base_args/data_args.py:28-34]()

---

# Page: Dataset Loading and Preprocessing

# Dataset Loading and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/utils/run_dataset_info.py](scripts/utils/run_dataset_info.py)
- [scripts/utils/run_model_info.py](scripts/utils/run_model_info.py)
- [swift/arguments/base_args/data_args.py](swift/arguments/base_args/data_args.py)
- [swift/arguments/base_args/model_args.py](swift/arguments/base_args/model_args.py)
- [swift/dataset/__init__.py](swift/dataset/__init__.py)
- [swift/dataset/loader.py](swift/dataset/loader.py)
- [swift/dataset/preprocessor/core.py](swift/dataset/preprocessor/core.py)
- [swift/dataset/utils.py](swift/dataset/utils.py)
- [tests/general/test_data_preprocess.py](tests/general/test_data_preprocess.py)
- [tests/general/test_dataset_cache_safety.py](tests/general/test_dataset_cache_safety.py)
- [tests/general/test_dataset_routing_tag.py](tests/general/test_dataset_routing_tag.py)
- [tests/general/test_dataset_source.py](tests/general/test_dataset_source.py)
- [tests/general/test_lazy_dataset_retries.py](tests/general/test_lazy_dataset_retries.py)
- [tests/general/test_serialized_messages.py](tests/general/test_serialized_messages.py)
- [tests/utils/test_tool_response_name.py](tests/utils/test_tool_response_name.py)

</details>



## Overview and Purpose

This page documents how `ms-swift` loads, resolves, and preprocesses datasets for training and inference. It covers `load_dataset`, the `DATASET_MAPPING` registry, `AutoPreprocessor` and sub-preprocessors, streaming datasets, lazy loading/retries, caching, `dataset_num_proc`, and dataset dispatching.

Dataset handling bridges raw inputs (from ModelScope Hub, HuggingFace Hub, or local files) and tokenized tensors consumed by the training loop.

Title: "Dataset Processing Architecture"
```mermaid
flowchart TD
    CLI["User CLI / API"] -->|"--dataset / load_dataset"| DL["DatasetLoader [swift/dataset/loader.py:23]"]
    DL -->|"_load_repo_dataset"| HUB["Hub / Local Path"]
    DL -->|"_load_dataset_path"| RAW["HfDataset (raw) [swift/dataset/loader.py:51]"]
    RAW --> RP["RowPreprocessor [swift/dataset/preprocessor/core.py:27]"]
    RP -->|"_normalize_tools / _check_messages"| STD["HfDataset (standard format)"]
    STD --> EP["EncodePreprocessor [swift/dataset/utils.py:122]"]
    EP -->|"template.encode"| TKN["HfDataset (tokenized)"]
    TKN --> LAZY["LazyLLMDataset [swift/dataset/utils.py:58]"]
    LAZY -->|"--streaming / batching"| TRN["Seq2SeqTrainer / DataLoader"]
```
Sources: [swift/dataset/loader.py:23-70](), [swift/dataset/preprocessor/core.py:27](), [swift/dataset/utils.py:58-130]()

---

## Dataset Loading and the `DATASET_MAPPING` Registry

Datasets are registered via `register_dataset` and stored globally in `DATASET_MAPPING`. The primary entry point for loading datasets is `load_dataset`, which instantiates `DatasetLoader` [swift/dataset/loader.py:23]().

- **Dataset Naming Syntax**: Datasets can be specified via strings formatted as `dataset_id_or_path:subset#count` [swift/arguments/base_args/data_args.py:17-25]().
- **Subset Resolution**: `DatasetLoader._select_subsets` resolves missing or wildcard subsets [swift/dataset/loader.py:143-156]().
- **Retries and Robustness**: When downloading from repositories via `DatasetLoader._load_repo_dataset`, downloads retry up to 3 times with `safe_ddp_context` barriers [swift/dataset/loader.py:73-125]().

Sources: [swift/dataset/loader.py:23-156](), [swift/arguments/base_args/data_args.py:12-25]()

---

## AutoPreprocessor and Sub-Preprocessors

The preprocessing layer standardizes heterogeneous input schemas into the ms-swift standard format (`messages`, `images`, `tools`, etc.).

### Class Hierarchy and Code Entities

Title: "Preprocessor Execution Pipeline"
```mermaid
classDiagram
    class BaseDatasetLoader {
        <<interface>>
    }
    class DatasetLoader {
        +num_proc int
        +streaming bool
        +_load_dataset_path()
        +_load_repo_dataset()
    }
    class RowPreprocessor {
        +cache_format_version str
        +_check_messages()
        +_cast_mm_data()
        +_normalize_tools()
    }
    class EncodePreprocessor {
        +template Template
        +preprocess(row)
    }
    class AddLengthPreprocessor {
        +preprocess(row)
    }
    BaseDatasetLoader <|-- DatasetLoader
    RowPreprocessor <|-- EncodePreprocessor
    EncodePreprocessor <|-- AddLengthPreprocessor
```
Sources: [swift/dataset/loader.py:23](), [swift/dataset/preprocessor/core.py:27](), [swift/dataset/utils.py:122-138]()

- **`RowPreprocessor`**: Implements core safety checks (`_check_messages`), multimodal casting (`_cast_mm_data`), and tool schema normalization (`_normalize_tools`) [swift/dataset/preprocessor/core.py:84-150](). It defines `cache_format_version = 'v2'` to invalidate stale arrow caches when schemas change [swift/dataset/preprocessor/core.py:58]().
- **`EncodePreprocessor`**: Wraps a `Template` to map raw or preprocessed rows into tokenized `input_ids` and `labels` [swift/dataset/utils.py:122-130]().
- **`AddLengthPreprocessor`**: Extends `EncodePreprocessor` to inject sequence lengths back into the row metadata [swift/dataset/utils.py:132-138]().

Sources: [swift/dataset/preprocessor/core.py:27-150](), [swift/dataset/utils.py:122-138]()

---

## Streaming Datasets, Lazy Loading, and Retries

For large-scale corpora or memory-constrained training, ms-swift provides streaming and lazy evaluation mechanisms.

- **Streaming Mode**: Enabled via `--streaming true` in `DataArguments`, returning `HfIterableDataset` instances where preprocessing occurs on-the-fly [swift/arguments/base_args/data_args.py:46-48]().
- **`LazyLLMDataset`**: Defined in `swift/dataset/utils.py`, this `torch.utils.data.Dataset` wrapper tokenizes samples lazily during data fetching [swift/dataset/utils.py:58-60]().
  - **Retry Mechanism**: If an exception (such as `MaxLengthError` or `ValueError`) occurs during encoding, `LazyLLMDataset.__getitem__` catches it and randomly fetches up to `n_try_fetch` alternative rows [swift/dataset/utils.py:85-117]().
  - **Strict Mode**: When `strict=True`, exceptions are raised immediately without fallback [swift/dataset/utils.py:72-105]().

Sources: [swift/dataset/utils.py:58-120](), [swift/arguments/base_args/data_args.py:46-54]()

---

## Caching, Parallelism, and Dataloader Dispatch

Dataset processing relies on HuggingFace `datasets` caching and multiprocessing parameters to accelerate throughput.

- **`dataset_num_proc`**: Controls the process count passed to `.map()` during preprocessing [swift/dataset/loader.py:37](), [swift/arguments/base_args/data_args.py:38]().
- **`load_from_cache_file`**: Toggles whether HuggingFace dataset map caches are reused [swift/dataset/loader.py:38](), [swift/arguments/base_args/data_args.py:39-40]().
- **Temporary Cache Directories**: `get_temporary_cache_files_directory` manages scratch spaces under the modelscope cache directory for intermediate arrow operations [swift/dataset/utils.py:143-160]().

Sources: [swift/dataset/loader.py:23-44](), [swift/arguments/base_args/data_args.py:38-41](), [swift/dataset/utils.py:143-160]()

---

# Page: Custom Datasets and Formats

# Custom Datasets and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Customization/Custom-dataset.md](docs/source/Customization/Custom-dataset.md)
- [docs/source_en/Customization/Custom-dataset.md](docs/source_en/Customization/Custom-dataset.md)
- [swift/arguments/base_args/data_args.py](swift/arguments/base_args/data_args.py)
- [swift/arguments/base_args/model_args.py](swift/arguments/base_args/model_args.py)
- [swift/dataset/loader.py](swift/dataset/loader.py)
- [swift/megatron/arguments/export_args.py](swift/megatron/arguments/export_args.py)
- [swift/template/template_inputs.py](swift/template/template_inputs.py)
- [swift/template/utils.py](swift/template/utils.py)
- [tests/general/test_dataset_routing_tag.py](tests/general/test_dataset_routing_tag.py)
- [tests/general/test_dataset_source.py](tests/general/test_dataset_source.py)
- [tests/general/test_rejected_response.py](tests/general/test_rejected_response.py)
- [tests/loss_scale/test_last_user_round.py](tests/loss_scale/test_last_user_round.py)

</details>



This page documents the three methods for integrating custom datasets into `ms-swift`, all recognized dataset schema formats, and the `DatasetMeta` / `SubsetDataset` API used by the registration system.

For how the dataset loading pipeline processes registered datasets (streaming, caching, `AutoPreprocessor` internals), see [6.1 Dataset Loading and Preprocessing](). For how the template system consumes the standard format during training encoding, see [3.2 Template System]().

---

## Integration Methods Overview

There are three paths to bring a custom dataset into `ms-swift`. They differ in flexibility and implementation complexity:

**Integration methods and code entity mapping**

```mermaid
flowchart TD
    M1["CLI Flag (--dataset)"]
    M2["dataset_info.json / --custom_dataset_info"]
    M3["register_dataset() / DatasetMeta"]
    AP["swift.dataset.AutoPreprocessor"]
    DM["swift.dataset.DatasetMeta"]
    DML["swift.dataset.register.DATASET_MAPPING"]
    SF["Standard Format (messages-keyed HfDataset)"]

    M1 --> AP
    M2 --> DM
    M3 --> DM
    AP --> SF
    DM --> DML
    DML --> SF
```

> Sources: [docs/source_en/Customization/Custom-dataset.md:1-8](), [swift/dataset/loader.py:15-18]()

| Method | Entry Point | Uses `AutoPreprocessor` | Requires Code Change | Recommended For |
|---|---|---|---|---|
| 1 — CLI flag | `--dataset <path>` | Yes (automatic) | No | First-time users |
| 2 — `dataset_info.json` | `--custom_dataset_info xxx.json` or built-in file | Yes (automatic) | JSON only | Developers extending `ms-swift` without `git clone` |
| 3 — `register_dataset` | Python call / `--external_plugins xxx.py` | Optional (override) | Python | Developers needing custom preprocessing |

Methods 1 and 2 are implemented on top of Method 3; the registration process occurs automatically under the hood [docs/source_en/Customization/Custom-dataset.md:8]().

---

## Method 1: CLI Direct Path

Pass one or more file paths (or dataset IDs) directly to the `--dataset` argument:

```bash
swift sft --dataset /path/to/data.jsonl /path/to/data2.csv ...
```

Supported file formats: `csv`, `json`, `jsonl`, `txt`, and folders (e.g., a `git clone`-d open-source dataset) [docs/source_en/Customization/Custom-dataset.md:5]().

Use `--columns` to rename columns before preprocessing:

```bash
swift sft --dataset my_data.jsonl --columns '{"input": "query", "output": "response"}'
```

`AutoPreprocessor` automatically detects the format and applies the correct sub-preprocessor (`MessagesPreprocessor`, `AlpacaPreprocessor`, or `ResponsePreprocessor`) [docs/source_en/Customization/Custom-dataset.md:14]().

> Sources: [docs/source_en/Customization/Custom-dataset.md:5-14](), [swift/dataset/loader.py:47-70]()

---

## Method 2: dataset_info.json

Add entries to `dataset_info.json` (built-in at `swift/dataset/data/dataset_info.json`) or supply an external file via `--custom_dataset_info xxx.json` [docs/source_en/Customization/Custom-dataset.md:6]().

Each entry is a JSON object with the following fields:

| Field | Type | Description |
|---|---|---|
| `ms_dataset_id` | `str` | ModelScope dataset ID |
| `hf_dataset_id` | `str` | HuggingFace dataset ID |
| `dataset_path` | `str` | Local file or folder path |
| `dataset_name` | `str` | Alias for use with `--dataset <name>` |
| `subsets` | `list` | Subset names or per-subset configs |
| `split` | `list` | Dataset splits to load, default `["train"]` |
| `columns` | `dict` | Column rename map applied before preprocessing |

**Example entries:**

```json
[
  { "ms_dataset_id": "xxx/xxx" },
  { "dataset_path": "/abs/path/to/my_data.jsonl" },
  {
    "ms_dataset_id": "<dataset_id>",
    "subsets": ["v1"],
    "split": ["train", "validation"],
    "columns": { "input": "query", "output": "response" }
  }
]
```

When a column is renamed to `"_"`, it is dropped. Setting `new_messages → messages` effectively replaces the `messages` column [docs/source_en/Customization/Custom-dataset.md:6]().

> Sources: [docs/source_en/Customization/Custom-dataset.md:6]()

---

## Method 3: register_dataset API

**Registration and preprocessor architecture**

```mermaid
flowchart LR
    subgraph "swift.dataset"
        RD["register_dataset(dataset_meta: DatasetMeta)"]
        DM["DatasetMeta"]
        SD["SubsetDataset"]
        DML["DATASET_MAPPING"]
        AP["AutoPreprocessor"]
        RP["ResponsePreprocessor"]
        MP["MessagesPreprocessor"]
        ALP["AlpacaPreprocessor"]
        LD["DatasetLoader._load_dataset_path()"]
    end

    RD -->|"registers into"| DML
    RD -->|"accepts"| DM
    DM -->|"subsets"| SD
    DM -->|"preprocess_func"| AP
    AP -->|"selects"| RP
    AP -->|"selects"| MP
    AP -->|"selects"| ALP
    DML -->|"queried by"| LD
```

> Sources: [swift/dataset/loader.py:15-18](), [swift/dataset/loader.py:47-70]()

### DatasetMeta Parameters

Defined in `swift/dataset/register.py`:

| Parameter | Description |
|---|---|
| `ms_dataset_id` | ModelScope dataset ID |
| `hf_dataset_id` | HuggingFace dataset ID |
| `dataset_path` | Local file/folder path |
| `dataset_name` | Alias for CLI `--dataset <name>` |
| `subsets` | List of subset names or `SubsetDataset` objects |
| `split` | Splits to load |
| `preprocess_func` | Callable: `HfDataset → HfDataset` (standard format) |

### SubsetDataset

`SubsetDataset` lets you assign per-subset splits and column mappings. For external plugin use, place the registration code in a Python file and pass `--external_plugins my_datasets.py` [docs/source_en/Customization/Custom-dataset.md:7]().

> Sources: [docs/source_en/Customization/Custom-dataset.md:7](), [swift/dataset/loader.py:72-141]()

---

## Standard Dataset Format

All paths above ultimately produce a dataset with recognized top-level keys. The `messages` key is always required [docs/source_en/Customization/Custom-dataset.md:12]().

| Key | Required | Description |
|---|---|---|
| `messages` | **Yes** | List of role/content dicts forming the conversation |
| `rejected_response` | No | DPO/ORPO/CPO/SimPO/RM training |
| `label` | No | KTO training (`bool`) or classification tasks |
| `images` | No | List of image paths / URLs / base64 strings |
| `videos` | No | List of video paths / URLs |
| `audios` | No | List of audio paths / URLs |
| `tools` | No | Tool definitions for Agent tasks |
| `objects` | No | Grounding task bounding box data |

**AutoPreprocessor routing flow**

```mermaid
flowchart TD
    INPUT["Raw dataset row"]
    HAS_MSG{"has 'messages'\nor 'conversation'?"}
    HAS_INST{"has 'instruction'\nor 'input'?"}
    HAS_QR{"has 'query', 'prompt',\nor 'input'?"}
    MSGP["MessagesPreprocessor"]
    ALPP["AlpacaPreprocessor"]
    RESP["ResponsePreprocessor"]
    STD["StdTemplateInputs / Standard Format"]

    INPUT --> HAS_MSG
    HAS_MSG -->|Yes| MSGP
    HAS_MSG -->|No| HAS_INST
    HAS_INST -->|Yes| ALPP
    HAS_INST -->|No| HAS_QR
    HAS_QR -->|Yes| RESP
    MSGP --> STD
    ALPP --> STD
    RESP --> STD
```

> Sources: [docs/source_en/Customization/Custom-dataset.md:12-14](), [swift/template/template_inputs.py:66-160]()

---

## Input Formats Accepted by AutoPreprocessor

### Messages and Tool Formats

`ms-swift` supports OpenAI and Anthropic message formats, including tool calls and multimodal blocks, which are normalized by `MessagesPreprocessor` [docs/source_en/Customization/Custom-dataset.md:14]().

- **OpenAI Tool-call**: Uses `tool_calls` in assistant messages and `role: tool` for results [docs/source_en/Customization/Custom-dataset.md:29-32]().
- **Anthropic Tool-use**: Uses `type: tool_use` and `type: tool_result` content blocks [docs/source_en/Customization/Custom-dataset.md:40-48]().
- **Tool Normalization**: Implemented via `normalize_openai_tool_calls` in `swift/template/template_inputs.py` [swift/template/template_inputs.py:14-62]().

### Query-Response and Alpaca Formats

- **Query-Response**: Accepts aliases like `prompt`, `instruction`, `question` for query, and `answer`, `output`, `solution` for response [docs/source_en/Customization/Custom-dataset.md:50-57]().
- **Alpaca**: Combines `instruction` and `input` into a single query string [docs/source_en/Customization/Custom-dataset.md:59-63]().

> Sources: [docs/source_en/Customization/Custom-dataset.md:14-63](), [swift/template/template_inputs.py:14-62]()

---

## Format by Training Task

### SFT and Pre-training

- **Pre-training**: Only `assistant` role messages are used [docs/source_en/Customization/Custom-dataset.md:70-76]().
- **SFT**: Multi-turn conversation. Supports `loss` (bool) and `loss_scale` (float) fields per assistant message to control training objectives [docs/source_en/Customization/Custom-dataset.md:78-90]().

### RLHF Tasks

- **DPO/ORPO/SimPO**: Requires `rejected_response` (the negative completion) alongside `messages` (the positive completion) [docs/source_en/Customization/Custom-dataset.md:12](), tested via `tests/general/test_rejected_response.py` [tests/general/test_rejected_response.py:16-62]().
- **KTO**: Requires a `label` boolean field [docs/source_en/Customization/Custom-dataset.md:12]().
- **GRPO**: Prompt-only format. The last message is typically a `user` turn; extra fields like `solution` are passed to reward functions [docs/source_en/Customization/Custom-dataset.md:55]().

### Grounding and Agent Tasks

- **Grounding**: Uses an `objects` key for bounding box data [docs/source_en/Customization/Custom-dataset.md:12]().
- **Agent**: Uses a `tools` field for tool definitions and handles `tool_calls` in the `messages` list [docs/source_en/Customization/Custom-dataset.md:12-32](), verified by routing and test suites [tests/general/test_dataset_routing_tag.py:36-72]().

> Sources: [docs/source_en/Customization/Custom-dataset.md:12-90](), [tests/general/test_rejected_response.py:16-62](), [tests/general/test_dataset_routing_tag.py:36-72]()

---

## Multimodal Format

Multimodal data is handled by adding `images`, `videos`, or `audios` lists in `StdTemplateInputs` [swift/template/template_inputs.py:76-79](). In message content, `image_url` or `source` blocks from provider formats are converted to `<image>` placeholders [docs/source_en/Customization/Custom-dataset.md:37-48](). Media elements are extracted and validated via `StdTemplateInputs.remove_messages_media` [swift/template/template_inputs.py:161-170]().

> Sources: [docs/source_en/Customization/Custom-dataset.md:37-48](), [swift/template/template_inputs.py:76-170]()

---

# Page: Packing, Padding-Free, and Cached Datasets

# Packing, Padding-Free, and Cached Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/megatron/rlhf/gkd/opsd.sh](examples/megatron/rlhf/gkd/opsd.sh)
- [examples/train/grpo/qwen2_5_omni/grpo.sh](examples/train/grpo/qwen2_5_omni/grpo.sh)
- [examples/train/multimodal/omni/infer.sh](examples/train/multimodal/omni/infer.sh)
- [examples/train/multimodal/omni/sft.sh](examples/train/multimodal/omni/sft.sh)
- [examples/train/packing/qwen2_5_omni.sh](examples/train/packing/qwen2_5_omni.sh)
- [examples/train/packing/qwen2_5_vl.sh](examples/train/packing/qwen2_5_vl.sh)
- [examples/train/packing/streaming.sh](examples/train/packing/streaming.sh)
- [examples/train/rlhf/opsd/opsd.sh](examples/train/rlhf/opsd/opsd.sh)
- [examples/train/rlhf/opsd/opsd_plugin.py](examples/train/rlhf/opsd/opsd_plugin.py)
- [swift/dataloader/dispatcher.py](swift/dataloader/dispatcher.py)
- [swift/dataset/packing.py](swift/dataset/packing.py)
- [swift/megatron/trainers/vocab_parallel_utils.py](swift/megatron/trainers/vocab_parallel_utils.py)
- [tests/general/test_packing_multiprocessing_context.py](tests/general/test_packing_multiprocessing_context.py)
- [tests/megatron/test_vocab_parallel_grad.py](tests/megatron/test_vocab_parallel_grad.py)
- [tests/test_align/test_template/test_spark.py](tests/test_align/test_template/test_spark.py)

</details>



This page documents the internal architecture of dataset packing, padding-free training optimizations, multiprocessing context management, streaming packing, and cached tokenized dataset reuse within `ms-swift`. The primary implementation resides in `swift/dataset/packing.py` [swift/dataset/packing.py:1-155]().

---

## 1. Packing Architecture and Strategies

Dataset packing concatenates multiple short text or multimodal samples into a single sequence up to `max_length` (`packing_length`), maximizing GPU compute utilization and eliminating padding tokens. `ms-swift` implements packing through map-style (`PackingDataset`) and iterable (`IterablePackingDataset`) classes.

The core sequence packing logic is handled by `calculate_matched_group`, which supports two distinct strategies: `binpack` (default) and `sequential` [swift/dataset/packing.py:55-87]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLS1["Raw Conversations / Samples"] --> NLS2["Length Extraction & Chunking"]
        NLS2 --> NLS3["Bin-Packing or Sequential Packing"]
        NLS3 --> NLS4["Packed Batches Ready for Training"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CES1["swift.dataset.packing.PackingDataset"] --> CES2["swift.dataset.packing.calculate_matched_group"]
        CES2 --> CES3["binpacking.to_constant_volume"]
        CES2 --> CES4["Sequential Next-Fit Greedy Packer"]
    end

    NLS1 -.-> CES1
    NLS3 -.-> CES2
    NLS4 -.-> CES3
```
*Figure 1: Bridging Natural Language sequence packing to core codebase functions.*

### Packing Strategies
- **`binpack` (Best-Fit Decreasing)**: Uses the `binpacking` library (`binpacking.to_constant_volume`) with `weight_pos=1` to pack sequences into constant volume bins, minimizing fragmentation and unused space [swift/dataset/packing.py:79-86]().
- **`sequential` (Order-Preserving Next-Fit)**: Implements an order-preserving greedy packing strategy that maintains a single open pack and flushes it when the next sample exceeds `packing_length`, preserving original sample order [swift/dataset/packing.py:58-78]().

| Strategy Name | Algorithm | Order Preservation | Use Case |
| :--- | :--- | :--- | :--- |
| `binpack` | Best-Fit Decreasing (Constant Volume) | No (Optimized for density) | Standard pre-training and SFT where sample order is independent |
| `sequential` | Next-Fit Greedy | Yes (Strict input order) | Stateful multi-turn or causal sequences requiring strict temporal ordering |

Sources: [swift/dataset/packing.py:55-87]()

---

## 2. Multiprocessing Context Resolution and Worker Lifecycles

Parallel packing relies on Python's `multiprocessing` module. To prevent deadlocks caused by initialized CUDA contexts or `torch.distributed` process groups in forked child processes, `ms-swift` implements dynamic context resolution via `_resolve_mp_context` and worker spawning via `_spawn_workers` [swift/dataset/packing.py:18-52]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Dataset Tokenization & Length Calculation"] --> NL2["Check CUDA / Distributed State"]
        NL2 --> NL3["Select Safe Multiprocessing Context"]
        NL3 --> NL4["Spawn Parallel Workers & Aggregate via Queue"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["swift.dataset.packing.PackingDataset.__init__"] --> CE2["swift.dataset.packing._resolve_mp_context"]
        CE2 --> CE3["swift.dataset.packing._spawn_workers"]
        CE3 --> CE4["multiprocessing.Process / Queue"]
    end

    NL1 -.-> CE1
    NL3 -.-> CE2
    NL4 -.-> CE3
```
*Figure 2: Multiprocessing context resolution and worker lifecycle management.*

### Implementation Details
- **`_resolve_mp_context(multiprocessing_context)`**: If `multiprocessing_context` is explicitly specified, it returns that context. Otherwise, it checks `torch.cuda.is_initialized()` and `dist.is_initialized()`. If CUDA or distributed training is active, it switches to `spawn`; otherwise, it preserves the platform default (`fork` on Python $\le 3.13$, `forkserver` on Python $\ge 3.14$) [swift/dataset/packing.py:18-36]().
- **`_spawn_workers(ctx, *, target, jobs)`**: Starts background worker processes using daemon mode. It deliberately avoids falling back to `fork` upon pickling failures under `spawn`, ensuring loud failures over silent threadpool/CUDA deadlocks [swift/dataset/packing.py:38-52]().

Sources: [swift/dataset/packing.py:18-52](), [tests/general/test_packing_multiprocessing_context.py:1-181]()

---

## 3. Padding-Free Encoding and Sequence Parallelism Integration

When `--packing true` or padding-free training is enabled, `template.packing = True` and `template.padding_free = True` are set [swift/dataset/packing.py:106-107](). Padding-free encoding flattens packed sequences into 1D tensors of valid tokens, omitting padding masks and integrating with sequence parallelism frameworks such as Megatron-LM Ulysses or ring attention.

```mermaid
graph TD
    A["Template Encoding"] --> B["Set template.packing = True"]
    B --> C["Set template.padding_free = True"]
    C --> D["Flatten Packed Sequences into 1D Token Tensors"]
    D --> E["Sequence Parallelism Sharding (Ulsyes / Ring Attention)"]
```
*Figure 3: Data flow for padding-free sequence encoding and parallel sharding.*

Sources: [swift/dataset/packing.py:106-107](), [examples/train/packing/qwen2_5_vl.sh:4-5]()

---

## 4. Streaming Packing and Large-Scale Dataset Handling

For large local files or remote Hugging Face datasets where loading the entire dataset into memory is prohibitive, `ms-swift` supports streaming datasets with online packing (`--streaming true`) [examples/train/packing/streaming.sh:1-34]().

### Configuration Parameters
- `--streaming true`: Enables iterable dataset loading.
- `--shuffle_buffer_size 1000`: Specifies the buffer size for shuffling streaming items.
- `--packing true`: Enables online sequence packing over the streaming iterator via `IterablePackingDataset`.

Sources: [examples/train/packing/streaming.sh:1-34]()

---

## 5. Caching, Exporting, and Reusing Tokenized Datasets

To avoid redundant tokenization overhead across training runs, `ms-swift` integrates with Hugging Face `datasets` caching mechanisms alongside internal length caching.

### Key Mechanisms
- `--load_from_cache_file true`: Instructs preprocessing and tokenization pipelines to check local disk caches (`.arrow` files) before executing transformations [examples/train/packing/qwen2_5_omni.sh:15]().
- `--dataset_num_proc`: Controls the multiprocessing degree for parallel dataset mapping and tokenization.
- **Length Metadata Injection**: `PackingDataset` extracts precomputed lengths (`self.dataset['lengths']`) to partition chunks across workers without re-running tokenization [swift/dataset/packing.py:118-126]().

Sources: [swift/dataset/packing.py:118-126](), [examples/train/packing/qwen2_5_omni.sh:1-40]()

---

# Page: Model Export and Quantization

# Model Export and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Export-and-push.md](docs/source/Instruction/Export-and-push.md)
- [docs/source_en/Instruction/Export-and-push.md](docs/source_en/Instruction/Export-and-push.md)
- [examples/export/quantize/awq.sh](examples/export/quantize/awq.sh)
- [examples/export/quantize/gptq.sh](examples/export/quantize/gptq.sh)
- [examples/export/quantize/gptq_v2.sh](examples/export/quantize/gptq_v2.sh)
- [examples/export/quantize/mllm/awq.sh](examples/export/quantize/mllm/awq.sh)
- [examples/export/quantize/mllm/gptq.sh](examples/export/quantize/mllm/gptq.sh)
- [examples/export/quantize/moe/awq.sh](examples/export/quantize/moe/awq.sh)
- [swift/model/models/llava.py](swift/model/models/llava.py)
- [swift/model/models/valley.py](swift/model/models/valley.py)
- [swift/model/utils.py](swift/model/utils.py)
- [swift/pipelines/export/merge_lora.py](swift/pipelines/export/merge_lora.py)
- [swift/pipelines/export/quant.py](swift/pipelines/export/quant.py)
- [swift/template/templates/llava.py](swift/template/templates/llava.py)
- [swift/utils/tb_utils.py](swift/utils/tb_utils.py)
- [tests/export/test_gptq_save.py](tests/export/test_gptq_save.py)
- [tests/export/test_startlux_merge.py](tests/export/test_startlux_merge.py)
- [tests/test_decision_export.py](tests/test_decision_export.py)
- [tests/utils/test_tb_utils.py](tests/utils/test_tb_utils.py)

</details>



This page provides a high-level overview of model export, LoRA adapter merging, post-training quantization (PTQ), hub pushing, and format conversion capabilities in `ms-swift`. The `swift export` CLI command and its underlying modules unify these operations to prepare models for deployment, efficient inference, or continued training.

For detailed documentation, refer to the child pages:
- [LoRA Merging and Hub Push](#7.1)
- [Post-Training Quantization](#7.2)

---

## Overview of Export Capabilities

The export subsystem in `ms-swift` bridges training artifacts with serving engines and model registries. It handles adapter merging, quantization, model hub uploads, and cross-framework weight conversion.

**Export subsystem to code mapping**

```mermaid
flowchart TD
  CLI["swift export CLI"] -->|dispatches to| EA["ExportArguments\nswift/arguments"]
  EA -->|operates on| ME["prepare_model_template()\nswift/pipelines/utils.py"]
  ME -->|merges adapters| ML["merge_lora()\nswift/pipelines/export/merge_lora.py"]
  ME -->|quantizes model| QE["QuantEngine\nswift/pipelines/export/quant.py"]
  ME -->|converts weights| MC["convert_hf2mcore()\nswift/megatron/convert.py"]
```

Sources: [swift/arguments/base.py:1-50](), [swift/pipelines/export/merge_lora.py:28-82](), [swift/pipelines/export/quant.py:21-76](), [swift/megatron/convert.py:32-120]()

---

## 7.1 LoRA Merging and Hub Push

LoRA adapters trained via PEFT or `Swift` [swift/tuners/swift.py:1-50]() can be permanently folded into the base model weights using `merge_lora()` [swift/pipelines/export/merge_lora.py:28-82](). This produces a standalone model checkpoint compatible with standard inference engines and vLLM without requiring dynamic adapter loading overhead. Furthermore, `swift export` supports pushing trained checkpoints, merged models, or quantized weights directly to the ModelScope Hub or HuggingFace Hub using unified hub configuration arguments [docs/source_en/Instruction/Export-and-push.md:46-62]().

For detailed instructions on adapter merging semantics, Ollama/GGUF-style exports, hub pushing configurations, and Megatron format conversions, see [LoRA Merging and Hub Push](#7.1).

Sources: [swift/pipelines/export/merge_lora.py:28-82](), [docs/source_en/Instruction/Export-and-push.md:46-62]()

---

## 7.2 Post-Training Quantization

Post-training quantization (PTQ) reduces memory footprint and accelerates inference by casting weights to lower bit-widths. `ms-swift` implements a unified quantization pipeline via `QuantEngine` [swift/pipelines/export/quant.py:21-76]() supporting AWQ, GPTQ, BNB 4/8-bit, HQQ, FP8, and EntroPack. While AWQ and GPTQ require a calibration dataset (`--dataset`) to optimize quantization scaling factors [swift/pipelines/export/quant.py:90-135](), BNB and FP8 operate directly on uncalibrated weights [docs/source_en/Instruction/Export-and-push.md:7-10]().

For detailed configuration of calibration datasets, MoE/MLLM quantization scripts, and hardware constraints, see [Post-Training Quantization](#7.2).

Sources: [swift/pipelines/export/quant.py:21-135](), [docs/source_en/Instruction/Export-and-push.md:7-34]()

---

## Megatron Format Conversion Pipeline

In addition to HuggingFace checkpoints, `ms-swift` supports bidirectional conversion between HuggingFace format and Megatron Core (`mcore`) sharded checkpoints through `convert_hf2mcore()` and `convert_mcore2hf()` [swift/megatron/convert.py:32-120](). This allows models trained using Megatron parallelism (TP/PP/SP) to be exported to standard HuggingFace format or vice-versa using `GPTBridge` weight mapping utilities.

**Megatron conversion mapping**

```mermaid
flowchart LR
  subgraph "HuggingFace Space"
    HF["PreTrainedModel\nTransformers"]
  end
  subgraph "Conversion Bridge"
    GB["GPTBridge\nswift/megatron/bridge.py"]
  end
  subgraph "Megatron Space"
    MC["GPTModel\nMegatron Core"]
  end
  HF -->|convert_hf2mcore| GB
  GB -->|load_weights| MC
  MC -->|convert_mcore2hf| GB
  GB -->|save_weights| HF
```

Sources: [swift/megatron/convert.py:32-120](), [swift/megatron/arguments/export_args.py:13-68]()

---

# Page: LoRA Merging and Hub Push

# LoRA Merging and Hub Push

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/MUSA-support.md](docs/source/BestPractices/MUSA-support.md)
- [docs/source/Instruction/Export-and-push.md](docs/source/Instruction/Export-and-push.md)
- [docs/source/Megatron-SWIFT/LoRA-Training.md](docs/source/Megatron-SWIFT/LoRA-Training.md)
- [docs/source/Megatron-SWIFT/Mcore-Bridge.md](docs/source/Megatron-SWIFT/Mcore-Bridge.md)
- [docs/source_en/BestPractices/MUSA-support.md](docs/source_en/BestPractices/MUSA-support.md)
- [docs/source_en/Instruction/Export-and-push.md](docs/source_en/Instruction/Export-and-push.md)
- [docs/source_en/Megatron-SWIFT/LoRA-Training.md](docs/source_en/Megatron-SWIFT/LoRA-Training.md)
- [docs/source_en/Megatron-SWIFT/Mcore-Bridge.md](docs/source_en/Megatron-SWIFT/Mcore-Bridge.md)
- [requirements/musa.txt](requirements/musa.txt)
- [swift/megatron/convert.py](swift/megatron/convert.py)
- [swift/megatron/pipelines/export/export.py](swift/megatron/pipelines/export/export.py)
- [swift/model/models/llava.py](swift/model/models/llava.py)
- [swift/model/models/valley.py](swift/model/models/valley.py)
- [swift/model/utils.py](swift/model/utils.py)
- [swift/pipelines/export/merge_lora.py](swift/pipelines/export/merge_lora.py)
- [swift/pipelines/export/quant.py](swift/pipelines/export/quant.py)
- [swift/template/templates/llava.py](swift/template/templates/llava.py)
- [swift/tuners/peft.py](swift/tuners/peft.py)
- [swift/utils/hub_utils.py](swift/utils/hub_utils.py)
- [tests/export/test_gptq_save.py](tests/export/test_gptq_save.py)
- [tests/export/test_startlux_merge.py](tests/export/test_startlux_merge.py)
- [tests/test_decision_export.py](tests/test_decision_export.py)
- [tests/utils/test_hub_utils.py](tests/utils/test_hub_utils.py)

</details>



This page documents the export and conversion subsystems within `ms-swift`, focusing on LoRA adapter merging semantics, pushing models to the ModelScope and Hugging Face hubs, and bidirectional format conversion between Hugging Face (HF) and Megatron-Core (`mcore`) architectures.

---

## 1. LoRA Merging Semantics and Implementation

When training models using Parameter-Efficient Fine-Tuning (PEFT) methods such as LoRA, adapters are typically stored separately from the base model weights. The `merge_lora` pipeline merges these adapter weights directly into the base model's linear layers (`linear.weight += (scaling * B @ A)`), producing a standalone full-weight model checkpoint.

The core merging routine is implemented in `swift/pipelines/export/merge_lora.py` [swift/pipelines/export/merge_lora.py:28-82](). 

### Key Functions and Semantics

- **`check_tie_word_embeddings(model)`**: When word embeddings are tied (`tie_word_embeddings = True`), merging PEFT modules-to-save into input and output embedding layers can cause circular reference or duplication errors during state dict serialization. This helper detects if both input and output embeddings are wrapped in `ModulesToSaveWrapper` and safely unties them by setting `tie_word_embeddings` to `false` [swift/pipelines/export/merge_lora.py:14-26]().
- **Quantization Fallback**: If the base model was loaded with quantization (e.g., bitsandbytes or GPTQ), merging is performed on the unquantized or original model by temporarily unsetting `args.quant_method` during model preparation, ensuring numerical stability before merging [swift/pipelines/export/merge_lora.py:36-42]().
- **Decision Head Handling**: For typed-decision scoring models (`task_type == 'decision'`), the backbone and scoring head weights are separated during state dict collection so that backbone loaders do not mismatch `scoring_head` keys [swift/pipelines/export/merge_lora.py:50-55](). The scoring head configuration and weights are separately exported into `scoring_head/` subdirectories [swift/pipelines/export/merge_lora.py:66-74]().

### LoRA Merging Architecture

```mermaid
graph TD
    A["ExportArguments"] --> B["prepare_model_template(args)"]
    B --> C["Swift.merge_and_unload(model)"]
    C --> D["check_tie_word_embeddings(model)"]
    D --> E["Extract Scoring Head if Decision Task"]
    E --> F["save_checkpoint(...)"]
    F --> G["Merged Full-Weight Model Directory"]

    subgraph "Files"
        H["swift/pipelines/export/merge_lora.py"]
    end
```

Sources: [swift/pipelines/export/merge_lora.py:1-82]()

---

## 2. Hub Push Integration

`ms-swift` integrates with both the ModelScope Hub and Hugging Face Hub to push trained models, adapters, and quantized artifacts using the `swift export` CLI or Python API.

### Pushing Models to Hub

To push a checkpoint or merged model to the hub, configure export arguments with `--push_to_hub true` [docs/source_en/Instruction/Export-and-push.md:46-57](). By default, models are pushed to the ModelScope Hub; setting `--use_hf true` routes the push to the Hugging Face Hub [docs/source_en/Instruction/Export-and-push.md:48]().

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--push_to_hub` | `bool` | `false` | Whether to upload the exported directory to a remote model hub. |
| `--use_hf` | `bool` | `false` | If `true`, push to Hugging Face Hub; otherwise, push to ModelScope Hub. |
| `--hub_model_id` | `str` | `None` | Target repository identifier (e.g., `org/model-name`). |
| `--hub_token` | `str` | `None` | API token or SDK access token for authentication. |
| `--hub_private_repo` | `bool` | `false` | Automatically create a private repository if it does not exist. |

### Safe Snapshot Downloads and Hub Utilities

Model downloading, token management, and cache directory resolution are managed by `swift/utils/hub_utils.py` [swift/utils/hub_utils.py:1-114](). The function `safe_snapshot_download` handles distributed training context protection via DDP barriers and filters out unnecessary binary extensions (`*.gguf`, `*.pth`, `consolidated*`) unless requested [swift/utils/hub_utils.py:22-114]().

```mermaid
graph TD
    A["swift export --push_to_hub true"] --> B["Export Pipeline Execution"]
    B --> C{"use_hf flag?"}
    C -->|False| D["ModelScope Hub API HubApi"]
    C -->|True| E["Hugging Face Hub API"]
    D --> F["Remote Repository ModelScope"]
    E --> G["Remote Repository HuggingFace"]

    subgraph "Hub Utilities Code"
        H["swift/utils/hub_utils.py"]
    end
```

Sources: [swift/utils/hub_utils.py:22-114](), [docs/source_en/Instruction/Export-and-push.md:46-57]()

---

## 3. Megatron-SWIFT HF ↔ mcore Format Conversion

To bridge Hugging Face transformers models with Megatron-Core (`mcore`), `ms-swift` provides bidirectional conversion routines supporting tensor parallelism, pipeline parallelism, and distributed checkpoints.

### Conversion Pipelines

Conversion can be invoked via `swift export`, `megatron export`, or programmatically through `MegatronExport` (`swift/megatron/pipelines/export/export.py`) and conversion hooks (`swift/megatron/convert.py`) [swift/megatron/convert.py:33-125](), [swift/megatron/pipelines/export/export.py:18-135]().

1. **HF to MCore (`convert_hf2mcore`)**:
   - Loads the HF model and template via `prepare_model_template` [swift/megatron/convert.py:35]()
   - Instantiates the corresponding Megatron Core model via `get_mcore_model` [swift/megatron/convert.py:53]()
   - Maps weights using the model-specific `bridge` instance (`mg_model.config.bridge.load_weights`) [swift/megatron/convert.py:55-56]()
   - Serializes the distributed checkpoint using `save_mcore_checkpoint` [swift/megatron/convert.py:66]()

2. **MCore to HF (`convert_mcore2hf`)**:
   - Loads the MCore checkpoint via `load_mcore_checkpoint` [swift/megatron/convert.py:96]()
   - If a LoRA adapter (`--mcore_adapter`) is present, wraps the model with PEFT, loads adapter weights, and optionally invokes `peft_model.merge_and_unload()` [swift/megatron/convert.py:97-101]()
   - Converts weights back to Hugging Face format using `bridge.save_weights` [swift/megatron/convert.py:106]()

### Conversion Architecture

```mermaid
graph TD
    A["MegatronExport / swift export"] --> B{"Conversion Direction"}
    B -->|--to_mcore true| C["convert_hf2mcore"]
    B -->|--to_hf true| D["convert_mcore2hf"]
    
    C --> E["prepare_model_template"]
    E --> F["get_mcore_model"]
    F --> G["bridge.load_weights"]
    G --> H["save_mcore_checkpoint"]

    D --> I["get_mcore_model"]
    I --> J["load_mcore_checkpoint"]
    J --> K{"Merge LoRA?"}
    K -->|Yes| L["peft_model.merge_and_unload"]
    K -->|No| M["bridge.save_weights (PEFT format)"]
    L --> M

    subgraph "Conversion Modules"
        N["swift/megatron/convert.py"]
        O["swift/megatron/pipelines/export/export.py"]
    end
```

Sources: [swift/megatron/convert.py:33-125](), [swift/megatron/pipelines/export/export.py:18-135](), [docs/source_en/Megatron-SWIFT/LoRA-Training.md:10-151]()

---

# Page: Post-Training Quantization

# Post-Training Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Export-and-push.md](docs/source/Instruction/Export-and-push.md)
- [docs/source_en/Instruction/Export-and-push.md](docs/source_en/Instruction/Export-and-push.md)
- [examples/export/quantize/awq.sh](examples/export/quantize/awq.sh)
- [examples/export/quantize/gptq.sh](examples/export/quantize/gptq.sh)
- [examples/export/quantize/gptq_v2.sh](examples/export/quantize/gptq_v2.sh)
- [examples/export/quantize/mllm/awq.sh](examples/export/quantize/mllm/awq.sh)
- [examples/export/quantize/mllm/gptq.sh](examples/export/quantize/mllm/gptq.sh)
- [examples/export/quantize/moe/awq.sh](examples/export/quantize/moe/awq.sh)
- [swift/model/models/llava.py](swift/model/models/llava.py)
- [swift/model/models/valley.py](swift/model/models/valley.py)
- [swift/model/utils.py](swift/model/utils.py)
- [swift/pipelines/export/merge_lora.py](swift/pipelines/export/merge_lora.py)
- [swift/pipelines/export/quant.py](swift/pipelines/export/quant.py)
- [swift/template/templates/llava.py](swift/template/templates/llava.py)
- [swift/utils/tb_utils.py](swift/utils/tb_utils.py)
- [tests/export/test_gptq_save.py](tests/export/test_gptq_save.py)
- [tests/export/test_startlux_merge.py](tests/export/test_startlux_merge.py)
- [tests/test_decision_export.py](tests/test_decision_export.py)
- [tests/utils/test_tb_utils.py](tests/utils/test_tb_utils.py)

</details>



## Purpose and Scope

This page documents the post-training quantization subsystem in `ms-swift`, which is driven primarily by the `swift export` command and the `QuantEngine` class [swift/pipelines/export/quant.py:21-67](). It covers supported quantization algorithms (AWQ, GPTQ, GPTQ v2, BNB 4/8-bit, FP8, HQQ, and EntroPack), calibration dataset processing workflows, multimodal and Mixture-of-Experts (MoE) quantization recipes, and known framework constraints.

---

## Supported Quantization Techniques and Feature Matrix

`ms-swift` supports diverse quantization backends with varying requirements for calibration data, inference engines, and continued training support (such as QLoRA).

| Quantization Technique | Calibration Required | Multimodal Support | Inference Acceleration (vLLM/SGLang/LMDeploy) | Continued Training (QLoRA) |
| ---------------------- | -------------------- | ------------------ | --------------------------------------------- | -------------------------- |
| **AWQ**                | Yes                  | ✅ (Select models) | ✅                                            | ✅                         |
| **GPTQ / GPTQ v2**     | Yes                  | ✅                 | ✅                                            | ✅                         |
| **BNB (4/8-bit)**      | No                   | ❌                 | ✅                                            | ✅                         |
| **FP8**                | No                   | ✅                 | ✅                                            | ✅                         |
| **HQQ**                | No                   | ❌                 | ✅                                            | ✅                         |
| **EntroPack**          | No                   | ❌                 | ✅                                            | ✅                         |

Sources: [docs/source_en/Instruction/Export-and-push.md:9-17](), [swift/pipelines/export/quant.py:38-66]()

---

## The `QuantEngine` Pipeline

The quantization process is centrally managed by `QuantEngine` defined in `swift/pipelines/export/quant.py`. When invoking `swift export` with a quantization method, `QuantEngine` coordinates model loading, calibration data ingestion, quantization execution, and artifact serialization.

```mermaid
graph TD
    A["CLI / Python API Entry"] --> B["QuantEngine.__init__<br/>swift/pipelines/export/quant.py:21-35"]
    B --> C["prepare_model_template<br/>swift/pipelines/export/quant.py:29"]
    C --> D["QuantEngine.quantize<br/>swift/pipelines/export/quant.py:36-76"]
    D --> E{"quant_method"}
    E -->|awq| F["awq_model_quantize<br/>swift/pipelines/export/quant.py:153-163"]
    E -->|gptq / gptq_v2| G["gptq_model_quantize<br/>swift/pipelines/export/quant.py:46-61"]
    E -->|bnb / fp8 / entropack| H["Direct save_pretrained<br/>swift/pipelines/export/quant.py:63-64"]
    F --> I["save_checkpoint<br/>swift/pipelines/export/quant.py:70-75"]
    G --> I
    H --> I
```
Sources: [swift/pipelines/export/quant.py:21-76]()

### Core Implementation Details

1. **Initialization (`QuantEngine.__init__`)**:
   - Accepts `ExportArguments` [swift/pipelines/export/quant.py:23-24]().
   - For AWQ, injects `AutoAWQForCausalLM` as the auto model class [swift/pipelines/export/quant.py:26-28]().
   - Prepares the model and template via `prepare_model_template(args, **kwargs)` [swift/pipelines/export/quant.py:29]() and disables KV-cache (`use_cache = False`) [swift/pipelines/export/quant.py:31-32]().

2. **Quantization Execution (`QuantEngine.quantize`)**:
   - Validates `quant_bits` (unless using `fp8` or `entropack`) [swift/pipelines/export/quant.py:38-39]().
   - Executes backend-specific quantization routines (`awq_model_quantize` or `gptq_model_quantize`) [swift/pipelines/export/quant.py:40-61]().
   - Persists checkpoints, tokenizers, processors, and companion metadata using `save_checkpoint` [swift/pipelines/export/quant.py:70-75]().

---

## Calibration Datasets and Data Flow

Algorithms like AWQ and GPTQ require calibration datasets to compute optimal quantization scales. 

### Dataset Loading and Chunking (`_get_quant_dataset`)
`QuantEngine._get_quant_dataset` loads datasets specified by `--dataset`, shuffles them, encodes text or multimodal inputs using the active `Template`, and divides the token stream into fixed blocks (`--max_length`) [swift/pipelines/export/quant.py:90-135]().

```mermaid
graph LR
    A["load_dataset<br/>swift/pipelines/export/quant.py:98"] --> B["Template.encode<br/>swift/pipelines/export/quant.py:109"]
    B --> C["Sample Collection<br/>swift/pipelines/export/quant.py:103-122"]
    C --> D["Token Concatenation & Splitting<br/>swift/pipelines/export/quant.py:125-135"]
    D --> E["Calibration Tensors Ready"]
```
Sources: [swift/pipelines/export/quant.py:90-135]()

- **Sample Limit**: Controlled via `--quant_n_samples` (default e.g., 256 or 64) [examples/export/quantize/gptq.sh:8](), [examples/export/quantize/moe/awq.sh:8]().
- **Multimodal Handling**: For MLLM models, image/video inputs are retained during calibration data preparation through `template.pre_forward_hook` [swift/pipelines/export/quant.py:84-86]() and labels are popped for GPTQ [swift/pipelines/export/quant.py:112-114]().

---

## Specialized Quantization Scenarios

### 1. Mixture of Experts (MoE) Quantization
MoE models (e.g., Qwen3-30B-A3B) contain sparse expert feed-forward layers alongside shared attention mechanisms. Quantizing them requires adequate calibration sample lengths and multi-GPU memory mapping [examples/export/quantize/moe/awq.sh:3-13]().

Example script invocation:
```bash
CUDA_VISIBLE_DEVICES=0,1 \
swift export \
    --model Qwen/Qwen3-30B-A3B \
    --dataset 'swift/Qwen3-SFT-Mixin' \
    --device_map auto \
    --quant_n_samples 64 \
    --quant_batch_size -1 \
    --max_length 8192 \
    --quant_method awq \
    --quant_bits 4 \
    --output_dir Qwen3-30B-A3B-AWQ
```
Sources: [examples/export/quantize/moe/awq.sh:3-13]()

### 2. Multimodal Large Language Models (MLLM) Quantization
Multimodal quantization exports vision-language models (e.g., Qwen2.5-VL) by passing multimodal calibration datasets containing text, image, and video samples [examples/export/quantize/mllm/awq.sh:3-18]().

Example script invocation:
```bash
CUDA_VISIBLE_DEVICES=0 \
MAX_PIXELS=1003520 \
VIDEO_MAX_PIXELS=50176 \
FPS_MAX_FRAMES=12 \
swift export \
    --model Qwen/Qwen2.5-VL-3B-Instruct \
    --dataset 'AI-ModelScope/alpaca-gpt4-data-zh#500' \
              'AI-ModelScope/alpaca-gpt4-data-en#500' \
              'modelscope/coco_2014_caption:validation#500' \
              'swift/VideoChatGPT:Generic#500' \
    --quant_n_samples 256 \
    --quant_batch_size -1 \
    --max_length 2048 \
    --quant_method awq \
    --quant_bits 4 \
    --output_dir Qwen2.5-VL-3B-Instruct-AWQ
```
Sources: [examples/export/quantize/mllm/awq.sh:3-18]()

---

## Dependencies and Installation

Quantization backends rely on external python packages installed separately depending on the targeted format [docs/source_en/Instruction/Export-and-push.md:18-34]():

```shell
# AWQ Quantization
pip install autoawq -U

# GPTQ / GPTQ v2 Quantization
pip install gptqmodel optimum -U

# BitsAndBytes (BNB) Quantization
pip install bitsandbytes -U
```
Sources: [docs/source_en/Instruction/Export-and-push.md:18-34]()

---

## Known Constraints and Gotchas

1. **GPTQ v1 vs. v2 Format Preservation**:
   - GPTQ backends may store symmetric weights in GPTQ v1 format even when `--quant_method gptq_v2` is specified during quantization [docs/source_en/Instruction/Export-and-push.md:44]().
   - `ms-swift` records the active format inside the exported `quantization_config` to ensure seamless model reloading [tests/export/test_gptq_save.py:85-90]().
2. **CUDA and AutoAWQ Version Pairing**:
   - `autoawq` binary wheels are tightly coupled with specific PyTorch and CUDA versions. If dependency conflicts occur, install with `--no-deps` [docs/source_en/Instruction/Export-and-push.md:22-24]().
3. **KV-Cache Invalidation**:
   - `QuantEngine` forces `use_cache = False` during calibration to prevent unexpected tensor dimension mismatches during forward hooks [swift/pipelines/export/quant.py:31-32]().

Sources: [docs/source_en/Instruction/Export-and-push.md:44](), [swift/pipelines/export/quant.py:31-32](), [tests/export/test_gptq_save.py:85-90]()

---

# Page: Web UI System

# Web UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/ui/app.py](swift/ui/app.py)
- [swift/ui/base.py](swift/ui/base.py)
- [swift/ui/llm_eval/llm_eval.py](swift/ui/llm_eval/llm_eval.py)
- [swift/ui/llm_export/llm_export.py](swift/ui/llm_export/llm_export.py)
- [swift/ui/llm_grpo/external_rollout.py](swift/ui/llm_grpo/external_rollout.py)
- [swift/ui/llm_grpo/external_runtime.py](swift/ui/llm_grpo/external_runtime.py)
- [swift/ui/llm_infer/llm_infer.py](swift/ui/llm_infer/llm_infer.py)
- [swift/ui/llm_infer/model.py](swift/ui/llm_infer/model.py)
- [swift/ui/llm_infer/runtime.py](swift/ui/llm_infer/runtime.py)
- [swift/ui/llm_sample/llm_sample.py](swift/ui/llm_sample/llm_sample.py)
- [swift/ui/llm_train/dataset.py](swift/ui/llm_train/dataset.py)
- [swift/ui/llm_train/llm_train.py](swift/ui/llm_train/llm_train.py)
- [swift/ui/llm_train/lora.py](swift/ui/llm_train/lora.py)
- [swift/ui/llm_train/model.py](swift/ui/llm_train/model.py)
- [swift/ui/llm_train/runtime.py](swift/ui/llm_train/runtime.py)

</details>



## Purpose and Scope

The Web UI System provides a Gradio-based graphical interface for all `ms-swift` operations including training, inference, deployment, evaluation, and export [swift/ui/app.py:15-21](). It offers zero-code access to framework capabilities through an interactive browser application (`SwiftWebUI`) [swift/ui/app.py:59-64](). The system acts as a translation layer converting user interface configurations into underlying CLI commands executed in background subprocesses [swift/ui/llm_train/llm_train.py:31](), complete with process supervision, log inspection, and metric visualization [swift/ui/llm_train/runtime.py:26-254]().

This is a PARENT page. For comprehensive technical details on the underlying component architecture, see [UI Framework and Components](#8.1). For runtime execution mechanics, process tracking, and rollout management, see [UI Task Execution and Runtime](#8.2).

**Sources:** [swift/ui/app.py:15-64](), [swift/ui/llm_train/llm_train.py:31](), [swift/ui/llm_train/runtime.py:26-254]()

---

## Architecture and Application Entry

The entry point for the graphical interface is the `swift web-ui` command, which invokes `webui_main()` and initializes the `SwiftWebUI` pipeline class [swift/ui/app.py:59-132](). `SwiftWebUI` constructs a main `gr.Blocks` application containing distinct tab modules for each major workflow: training, RLHF, GRPO, inference, export, evaluation, and sampling [swift/ui/app.py:81-96]().

```mermaid
graph TB
    CLI["swift web-ui"] --> Main["webui_main()"]
    Main --> App["SwiftWebUI (SwiftPipeline)"]
    App --> Blocks["gr.Blocks Application"]
    
    subgraph "Workspace Tabs"
        Train["LLMTrain"]
        RLHF["LLMRLHF"]
        GRPO["LLMGRPO"]
        Infer["LLMInfer"]
        Export["LLMExport"]
        Eval["LLMEval"]
        Sample["LLMSample"]
    end
    
    Blocks --> Train
    Blocks --> RLHF
    Blocks --> GRPO
    Blocks --> Infer
    Blocks --> Export
    Blocks --> Eval
    Blocks --> Sample
```

**Sources:** [swift/ui/app.py:59-132]()

---

## 8.1 UI Framework and Components

The UI framework is built around the `BaseUI` abstraction [swift/ui/base.py:94](). Individual tabs compose functionality using the `sub_ui` pattern, combining modular sub-components such as model selection, dataset configuration, hyperparameter tuning, and quantization settings [swift/ui/llm_train/llm_train.py:36-52](). Elements are dynamically instantiated from underlying argument dataclasses (e.g., `RLHFArguments`, `DeployArguments`, `ExportArguments`) and enriched with multi-language localization (`locale_dict`) via decorators [swift/ui/base.py:33-78](), [swift/ui/app.py:101-127]().

For deep technical details on `BaseUI`, dynamic element bindings, localization, sub-UI hierarchies, and parameter panels (model, dataset, lora, hyper, advanced, quantization, save), see [UI Framework and Components](#8.1).

**Sources:** [swift/ui/base.py:33-102](), [swift/ui/llm_train/llm_train.py:36-52](), [swift/ui/app.py:101-127]()

---

## 8.2 UI Task Execution and Runtime

The runtime subsystem handles the bridge between UI actions and system processes [swift/ui/llm_train/runtime.py:26](), [swift/ui/llm_infer/runtime.py:20](). When a user triggers an operation (such as training or deployment), the UI compiles the parameters into a command list, launches it via background process routines, and tracks its process ID (PID) [swift/ui/llm_infer/llm_infer.py:158-160](), [swift/ui/llm_export/llm_export.py:141-153](). The `Runtime` modules provide task discovery (`refresh_tasks`), process termination (`kill_task`), real-time log polling (`update_log`), and TensorBoard metrics plotting [swift/ui/llm_train/runtime.py:26-254](), [swift/ui/llm_infer/runtime.py:20-93](). Specialized tabs like GRPO and RLHF also integrate external rollout management and reward server interactions.

For detailed documentation on background task launching, runtime monitoring routines, TensorBoard plotting integration, and GRPO/RLHF rollout management, see [UI Task Execution and Runtime](#8.2).

**Sources:** [swift/ui/llm_train/runtime.py:26-254](), [swift/ui/llm_infer/runtime.py:20-93](), [swift/ui/llm_infer/llm_infer.py:158-160]()

---

# Page: UI Framework and Components

# UI Framework and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/ui/app.py](swift/ui/app.py)
- [swift/ui/base.py](swift/ui/base.py)
- [swift/ui/llm_eval/llm_eval.py](swift/ui/llm_eval/llm_eval.py)
- [swift/ui/llm_eval/model.py](swift/ui/llm_eval/model.py)
- [swift/ui/llm_eval/runtime.py](swift/ui/llm_eval/runtime.py)
- [swift/ui/llm_export/export.py](swift/ui/llm_export/export.py)
- [swift/ui/llm_export/llm_export.py](swift/ui/llm_export/llm_export.py)
- [swift/ui/llm_export/model.py](swift/ui/llm_export/model.py)
- [swift/ui/llm_export/runtime.py](swift/ui/llm_export/runtime.py)
- [swift/ui/llm_grpo/external_rollout.py](swift/ui/llm_grpo/external_rollout.py)
- [swift/ui/llm_grpo/external_runtime.py](swift/ui/llm_grpo/external_runtime.py)
- [swift/ui/llm_infer/llm_infer.py](swift/ui/llm_infer/llm_infer.py)
- [swift/ui/llm_infer/model.py](swift/ui/llm_infer/model.py)
- [swift/ui/llm_infer/runtime.py](swift/ui/llm_infer/runtime.py)
- [swift/ui/llm_sample/llm_sample.py](swift/ui/llm_sample/llm_sample.py)
- [swift/ui/llm_train/advanced.py](swift/ui/llm_train/advanced.py)
- [swift/ui/llm_train/dataset.py](swift/ui/llm_train/dataset.py)
- [swift/ui/llm_train/hyper.py](swift/ui/llm_train/hyper.py)
- [swift/ui/llm_train/llm_train.py](swift/ui/llm_train/llm_train.py)
- [swift/ui/llm_train/lora.py](swift/ui/llm_train/lora.py)
- [swift/ui/llm_train/model.py](swift/ui/llm_train/model.py)
- [swift/ui/llm_train/quantization.py](swift/ui/llm_train/quantization.py)
- [swift/ui/llm_train/runtime.py](swift/ui/llm_train/runtime.py)
- [swift/ui/llm_train/save.py](swift/ui/llm_train/save.py)
- [swift/ui/llm_train/self_cog.py](swift/ui/llm_train/self_cog.py)

</details>



## Purpose and Scope
This document details the architecture of the `ms-swift` Web UI framework located under `swift/ui/`. It covers the core `BaseUI` abstraction, the decorator-based auto-wiring and dynamic element generation from argument dataclasses, the internalization/i18n localization pipeline, hierarchical `sub_ui` composition, and the specialized parameter panels (model, dataset, lora, hyper, advanced, quantization, save) that power training, inference, export, evaluation, and sampling tabs.

---

## 1. The `BaseUI` Architecture and Composition Model

The Web UI is structured around a modular component pattern where every tab or sub-panel inherits from `BaseUI` (`[swift/ui/base.py:94-187]()`). The top-level application entry point is `SwiftWebUI`, which inherits from `SwiftPipeline` (`[swift/ui/app.py:59-130]`). `SwiftWebUI` instantiates the Gradio application container (`gr.Blocks`), registers top-level group tabs such as `LLMTrain`, `LLMRLHF`, `LLMGRPO`, `LLMInfer`, `LLMExport`, `LLMEval`, and `LLMSample`, and orchestrates concurrent queues and lifecycle binding.

Hierarchical composition is achieved via the `sub_ui` class attribute. For instance, `LLMTrain` declares sub-components including `Model`, `Dataset`, `Runtime`, `Save`, `Optimizer`, `Task`, `Tuner`, `Hyper`, `Quantization`, `SelfCog`, `Advanced`, and `ReportTo` (`[swift/ui/llm_train/llm_train.py:36-52]()`). When `BaseUI.build_ui()` is called, it manages global builder states to recursively construct sub-components and accumulate element references into `element_dict`.

```mermaid
graph TD
    A["SwiftWebUI (swift/ui/app.py)"] --> B["gr.Blocks (Gradio App)"]
    B --> C["LLMTrain (swift/ui/llm_train/llm_train.py)"]
    B --> D["LLMInfer (swift/ui/llm_infer/llm_infer.py)"]
    B --> E["LLMExport (swift/ui/llm_export/llm_export.py)"]
    C --> F["BaseUI.build_ui (swift/ui/base.py)"]
    F --> G["Model (swift/ui/llm_train/model.py)"]
    F --> H["Dataset (swift/ui/llm_train/dataset.py)"]
    F --> I["Runtime (swift/ui/llm_train/runtime.py)"]
    F --> J["Save (swift/ui/llm_train/save.py)"]
```
*Sources: [swift/ui/app.py:59-130](), [swift/ui/base.py:120-135](), [swift/ui/llm_train/llm_train.py:36-52]()*

---

## 2. Dynamic Element Generation and Dataclass Binding

A key design pattern in `ms-swift` UI is bridging argument dataclasses (`BaseArguments` and its subclasses like `InferArguments`, `ExportArguments`, `EvalArguments`, `RLHFArguments`) directly to Gradio UI controls without manual boilerplate wiring.

This is implemented via the `update_data` decorator in `swift/ui/base.py` (`[swift/ui/base.py:33-78]()`). It monkey-patches the initialization methods of core Gradio components (`Textbox`, `Dropdown`, `Checkbox`, `Slider`, `TabItem`, `Accordion`, `Button`, `File`, `Image`, `Video`, `Audio`). When a component is initialized with an `elem_id`, `update_data`:
1. Queries choices and default values from the active argument dataclass via `base_builder.choice(elem_id)` and `base_builder.default(elem_id)` (`[swift/ui/base.py:41-53]()`).
2. Injects internationalized labels, tips, and info texts from `builder.locale(elem_id, builder.lang)` (`[swift/ui/base.py:56-63]()`).
3. Appends the argument name to the label (`[swift/ui/base.py:66-68]`).
4. Registers the component instance into `builder.element_dict[elem_id]` (`[swift/ui/base.py:75]()`).

```mermaid
graph TD
    A["Argument Dataclass (InferArguments/RLHFArguments)"] -->|get_default_value / get_choices| B["BaseUI (swift/ui/base.py)"]
    B -->|update_data decorator| C["Gradio Component Init (Textbox/Dropdown)"]
    C -->|Auto-wires elem_id| D["BaseUI.element_dict"]
    D -->|Valid Elements Map| E["Task Submissions / CLI Generation"]
```
*Sources: [swift/ui/base.py:33-78](), [swift/ui/base.py:94-125]()*

---

## 3. Localization and i18n System

The Web UI supports multilingual execution (`zh` and `en`), configured via the `SWIFT_UI_LANG` environment variable or the `--lang` argument in `WebUIArguments` (`[swift/ui/app.py:64-70]()`).

Each subclass of `BaseUI` defines a `locale_dict` dictionary mapping UI element identifiers to language-specific dictionaries (`zh` and `en`) containing `label`, `info`, and `value` fields. The active language is set across all UI groups during application startup (`[swift/ui/app.py:74-80]()`):

```python
LLMTrain.set_lang(lang)
LLMRLHF.set_lang(lang)
LLMGRPO.set_lang(lang)
LLMInfer.set_lang(lang)
LLMExport.set_lang(lang)
LLMEval.set_lang(lang)
LLMSample.set_lang(lang)
```

When Gradio elements initialize, `update_data` queries `builder.locale(elem_id, builder.lang)` to populate dynamic text attributes (`[swift/ui/base.py:55-63]()`).

Sources: `[swift/ui/app.py:59-80]()`, `[swift/ui/base.py:55-78]()`, `[swift/ui/llm_train/llm_train.py:54-229]()`

---

## 4. Tab Composition and Parameter Panels

Each tab group encapsulates specific pipelines (training, inference, export, etc.) and breaks down complex configuration arguments into logical sub-UI parameter panels.

### Model Panel (`Model`)
The model panel handles base model selection, model type resolution, prompt template mapping, system prompts, and training record cache management.
- **Implementation**: Defined in `swift/ui/llm_train/model.py` and `swift/ui/llm_infer/model.py`.
- **Key Elements**: `model` (dropdown with custom values enabled), `model_type` (dropdown of supported model types), `template` (dropdown mapped to `TEMPLATE_MAPPING`), `system` (textbox for system prompt configuration), and `train_record` / `clear_cache` for historical runs (`[swift/ui/llm_train/model.py:93-116]()`, `[swift/ui/llm_infer/model.py:103-122]()`).

### Dataset Panel (`Dataset`)
Configures training and evaluation data sources, tokenization constraints, and batching behavior.
- **Implementation**: Defined in `swift/ui/llm_train/dataset.py`.
- **Key Elements**: `dataset` (multiselect dropdown supporting built-in dataset codes and local paths), `split_dataset_ratio` (slider for validation split), `max_length` (slider up to 32768 tokens), and `padding_free` (checkbox for unpadded batching) (`[swift/ui/llm_train/dataset.py:63-70]()`).

### LoRA and Tuner Panel (`LoRA` / `Tuner`)
Sets parameters specific to Parameter-Efficient Fine-Tuning (PEFT).
- **Implementation**: Defined in `swift/ui/llm_train/lora.py`.
- **Key Elements**: `lora_rank`, `lora_alpha`, `lora_dropout`, `lora_dtype`, `use_rslora`, and `use_dora` (`[swift/ui/llm_train/lora.py:58-68]()`).

### Hyperparameters, Advanced, Quantization, and Save Panels
- **Hyperparameters**: Controls learning rate, weight decay, warmup ratio, batch size, and gradient accumulation.
- **Advanced**: Manages gradient checkpointing, flash attention, Liger kernel integration, and sequence parallelism (`[swift/ui/llm_train/llm_train.py:168-187]()`).
- **Quantization**: Configures quantization method (AWQ, GPTQ, BitsAndBytes 4/8-bit).
- **Save**: Controls saving strategy, evaluation strategy, and logging intervals.

```mermaid
graph TD
    sub0["LLMTrain (swift/ui/llm_train/llm_train.py)"] --> sub1["ModelPanel (swift/ui/llm_train/model.py)"]
    sub0 --> sub2["DatasetPanel (swift/ui/llm_train/dataset.py)"]
    sub0 --> sub3["LoRAPanel (swift/ui/llm_train/lora.py)"]
    sub0 --> sub4["HyperPanel (swift/ui/llm_train/hyper.py)"]
    sub0 --> sub5["AdvancedPanel (swift/ui/llm_train/advanced.py)"]
    sub0 --> sub6["QuantizationPanel (swift/ui/llm_train/quantization.py)"]
    sub0 --> sub7["SavePanel (swift/ui/llm_train/save.py)"]
    sub0 --> sub8["RuntimePanel (swift/ui/llm_train/runtime.py)"]
```
*Sources: [swift/ui/llm_train/llm_train.py:36-52](), [swift/ui/llm_train/model.py:93-116](), [swift/ui/llm_train/dataset.py:63-70](), [swift/ui/llm_train/lora.py:58-68]()*

---

# Page: UI Task Execution and Runtime

# UI Task Execution and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/arguments/base_args/base_args.py](swift/arguments/base_args/base_args.py)
- [swift/ui/app.py](swift/ui/app.py)
- [swift/ui/base.py](swift/ui/base.py)
- [swift/ui/llm_eval/llm_eval.py](swift/ui/llm_eval/llm_eval.py)
- [swift/ui/llm_export/llm_export.py](swift/ui/llm_export/llm_export.py)
- [swift/ui/llm_grpo/__init__.py](swift/ui/llm_grpo/__init__.py)
- [swift/ui/llm_grpo/external_rollout.py](swift/ui/llm_grpo/external_rollout.py)
- [swift/ui/llm_grpo/external_runtime.py](swift/ui/llm_grpo/external_runtime.py)
- [swift/ui/llm_grpo/grpo_advanced.py](swift/ui/llm_grpo/grpo_advanced.py)
- [swift/ui/llm_grpo/llm_grpo.py](swift/ui/llm_grpo/llm_grpo.py)
- [swift/ui/llm_grpo/model.py](swift/ui/llm_grpo/model.py)
- [swift/ui/llm_grpo/reward.py](swift/ui/llm_grpo/reward.py)
- [swift/ui/llm_grpo/rollout.py](swift/ui/llm_grpo/rollout.py)
- [swift/ui/llm_grpo/runtime.py](swift/ui/llm_grpo/runtime.py)
- [swift/ui/llm_infer/llm_infer.py](swift/ui/llm_infer/llm_infer.py)
- [swift/ui/llm_infer/model.py](swift/ui/llm_infer/model.py)
- [swift/ui/llm_infer/runtime.py](swift/ui/llm_infer/runtime.py)
- [swift/ui/llm_rlhf/llm_rlhf.py](swift/ui/llm_rlhf/llm_rlhf.py)
- [swift/ui/llm_rlhf/rlhf.py](swift/ui/llm_rlhf/rlhf.py)
- [swift/ui/llm_rlhf/runtime.py](swift/ui/llm_rlhf/runtime.py)
- [swift/ui/llm_sample/llm_sample.py](swift/ui/llm_sample/llm_sample.py)
- [swift/ui/llm_train/dataset.py](swift/ui/llm_train/dataset.py)
- [swift/ui/llm_train/llm_train.py](swift/ui/llm_train/llm_train.py)
- [swift/ui/llm_train/lora.py](swift/ui/llm_train/lora.py)
- [swift/ui/llm_train/model.py](swift/ui/llm_train/model.py)
- [swift/ui/llm_train/runtime.py](swift/ui/llm_train/runtime.py)
- [swift/ui/llm_train/utils.py](swift/ui/llm_train/utils.py)
- [swift/utils/constants.py](swift/utils/constants.py)

</details>



## Purpose and Scope

This page documents the task execution pipeline, background process management, and runtime monitoring mechanisms within the `ms-swift` Web UI (`swift/ui`). It details how Gradio web components translate user configurations into command-line arguments, spawn detached background processes via `Popen`, monitor active jobs using `psutil`, tail execution logs, stream TensorBoard metrics, and handle specialized reinforcement learning (RLHF/GRPO) runtime and rollout tasks.

---

## UI Task Launching and Subprocess Management

When a user configures a task (such as SFT training, inference deployment, model export, or evaluation) in the Gradio interface and clicks the submit button (e.g., `🚀 Begin`), the application aggregates the widget states, builds corresponding arguments, and invokes a background execution helper (`run_command_in_background_with_popen`) defined in `swift/ui/llm_train/utils.py` and utilized across UI modules [swift/ui/llm_train/llm_train.py:31-32](), [swift/ui/llm_infer/llm_infer.py:19](), [swift/ui/llm_export/llm_export.py:16]().

The execution flow constructs standard `swift` command-line lists (e.g., `swift sft`, `swift deploy`, `swift export`, `swift eval`), injects selected GPU environment variables (`CUDA_VISIBLE_DEVICES` or `ASCEND_VISIBLE_DEVICES`), and spawns a subprocess using Python's `subprocess.Popen`.

### Task Execution Architecture

```mermaid
graph TD
    UI[("Gradio UI Elements\n(swift/ui/llm_train/llm_train.py)")] -->|Collects values| Args["Argument Dataclasses\n(BaseArguments / SftArguments)"]
    Args -->|Builds CLI command| Cmd["Command List\n(swift sft --model ...)"]
    Cmd -->|Invokes| PopenFunc["run_command_in_background_with_popen\n(swift/ui/llm_train/utils.py)"]
    PopenFunc -->|Spawns process| Subprocess["subprocess.Popen\n(OS Background Process)"]
    Subprocess -->|Writes output| LogFile["Run Log File\n(run.log / args.json)"]
```

*Sources: [swift/ui/llm_train/llm_train.py:1-32](), [swift/ui/llm_infer/llm_infer.py:15-22]()*, [swift/ui/llm_export/llm_export.py:13-20]()*

---

## Runtime Module and Process Lifecycle

The `Runtime` class—implemented separately for training (`swift/ui/llm_train/runtime.py`), inference (`swift/ui/llm_infer/runtime.py`), evaluation, and export—provides the accordion UI panel responsible for tracking running tasks, tailing logs, refreshing task lists, and terminating background jobs.

### Key Runtime Operations

1. **Task Discovery (`refresh_tasks`)**: Scans active operating system processes using `psutil` to locate running `swift` command instances and match their output directories and process IDs (`pid`).
2. **Process Validation (`_is_known_task`)**: Validates whether a running task string corresponds to an active server-side process via `psutil.Process(pid_int)`, checking command-line signatures (`swift`, `deploy`, `sft`, etc.). If the process has already exited, it falls back to inspecting artifact directories for `args.json`, `run.log`, or `logging` files [swift/ui/llm_infer/runtime.py:125-157]().
3. **Log Tailing (`update_log` and `wait`)**: Reads incremental updates from the task's designated log file using a buffered file reader loop, updating the Gradio `Textbox` component in real-time [swift/ui/llm_infer/runtime.py:169-200]().
4. **Task Termination (`kill_task`)**: Terminates the background process tree associated with the selected task UID or PID.

### Runtime Monitoring Data Flow

```mermaid
graph TD
    User["User Interface\n(Runtime Accordion)"] -->|Clicks 'Show running status'| UpdateLog["Runtime.update_log\n(swift/ui/llm_infer/runtime.py)"]
    UpdateLog -->|Initiates poll loop| WaitFn["Runtime.wait\n(swift/ui/llm_infer/runtime.py)"]
    WaitFn -->|Validates process| IsKnown["Runtime._is_known_task\n(psutil / artifact check)"]
    IsKnown -->|Active PID| FileRead["Open & Read run.log\n(Incremental file seek)"]
    FileRead -->|Streams lines| LogBox["Gradio Textbox\n(elem_id='log')"]
    User -->|Clicks 'Kill running task'| KillTask["Runtime.kill_task\n(Terminate Process Tree)"]
```

*Sources: [swift/ui/llm_train/runtime.py:26-38](), [swift/ui/llm_infer/runtime.py:20-194]()*, [swift/ui/llm_export/llm_export.py:19-25]()*

---

## TensorBoard Integration and Plotting

For training workflows (`LLMTrain`), the `Runtime` module integrates TensorBoard event file parsers to render inline training metrics directly within the Gradio interface without requiring an external TensorBoard browser tab.

### Plot Configurations
`Runtime` defines preset metric plot configurations tailored to different optimization objectives:
* **SFT Plots (`sft_plot`)**: Tracks `train/loss`, `train/acc`, `train/learning_rate`, `eval/loss`, and `eval/acc` with smoothing factors [swift/ui/llm_train/runtime.py:40-61]().
* **DPO Plots (`dpo_plot`)**: Tracks `train/loss`, `train/rewards/accuracies`, `train/rewards/margins`, `train/logps/chosen`, and `train/logps/rejected` [swift/ui/llm_train/runtime.py:63-84]().
* **KTO Plots (`kto_plot`)**: Tracks `kl`, `rewards/chosen_sum`, `logps/chosen_sum`, `rewards/rejected_sum`, and `logps/rejected_sum` [swift/ui/llm_train/runtime.py:86-107]().
* **ORPO Plots (`orpo_plot`)**: Tracks `train/loss`, `train/rewards/accuracies`, `train/rewards/margins`, `train/rewards/chosen`, and `train/log_odds_ratio` [swift/ui/llm_train/runtime.py:109-130]().
* **GRPO Plots (`grpo_plot`)**: Tracks `train/loss`, `train/reward`, `train/learning_rate`, `train/completions/mean_length`, and `train/kl` [swift/ui/llm_train/runtime.py:132-153]().

These metrics are read using utility functions (`read_tensorboard_file` and `tensorboard_smoothing`) from `swift.utils` and rendered using Matplotlib/Gradio plot components [swift/ui/llm_train/runtime.py:19]().

*Sources: [swift/ui/llm_train/runtime.py:19-153]()*

---

## GRPO, RLHF Tabs, and External Rollout Management

Advanced alignment tabs such as `LLMGRPO` (`swift/ui/llm_grpo/llm_grpo.py`) and `LLMRLHF` (`swift/ui/llm_rlhf/llm_rlhf.py`) extend the base execution framework to manage complex distributed reinforcement learning loops, asynchronous reward models, and external rollout servers.

### Rollout and External Runtime Architecture
* **External Rollout Management**: Handled via modules like `swift/ui/llm_grpo/external_rollout.py` and `swift/ui/llm_grpo/external_runtime.py`, allowing the UI to spin up vLLM inference engines (`swift rollout`) separately from the trainer process.
* **Colocate vs. Async Modes**: The UI parameter panels pass arguments governing whether vLLM rollout workers share GPU memory with the trainer process or run as standalone microservices communicating over HTTP/gRPC.
* **Reward Plugin Configuration**: The `LLMGRPO` and `LLMRLHF` tabs interface with `swift/ui/llm_grpo/reward.py` to configure reward function plugins (math accuracy, format checking, rule-based verification) injected into the training loop via `--external_plugins`.

*Sources: [swift/ui/app.py:17-21](), [swift/ui/llm_train/llm_train.py:28-29]()*

---

# Page: Evaluation, Testing, and CI

# Evaluation, Testing, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/ci_container_test.sh](.dev_scripts/ci_container_test.sh)
- [.dev_scripts/dockerci.sh](.dev_scripts/dockerci.sh)
- [.dev_scripts/dockerci_npu.sh](.dev_scripts/dockerci_npu.sh)
- [.github/workflows/citest.yaml](.github/workflows/citest.yaml)
- [.github/workflows/citest_npu.yaml](.github/workflows/citest_npu.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/source_en/Instruction/Evaluation.md](docs/source_en/Instruction/Evaluation.md)
- [requirements/npu.txt](requirements/npu.txt)
- [tests/run.py](tests/run.py)
- [tests/run_config.yaml](tests/run_config.yaml)

</details>



This page provides an overview of the quality assurance framework in `ms-swift`, covering standardized model evaluation via **EvalScope** integration, the comprehensive test suite (`tests/`), and automated continuous integration (CI) pipelines across GPU and NPU environments.

## Quality Assurance Architecture

The quality assurance subsystem in `ms-swift` spans three primary pillars: evaluation of model capabilities across standard and custom benchmarks, unit/integration testing of internal modules, and containerized CI validation.

```mermaid
graph TB
    subgraph "Evaluation_Subsystem"
        EvalCLI["swift eval"] --> EvalArgs["EvalArguments"]
        EvalArgs --> EvalScope["EvalScope Backends<br/>(Native / OpenCompass / VLMEvalKit)"]
    end

    subgraph "Testing_Subsystem"
        TestScript["tests/run.py"] --> RunConfig["tests/run_config.yaml"]
        RunConfig --> TestSuites["Test Directories<br/>(general / train / infer / deploy)"]
    end

    subgraph "CI_Pipelines"
        GH["GitHub Actions<br/>(.github/workflows/citest.yaml)"] --> DockerCI[".dev_scripts/dockerci.sh"]
        GH_NPU["GitHub Actions NPU<br/>(.github/workflows/citest_npu.yaml)"] --> DockerNPU[".dev_scripts/dockerci_npu.sh"]
        DockerCI --> ContainerTest[".dev_scripts/ci_container_test.sh"]
    end
```

Sources: [docs/source_en/Instruction/Evaluation.md:7-13](), [tests/run.py:102-114](), [.github/workflows/citest.yaml:40-77](), [.github/workflows/citest_npu.yaml:39-98]()

---

## Evaluation System

The evaluation subsystem provides a unified interface for assessing model performance on standard benchmarks and custom datasets. Powered by the **EvalScope** framework, it supports text-based models, multimodal Large Language Models (MLLMs), and models served via OpenAI-compatible endpoints [docs/source_en/Instruction/Evaluation.md:7-13]().

### Evaluation Backends & Arguments
`ms-swift` dispatches evaluation tasks through three backends selected via `--eval_backend` [docs/source_en/Instruction/Evaluation.md:84-84]():
1. **Native**: Default text evaluation backend supporting result visualization and custom datasets [docs/source_en/Instruction/Evaluation.md:15-18]().
2. **OpenCompass**: Advanced NLP benchmark suite for comprehensive LLM assessment [docs/source_en/Instruction/Evaluation.md:25-27]().
3. **VLMEvalKit**: Dedicated multimodal evaluation backend for MLLMs [docs/source_en/Instruction/Evaluation.md:36-38]().

Key configuration arguments managed by `EvalArguments` include `eval_limit`, `eval_generation_config`, `judge_model_args`, and `eval_url` for URL-based API evaluation [docs/source_en/Instruction/Evaluation.md:79-102](). Additionally, evaluation can be executed inline during Supervised Fine-Tuning (SFT) by enabling `--eval_use_evalscope` [docs/source_en/Instruction/Evaluation.md:133-143]().

For detailed instructions on evaluation parameters, custom datasets, and result reporting, see [Evaluation System](#9.1).

Sources: [docs/source_en/Instruction/Evaluation.md:1-152](), [tests/eval/test_eval.py:8-58]()

---

## Test Suite and CI Pipelines

The `tests/` directory houses the test suite for validating core modules, training loops, inference engines, deployment servers, and template Jinja alignments.

### Test Orchestration and CI Workflows
* **Test Suite Execution**: Test runner script `tests/run.py` coordinates test collection and execution across modules using configuration parameters defined in `tests/run_config.yaml` [tests/run.py:102-125](), [tests/run_config.yaml:1-8]().
* **GitHub Actions & Docker CI**: Workflows such as `.github/workflows/citest.yaml` and `.github/workflows/citest_npu.yaml` trigger containerized test scripts (`.dev_scripts/dockerci.sh` and `.dev_scripts/dockerci_npu.sh`) to execute test cases under isolated hardware environments [-.github/workflows/citest.yaml:40-78](), [.github/workflows/citest_npu.yaml:39-98](), [.dev_scripts/dockerci.sh:11-80]().
* **NPU Runtime Verification**: Ascend NPU CI environments are initialized and verified via `.dev_scripts/ci_container_test.sh`, which enforces pip constraint management and runtime checks [.dev_scripts/ci_container_test.sh:1-100]().

For detailed documentation on the `tests/` directory layout, runner configurations, and CI pipelines, see [Test Suite and CI Pipelines](#9.2).

Sources: [tests/run.py:1-125](), [tests/run_config.yaml:1-8](), [.github/workflows/citest.yaml:40-77](), [.github/workflows/citest_npu.yaml:39-98](), [.dev_scripts/ci_container_test.sh:1-100]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source_en/Instruction/Evaluation.md](docs/source_en/Instruction/Evaluation.md)
- [swift/metrics/acc.py](swift/metrics/acc.py)
- [tests/utils/test_acc_metrics.py](tests/utils/test_acc_metrics.py)

</details>



The evaluation system in ms-swift provides standardized evaluation metrics and validation workflows for both raw models and fine-tuned checkpoints. It integrates the EvalScope evaluation framework from the Magic Tower community to support multi-backend execution, standard and custom datasets, and mid-training evaluation.

Sources: [docs/source_en/Instruction/Evaluation.md:1-10]()

---

## 1. Evaluation Backhends and Architecture

ms-swift delegates evaluation tasks to specialized backends through a unified configuration interface. Three primary evaluation backends are supported:

1. **Native (Default):** Primarily handles pure text evaluation and supports result visualization. Supports datasets such as `'arc'`, `'bbh'`, `'ceval'`, `'cmmlu'`, `'competition_math'`, `'general_qa'`, `'gpqa'`, `'gsm8k'`, `'hellaswag'`, `'humaneval'`, `'ifeval'`, `'iquiz'`, `'mmlu'`, `'mmlu_pro'`, `'race'`, `'trivia_qa'`, and `'truthful_qa'` [docs/source_en/Instruction/Evaluation.md:15-23]().
2. **OpenCompass:** Focused on comprehensive text evaluation, though it currently does not support native visualization of results within the SWIFT wrapper. Supports a wide range of benchmarks including `'obqa'`, `'cmb'`, `'ceval'`, `'gsm8k'`, `'mmlu'`, and `'humaneval'` [docs/source_en/Instruction/Evaluation.md:25-34]().
3. **VLMEvalKit:** Dedicated to multimodal model evaluation (vision-language benchmarks). Supports datasets such as `'MME'`, `'POPE'`, `'MMBench'`, `'SeedBench2'`, `'MathVista_MINI'`, `'LLaVABench'`, and `'Video-MME'` [docs/source_en/Instruction/Evaluation.md:36-51]().

```mermaid
graph TD
    UserCommand["UserCLI: swift eval"] --> EvalDispatcher["CLI Dispatcher: swift/cli/main.py"]
    EvalDispatcher --> SwiftEval["Eval Module: swift eval command"]
    
    subgraph "Natural Language Space to Code Entity Space"
        SwiftEval --> BackendRouter{"Backend Selector: eval_backend"}
        BackendRouter -->|"Native"| NativeEval["EvalScope Native Backend"]
        BackendRouter -->|"OpenCompass"| OC Eval["OpenCompass Integration"]
        BackendRouter -->|"VLMEvalKit"| VLM Eval["VLMEvalKit Integration"]
    end
    
    NativeEval --> ResultViz["Result Visualization & Metrics"]
```
*Figure 1: Evaluation backend routing architecture.*

Sources: [docs/source_en/Instruction/Evaluation.md:11-51]()

---

## 2. CLI Evaluation Command and Arguments

Evaluation can be executed independently via the command line interface using `swift eval`. The framework supports pure text evaluation, multimodal evaluation, URL evaluation, and custom datasets [docs/source_en/Instruction/Evaluation.md:67-69]().

### Basic and Complex Execution Examples

```shell
CUDA_VISIBLE_DEVICES=0 \
swift eval \
    --model Qwen/Qwen2.5-0.5B-Instruct \
    --eval_backend Native \
    --infer_backend transformers \
    --eval_limit 10 \
    --eval_dataset gsm8k
```
[docs/source_en/Instruction/Evaluation.md:73-81]()

For advanced validation scenarios requiring specific dataset configurations, generation constraints, or debugging flags:

```shell
CUDA_VISIBLE_DEVICES=0 \
swift eval \
    --model Qwen/Qwen2.5-0.5B-Instruct \
    --eval_backend Native \
    --infer_backend transformers \
    --eval_limit 10 \
    --eval_dataset gsm8k \
    --eval_dataset_args '{"gsm8k": {"few_shot_num": 0, "filters": {"remove_until": "</think>"}}}' \
    --eval_generation_config '{"max_tokens": 512, "temperature": 0}' \
    --extra_eval_args '{"ignore_errors": true, "debug": true}'
```
[docs/source_en/Instruction/Evaluation.md:91-102]()

Key argument definitions:
* `--model`: Specifies a local model path or a ModelScope model ID [docs/source_en/Instruction/Evaluation.md:83]()
* `--eval_backend`: Selects the engine (`Native`, `OpenCompass`, or `VLMEvalKit`) [docs/source_en/Instruction/Evaluation.md:84]()
* `--infer_backend`: Inference engine (`transformers`, `vllm`, `sglang`, `lmdeploy`) [docs/source_en/Instruction/Evaluation.md:85]()
* `--eval_limit`: Limits sample size per evaluation dataset for rapid debugging [docs/source_en/Instruction/Evaluation.md:86]()
* `--eval_dataset`: Target evaluation datasets separated by spaces [docs/source_en/Instruction/Evaluation.md:87]()

Sources: [docs/source_en/Instruction/Evaluation.md:67-105]()

---

## 3. Evaluation During Training

ms-swift allows model performance tracking during fine-tuning by invoking EvalScope within the training loop [docs/source_en/Instruction/Evaluation.md:106-108]().

```shell
CUDA_VISIBLE_DEVICES=0 \
swift sft \
  --model "Qwen/Qwen2.5-0.5B-Instruct" \
  --tuner_type "lora" \
  --dataset "AI-ModelScope/alpaca-gpt4-data-zh#100" \
  --torch_dtype "bfloat16" \
  --num_train_epochs "1" \
  --per_device_train_batch_size "1" \
  --learning_rate "1e-4" \
  --lora_rank "8" \
  --lora_alpha "32" \
  --target_modules "all-linear" \
  --gradient_accumulation_steps "16" \
  --save_steps "50" \
  --save_total_limit "5" \
  --logging_steps "5" \
  --max_length "2048" \
  --eval_strategy "steps" \
  --eval_steps "5" \
  --per_device_eval_batch_size "5" \
  --eval_use_evalscope \
  --eval_dataset "gsm8k" \
  --eval_dataset_args '{"gsm8k": {"few_shot_num": 0}}' \
  --eval_limit "10"
```
[docs/source_en/Instruction/Evaluation.md:112-137]()

```mermaid
graph TD
    TrainingLoop["Seq2SeqTrainer Loop: swift sft"] --> CheckpointTrigger{"Eval Step Reached?"}
    
    subgraph "Natural Language Space to Code Entity Space"
        CheckpointTrigger -->|"Yes"| EvalUseCheck["Check --eval_use_evalscope"]
        EvalUseCheck --> EvalScopeBridge["EvalScope Callback / Runner"]
        EvalScopeBridge --> DatasetLoader["Eval Dataset Loader: eval_dataset"]
        DatasetLoader --> ModelGeneration["Model Inference Generation"]
        ModelGeneration --> MetricCompute["Compute Evaluation Metrics"]
    end
    
    MetricCompute --> TrainingLogs["Log Metrics to TensorBoard / Console"]
```
*Figure 2: Mid-training evaluation execution flow.*

Sources: [docs/source_en/Instruction/Evaluation.md:106-147]()

---

## 4. Internal Metrics and Accuracy Computation

Aside from external EvalScope benchmarks, ms-swift implements native trainer metrics for computing token-level and sequence-level accuracy (`AccMetrics` and `compute_acc`) [swift/metrics/acc.py:10-69]().

### Accuracy Computation Functions

The `compute_acc` function handles standard batch tensors as well as packed sequences (`padding_free`) using cumulative sequence lengths (`cu_seqlens`) [swift/metrics/acc.py:10-50]().

```python
def compute_acc(preds,
                labels,
                *,
                acc_strategy: Literal['token', 'seq'] = 'token',
                is_encoder_decoder: bool = False,
                cu_seqlens=None) -> Dict[str, List[float]]:
    ...
```
[swift/metrics/acc.py:10-15]()

The `AccMetrics` class integrates directly with Hugging Face's `EvalPrediction` interface:

```python
class AccMetrics(EvalMetrics):

    def compute_metrics(self, eval_prediction: EvalPrediction) -> Dict[str, float]:
        metric = compute_acc(
            eval_prediction.predictions,
            eval_prediction.label_ids,
            acc_strategy=self.args.acc_strategy,
            is_encoder_decoder=self.trainer.is_encoder_decoder)
        if len(metric) == 0:
            return {}
        return {k: sum(v) / len(v) for k, v in metric.items()}

    def preprocess_logits_for_metrics(self, logits: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
        if isinstance(logits, (list, tuple)):
            logits = logits[0]
        preds = logits.argmax(dim=-1)
        return preds
```
[swift/metrics/acc.py:53-69]()

Unit tests for accuracy metrics validate correct masking of ignored prompt tokens (`-100`) across standard and packed batches:

```python
class TestComputeAcc(unittest.TestCase):

    def test_padding_free_seq_acc_skips_ignored_labels(self):
        metrics = compute_acc(PACKED_PREDS, PACKED_LABELS, acc_strategy='seq', cu_seqlens=CU_SEQLENS)
        self.assertEqual([bool(acc) for acc in metrics['seq_acc']], [True, False])
    ...
```
[tests/utils/test_acc_metrics.py:27-33]()

Sources: [swift/metrics/acc.py:1-69](), [tests/utils/test_acc_metrics.py:1-58]()

---

## 5. Custom Datasets and Result Reporting

The evaluation system supports two built-in custom dataset structures:
1. **Multiple-Choice Questions (MCQ)**
2. **Question-and-Answer (QA)**

Results are logged automatically and can be serialized or visualized when using the Native backend [docs/source_en/Instruction/Evaluation.md:15-23]().

Sources: [docs/source_en/Instruction/Evaluation.md:150-152]()

---

# Page: Test Suite and CI Pipelines

# Test Suite and CI Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/ci_container_test.sh](.dev_scripts/ci_container_test.sh)
- [.dev_scripts/dockerci.sh](.dev_scripts/dockerci.sh)
- [.dev_scripts/dockerci_npu.sh](.dev_scripts/dockerci_npu.sh)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/citest.yaml](.github/workflows/citest.yaml)
- [.github/workflows/citest_npu.yaml](.github/workflows/citest_npu.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_CN.md](CONTRIBUTING_CN.md)
- [MANIFEST.in](MANIFEST.in)
- [requirements/npu.txt](requirements/npu.txt)
- [setup.py](setup.py)
- [tests/llm/test_run.py](tests/llm/test_run.py)
- [tests/llm/test_template.py](tests/llm/test_template.py)
- [tests/run.py](tests/run.py)
- [tests/run_config.yaml](tests/run_config.yaml)
- [tests/train/test_sft.py](tests/train/test_sft.py)

</details>



The testing and continuous integration (CI) subsystem in `ms-swift` provides rigorous quality assurance across multiple dimensions: model training pipelines, inference engines, deployment APIs, template alignment against Hugging Face Jinja chat templates, sequence parallelism, and hardware-specific backends including NVIDIA GPUs and Ascend NPUs. 

This page details the organization of the `tests/` directory, the custom test orchestration engine (`tests/run.py`), alignment validation suites, and containerized CI workflows (`.dev_scripts/dockerci.sh` and GitHub Actions).

---

## 1. Test Suite Layout (`tests/`)

The `tests/` directory is structured by functional subsystem. Each subdirectory isolates a distinct domain of the `ms-swift` ecosystem:

*   **`tests/general/`**: General framework sanity checks, argument parsing, and basic utility unit tests.
*   **`tests/train/`**: Training pipeline validation, covering Supervised Fine-Tuning (`swift sft`), PEFT configurations (LoRA, Unsloth, full fine-tuning), and distributed backends (DDP, DeepSpeed ZeRO-3) [tests/train/test_sft.py:1-102]().
*   **`tests/megatron/`**: Megatron-SWIFT large-scale training integration tests (parallelism strategies, bridge weight mapping).
*   **`tests/infer/`**: Inference backend correctness tests across `TransformersEngine`, `vLLM`, `SGLang`, and `LMDeploy`.
*   **`tests/deploy/`**: OpenAI-compatible REST server deployment and multi-adapter serving verification.
*   **`tests/test_align/`**: Alignment and tokenization validation tests, checking sequence encoding, loss masking, and chat templates.
*   **`tests/sequence_parallel/`**: Sequence parallelism modules (Ulysses and ring attention across CUDA and NPU).
*   **`tests/utils/`**: Utility helper functions, hub downloading, and device management test cases.

```mermaid
graph TD
    Root["tests/"] --> General["tests/general/"]
    Root --> Train["tests/train/\n(e.g., test_sft.py)"]
    Root --> Megatron["tests/megatron/"]
    Root --> Infer["tests/infer/"]
    Root --> Deploy["tests/deploy/"]
    Root --> Align["tests/test_align/"]
    Root --> SP["tests/sequence_parallel/"]
    Root --> Utils["tests/utils/"]

    subgraph "Training Validation"
        Train --> SftTest["test_sft.py\n(test_llm_ddp, test_unsloth, test_mllm_zero3)"]
    end
```
*Sources: [tests/train/test_sft.py:1-102]()*

---

## 2. Test Execution Engine (`tests/run.py` & `run_config.yaml`)

Rather than relying purely on standard `pytest` runners, `ms-swift` implements a customized orchestration script at `tests/run.py`. This script handles parallel test execution, device allocation across multiple GPUs or Ascend NPUs, result aggregation, and integration tagging.

### Key Functions in `tests/run.py`
*   `gather_test_suites_files(test_dir, pattern)`: Discovers test case filenames recursively matching the given pattern [tests/run.py:117-124]().
*   `gather_test_suites_in_files(test_dir, case_file_list, list_tests)`: Builds a `unittest.TestSuite` from the selected case files using `unittest.defaultTestLoader.discover` [tests/run.py:102-114]().
*   `async_run_command_with_popen(cmd, device_id)`: Spawns asynchronous worker subprocesses while assigning isolated device visibility (e.g., setting `ASCEND_RT_VISIBLE_DEVICES` or `CUDA_VISIBLE_DEVICES` per worker index) [tests/run.py:157-166]().
*   `statistics_test_result(df)`: Aggregates success, failure, error, and skipped counts into a final summary and commits model-specific UT results [tests/run.py:58-100]().

### Configuration via `run_config.yaml`
Test suites are parameterized via configuration files such as `tests/run_config.yaml`, which define which model families and tasks are executed under different test tiers (smoke tests vs. comprehensive nightly regressions).

```mermaid
graph TD
    RunPy["tests/run.py\n(cli_main / entry)"] --> Gather["gather_test_suites_files()\nand gather_test_suites_in_files()"]
    Gather --> Config["tests/run_config.yaml"]
    Config --> Suite["unittest.TestSuite"]
    Suite --> Exec["async_run_command_with_popen()\n(GPU/NPU Worker Allocation)"]
    Exec --> Stats["statistics_test_result()\n(DF Aggregation & Reporting)"]
```
*Sources: [tests/run.py:58-166]()*, [tests/run_config.yaml]*

---

## 3. Alignment and Template Verification (`tests/llm/test_template.py`)

A critical requirement of `ms-swift` is maintaining exact compatibility with Hugging Face chat templates and tokenizer outputs. The test suite includes explicit validation cases in `tests/llm/test_template.py` to ensure that custom tokenization, agent tool-calling syntax, and standard Jinja templates produce identical generation behaviors.

### Template Alignment Mechanism
In `tests/llm/test_template.py`, tests such as `TestTemplate.test_template` instantiate a model engine (e.g., `TransformersEngine`) and execute generations twice: once using native `ms-swift` template formatting and once switching `engine.template.template_backend = 'jinja'` [tests/llm/test_template.py:38-48](). The assertions verify that responses remain identical [tests/llm/test_template.py:47]():

```python
    @unittest.skipIf(not torch.cuda.is_available(), reason='GPTQ is only available on GPU')
    @unittest.skipIf(importlib.util.find_spec('gptqmodel') is None, reason='gptqmodel is not installed')
    def test_template(self):
        engine = TransformersEngine('Qwen/Qwen2.5-3B-Instruct-GPTQ-Int4')
        response = _infer_model(engine)
        engine.template.template_backend = 'jinja'
        response2 = _infer_model(engine)
        assert response == response2
```
*Sources: [tests/llm/test_template.py:38-48]()*

Additionally, tool-calling and multi-turn message joining are tested via `test_tool_message_join`, which ensures that observation keywords and action tokens correctly format conversation history [tests/llm/test_template.py:49-108]().

---

## 4. CI Workflows and Container Infrastructure

Continuous integration relies on containerized environments managed by GitHub Actions workflows (`.github/workflows/citest.yaml`, `.github/workflows/citest_npu.yaml`), local Docker orchestration scripts (`.dev_scripts/dockerci.sh`), and container test runners (`.dev_scripts/ci_container_test.sh`).

### Docker CI Pipeline (`.dev_scripts/dockerci.sh`)
The Docker CI script searches for available GPU pairs (e.g., `0,1` and `2,3`), acquires file locks to prevent resource contention (`/tmp/gpu$gpu`), and spawns isolated docker containers (`swift-ci-$idx`) [tests/run.py:58-166](), [.dev_scripts/dockerci.sh:7-55]().

```mermaid
graph TD
    DockerCI[".dev_scripts/dockerci.sh"] --> Lock["Acquire GPU File Lock\n(/tmp/gpu0, /tmp/gpu2)"]
    Lock --> RunDocker["docker run --gpus device=$gpu\n-v $CODE_DIR:/ms-swift"]
    RunDocker --> ContainerTest[".dev_scripts/ci_container_test.sh"]
    ContainerTest --> TestRun["python tests/run.py\n--parallel 2 --run_config tests/run_config.yaml"]
```
*Sources: [.dev_scripts/dockerci.sh:7-80]()*

### Ascend NPU CI Infrastructure (`ci_container_test.sh`)
For Huawei Ascend NPU environments, `.dev_scripts/ci_container_test.sh` establishes strict pip constraint files to prevent CUDA package contamination and validates `torch_npu` runtime matching [.dev_scripts/ci_container_test.sh:1-87]():

```bash
setup_npu_pip_constraints() {
    cat >"$NPU_CONSTRAINT_FILE" <<EOF
torch==$NPU_TORCH_VERSION
torch_npu==$NPU_TORCH_NPU_VERSION
modelscope==$NPU_MODELSCOPE_VERSION
EOF
    if [ "$NPU_PIP_BLOCK_CUDA_DEPS" == "True" ]; then
        cat >>"$NPU_CONSTRAINT_FILE" <<'EOF'
cuda-toolkit<0
nvidia-cublas<0
nvidia-cuda-runtime<0
EOF
    fi
    export PIP_CONSTRAINT="$NPU_CONSTRAINT_FILE"
}
```
*Sources: [.dev_scripts/ci_container_test.sh:14-56]()*

The script checks `torch.npu.is_available()`, reports hardware diagnostics via `npu-smi info`, and proceeds to run the distributed testing suite [.dev_scripts/ci_container_test.sh:102-171]().

---

## Sources
- `tests/llm/test_run.py`
- `setup.py`
- `tests/llm/test_template.py`
- `.dev_scripts/ci_container_test.sh`
- `CONTRIBUTING_CN.md`
- `CONTRIBUTING.md`
- `tests/train/test_sft.py`
- `MANIFEST.in`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `tests/run.py`
- `.dev_scripts/dockerci.sh`
- `.pre-commit-config.yaml`

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Qwen3_8-Best-Practice.md](docs/source/BestPractices/Qwen3_8-Best-Practice.md)
- [docs/source/BestPractices/deepseek-v4.md](docs/source/BestPractices/deepseek-v4.md)
- [docs/source/Instruction/Frequently-asked-questions.md](docs/source/Instruction/Frequently-asked-questions.md)
- [docs/source/Instruction/GRPO/AdvancedResearch/router_replay.md](docs/source/Instruction/GRPO/AdvancedResearch/router_replay.md)
- [docs/source_en/BestPractices/Qwen3_8-Best-Practice.md](docs/source_en/BestPractices/Qwen3_8-Best-Practice.md)
- [docs/source_en/BestPractices/deepseek-v4.md](docs/source_en/BestPractices/deepseek-v4.md)
- [docs/source_en/Instruction/Frequently-asked-questions.md](docs/source_en/Instruction/Frequently-asked-questions.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/router_replay.md](docs/source_en/Instruction/GRPO/AdvancedResearch/router_replay.md)

</details>



This section covers advanced configuration, optimization, extension, and hardware-specific topics that go beyond standard training and inference workflows. As a parent page, it provides a high-level architectural overview of the framework's extension mechanisms, memory management strategies, tuner internals, platform-specific support, and best practices, pointing to dedicated child pages for deep technical details.

## Overview of Advanced Subsystems

The advanced subsystems in `ms-swift` interact through well-defined extension points, plugin loaders, argument classes, and platform patches.

```mermaid
graph TD
    [AdvancedTopics] --> [MemOpt["MemoryOptimizationTechniques (10.1)"]]
    [AdvancedTopics] --> [CustomExt["CustomizationAndExtensionGuide (10.2)"]]
    [AdvancedTopics] --> [TunerInt["TunerFrameworkInternals (10.3)"]]
    [AdvancedTopics] --> [HwSupp["HardwareSpecificSupport (10.4)"]]
    [AdvancedTopics] --> [BestPrac["BestPracticesAndFAQ (10.5)"]]

    subgraph "Core Integration Layers"
    [MemOpt] --> [SwiftMixin["swift/trainers/mixin.py"]]
    [CustomExt] --> [Registries["DATASET_MAPPING / MODEL_MAPPING"]]
    [TunerInt] --> [SwiftModel["swift/tuners/"]]
    [HwSupp] --> [NpuPatch["swift/model/npu_patch/"]]
    end
```
Sources: [swift/trainers/mixin.py:68-152](), [swift/trainers/arguments.py:18-57]()

---

## 10.1. Memory Optimization Techniques

Memory optimization is critical when scaling large language models and multimodal networks to limited hardware. `ms-swift` provides a unified suite of flags and integrated libraries to drastically reduce activation and parameter memory overhead during training and inference.

Techniques covered include gradient checkpointing, `flash_attn`, `liger_kernel`, quantization-aware training (QAT), padding-free training, sequence packing, NEFTune, activation CPU offload, and adapter offloading. These options can be enabled directly via CLI arguments or Python API dataclasses.

For details, see [Memory Optimization Techniques](#10.1).

Sources: [swift/trainers/arguments.py:18-57](), [swift/trainers/mixin.py:68-152]()

---

## 10.2. Customization and Extension Guide

Extending `ms-swift` with custom models, templates, datasets, loss scaling configurations, and custom reward functions is streamlined via registration decorators and plugin hooks. The `--external_plugins` argument dynamically imports custom python modules at startup.

Plugin metadata classes like `ModelMeta`, `TemplateMeta`, and `DatasetMeta` map custom implementations directly into the framework's core registries. Additionally, users can define custom reward functions for reinforcement learning or multi-turn schedulers for complex agent tasks.

For details, see [Customization and Extension Guide](#10.2).

Sources: [swift/trainers/mixin.py:44-55](), [docs/source_en/Instruction/Command-line-parameters.md:19-25]()

---

## 10.3. Tuner Framework Internals

Parameter-Efficient Fine-Tuning (PEFT) in `ms-swift` is managed through the static `Swift` class and the `SwiftModel` wrapper architecture. These modules handle the adapter lifecycle, forward pass hooks, activation mixing, and offloading helpers.

Internally, `SwiftOutput` handles callback integration during adapter updates, while `OffloadHelper` manages memory tiering for large tuners. The framework also supports advanced features like PEFT compatibility layers and `add_weighted_adapter` for combining multiple fine-tuned modules.

For details, see [Tuner Framework Internals](#10.3).

Sources: [swift/trainers/mixin.py:88-124]()

---

## 10.4. Hardware-Specific Support

While `ms-swift` is optimized for NVIDIA CUDA architectures, it provides robust first-class support for alternative hardware accelerators. This includes Huawei Ascend NPUs (via CANN, MindSpeed, vLLM-Ascend, and specialized `npu_patch` modules), AMD ROCm, Moore Threads MUSA, and Metax GPUs.

Specialized modules handle platform-specific quirks, such as FSDP tensor casting constraints and environment bootstrapping for HCCL timeouts on Ascend NPUs. Setup guidelines, hardware limitations, and recommended configuration strategies are documented for each accelerator.

For details, see [Hardware-Specific Support](#10.4).

Sources: [swift/model/npu_patch/env.py:62-70](), [swift/model/npu_patch/fsdp.py:49-55]()

---

## 10.5. Best Practices and FAQ

The best practices and troubleshooting segment synthesizes expert deployment and tuning knowledge from across the codebase. It includes model-specific guides (such as Qwen3, Qwen3-VL, DeepSeek-V4, and Qwen3.5), elastic training configurations, and a comprehensive frequently-asked-questions (FAQ) troubleshooting list addressing common dataset errors, training anomalies, and distributed synchronization issues.

For details, see [Best Practices and FAQ](#10.5).

Sources: [docs/source_en/Instruction/Frequently-asked-questions.md:1-45](), [docs/source_en/BestPractices/deepseek-v4.md:1-20]()

---

# Page: Memory Optimization Techniques

# Memory Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Command-line-parameters.md](docs/source/Instruction/Command-line-parameters.md)
- [docs/source_en/Instruction/Command-line-parameters.md](docs/source_en/Instruction/Command-line-parameters.md)
- [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json](examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json)
- [examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh](examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh)
- [examples/megatron/rlhf/gkd/opsd.sh](examples/megatron/rlhf/gkd/opsd.sh)
- [examples/train/rlhf/opsd/opsd.sh](examples/train/rlhf/opsd/opsd.sh)
- [examples/train/rlhf/opsd/opsd_plugin.py](examples/train/rlhf/opsd/opsd_plugin.py)
- [swift/callbacks/activation_cpu_offload.py](swift/callbacks/activation_cpu_offload.py)
- [swift/dataloader/dispatcher.py](swift/dataloader/dispatcher.py)
- [swift/dataset/packing.py](swift/dataset/packing.py)
- [swift/megatron/trainers/vocab_parallel_utils.py](swift/megatron/trainers/vocab_parallel_utils.py)
- [swift/model/fsdp.py](swift/model/fsdp.py)
- [swift/model/npu_patch/fsdp.py](swift/model/npu_patch/fsdp.py)
- [swift/trainers/arguments.py](swift/trainers/arguments.py)
- [swift/trainers/mixin.py](swift/trainers/mixin.py)
- [swift/utils/transformers_utils.py](swift/utils/transformers_utils.py)
- [tests/general/test_packing_multiprocessing_context.py](tests/general/test_packing_multiprocessing_context.py)
- [tests/megatron/test_vocab_parallel_grad.py](tests/megatron/test_vocab_parallel_grad.py)
- [tests/models/test_qwen4_exp_fsdp.py](tests/models/test_qwen4_exp_fsdp.py)
- [tests/test_align/test_template/test_spark.py](tests/test_align/test_template/test_spark.py)

</details>



This page documents memory optimization strategies and techniques available in `ms-swift` for reducing GPU, NPU, and MPS memory consumption during training and inference. These techniques enable training larger models or using larger batch sizes on limited hardware.

For distributed training parallelism strategies, see [4.4 Distributed Training with Standard Frameworks](). For Megatron-specific memory and parallelism configurations, see [4.5 Megatron-SWIFT Large-Scale Training]().

## Overview

`ms-swift` provides multiple layers of memory optimization:

1. **Device-level memory management** — Manual cache clearing and garbage collection across CUDA, NPU, and MPS (`swift/utils/torch_utils.py`) [swift/utils/torch_utils.py:136-148]().
2. **Gradient checkpointing** — Trading computation for memory by recomputing activations; supports dynamic patching for models without native support (`swift/trainers/utils.py`, `swift/trainers/mixin.py`) [swift/trainers/mixin.py:144](), [swift/trainers/utils.py:59-60]().
3. **Flash Attention** — Fused attention kernel configured via `attn_impl` (`docs/source_en/Instruction/Command-line-parameters.md`) [docs/source_en/Instruction/Command-line-parameters.md:43-45]().
4. **Liger Kernel** — Fused Triton kernels controlled via `use_liger_kernel` (`swift/trainers/arguments.py`) [swift/trainers/arguments.py:56]().
5. **Quantization-aware training** — Load model weights in 4-bit/8-bit (BNB, HQQ) and train with adapters (`swift/tuners/lora_layers.py`) [swift/tuners/lora_layers.py:75-148]().
6. **Padding-free and packing** — Eliminate padding waste or pre-pack multiple short sequences into a single context window (`swift/dataset/packing.py`) [swift/dataset/packing.py:89-152]().
7. **NEFTune noise** — Embedding noise regularization (`docs/source_en/Instruction/Command-line-parameters.md`) [docs/source_en/Instruction/Command-line-parameters.md:260]().
8. **Activation CPU offload** — Offloading saved tensors for backward pass to CPU via hooks (`swift/callbacks/activation_cpu_offload.py`) [swift/callbacks/activation_cpu_offload.py:77-111]().
9. **Adapter offloading** — Keeping inactive LoRA adapters on CPU or meta devices via `OffloadHelper` (`swift/tuners/lora_layers.py`) [swift/tuners/lora_layers.py:41-66]().

---

## Device Memory Management

### Cache Clearing and Garbage Collection

`ms-swift` unifies cache management across CUDA, NPU, and MPS.

```mermaid
graph TB
    subgraph "Execution Space"
        User["User Code / Trainer"] -->|"Explicit cleanup"| gc_collect["gc_collect()"]
    end

    subgraph "swift/utils/torch_utils.py"
        gc_collect --> PythonGC["gc.collect()"]
        gc_collect --> empty_cache["empty_cache()"]
    end

    subgraph "Device-Specific API Space"
        empty_cache -->|"is_torch_cuda_available()"| CUDA["torch.cuda.empty_cache()"]
        empty_cache -->|"is_torch_npu_available()"| NPU["torch.npu.empty_cache()"]
        empty_cache -->|"is_torch_mps_available()"| MPS["torch.mps.empty_cache()"]
    end
```

Sources: `[swift/utils/torch_utils.py:136-148]()`

### Device Detection and Management

| Function | Purpose | File Reference |
| :--- | :--- | :--- |
| `get_device(local_rank)` | Returns device string (`cuda:0`, `npu:0`, `mps:0`, `cpu`) | `[swift/utils/torch_utils.py:79-92]()` |
| `get_current_device()` | Returns current device index or name | `[swift/utils/torch_utils.py:95-104]()` |
| `get_torch_device()` | Returns torch device module (`torch.cuda`, `torch.npu`, etc.) | `[swift/utils/torch_utils.py:107-115]()` |
| `set_device(local_rank)` | Sets active device for current process | `[swift/utils/torch_utils.py:118-124]()` |
| `get_device_count()` | Returns number of available devices | `[swift/utils/torch_utils.py:127-133]()` |

Sources: `[swift/utils/torch_utils.py:79-133]()`

---

## Gradient Checkpointing

Gradient checkpointing reduces memory usage by recomputing activations during the backward pass instead of storing them during the forward pass.

### Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `gradient_checkpointing` | bool | `True` | Enable gradient checkpointing for the main model. |
| `vit_gradient_checkpointing` | Optional[bool] | `None` | Enable gradient checkpointing for ViT components. |
| `gradient_checkpointing_kwargs` | Union[dict, str] | `None` | Additional keyword arguments for `torch.utils.checkpoint.checkpoint`. |

Sources: `[swift/trainers/arguments.py:29-34]()`, `[docs/source_en/Instruction/Command-line-parameters.md:196-198]()`

### Gradient Checkpointing Initialization Flow

```mermaid
graph TB
    subgraph "Configuration Space"
        GradCkpt["TrainArgumentsMixin.gradient_checkpointing"]
        VitGradCkpt["TrainArgumentsMixin.vit_gradient_checkpointing"]
    end

    subgraph "Trainer Initialization (swift/trainers/mixin.py)"
        SwiftMixinInit["SwiftMixin.__init__"] --> FixGC["SwiftMixin._fix_gradient_checkpointing()"]
    end

    subgraph "Dynamic Patching Space (swift/trainers/utils.py)"
        FixGC -->|"model lacks native GC"| DynGC["dynamic_gradient_checkpointing()"]
        DynGC --> FindMod["find_module_list(model)"]
        FindMod --> PatchFwd["_add_gradient_checkpointing()"]
    end

    GradCkpt --> SwiftMixinInit
    VitGradCkpt --> SwiftMixinInit
```

Sources: `[swift/trainers/arguments.py:29-34]()`, `[swift/trainers/mixin.py:144]()`, `[swift/trainers/utils.py:59-60]()`

---

## Flash Attention

Flash Attention reduces peak memory complexity from $O(N^2)$ to $O(N)$ for the attention operation.

**Configuration:** `--attn_impl flash_attention_2` (or `flash_attn` for backward compatibility) [docs/source_en/Instruction/Command-line-parameters.md:43-45]().

| `attn_impl` Value | Effect |
| :--- | :--- |
| `None` | Read from model's `config.json`. |
| `'eager'` | Standard PyTorch attention implementation. |
| `'sdpa'` | PyTorch scaled-dot-product attention (FlashAttention/MemEff via PyTorch). |
| `'flash_attention_2'` / `'flash_attn'` | Official FlashAttention-2 kernels. |

Sources: `[docs/source_en/Instruction/Command-line-parameters.md:43-45]()`

---

## Liger Kernel

Liger Kernel provides Triton-based fused kernels (such as fused linear cross-entropy, RMSNorm, and SwiGLU) that significantly reduce activation memory and accelerate training throughput.

**Configuration:** `--use_liger_kernel true` [swift/trainers/arguments.py:56]()

The `use_liger_kernel` flag is defined in `TrainArgumentsMixin` and validated via `is_liger_available()` [swift/trainers/arguments.py:13]().

Sources: `[swift/trainers/arguments.py:56]()`, `[swift/trainers/arguments.py:13]()`

---

## Quantization-Aware Training

`ms-swift` supports loading and training quantized models using `bitsandbytes` (BNB), `HQQ`, and other backends.

| Parameter | Description |
| :--- | :--- |
| `quant_method` | Quantization backend (`'bnb'`, `'hqq'`, `'eetq'`). |
| `quant_bits` | Bit-width (`4` or `8`). |
| `bnb_4bit_compute_dtype` | Compute dtype during 4-bit training (e.g., `bfloat16`). |

In `swift/tuners/lora_layers.py`, specialized quantized linear layers (`Linear8bitLt`, `Linear4bit`) are instantiated when quantized states are detected.

Sources: `[docs/source_en/Instruction/Command-line-parameters.md:144-157]`, `[swift/tuners/lora_layers.py:75-148]()`

---

## Padding-Free and Packing

* **Padding-Free:** Eliminates padding tokens from batches by flattening sequences and utilizing cumulative sequence lengths (`cu_seqlens`).
* **Packing:** Combines multiple short training samples into a single window up to `max_length`. `PackingDataset` handles multi-process packing using bin-packing algorithms [swift/dataset/packing.py:89-152]().

```mermaid
graph TB
    subgraph "Dataset Space (swift/dataset/packing.py)"
        RawDataset["Dataset / Tokenized Rows"] --> PackingDataset["PackingDataset.__init__"]
        PackingDataset --> ResolveCtx["_resolve_mp_context()"]
        ResolveCtx --> SpawnWorkers["_spawn_workers()"]
        SpawnWorkers --> CalcGroup["calculate_matched_group()"]
    end

    subgraph "Bin Packing Strategies"
        CalcGroup -->|"strategy='binpack'"| Binpack["Best-Fit-Decreasing Binpack"]
        CalcGroup -->|"strategy='sequential'"| Sequential["Next-Fit Sequential Packing"]
    end
```

| Strategy | Behavior |
| :--- | :--- |
| `binpack` | Best-fit-decreasing bin packing; reorders samples to maximize density (`binpacking` library) [swift/dataset/packing.py:79-81](). |
| `sequential` | Order-preserving greedy packing (next-fit), maintaining the dataset's chronological order [swift/dataset/packing.py:58-59](). |

Sources: `[swift/dataset/packing.py:18-87]`, `[swift/dataset/packing.py:89-152]()`

---

## NEFTune Noise

NEFTune adds uniform random noise to the embedding vectors during the forward pass, enhancing model generalization during SFT with negligible memory overhead.

**Configuration:** `--neftune_noise_alpha 5`

Sources: `[docs/source_en/Instruction/Command-line-parameters.md:260]()`

---

## Activation CPU Offload

To prevent out-of-memory (OOM) errors during deep network training with large batch sizes, intermediate activations can be offloaded to CPU memory using autograd hooks and offload handlers (`swift/callbacks/activation_cpu_offload.py`) [swift/callbacks/activation_cpu_offload.py:1-2]().

```mermaid
graph TB
    subgraph "Autograd Hook Space (swift/callbacks/activation_cpu_offload.py)"
        SaveTensor["torch._C._autograd._push_saved_tensors_default_hooks"] --> OnSave["on_save_for_backward()"]
        OnSave --> Push["OffloadHandler.tensor_push()"]
    end

    subgraph "Offload Handler Space"
        Push --> CPUStorage["Host CPU RAM Storage"]
        CPUStorage --> Pop["OffloadHandler.tensor_pop()"]
        Pop --> GetTensor["on_get_saved_tensor()"]
    end
```

| Class / Function | Role |
| :--- | :--- |
| `CpuOffloadHookWithOffloadHandler` | Context manager that installs PyTorch saved tensor hooks [swift/callbacks/activation_cpu_offload.py:77-111](). |
| `OffloadHandler` | Base class defining `tensor_push` and `tensor_pop` interfaces [swift/callbacks/activation_cpu_offload.py:113-130](). |
| `SynchronizedGroupOffloadHandler` | Synchronized CPU offloading implementation for device-to-host transfers [swift/callbacks/activation_cpu_offload.py:158-162](). |

Sources: `[swift/callbacks/activation_cpu_offload.py:77-182]()`

---

## Adapter CPU Offloading

When working with multiple PEFT adapters or large LoRA modules, inactive adapters can be offloaded to CPU memory or meta devices via `OffloadHelper` and `SwiftAdapter` [swift/tuners/lora_layers.py:41-66]()].

```mermaid
graph LR
    subgraph "Tuner Space (swift/tuners)"
        SetAdapter["set_adapter(adapter_names)"] --> SaveMem["save_memory(adapter_name, activate=False)"]
    end

    subgraph "Offload Execution"
        SaveMem --> OffloadLogic["Move adapter weights to CPU / meta device"]
        SetAdapter -->|"activate=True"| Reload["Restore weights to GPU"]
    end
```

Sources: `[swift/tuners/lora_layers.py:41-66]()`, `[swift/tuners/lora.py:158-166]()`

---

## Training Memory Optimizations

### Logits-to-Keep Optimization

The `use_logits_to_keep` parameter calculates and stores only the necessary logits corresponding to label positions during the forward pass, significantly lowering peak VRAM usage during loss computation [swift/trainers/arguments.py:69-71]().

Sources: `[swift/trainers/arguments.py:67-71]()`

### Multimodal Memory Controls

Visual tokens in MLLMs consume substantial memory. `ms-swift` controls vision memory through:
* Environment variables: `MAX_PIXELS`, `VIDEO_MAX_PIXELS`, `FPS_MAX_FRAMES` [docs/source_en/Instruction/Command-line-parameters.md:21-22]().
* Vision Tower Gradient Checkpointing: `vit_gradient_checkpointing` [swift/trainers/arguments.py:31-32]().

Sources: `[swift/trainers/arguments.py:29-32]()`, `[docs/source_en/Instruction/Command-line-parameters.md:21-22]()`

---

# Page: Customization and Extension Guide

# Customization and Extension Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Customization/Custom-dataset.md](docs/source/Customization/Custom-dataset.md)
- [docs/source/Instruction/GRPO/DeveloperGuide/reward_function.md](docs/source/Instruction/GRPO/DeveloperGuide/reward_function.md)
- [docs/source_en/Customization/Custom-dataset.md](docs/source_en/Customization/Custom-dataset.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md](docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md)
- [examples/train/grpo/plugin/plugin.py](examples/train/grpo/plugin/plugin.py)
- [swift/agent_template/mapping.py](swift/agent_template/mapping.py)
- [swift/agent_template/nemotron.py](swift/agent_template/nemotron.py)
- [swift/arguments/base_args/template_args.py](swift/arguments/base_args/template_args.py)
- [swift/loss_scale/agent.py](swift/loss_scale/agent.py)
- [swift/loss_scale/base.py](swift/loss_scale/base.py)
- [swift/loss_scale/config/ignore_think_prefix.json](swift/loss_scale/config/ignore_think_prefix.json)
- [swift/loss_scale/mapping.py](swift/loss_scale/mapping.py)
- [swift/loss_scale/other.py](swift/loss_scale/other.py)
- [swift/megatron/arguments/export_args.py](swift/megatron/arguments/export_args.py)
- [swift/model/models/__init__.py](swift/model/models/__init__.py)
- [swift/model/models/flint.py](swift/model/models/flint.py)
- [swift/model/models/llm.py](swift/model/models/llm.py)
- [swift/model/register.py](swift/model/register.py)
- [swift/rewards/orm.py](swift/rewards/orm.py)
- [swift/template/template_inputs.py](swift/template/template_inputs.py)
- [swift/template/templates/__init__.py](swift/template/templates/__init__.py)
- [swift/template/templates/flint.py](swift/template/templates/flint.py)
- [swift/template/templates/llm.py](swift/template/templates/llm.py)
- [swift/template/utils.py](swift/template/utils.py)
- [tests/general/test_nemotron_agent_template.py](tests/general/test_nemotron_agent_template.py)
- [tests/general/test_rejected_response.py](tests/general/test_rejected_response.py)
- [tests/loss_scale/test_ignore_think_prefix.py](tests/loss_scale/test_ignore_think_prefix.py)
- [tests/loss_scale/test_last_user_round.py](tests/loss_scale/test_last_user_round.py)
- [tests/test_align/test_template/test_agent.py](tests/test_align/test_template/test_agent.py)
- [tests/utils/test_math_orm_expressions.py](tests/utils/test_math_orm_expressions.py)
- [tests/utils/test_multiturn_length_rewards.py](tests/utils/test_multiturn_length_rewards.py)
- [tests/utils/test_rewards.py](tests/utils/test_rewards.py)
- [tests/utils/test_toolbench_reward.py](tests/utils/test_toolbench_reward.py)

</details>



This document provides a technical guide for extending the ms-swift framework. The architecture utilizes a registration-based system, allowing developers to integrate custom models, templates, datasets, loss weightings, external plugins, reward functions, and multi-turn schedulers through a unified interface without modifying the core library.

## 1. Overview of Extension Points

The ms-swift framework provides decoupled extension registries across its core subsystems:

```mermaid
graph TB
    subgraph "Extension_Points"
        ModelReg["Model Registration<br/>register_model()"]
        TemplateReg["Template Registration<br/>register_template()"]
        DatasetReg["Dataset Registration<br/>register_dataset()"]
        RewardReg["Reward Registration<br/>orms['name'] = Class"]
        SchedulerReg["Scheduler Registration<br/>multi_turns['name'] = Class"]
    end
    
    subgraph "Core_Registries"
        MODEL_MAPPING["MODEL_MAPPING<br/>Dict[str, ModelMeta]"]
        TEMPLATE_MAPPING["TEMPLATE_MAPPING<br/>Dict[str, TemplateMeta]"]
        DATASET_MAPPING["DATASET_MAPPING<br/>Dict[str, DatasetMeta]"]
        REWARD_REG["orms / rm_plugins"]
        TURN_REG["multi_turns"]
    end
    
    subgraph "Execution_Flow"
        GetModel["get_model_processor()"]
        GetTemplate["get_template()"]
        LoadDataset["load_dataset()"]
        RLHF_Train["RLHF/GRPO Trainer"]
    end
    
    ModelReg --> MODEL_MAPPING
    TemplateReg --> TEMPLATE_MAPPING
    DatasetReg --> DATASET_MAPPING
    RewardReg --> REWARD_REG
    SchedulerReg --> TURN_REG
    
    MODEL_MAPPING --> GetModel
    TEMPLATE_MAPPING --> GetTemplate
    DATASET_MAPPING --> LoadDataset
    REWARD_REG --> RLHF_Train
    TURN_REG --> RLHF_Train
```

Sources: [swift/model/register.py:31-43](), [swift/model/model_meta.py:20-20](), [examples/train/grpo/plugin/plugin.py:23-35](), [swift/rollout/multi_turn.py:105-107]()

---

## 2. Custom Model Registration

The model registration system enables adding new model architectures by defining a `ModelMeta` configuration instance and passing it to `register_model` [swift/model/register.py:31-43]().

### ModelMeta Structure
- `model_type`: Unique identifier string for the model type [swift/model/register.py:37-37]().
- `model_groups`: Groupings of ModelScope or HuggingFace identifiers [swift/model/models/minimax.py:81-86]().
- `loader_cls`: Subclass of `ModelLoader` handling tokenizer/processor construction [swift/model/register.py:160-171]().
- `template`: Default dialogue template identifier associated with the model [swift/model/models/minimax.py:88-88]().
- `architectures`: List of HuggingFace architecture class names [swift/model/models/minimax.py:89-89]().
- `model_arch`: An enum (e.g., `ModelArch.llama`) defining the underlying structure for PEFT application [swift/model/models/llm.py:33-33]().

Sources: [swift/model/register.py:31-43](), [swift/model/models/llm.py:23-33]()

---

## 3. Custom Template Registration

Templates map conversation messages into formatted input token sequences (`input_ids` and `labels`), supporting system prompts, chat separation tokens, and multimodal placeholders.

### Template Components and Registration
Custom templates use `TemplateMeta` to specify conversation boundaries and prompt wrappers:
- `prefix`: Initial tokens like BOS or system declarations [swift/template/templates/llm.py:17-24]().
- `prompt`: Single user turn formatting template containing `{{QUERY}}` [swift/template/templates/llm.py:20-20]().
- `chat_sep`: Separator between distinct turns [swift/template/templates/llm.py:21-21]().
- `suffix`: Terminal tokens appended after the assistant's response [swift/template/templates/llm.py:32-32]().

```mermaid
graph TB
    subgraph "Template_Entity_Space"
        TM["TemplateMeta"]
        T["Template Class"]
        Reg["register_template()"]
    end

    subgraph "Natural_Language_Structure"
        Prefix["prefix: system + bos"]
        Prompt["prompt: user turn"]
        ChatSep["chat_sep: turn separator"]
        Suffix["suffix: eos"]
    end

    TM --> Prefix
    TM --> Prompt
    TM --> ChatSep
    TM --> Suffix
    TM --"instantiates"--> T
    T --"stored in"--> Reg
```

Sources: [swift/template/templates/llm.py:7-24](), [swift/template/templates/llm.py:186-195]()

---

## 4. Custom Dataset Registration

Datasets can be integrated using three progressive methods: CLI arguments via `--dataset`, `dataset_info.json` entries, or manual registration using external plugins [docs/source_en/Customization/Custom-dataset.md:3-7]().

### Standard Dataset Format and Fine-Grained Loss Control
Standard datasets use a `messages` key containing role-content dictionaries. Developers can also apply row-level overrides via the `loss` and `loss_scale` fields within individual records [docs/source_en/Customization/Custom-dataset.md:12-16](), [docs/source_en/Customization/Custom-dataset.md:85-90]():
- **`loss`**: Boolean field (`true`/`false`) dictating whether a specific assistant turn contributes to loss calculation, overriding global `--loss_scale` strategies (except modifier rules like `ignore_empty_think`) [docs/source_en/Customization/Custom-dataset.md:85-85]().
- **`loss_scale`**: Float multiplier (e.g., `0.5` or `2.0`) assigned to specific turns. Requires `--is_binary_loss_scale false` if non-binary weights are used [docs/source_en/Customization/Custom-dataset.md:86-86]().

Sources: [docs/source_en/Customization/Custom-dataset.md:1-15](), [docs/source_en/Customization/Custom-dataset.md:85-90]()

---

## 5. Loss Scale Configurations

The `loss_scale` configuration in `TemplateArguments` dictates how cross-entropy loss weights are distributed across tokens [swift/arguments/base_args/template_args.py:65-68]().

### Strategy Types and Chaining
- **Base Strategies**:
  - `'default'`: All assistant responses (history included) have weight 1; system, user, and tool responses are ignored [swift/arguments/base_args/template_args.py:80-82]().
  - `'last_round'`: Loss is computed only for the final response round (after the last user turn) [swift/arguments/base_args/template_args.py:83-84]().
  - `'all'`: Loss computed for all tokens [swift/arguments/base_args/template_args.py:85-85]().
- **Modifiers and Agent Strategies**:
  - `'ignore_empty_think'`: Masks loss on empty reasoning blocks (``) [swift/arguments/base_args/template_args.py:86-87]().
  - `'ignore_think_prefix'`: Masks leading `<think>\n` tokens while keeping reasoning content trainable [swift/arguments/base_args/template_args.py:88-89]().
  - `'react'`, `'hermes'`, `'qwen'`: Multiplies `tool_call` token weights [swift/arguments/base_args/template_args.py:90-90]().
- **Chaining Syntax**: Base and non-base strategies can be combined using `+`, such as `'default+ignore_empty_think'` or `'last_round+hermes+ignore_empty_think'` [swift/arguments/base_args/template_args.py:71-79]().

Sources: [swift/arguments/base_args/template_args.py:65-90](), [swift/loss_scale/base.py:1-30]()

---

## 6. External Plugins (`--external_plugins`)

The `--external_plugins` argument dynamically loads custom Python modules during startup, injecting custom registrations (datasets, templates, reward functions) without altering repository code [examples/train/grpo/plugin/plugin.py:31-35]().

```python
# Example external plugin structure
from swift.rewards import ORM, orms

class CustomRewardFunction(ORM):
    def __call__(self, completions, **kwargs):
        return [1.0 if "correct" in c else 0.0 for c in completions]

orms['custom_reward'] = CustomRewardFunction
```

Sources: [examples/train/grpo/plugin/plugin.py:23-35]()

---

## 7. Custom Reward Functions (GRPO/RLHF)

Reward functions evaluate generated rollouts and return scalar scores during reinforcement learning [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:1-5]().

### Implementation Interface
- **Synchronous (`ORM`)**: Inherit from `ORM` and implement `__call__(completions, **kwargs)`. Extra dataset columns (like `solution`) and training states (`trainer_state`) are accessible via `kwargs` [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:11-30]().
- **Asynchronous (`AsyncORM`)**: Inherit from `AsyncORM` for I/O-bound tasks (e.g., HTTP API calls to generative reward servers), leveraging `asyncio.gather` for parallel evaluation [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:48-80]().

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        Trainer["GRPO/RolloutTrainer"]
        ORM_Class["ORM.__call__"]
        KWARGS["**kwargs"]
    end

    subgraph "Natural_Language_Data"
        Completions["Model Outputs"]
        Solution["Ground Truth Column"]
        TState["TrainerState"]
    end

    Trainer --"passes"--> Completions
    Trainer --"passes"--> Solution
    Trainer --"passes"--> TState
    Completions --> ORM_Class
    Solution --> KWARGS
    TState --> KWARGS
    ORM_Class --"returns"--> Scores["List[float]"]
```

Sources: [swift/rewards/orm.py:16-67](), [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_function.md:1-45]()

---

## 8. Multi-Turn Schedulers and GYM Environments

For multi-turn conversational agents and interactive RLHF workflows, ms-swift provides a rollout scheduler framework [swift/rollout/multi_turn.py:22-33]().

### GYM Interface & Scheduler Hooks
- **`Env` Interface**: Implements `reset()` to initialize trajectories and `step(action)` to process model actions and return environment feedback [docs/source_en/Instruction/GRPO/DeveloperGuide/gym_env.md:10-43]().
- **`MultiTurnScheduler`**: Manages turn partitioning, handles deterministic prefix matching, and controls loss masking across multi-turn trajectories [swift/rollout/multi_turn.py:35-112]().

Sources: [swift/rollout/multi_turn.py:22-112](), [examples/train/grpo/plugin/plugin.py:141-155]()

---

# Page: Tuner Framework Internals

# Tuner Framework Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Megatron-SWIFT/LoRA-Training.md](docs/source/Megatron-SWIFT/LoRA-Training.md)
- [docs/source/Megatron-SWIFT/Mcore-Bridge.md](docs/source/Megatron-SWIFT/Mcore-Bridge.md)
- [docs/source_en/Megatron-SWIFT/LoRA-Training.md](docs/source_en/Megatron-SWIFT/LoRA-Training.md)
- [docs/source_en/Megatron-SWIFT/Mcore-Bridge.md](docs/source_en/Megatron-SWIFT/Mcore-Bridge.md)
- [swift/__init__.py](swift/__init__.py)
- [swift/megatron/convert.py](swift/megatron/convert.py)
- [swift/megatron/pipelines/export/export.py](swift/megatron/pipelines/export/export.py)
- [swift/tuners/__init__.py](swift/tuners/__init__.py)
- [swift/tuners/base.py](swift/tuners/base.py)
- [swift/tuners/llamapro.py](swift/tuners/llamapro.py)
- [swift/tuners/lora.py](swift/tuners/lora.py)
- [swift/tuners/lora_layers.py](swift/tuners/lora_layers.py)
- [swift/tuners/mapping.py](swift/tuners/mapping.py)
- [swift/tuners/peft.py](swift/tuners/peft.py)
- [swift/tuners/reft.py](swift/tuners/reft.py)
- [swift/tuners/utils.py](swift/tuners/utils.py)

</details>



This page covers the internal architecture of ms-swift's tuner subsystem: the `Swift` static class, the `SwiftModel` wrapper, the callback protocol (`SwiftOutput`), adapter lifecycle methods, the `ActivationMixin` thread-aware activation system, and memory management layers like `_patch_param_wrapper` for DeepSpeed ZeRO-3. It also covers PEFT format compatibility and weighted adapter merging.

For information about the supported PEFT method types (LoRA, Adapter, Prompt, etc.) and how to configure them, see [Parameter-Efficient Fine-Tuning (PEFT)](). For how models are loaded and prepared before a tuner is applied, see [Model Loading and Registration]().

---

## Core Abstractions

The tuner framework is built on three base types, all defined in `swift/tuners/utils.py`.

### SwiftConfig

`SwiftConfig` is the base dataclass for all tuner configuration objects.

| Field | Type | Purpose |
|---|---|---|
| `swift_type` | `str` | Identifies the tuner type; matched against `SWIFT_MAPPING` at load time |
| `model_key_mapping` | `Optional[Union[dict, ModelKeys]]` | Maps architecture-level attribute names for tuners that need them (e.g., LLaMAPro) |

Every concrete config (e.g., `LoRAConfig`, `AdapterConfig`, `PromptConfig`) sets `swift_type` in `__post_init__` by reading from the `SwiftTuners` enum [swift/tuners/lora.py:47-50]().

`SwiftConfig.save_pretrained` writes `adapter_config.json` to a directory [swift/tuners/utils.py:43-62](). `SwiftConfig.from_pretrained` reads it, looks up the correct config class in `SWIFT_MAPPING`, and reconstructs the object [swift/tuners/utils.py:65-94]().

**Sources:** [swift/tuners/utils.py:29-108](), [swift/tuners/lora.py:47-50]()

---

### SwiftOutput

`SwiftOutput` is a dataclass returned by every `SwiftAdapter.prepare_model` implementation. It bundles the model with all the callbacks the framework needs to operate on that adapter.

| Field | Type | Called when |
|---|---|---|
| `model` | `nn.Module` or `None` | If non-`None`, replaces `SwiftModel.base_model` (used by tuners like LLaMAPro) |
| `config` | `SwiftConfig` | Always present; used for serialization and type dispatch |
| `state_dict_callback` | `fn(state_dict, adapter_name) -> dict` | On `save_pretrained` / `state_dict` to extract adapter-specific keys |
| `mark_trainable_callback` | `fn(model)` | After adapter setup, marks the correct parameters as `requires_grad=True` |
| `optimizer_group_callback` | `fn(model, **defaults) -> (set, list)` | Called by `create_optimizer_param_groups` to set per-parameter LR/decay |
| `load_state_dict_callback` | `fn(model, adapter_name, state_dict) -> dict` | Called before loading weights; transforms key names if needed |
| `save_callback` | `fn(model, output_dir, adapter_name)` | Replaces default save logic when set |
| `load_callback` | `fn(model, sub_folder, adapter_name)` | Replaces default load logic when set |

**Sources:** [swift/tuners/utils.py:111-145]()

---

### SwiftAdapter

`SwiftAdapter` is the abstract base class all concrete tuners inherit from.

**Required interface:**

| Method | Signature | Purpose |
|---|---|---|
| `prepare_model` | `(model, config, adapter_name) -> SwiftOutput` | Inject the tuner into the model and return a `SwiftOutput` |
| `activate_adapter` | `(module, adapter_name, activate, offload=None)` | Toggle a named adapter on or off, with optional offload |

**Sources:** [swift/tuners/utils.py:278-356]()

---

**Diagram: Core Type Hierarchy and Code Entities**

```mermaid
classDiagram
    class SwiftConfig {
        +str swift_type
        +Union dict model_key_mapping
        +save_pretrained(save_directory)
        +from_pretrained(pretrained_model_name_or_path)
    }
    class SwiftOutput {
        +nn.Module model
        +SwiftConfig config
        +FunctionType state_dict_callback
        +FunctionType mark_trainable_callback
        +FunctionType optimizer_group_callback
    }
    class SwiftAdapter {
        <<abstract>>
        +prepare_model(model, config, adapter_name) SwiftOutput
        +activate_adapter(module, adapter_name, activate, offload)
    }
    class LoRAConfig {
        +str lora_dtype
        +float lorap_lr_ratio
        +to_peft_config()
    }
    class LoRA {
        +prepare_model(model, config, adapter_name) SwiftOutput
        +activate_adapter(module, adapter_name, activate, offload)
    }
    SwiftConfig <|-- LoRAConfig : inherits
    SwiftAdapter <|-- LoRA : implements
    SwiftAdapter --> SwiftOutput : "returns"
    SwiftOutput --> SwiftConfig : "contains"
```

**Sources:** [swift/tuners/utils.py:29-145](), [swift/tuners/lora.py:17-167]()

---

## SWIFT_MAPPING and SwiftTuners

The `SWIFT_MAPPING` dict (in `swift/tuners/mapping.py`) maps each `SwiftTuners` enum value to a `(ConfigClass, AdapterClass)` tuple. This is how the framework performs type dispatch for configuration parsing and adapter instantiation.

**Diagram: Mapping Dispatch Mechanism**

```mermaid
flowchart TD
    EnumVal["SwiftTuners.LORA"] --> MappingLookup["SWIFT_MAPPING[SwiftTuners.LORA]"]
    MappingLookup --> TupleRes["(LoRAConfig, LoRA)"]
    TupleRes --> InstConfig["LoRAConfig()"]
    TupleRes --> InstAdapter["LoRA.prepare_model()"]
    InstAdapter --> Out["SwiftOutput"]
```

**Sources:** [swift/tuners/mapping.py:16-42](), [swift/tuners/lora.py:17-56]()

---

## SwiftModel Wrapper Internals

`SwiftModel` ([swift/tuners/base.py:31-40]()) is an `nn.Module` wrapper that manages a collection of named adapters on a `base_model`.

### Construction

`SwiftModel.__init__` accepts either a single `SwiftConfig` (stored under the name `'default'`) or a `Dict[str, SwiftConfig]`. For each adapter:

1. All active `PART`-type adapters are temporarily deactivated via `_deactivate_all_parts` [swift/tuners/base.py:115-122]().
2. `_prepare_model` is called, which resolves the adapter class from `SWIFT_MAPPING` and calls its `prepare_model` method [swift/tuners/base.py:65]().
3. Deactivated parts are reactivated [swift/tuners/base.py:67]().
4. If `SwiftOutput.model` is non-`None`, `base_model` is updated [swift/tuners/base.py:69-70]().
5. After all adapters are set up, `mark_trainable_callback` is called for each new adapter [swift/tuners/base.py:103-105]().

The `forward` method is dynamically synthesized using `MethodType` to mirror the signature of `base_model.forward` [swift/tuners/base.py:90-96]().

**Sources:** [swift/tuners/base.py:31-110]()

---

## Adapter Lifecycle

### activate_adapter / deactivate_adapter

`SwiftModel.activate_adapter(adapter_name)` resolves the correct `SwiftAdapter` class via `SWIFT_MAPPING` and delegates to its static `activate_adapter` method [swift/tuners/base.py:98]().

For LoRA, `LoRA.activate_adapter` calls `set_adapter` which toggles `requires_grad` and manages memory offloading [swift/tuners/lora.py:159-166]().

**Sources:** [swift/tuners/base.py:98](), [swift/tuners/lora.py:159-166]()

### save_pretrained and load

`SwiftModel.save_pretrained(save_directory, ...)`:
1. For each adapter: serializes its config, then either calls `output.save_callback` or calls `state_dict` filtered to that adapter's keys.
2. `extra_state_keys` are written to an `extra_states/` subdirectory [swift/tuners/base.py:42]().

`SwiftModel.load_state_dict(state_dict, strict=True, adapter_name=None)`:
- Maps standard LoRA keys to adapter-specific keys (e.g., `lora_A` to `lora_A.adapter_name`) [swift/tuners/base.py:124-151]().

**Sources:** [swift/tuners/base.py:42-151]()

---

## ActivationMixin and Layer Internals

`ActivationMixin` ([swift/tuners/utils.py:148-183]()) is a mixin added to every adapter module. It enables per-thread or global activation tracking.

### Thread-Aware Activation

The environment variable `USE_UNIQUE_THREAD` (default `'1'`) controls the thread mode [swift/tuners/utils.py:157](). In single-thread mode, thread key is always `0`. In multi-thread mode, thread key is `threading.get_ident()`.

- `set_activation(adapter_name, activate)`: Writes the activation state for the current thread [swift/tuners/utils.py:176-180]().
- `is_activated(adapter_name)`: Checks if an adapter is active on the current thread [swift/tuners/utils.py:182-183]().

**Sources:** [swift/tuners/utils.py:148-183]()

### LoRA Activation Mixin and DeepSpeed ZeRO-3 Patching

`LoRAActivationMixin` extends `ActivationMixin` for LoRA layers [swift/tuners/lora_layers.py:31-73](). It implements `set_adapter` to toggle gradients and call `SwiftAdapter.save_memory`.

To support DeepSpeed ZeRO-3 where parameters can be `NOT_AVAILABLE`, ms-swift patches `ParamWrapper.get_param` via `_patch_param_wrapper()` in `swift/tuners/peft.py` [swift/tuners/peft.py:87-123](). Instead of gathering the full parameter and cloning, it uses `ds_shape` and an expansion trick to create a stride-0 tensor with correct metadata using O(1) memory.

**Sources:** [swift/tuners/lora_layers.py:31-73](), [swift/tuners/peft.py:87-123]()

---

## PEFT Compatibility

`LoRAConfig` provides methods to interface with the standard PEFT library:
- `to_peft_config()`: Converts `swift.tuners.lora.LoraConfig` to `peft.LoraConfig` by popping Swift-specific fields like `lora_dtype` and `lorap_lr_ratio` [swift/tuners/lora.py:58-68]().
- `can_be_saved_to_peft()`: Returns `False` if using `use_qa_lora` or `use_merged_linear` [swift/tuners/lora.py:52-56]().

Additionally, `_cast_adapter_dtype_hook` prevents PEFT from silently upcasting explicitly configured fp16/bf16 adapters to fp32 [swift/tuners/peft.py:147-160]().

**Sources:** [swift/tuners/lora.py:52-71](), [swift/tuners/peft.py:41-160]()

---

## LLaMAPro Internals

`LLaMAPro` ([swift/tuners/llamapro.py:43-132]()) implements block expansion by inserting deep-copied blocks into the model architecture.

1. Locates the model's `module_list` [swift/tuners/llamapro.py:63]().
2. Iterates through existing layers, inserting a deep-copied plugin layer every `num_stride` steps [swift/tuners/llamapro.py:86-95]().
3. Marks all sub-modules as plugins via `ActivationMixin.mark_all_sub_modules_as_plugin` [swift/tuners/llamapro.py:92]().
4. Updates `layer_idx` or `layer_number` attributes for attention modules [swift/tuners/llamapro.py:134-150]().

**Sources:** [swift/tuners/llamapro.py:43-150]()

---

# Page: Hardware-Specific Support

# Hardware-Specific Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/MUSA-support.md](docs/source/BestPractices/MUSA-support.md)
- [docs/source/BestPractices/Metax-support.md](docs/source/BestPractices/Metax-support.md)
- [docs/source/BestPractices/NPU-support.md](docs/source/BestPractices/NPU-support.md)
- [docs/source_en/BestPractices/MUSA-support.md](docs/source_en/BestPractices/MUSA-support.md)
- [docs/source_en/BestPractices/Metax-support.md](docs/source_en/BestPractices/Metax-support.md)
- [docs/source_en/BestPractices/NPU-support.md](docs/source_en/BestPractices/NPU-support.md)
- [examples/ascend/train/olmo3/README.md](examples/ascend/train/olmo3/README.md)
- [examples/ascend/train/olmo3/sft_lora.sh](examples/ascend/train/olmo3/sft_lora.sh)
- [requirements/musa.txt](requirements/musa.txt)
- [swift/megatron/__init__.py](swift/megatron/__init__.py)
- [swift/megatron/pipelines/train/sft.py](swift/megatron/pipelines/train/sft.py)
- [swift/megatron/utils/megatron_fsdp_checkpoint.py](swift/megatron/utils/megatron_fsdp_checkpoint.py)
- [swift/model/models/olmo.py](swift/model/models/olmo.py)
- [swift/model/npu_patch/__init__.py](swift/model/npu_patch/__init__.py)
- [swift/model/npu_patch/megatron_checkpoint.py](swift/model/npu_patch/megatron_checkpoint.py)
- [swift/model/npu_patch/model.py](swift/model/npu_patch/model.py)
- [swift/model/npu_patcher.py](swift/model/npu_patcher.py)
- [swift/utils/hub_utils.py](swift/utils/hub_utils.py)
- [tests/general/test_olmo3_template.py](tests/general/test_olmo3_template.py)
- [tests/utils/test_hub_utils.py](tests/utils/test_hub_utils.py)

</details>



ms-swift provides extensive support for non-NVIDIA hardware accelerators, including Ascend NPU, AMD ROCm, Moore Threads MUSA, and Metax GPU. This support extends across training (SFT, RLHF, Megatron), inference, and deployment pipelines.

## Ascend NPU Support

ms-swift supports Ascend 950, Atlas A2, and Atlas A3 training series products [docs/source_en/BestPractices/NPU-support.md:15-28](). It provides a comprehensive stack including CANN integration, MindSpeed patches for Megatron, and NPU-specific model optimizations.

### Software Stack Requirements
For optimal performance on Ascend hardware, the following versions are recommended [docs/source_en/BestPractices/NPU-support.md:39-47]():
*   **CANN**: >= 8.5.1
*   **PyTorch**: >= 2.7.1
*   **torch_npu**: >= 2.7.1.post4
*   **vLLM-Ascend**: Optimized for CANN compatibility [docs/source_en/BestPractices/NPU-support.md:48-49]().

Sources: [docs/source_en/BestPractices/NPU-support.md:15-49]()

### NPU Model Patching and MindSpeed
ms-swift uses a patching mechanism to adapt standard models and training loops for NPU execution. This is primarily handled in the `swift.model.npu_patch` module.

#### Architecture of NPU Patching
The system applies patches for environment variables, FSDP compatibility, and specific model architectures to ensure numerical stability and performance on NPUs.

```mermaid
graph TD
    subgraph "NPU_Patching_System"
        A["apply_all_patches()"] --> B["env.apply_patch()"]
        A --> C["fsdp.apply_patch()"]
        A --> D["model.apply_patch()"]
        D -- "If enabled" --> E["NPU-specific Model Layers"]
    end
    
    subgraph "Megatron_SWIFT_NPU_Flow"
        F["MegatronSft.__init__"] --> G["apply_mindspeed_patches()"]
        G --> H["MindSpeed_Implementation"]
        H --> I["patch_mindspeed_fla_gdn_implementation()"]
        H --> J["patch_mindspeed_megatron_fsdp_gradient_scaling()"]
    end
```
Sources: [swift/model/npu_patcher.py:4-6](), [swift/megatron/pipelines/train/sft.py:43-50](), [swift/model/npu_patch/mindspeed.py:19-60]()

### Key NPU Components
*   **NPU Model Patching**: Controlled via `apply_all_patches` in `swift/model/npu_patch/__init__.py`. It handles monkey-patching of Transformers models (like Qwen2/3) for NPU compatibility, including `NpuRMSNorm` and `NpuGmmFunction` for MoE [swift/model/npu_patch/model.py:34-57](), [swift/model/npu_patch/__init__.py:32-45]().
*   **MindSpeed Integration**: When using Megatron-SWIFT, `apply_mindspeed_patches` is called to enable NPU-specific optimizations like Flash Attention and Gated Delta Net (GDN) fallbacks [swift/megatron/pipelines/train/sft.py:43-50]().
*   **MoE GMM Optimization**: Supports `moe_grouped_gemm` via `GmmFunction` which utilizes `torch_npu.npu_grouped_matmul` to optimize Mixture-of-Experts models like Qwen3-Omni on NPUs [swift/model/npu_patch/model.py:75-88]().
*   **Checkpoint Compatibility**: `optimizer_sharded_state_dict` in `swift/model/npu_patch/megatron_checkpoint.py` handles specific NPU scalar step tensor issues during checkpointing by canonicalizing optimizer step tensors [swift/model/npu_patch/megatron_checkpoint.py:62-99]().

Sources: [swift/model/npu_patch/__init__.py:32-45](), [swift/model/npu_patch/model.py:34-88](), [swift/model/npu_patch/megatron_checkpoint.py:62-99]()

### NPU Debugging and Profiling
Performance and accuracy data can be collected using hardware-specific tools:
1.  **NPU Profiler**: Uses `torch_npu.profiler.profile` to capture CPU and NPU activities by wrapping the training loop.
2.  **Accuracy Debugging**: Uses `msprobe` (MindStudio Probe). This requires disabling fusion operations like `--bias_dropout_fusion false` and `--cross_entropy_loss_fusion false` to allow the probe to hook into individual ops.

Sources: [docs/source_en/BestPractices/NPU-support.md:1-120]()

---

## AMD ROCm Support

ms-swift supports AMD GPUs via the ROCm stack. It is primarily verified on recent ROCm versions with PyTorch integration.

### Environment Setup
AMD support relies on the `amdgpu` drivers and ROCm software suite, providing a compatible interface via `torch.cuda`.

| Command | Purpose |
| :--- | :--- |
| `rocm-smi --showtopo` | Inspect GPU topology and NUMA affinity |
| `rocm-smi` | Check GPU utilization and VRAM |
| `torch.cuda.is_available()` | Returns `True` as ROCm provides a CUDA-compatible interface |

### Distributed Strategy
For AMD platforms, the recommended distributed backend is **HCCL** (AMD's implementation of collective communication). Users should ensure P2P communication is correctly identified via ROCm topology tools.

Sources: [docs/source_en/BestPractices/NPU-support.md:1-50]()

---

## Moore Threads MUSA Support

ms-swift provides support for Moore Threads GPUs through the MUSA runtime stack and `torchada` bindings [requirements/musa.txt:1-2]().

### Dependencies and Configuration
- Requires `torchada` and `transformers>=5.2.0` [requirements/musa.txt:1-2]().
- Leverages MUSA-adapted PyTorch operations for training and inference pipelines.

Sources: [requirements/musa.txt:1-2]()

---

## Metax GPU Support

Metax GPUs (e.g., C500) are supported through the MACA software stack, which provides high compatibility with the CUDA ecosystem [docs/source/BestPractices/Metax-support.md:66-67]().

### Hardware Integration
Metax devices are accessed via `/dev/dri` and `/dev/mxcd` device nodes in container environments [docs/source/BestPractices/Metax-support.md:10-14]().

```mermaid
graph LR
    subgraph "Metax_Runtime"
        A["torch.cuda.is_available()"] -- "Returns True" --> B["MACA_Stack"]
        B --> C["Metax_GPU_C500"]
    end
    subgraph "Monitoring_Tools"
        D["mx-smi"] -- "Status" --> C
        E["mx-smi_topo_-m"] -- "MetaXLink_Topology" --> C
    end
```
Sources: [docs/source/BestPractices/Metax-support.md:23-25](), [docs/source/BestPractices/Metax-support.md:59-62]()

### Training and Optimization
*   **Compatibility**: Standard ms-swift SFT scripts can run directly on Metax hardware due to the MACA compatibility layer [docs/source/BestPractices/Metax-support.md:110-114]().
*   **Performance**: Optimized packages are typically provided in the `/workspace` directory of Metax-specific images [docs/source/BestPractices/Metax-support.md:106-108]().

Sources: [docs/source/BestPractices/Metax-support.md:10-114]()

---

## Summary of Hardware Capabilities

| Feature | Ascend NPU | AMD ROCm | Moore Threads MUSA | Metax GPU |
| :--- | :--- | :--- | :--- | :--- |
| **SFT / CPT** | Supported [docs/source_en/BestPractices/NPU-support.md:54-55]() | Supported | Supported | Supported |
| **RLHF (GRPO/PPO)** | Supported [docs/source_en/BestPractices/NPU-support.md:65-66]() | Supported | Not Tested | Supported |
| **LoRA** | Supported [docs/source_en/BestPractices/NPU-support.md:63]() | Supported | Supported | Supported |
| **QLoRA** | Not Supported [docs/source_en/BestPractices/NPU-support.md:64]() | Supported | Not Tested | Supported |
| **Megatron-SWIFT** | Supported (MindSpeed) [docs/source_en/BestPractices/NPU-support.md:61]() | Supported | Not Tested | Supported |
| **Inference Engine** | vLLM-Ascend / PT [docs/source_en/BestPractices/NPU-support.md:69-70]() | vLLM / PT | PT | PT |

Sources: [docs/source_en/BestPractices/NPU-support.md:51-71](), [docs/source/BestPractices/Metax-support.md:23-25](), [requirements/musa.txt:1-2]()

---

# Page: Best Practices and FAQ

# Best Practices and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Qwen3-VL-Best-Practice.md](docs/source/BestPractices/Qwen3-VL-Best-Practice.md)
- [docs/source/BestPractices/Qwen3_8-Best-Practice.md](docs/source/BestPractices/Qwen3_8-Best-Practice.md)
- [docs/source/BestPractices/deepseek-v4.md](docs/source/BestPractices/deepseek-v4.md)
- [docs/source/Instruction/Frequently-asked-questions.md](docs/source/Instruction/Frequently-asked-questions.md)
- [docs/source/Instruction/GRPO/AdvancedResearch/router_replay.md](docs/source/Instruction/GRPO/AdvancedResearch/router_replay.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source_en/BestPractices/Qwen3-VL-Best-Practice.md](docs/source_en/BestPractices/Qwen3-VL-Best-Practice.md)
- [docs/source_en/BestPractices/Qwen3_8-Best-Practice.md](docs/source_en/BestPractices/Qwen3_8-Best-Practice.md)
- [docs/source_en/BestPractices/deepseek-v4.md](docs/source_en/BestPractices/deepseek-v4.md)
- [docs/source_en/Instruction/Frequently-asked-questions.md](docs/source_en/Instruction/Frequently-asked-questions.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/router_replay.md](docs/source_en/Instruction/GRPO/AdvancedResearch/router_replay.md)
- [docs/source_en/index.rst](docs/source_en/index.rst)
- [examples/megatron/lora/mtp.sh](examples/megatron/lora/mtp.sh)
- [examples/megatron/multimodal/omni/dense.sh](examples/megatron/multimodal/omni/dense.sh)
- [examples/megatron/multimodal/omni/moe.sh](examples/megatron/multimodal/omni/moe.sh)
- [examples/models/qwen3_next/mcore.sh](examples/models/qwen3_next/mcore.sh)
- [examples/models/qwen3_next/mtp.sh](examples/models/qwen3_next/mtp.sh)

</details>



## Purpose and Scope

This document synthesizes production best practices, model-specific adaptation guides, large-scale training recipes, and common troubleshooting resolutions for the `ms-swift` framework. It bridges natural language configuration intent with concrete code symbols, module pathways, and execution scripts found across `docs/source_en/BestPractices/` [docs/source/index.rst:1-88]().

---

## 1. Model-Specific Guides and Architecture Patterns

Model families such as Qwen3-VL, Qwen3.5/3.6/3.8, and DeepSeek-V4 introduce distinct attention mechanisms, vision-language processors, and reasoning topologies that require specific configuration profiles in `ms-swift`.

### Qwen3-VL and Multimodal Processing
The Qwen3-VL series relies on `qwen_vl_utils` for vision input pre-processing. When handling video data, avoid deadlocks in the `decord` backend by routing video ingestion through `torchcodec` or standard decoder configurations [docs/source_en/BestPractices/Qwen3-VL-Best-Practice.md:11-11](). 

During inference or fine-tuning, image token budgets and frame rates are controlled via environment variables such as `IMAGE_MAX_TOKEN_NUM`, `VIDEO_MAX_TOKEN_NUM`, and `FPS_MAX_FRAMES` [docs/source_en/BestPractices/Qwen3-VL-Best-Practice.md:77-78](). The `TransformersEngine` class processes these multimodal requests through structured `InferRequest` payloads [docs/source_en/BestPractices/Qwen3-VL-Best-Practice.md:81-87]().

### Qwen3.5, Qwen3.6, and Qwen3.8 Hybrid Thinking Models
Qwen3.5, Qwen3.6, and Qwen3.8 share structural layers but diverge in template behavior and reasoning control [docs/source_en/BestPractices/Qwen3_8-Best-Practice.md:5-11](). Specifically:
- **Qwen3.8 Template (`qwen3_8`)**: Exposes `reasoning_effort` parameters (`xhigh`, `medium`, `low`) to dynamically inject thinking constraints into system prompts [docs/source_en/BestPractices/Qwen3_8-Best-Practice.md:9-10]().
- **History Preservation**: Qwen3.8 retains historic `<think>` blocks across conversation turns, whereas Qwen3.5 and Qwen3.6 drop them by default [docs/source_en/BestPractices/Qwen3_8-Best-Practice.md:11-11]().
- **Dependencies**: Integration requires `flash-linear-attention` (FLA) for gated linear attention blocks alongside `causal-conv1d` [docs/source_en/BestPractices/Qwen3_8-Best-Practice.md:22-27]().

```mermaid
graph TD
    A["User Inference Request"] --> B["swift.infer_engine.TransformersEngine"]
    B --> C["swift.get_model_processor"]
    B --> D["swift.get_template"]
    C --> E["HuggingFace Model / Processor"]
    D --> F["Template Encoding (e.g. qwen3_8)"]
    F --> G["Tokenized Tensors & Prompt Routing"]
```
*Figure 1: Multimodal and Reasoning Inference Execution Flow*

Sources: `docs/source_en/BestPractices/Qwen3-VL-Best-Practice.md:1-11`, `docs/source_en/BestPractices/Qwen3_8-Best-Practice.md:1-12`

---

## 2. Megatron-SWIFT Large-Scale Training and MTP/FP8 Workflows

For massive Mixture-of-Experts (MoE) architectures and Multi-Token Prediction (MTP) variants like DeepSeek-V4 and Qwen3-Next, `ms-swift` provides a Megatron-Core bridging layer.

### DeepSeek-V4 and MTP Integration
DeepSeek-V4 training utilizes `Megatron-LM` combined with `mcore-bridge` and `ms-swift` [docs/source_en/BestPractices/deepseek-v4.md:6-11](). Precision alignment testing requires converting weights via `SafetensorLazyLoader` and `Fp8Dequantizer` before running validation checks through `megatron_export_main` with `MegatronExportArguments` [docs/source_en/BestPractices/deepseek-v4.md:35-114]().

```mermaid
graph TD
    A["Safetensor Checkpoints"] --> B["mcore_bridge.utils.SafetensorLazyLoader"]
    B --> C["mcore_bridge.utils.Fp8Dequantizer"]
    C --> D["swift.megatron.MegatronExportArguments"]
    D --> E["swift.megatron.megatron_export_main"]
    E --> F["Megatron-Core Bridge Model State"]
```
*File-Entity Bridge 2: Weight Conversion and Megatron Export Pipeline*

Sources: `docs/source_en/BestPractices/deepseek-v4.md:1-114`, `examples/models/qwen3_next/mcore.sh:1-48`

---

## 3. Distributed Execution, Packing, and Elastic Training

Optimizing throughput and preventing Out-Of-Memory (OOM) errors during high-concurrency training requires careful selection of memory-reduction and sequence-packing flags.

### Sequence Packing and Padding-Free Execution
- **Packing (`--packing true`)**: Concatenates multiple short sequences up to `--max_length` separated by special tokens to maximize GPU utilization. It **must** be paired with `flash_attn` to avoid attention mask corruption [docs/source_en/Instruction/Frequently-asked-questions.md:119-119]().
- **Constraints**: Linear attention variants (such as those in Qwen3.5 linear layers) do not support variable-length processing (`var_len`), making packing unrecommended for those modules [docs/source_en/Instruction/Frequently-asked-questions.md:120-120]().
- **Data Preprocessing**: Enabling `--group_by_length` or `--packing` mandates upfront dataset tokenization, which increases initial startup overhead [docs/source_en/BestPractices/Qwen3_8-Best-Practice.md:118-118]().

Sources: `docs/source_en/Instruction/Frequently-asked-questions.md:118-120`, `docs/source_en/BestPractices/Qwen3_8-Best-Practice.md:117-121`

---

## 4. Frequently Asked Questions (FAQ) and Troubleshooting Index

This section indexes common configuration failures, validation errors, and resolution pathways encountered during operations.

### Dataset and PyArrow Type Errors
- **Inconsistent Types Across Rows**: PyArrow enforces strict type enforcement. Grounding dataset objects (`objects`) and agent tool definitions (`tools`) must be explicitly cast as `str` to prevent batch collator crashes [docs/source_en/Instruction/Frequently-asked-questions.md:16-17]().
- **Empty Assistant Responses**: Encountering `ValueError: assistant_message: {'role': 'assistant', 'content': ''}` indicates missing generation targets in training splits. Clean or remove empty assistant turns from custom JSONL inputs [docs/source_en/Instruction/Frequently-asked-questions.md:18-25]().

### Trainer State and Checkpointing
- **Missing Checkpoint Attribute**: Errors stating `AttributeError: 'TrainerState' object has no attribute 'last_model_checkpoint'` typically occur when datasets are too small to fill a single training step. Expand the sample size or decrease `--gradient_accumulation_steps` [docs/source_en/Instruction/Frequently-asked-questions.md:17-17]().
- **Resuming Training**: To resume from a specific state without reloading optimizer states or random states, supply both `--resume_from_checkpoint` and `--resume_only_model` [docs/source_en/Instruction/Frequently-asked-questions.md:114-115]().

### Debugging Python Scripts Directly
For step-by-step code debugging outside the CLI dispatcher, invoke python entry points directly using `sft_main` and `SftArguments` [docs/source_en/Instruction/Frequently-asked-questions.md:80-92]():
```python
from swift import sft_main, SftArguments
result = sft_main(SftArguments(
    model='Qwen/Qwen2.5-7B-Instruct',
    tuner_type='lora',
    dataset=['AI-ModelScope/alpaca-gpt4-data-zh#500'],
    torch_dtype='bfloat16'
))
```

Sources: `docs/source_en/Instruction/Frequently-asked-questions.md:1-120`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/source/BestPractices/Decision.md](docs/source/BestPractices/Decision.md)
- [docs/source/GetStarted/SWIFT-installation.md](docs/source/GetStarted/SWIFT-installation.md)
- [docs/source/Instruction/Supported-models-and-datasets.md](docs/source/Instruction/Supported-models-and-datasets.md)
- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source/Megatron-SWIFT/Quick-start.md](docs/source/Megatron-SWIFT/Quick-start.md)
- [docs/source_en/BestPractices/Decision.md](docs/source_en/BestPractices/Decision.md)
- [docs/source_en/GetStarted/SWIFT-installation.md](docs/source_en/GetStarted/SWIFT-installation.md)
- [docs/source_en/Instruction/Supported-models-and-datasets.md](docs/source_en/Instruction/Supported-models-and-datasets.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/Quick-start.md](docs/source_en/Megatron-SWIFT/Quick-start.md)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/install_all.sh](requirements/install_all.sh)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/dataset/preprocessor/__init__.py](swift/dataset/preprocessor/__init__.py)
- [swift/dataset/preprocessor/decision.py](swift/dataset/preprocessor/decision.py)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/model/constant.py](swift/model/constant.py)
- [swift/model/decision_head.py](swift/model/decision_head.py)
- [swift/model/model_arch.py](swift/model/model_arch.py)
- [swift/model/models/decision.py](swift/model/models/decision.py)
- [swift/template/constant.py](swift/template/constant.py)
- [swift/template/templates/decision.py](swift/template/templates/decision.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)
- [tests/test_align/test_template/test_llm.py](tests/test_align/test_template/test_llm.py)
- [tests/test_align/test_template/test_video.py](tests/test_align/test_template/test_video.py)
- [tests/test_align/test_template/test_vision.py](tests/test_align/test_template/test_vision.py)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the **ms-swift** framework. It serves as a technical bridge for onboarding developers, mapping high-level machine learning terminology to their concrete implementations across the `swift` directory structure.

---

## Core Framework Concepts

### SWIFT (Scalable lightWeight Infrastructure for Fine-Tuning)
The core codebase repository and framework name, representing a scalable, lightweight infrastructure designed for pre-training, supervised fine-tuning (SFT), reinforcement learning from human feedback (RLHF), evaluation, quantization, and deployment of large language and multimodal models [README.md:1-54]().
*   **Code Pointer**: Root package initialization in `swift/__init__.py` [swift/megatron/init.py:1-1]()

### Model Type (`model_type`)
A unique string identifier within ms-swift that groups models sharing identical architecture families, weight-loading logic, and tokenizer/template requirements [docs/source_en/Instruction/Supported-models-and-datasets.md:6-10](). This is distinct from the raw HuggingFace `config.json` string.
*   **Code Pointer**: Registered via decorators pointing to `ModelMeta` in `swift/model/model_arch.py` [swift/model/model_arch.py:1-1]()

### Template Engine
The subsystem responsible for formatting raw conversation histories (roles like `system`, `user`, `assistant`) into model-specific token streams (`input_ids` and `labels`), handling masking, truncation, and tool-call markup [docs/source_en/Instruction/Supported-models-and-datasets.md:8-10]().
*   **Code Pointer**: Base class defined in `swift/template/base.py` [swift/megatron/trainers/base.py:39-40]()

Sources: [README.md:1-54](), [docs/source_en/Instruction/Supported-models-and-datasets.md:6-10](), [swift/megatron/trainers/base.py:39-40]()

---

## Training and Optimization Terms

### Padding-Free Training
An optimization technique that removes redundant padding tokens within a batch by concatenating variable-length sequences into a single 1D tensor, utilizing flash-attention metadata to delineate sequence boundaries [README.md:65-66]().
*   **Code Pointer**: Controlled via `--padding_free` in `swift/megatron/arguments/megatron_args.py` [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:78-80]()

### Packing
The practice of concatenating multiple distinct short training samples into a single sequence up to the maximum model length (`max_length`) to eliminate padding waste and optimize GPU throughput [README.md:67-68]().
*   **Code Pointer**: Handled during dataset preprocessing and collation in `swift/dataset/packing.py`

### Loss Scale (`loss_scale`)
A token-level or region-specific weighting mechanism applied to compute loss selectively (e.g., masking out prompt tokens so gradients are only calculated on assistant completion responses).
*   **Code Pointer**: Defined in template constants and configuration maps in `swift/template/constant.py` [swift/template/constant.py:1-1]()

### EntroPack
A flexible-rate quantization and compression format integrated into ms-swift to fine-tune and run inference on models with fine-grained bit-width allocations tailored to memory budgets [README_CN.md:77-77]().
*   **Code Pointer**: Configured via quantization scripts in `examples/train/qlora/entropack.sh` [README_CN.md:77-77]()

Sources: [README.md:65-68](), [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:78-80](), [README_CN.md:77-77]()

---

## RLHF and Alignment Concepts

### GRPO (Group Relative Policy Optimization)
An efficient reinforcement learning alignment algorithm that evaluates a group of generations sampled from the policy for a single prompt, normalizing their rewards relative to the group mean to derive policy gradients without a separate critic model [README.md:71-72]().
*   **Code Pointer**: Arguments and parameters defined in `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:73-79]()

### DAPO (Dynamic Advantage Policy Optimization)
An advanced variant of GRPO incorporating dynamic sampling, overlong filtering, and adaptive reward scaling to stabilize long-context reasoning training [swift/megatron/arguments/megatron_args.py:143-146]().
*   **Code Pointer**: `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:143-146]()

### GKD (Generalized Knowledge Distillation)
An offline/online alignment strategy combining Jensen-Shannon Divergence (JSD) loss between student and teacher model output distributions alongside standard cross-entropy or SFT objectives [swift/megatron/arguments/megatron_args.py:43-63]().
*   **Code Pointer**: `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:43-63]()

### OPSD / OPD-RL
On-Policy Distillation as RL, where a teacher model generates KL-divergence penalties injected directly into the advantage calculations of a GRPO rollout loop [swift/megatron/arguments/megatron_args.py:64-67]().
*   **Code Pointer**: `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:64-67]()

### ORM (Outcome Reward Model)
A reward plugin or scoring component that evaluates final generated answers or intermediate reasoning paths against ground-truth conditions [README.md:71-72]().
*   **Code Pointer**: Reward plugin infrastructure implemented under `swift/rewards/orm.py` [swift/megatron/arguments/megatron_args.py:130-130]()

Sources: [README.md:71-72](), [swift/megatron/arguments/megatron_args.py:43-146]()

---

## Megatron-SWIFT & Distributed Execution

### Mcore-Bridge
A bridging framework that allows users to leverage NVIDIA Megatron-Core training architectures while interacting with configuration patterns and interfaces mirroring HuggingFace [README_CN.md:94-94]().
*   **Code Pointer**: `mcore_bridge` package integration in `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:7-7]()

### GPTBridge
The weight conversion and alignment mechanism that maps standard HuggingFace state dictionaries directly to Megatron-Core (mcore) tensor structures and vice-versa [swift/megatron/trainers/base.py:30-31]().
*   **Code Pointer**: `swift/megatron/model/gpt_bridge.py` [swift/megatron/arguments/megatron_args.py:7-7]()

### Parallelism Axes (TP / PP / CP / EP / VPP)
The multi-dimensional distributed training strategies supported in Megatron-SWIFT [README.md:70-70]():
*   **TP (Tensor Parallelism)**: Splits individual linear layers across GPUs [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9-9]().
*   **PP (Pipeline Parallelism)**: Splits sequential model layers across distinct GPU stages [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9-9]().
*   **CP (Context Parallelism)**: Splits long sequence length dimensions for attention computation [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9-9]().
*   **EP (Expert Parallelism)**: Distributes Mixture-of-Experts (MoE) router layers across ranks.
*   **VPP (Virtual Pipeline Parallelism)**: Interleaves multiple smaller virtual pipeline chunks per GPU to reduce pipeline bubbles.

### EvalScope
The evaluation backend integrated into ms-swift supporting standardized evaluation across over 100 benchmarks for text and multimodal models [README.md:75-76]().
*   **Code Pointer**: CLI evaluation module dispatcher in `swift/cli/eval.py`

Sources: [README_CN.md:94-94](), [swift/megatron/trainers/base.py:30-31](), [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9-9](), [README.md:70-76]()

---

## Multimodal and Architecture Concepts

### Vision Tower
The sub-network (e.g., CLIP, ViT) responsible for processing raw visual inputs (images or video frames) into continuous embedding representations [README.md:67-68]().
*   **Code Pointer**: Model processing utilities in `swift/model/`

### Aligner
The projection layer or MLP connector that maps Vision Tower output features into the input token embedding space of the primary Large Language Model [README.md:67-68]().
*   **Code Pointer**: Multimodal components registered in `swift/model/model_arch.py` [swift/model/model_arch.py:1-1]()

### Template Backend
The architectural parser mapping dataset conversation roles and multi-turn layouts into structured model prompts across vendors (e.g., Qwen, InternVL, DeepSeek) [README.md:68-68]().
*   **Code Pointer**: Registered via `register_template` in `swift/template/base.py` [swift/megatron/trainers/base.py:39-40]()

### ScoringHead (`ScoringHead`)
A specialized linear head and preprocessor designed for sequence classification and typed-decision scoring tasks (System-1 calibration scoring) [README_CN.md:80-80]().
*   **Code Pointer**: `swift/model/decision_head.py` [swift/model/decision_head.py:1-1]()

Sources: [README.md:67-68](), [swift/model/model_arch.py:1-1](), [swift/megatron/trainers/base.py:39-40](), [README_CN.md:80-80](), [swift/model/decision_head.py:1-1]()

---

## System Architecture Diagrams

### Natural Language Space to Code Entity Space: System Component Mapping
This diagram maps abstract domain concepts and user-facing CLI inputs to their concrete Python execution entities within the codebase.

```mermaid
graph TD
    NL_Model[""Model Type (model_type)""] --> Code_Model[""swift/model/model_arch.py: ModelMeta""]
    NL_Template[""Template Engine""] --> Code_Template[""swift/template/base.py: Template""]
    NL_Bridge[""mcore-bridge""] --> Code_Bridge[""swift/megatron/model/gpt_bridge.py: GPTBridge""]
    NL_Scoring[""ScoringHead""] --> Code_Scoring[""swift/model/decision_head.py: ScoringHead""]
    
    Code_Model --> Engine[""swift/model/utils.py: get_model_processor""]
    Code_Template --> Engine
    Code_Bridge --> MegatronTrainer[""swift/megatron/trainers/base.py: BaseMegatronTrainer""]
```
Sources: [swift/model/model_arch.py:1-1](), [swift/template/base.py:1-1](), [swift/megatron/model/gpt_bridge.py:1-1](), [swift/model/decision_head.py:1-1](), [swift/megatron/trainers/base.py:30-50]()

### Execution Flow: Distributed RLHF & GRPO Training
This diagram traces how high-level RLHF arguments flow into Megatron and standard trainer instances.

```mermaid
graph LR
    Args[""swift/megatron/arguments/megatron_args.py: RLHFMegatronArgumentsMixin""] --> Init[""swift/megatron/init.py: initialize_megatron""]
    Init --> ModelBuild[""swift/megatron/model/get_mcore_model""]
    ModelBuild --> Trainer[""swift/megatron/trainers/base.py: BaseMegatronTrainer""]
    Trainer --> Rollout[""vLLM Engine / SwiftRolloutDeploy""]
    Rollout --> Rewards[""swift/rewards/orm.py: compute_rewards""]
    Rewards --> Loss[""Group Relative Policy Optimization Loss""]
```
Sources: [swift/megatron/arguments/megatron_args.py:23-28](), [swift/megatron/init.py:1-17](), [swift/megatron/trainers/base.py:50-68](), [swift/rewards/orm.py:1-1]()

---

## Summary Table of Key Classes and Terms

| Term / Jargon | Code Symbol / Entity | Primary Role |
| :--- | :--- | :--- |
| **Model Type** | `swift/model/model_arch.py: ModelMeta` | Associates architecture identifiers with model loaders [swift/model/model_arch.py:1-1]() |
| **Template** | `swift/template/base.py: Template` | Converts conversations to token IDs and masks [swift/megatron/trainers/base.py:39-40]() |
| **GPTBridge** | `swift/megatron/model/gpt_bridge.py: GPTBridge` | Maps HuggingFace weights to Megatron-Core layouts [swift/megatron/arguments/megatron_args.py:7-7]() |
| **ScoringHead** | `swift/model/decision_head.py: ScoringHead` | Typed-decision scoring and calibration [swift/model/decision_head.py:1-1]() |
| **BaseMegatronTrainer** | `swift/megatron/trainers/base.py: BaseMegatronTrainer` | Core distributed training loop for Megatron-SWIFT [swift/megatron/trainers/base.py:50-55]() |
| **RLHF Mixin** | `swift/megatron/trainers/rlhf_mixin.py` | Shared utilities for alignment algorithms (GRPO, DPO, etc.) [swift/megatron/arguments/megatron_args.py:23-28]() |

Sources: [swift/model/model_arch.py:1-1](), [swift/megatron/trainers/base.py:39-55](), [swift/megatron/arguments/megatron_args.py:7-28](), [swift/model/decision_head.py:1-1]()