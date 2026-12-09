<!-- source: DeepWiki mcp.deepwiki.com · repo mosaicml/llm-foundry · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfoundry/README.md](llmfoundry/README.md)
- [llmfoundry/__init__.py](llmfoundry/__init__.py)
- [llmfoundry/_version.py](llmfoundry/_version.py)
- [llmfoundry/models/hf/hf_causal_lm.py](llmfoundry/models/hf/hf_causal_lm.py)
- [scripts/train/README.md](scripts/train/README.md)
- [setup.py](setup.py)

</details>



LLM Foundry is a comprehensive toolkit for training, fine-tuning, evaluating, and deploying large language models built on top of [Composer](https://github.com/mosaicml/composer) and the MosaicML platform. The codebase provides production-ready infrastructure for working with LLMs ranging from 125M to 70B+ parameters, supporting both custom MPT (MosaicML Pretrained Transformer) models and HuggingFace model integrations [README.md:27-35]().

This page provides a high-level overview of the system architecture, core workflows, and key code entities. For specific subsystems, see:
- Installation and setup: [Installation and Dependencies](#1.1)
- Data processing details: [Data Processing](#2)
- Model architectures: [Models](#3)
- Training system details: [Training](#4)
- Evaluation and inference: [Evaluation and Inference](#5)
- Deployment configurations: [Deployment](#6)

## System Architecture

LLM Foundry is organized into modular subsystems that bridge high-level YAML configurations to low-level PyTorch execution.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["llmfoundry CLI<br/>llmfoundry.cli.cli:app"]
        TrainScript["scripts/train/train.py"]
        EvalScript["scripts/eval/eval.py"]
    end
    
    subgraph "Command Layer"
        TrainCmd["llmfoundry.command_utils.train.train()"]
        EvalCmd["llmfoundry.command_utils.eval.eval()"]
    end
    
    subgraph "Component Builders"
        Builders["llmfoundry.utils.builders<br/>build_composer_model()<br/>build_tokenizer()<br/>build_optimizer()"]
    end
    
    subgraph "Model Layer"
        MPT["llmfoundry.models.mpt.MPTModel"]
        HFModels["llmfoundry.models.hf.ComposerHFCausalLM"]
    end
    
    subgraph "Data Layer"
        TextData["llmfoundry.data.text_data.StreamingTextDataset"]
        FinetuneData["llmfoundry.data.finetuning.StreamingFinetuningDataset"]
    end
    
    subgraph "Infrastructure"
        Trainer["composer.Trainer"]
        Lion["llmfoundry.optim.DecoupledLionW"]
    end
    
    CLI --> TrainCmd
    TrainScript --> TrainCmd
    
    TrainCmd --> Builders
    Builders --> MPT
    Builders --> HFModels
    Builders --> TextData
    Builders --> FinetuneData
    Builders --> Lion
    
    TrainCmd --> Trainer
    Trainer --> MPT
    Trainer --> HFModels
```

**Sources:** [setup.py:167-169](), [llmfoundry/README.md:6-15](), [llmfoundry/__init__.py:39-53](), [README.md:31-40]()

### Package Structure

The repository is organized into the following top-level directories:

| Directory | Purpose | Key Components |
|-----------|---------|-----------|
| `llmfoundry/` | Core library source code | `models/`, `data/`, `callbacks/`, `optim/` |
| `scripts/` | Executable workloads | `train/`, `eval/`, `data_prep/`, `inference/` |
| `mcli/` | Cloud orchestration | MosaicML platform YAML templates |

**Sources:** [README.md:31-40](), [setup.py:12-15]()

## Core Training Workflow

The training workflow typically starts from a YAML configuration file and ends with a checkpointed model.

```mermaid
flowchart LR
    subgraph "Configuration"
        YAML["YAML Config<br/>yamls/pretrain/*.yaml"]
    end
    
    subgraph "Logic Flow"
        Load["train_from_yaml()"]
        Build["llmfoundry.utils.builders"]
        Train["trainer.fit()"]
    end
    
    subgraph "Code Entities"
        C_Model["ComposerMPTCausalLM"]
        C_Data["StreamingTextDataset"]
        C_Opt["DecoupledLionW"]
    end
    
    YAML --> Load
    Load --> Build
    Build --> C_Model
    Build --> C_Data
    Build --> C_Opt
    C_Model --> Train
    C_Data --> Train
    C_Opt --> Train
```

**Sources:** [scripts/train/README.md:103-111](), [llmfoundry/README.md:6-15](), [llmfoundry/__init__.py:54-65]()

### Training Entry Points

LLM Foundry provides two primary ways to start training:
1. **Composer Launcher**: `composer scripts/train/train.py <config.yaml>` [scripts/train/README.md:107-111]()
2. **CLI Entry Point**: `llmfoundry train <config.yaml>` [setup.py:167-169]()

## Model Families

LLM Foundry supports two primary model families:

### MPT (MosaicML Pretrained Transformer)
Custom GPT-style models optimized for efficiency and scale. Key classes include:
- `MPTModel`: The core transformer architecture [llmfoundry/README.md:8]().
- `ComposerMPTCausalLM`: A wrapper that integrates MPT with the Composer Trainer [llmfoundry/__init__.py:58-64]().
- `MPTConfig`: Configuration class for MPT hyperparameters [llmfoundry/__init__.py:60]().

### HuggingFace Models
Integration with the HuggingFace ecosystem allows training standard architectures:
- `ComposerHFCausalLM`: Wrapper for HF `AutoModelForCausalLM` [llmfoundry/models/hf/hf_causal_lm.py:30-62]().
- Supports PEFT (Parameter-Efficient Fine-Tuning) via `peft_config` [llmfoundry/models/hf/hf_causal_lm.py:45-46]().

**Sources:** [llmfoundry/README.md:8-10](), [llmfoundry/models/hf/hf_causal_lm.py:1-110]()

## Package Infrastructure

### Dependencies
The project uses a layered dependency structure to support various hardware and feature sets:
- **Core**: `torch`, `transformers`, `mosaicml-streaming`, `composer` [setup.py:53-76]().
- **Optional Extras**: `gpu` (Flash Attention), `peft`, `megablocks` (MoE), `te` (TransformerEngine) [setup.py:106-128]().

For a detailed guide on environment setup, see [Installation and Dependencies](#1.1).

### Dataset Streaming
LLM Foundry utilizes `StreamingDataset` to enable high-performance training over large datasets without local storage bottlenecks.
- `StreamingTextDataset`: For pretraining on raw text [llmfoundry/README.md:11]().
- `StreamingFinetuningDataset`: For instruction and chat tuning [llmfoundry/__init__.py:55]().

**Sources:** [setup.py:53-147](), [scripts/train/README.md:3-4](), [llmfoundry/README.md:11-12]()

---

