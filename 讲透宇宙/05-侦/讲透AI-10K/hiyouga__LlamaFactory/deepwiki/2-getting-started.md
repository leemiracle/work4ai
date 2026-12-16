<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docker/docker-cuda/Dockerfile](docker/docker-cuda/Dockerfile)
- [docker/docker-cuda/Dockerfile.base](docker/docker-cuda/Dockerfile.base)
- [docker/docker-cuda/docker-compose.yml](docker/docker-cuda/docker-compose.yml)
- [docker/docker-npu/Dockerfile](docker/docker-npu/Dockerfile)
- [docker/docker-npu/docker-compose.yml](docker/docker-npu/docker-compose.yml)
- [docker/docker-rocm/Dockerfile](docker/docker-rocm/Dockerfile)
- [docker/docker-rocm/docker-compose.yml](docker/docker-rocm/docker-compose.yml)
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



This guide provides a quick introduction to installing LlamaFactory and running your first training job. It covers the essential steps to get from zero to a working fine-tuning setup in minutes. For detailed installation instructions and environment configuration, see [Installation and Environment](#2.1). For comprehensive CLI command documentation, see [CLI Commands and Usage](#2.2).

## Prerequisites Overview

LlamaFactory requires the following minimum system specifications:

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Python | 3.11 | 3.12+ |
| PyTorch | 2.4.0 | 2.6.0+ [docker/docker-cuda/Dockerfile:2]() |
| Transformers | 4.55.0 | 4.55.0+ |
| CUDA (GPU) | 11.8+ | 12.4+ [docker/docker-cuda/Dockerfile:2]() |
| GPU Memory | 8GB | 24GB+ |

**Operating Systems**: Linux, Windows, macOS (with Apple Silicon support via MPS) [README.md:473-485]().

**Hardware Support**: NVIDIA CUDA GPUs, AMD ROCm GPUs, Ascend NPUs, Apple MPS [README.md:90-98](), [src/llamafactory/extras/constants.py:58-92]().

Sources: [README.md:90-485](), [docker/docker-cuda/Dockerfile:1-3](), [src/llamafactory/extras/constants.py:58-92]()

## Installation Quick Start

### Option 1: Install from PyPI (Recommended)

```bash
pip install llamafactory
```

### Option 2: Install from Source

```bash
git clone --depth 1 https://github.com/hiyouga/LlamaFactory.git
cd LlamaFactory
pip install -e ".[torch,metrics]"
```

### Option 3: Using Docker

LlamaFactory provides specialized Dockerfiles for different hardware backends:
- **CUDA**: `docker/docker-cuda/Dockerfile` [docker/docker-cuda/Dockerfile:1-3]()
- **NPU**: `docker/docker-npu/Dockerfile` [docker/docker-npu/Dockerfile:1-4]()
- **ROCm**: `docker/docker-rocm/Dockerfile` [docker/docker-rocm/Dockerfile:1-4]()

### Verify Installation

After installation, verify that the `llamafactory-cli` or `lmf` command is available:

```bash
llamafactory-cli version
```

Sources: [README.md:486-529](), [docker/docker-cuda/Dockerfile:1-35](), [docker/docker-npu/Dockerfile:1-41](), [docker/docker-rocm/Dockerfile:1-37]()

## System Entry Points

LlamaFactory provides multiple entry points for different use cases. Both `llamafactory-cli` and `lmf` map to the same internal `main` function.

Titled: LlamaFactory Execution Flow
```mermaid
graph TB
    User["User"]
    
    subgraph "Entry Points"
        CLI["llamafactory-cli<br/>(Command Line)"]
        LMF["lmf<br/>(CLI Shortcut)"]
    end
    
    subgraph "Internal Dispatcher [src/llamafactory/cli.py]"
        Main["main()"]
        V0["launcher.launch() [v0]"]
        V1["launcher.launch() [v1]"]
    end
    
    subgraph "Actions [src/llamafactory/extras/constants.py]"
        Train["train<br/>(TRAINING_STAGES)"]
        Chat["chat<br/>(CLI interface)"]
        API["api<br/>(OpenAI-style)"]
        WebUI["webui<br/>(LLaMA Board)"]
        Export["export<br/>(Merge/Quantize)"]
    end
    
    User --> CLI
    User --> LMF
    
    CLI --> Main
    LMF --> Main
    
    Main -->|Default| V0
    Main -->|USE_V1=1| V1
    
    V0 --> Train
    V0 --> Chat
    V0 --> API
    V0 --> WebUI
    V0 --> Export
```

**CLI Entry Point**: The `main()` function in `src/llamafactory/cli.py` acts as a traffic controller between the stable v0 architecture and the experimental v1 architecture based on the `USE_V1` environment variable [src/llamafactory/cli.py:16-24]().

Sources: [src/llamafactory/cli.py:16-24](), [src/llamafactory/extras/constants.py:108-115]()

## Your First Training Job

### Step 1: Prepare Configuration

LlamaFactory uses a hierarchical argument system. For training, it expects specific argument classes defined in the `hparams` module. You can use provided examples in the `examples/` directory as a starting point [examples/README.md:1-22]().

### Step 2: Execute Training

Run the training command using a YAML configuration:

```bash
llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml
```

This command invokes the `train` workflow [examples/README.md:21-22]().

### Step 3: Monitor Training

During training, LlamaFactory logs metrics to `trainer_log.jsonl` [src/llamafactory/extras/constants.py:104]() and standard output. Training artifacts like adapters are saved to the specified `output_dir` using standard naming conventions defined in `CHECKPOINT_NAMES` [src/llamafactory/extras/constants.py:26-33]().

Sources: [examples/README.md:1-22](), [src/llamafactory/extras/constants.py:26-104]()

## Configuration Flow

The following diagram bridges the user's natural language configuration to the code's entity space:

Titled: Configuration and Argument Parsing
```mermaid
flowchart TD
    YAML["YAML Config File"]
    CLI_ARGS["CLI Arguments"]
    
    subgraph "Parsing Logic [src/llamafactory/chat/chat_model.py]"
        GIA["get_infer_args()"]
    end
    
    subgraph "Argument Containers"
        MA["ModelArguments"]
        DA["DataArguments"]
        FA["FinetuningArguments"]
        GA["GeneratingArguments"]
    end
    
    subgraph "Execution [src/llamafactory/chat/chat_model.py]"
        CM["ChatModel.__init__"]
        Engine["BaseEngine Implementation"]
    end
    
    YAML --> GIA
    CLI_ARGS --> GIA
    GIA --> MA
    GIA --> DA
    GIA --> FA
    GIA --> GA
    
    MA --> CM
    DA --> CM
    FA --> CM
    GA --> CM
    
    CM --> Engine
```

**Key Code Entities**:
- `get_infer_args()`: Orchestrates the retrieval of arguments for inference tasks [src/llamafactory/chat/chat_model.py:48]().
- `METHODS`: Defines valid training types like `full`, `freeze`, `lora`, and `oft` [src/llamafactory/extras/constants.py:76]().
- `TRAINING_STAGES`: Maps human-readable stages to internal identifiers like `sft`, `rm`, `ppo`, and `dpo` [src/llamafactory/extras/constants.py:108-115]().

Sources: [src/llamafactory/chat/chat_model.py:48-75](), [src/llamafactory/extras/constants.py:76-115]()

## Common First-Run Issues

| Issue | Symptom | Code Reference |
|-------|---------|----------------|
| Missing Backend | `ImportError: vLLM not install...` | [src/llamafactory/chat/chat_model.py:59-63]() |
| Unknown Engine | `NotImplementedError: Unknown backend...` | [src/llamafactory/chat/chat_model.py:75]() |
| Dataset Info Missing | Fails to find `dataset_info.json` | [src/llamafactory/extras/constants.py:37]() |
| Unsupported Role | `NotImplementedError: Unexpected role...` | [src/llamafactory/data/template.py:166]() |

Sources: [src/llamafactory/chat/chat_model.py:59-75](), [src/llamafactory/extras/constants.py:37](), [src/llamafactory/data/template.py:166]()

## Next Steps

After completing this quick start:

1. **Installation and Environment**: Deep dive into hardware-specific setups (NPU/ROCm) and environment flags like `USE_V1` in [Installation and Environment](#2.1).
2. **CLI Commands**: Learn the full syntax for `train`, `chat`, `export`, and `api` in [CLI Commands and Usage](#2.2).
3. **Data Pipeline**: Understand how to register your own datasets in `dataset_info.json` [src/llamafactory/extras/constants.py:37]().
4. **Model Support**: Check the `SUPPORTED_MODELS` registry to see if your model is supported [src/llamafactory/extras/constants.py:102]().

Sources: [src/llamafactory/extras/constants.py:37-102]()

---

