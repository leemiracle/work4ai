# Page: Overview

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

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [llmfoundry/callbacks/fdiff_callback.py](llmfoundry/callbacks/fdiff_callback.py)
- [llmfoundry/models/hf/hf_causal_lm.py](llmfoundry/models/hf/hf_causal_lm.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides comprehensive instructions for installing LLM Foundry and understanding its dependency structure. It covers hardware requirements, Docker images, installation methods, and platform-specific configurations. LLM Foundry is built on top of [Composer](https://github.com/mosaicml/composer) and [MosaicML Streaming](https://github.com/mosaicml/streaming) to provide a unified interface for training and deploying large language models.

## Hardware Requirements

LLM Foundry is optimized for high-performance training on NVIDIA GPUs. While it supports CPU-only environments for development and data processing, production training typically requires data-center grade accelerators.

**Supported Hardware Matrix**

| Device | Torch Version | CUDA Version | Status |
|--------|---------------|--------------|--------|
| NVIDIA A100-40GB/80GB | 2.7.0 | 12.8 | ✓ Supported |
| NVIDIA H100-80GB | 2.7.0 | 12.8 | ✓ Supported |
| AMD MI250/MI300 | 2.x (ROCm) | ROCm 5.4.2+ | Beta |
| Intel Gaudi2/Gaudi3 | Custom | N/A | Experimental |

Sources: [setup.py:59](), [README.md:94-98](), [README.md:109-118]()

## Docker Images

MosaicML provides prebuilt Docker images to ensure environment consistency. These images follow a hierarchical structure, layering LLM Foundry dependencies on top of optimized PyTorch base images.

### Image Hierarchy

```mermaid
graph TB
    subgraph "Base Images (mosaicml/pytorch)"
        PyTorchBase["2.7.0_cu128-python3.12-ubuntu22.04<br/>Standard CUDA 12.8"]
        PyTorchAWS["2.7.0_cu128-python3.12-ubuntu22.04-aws<br/>AWS EFA Optimized"]
    end
    
    subgraph "LLM Foundry Images (mosaicml/llm-foundry)"
        FoundryLatest["2.7.0_cu128-latest<br/>Includes all pip dependencies"]
        FoundryAWS["2.7.0_cu128_aws-latest<br/>Includes EFA + all pip dependencies"]
    end
    
    PyTorchBase --> FoundryLatest
    PyTorchAWS --> FoundryAWS
    
    FoundryLatest --> UserCode["pip install -e .[gpu]"]
```

The `Dockerfile` handles dependency caching by adding `setup.py` and running a dummy install before cloning the full repository. This optimizes build times for CI/CD and local development.

Sources: [Dockerfile:4-21](), [README.md:119-134]()

## Installation Methods

### With Docker (Recommended)

Using Docker is the most reliable way to ensure that system-level dependencies (like Infiniband drivers or Flash Attention build requirements) are met.

```bash
# Start from the LLM Foundry Docker image
docker pull mosaicml/llm-foundry:2.7.0_cu128-latest

# Clone and install in editable mode
git clone https://github.com/mosaicml/llm-foundry.git
cd llm-foundry
pip install -e ".[gpu]"
```

Sources: [README.md:142-151](), [Dockerfile:19-20]()

### Without Docker

If installing directly on a host, ensure you have PyTorch 2.7.0 installed.

```bash
git clone https://github.com/mosaicml/llm-foundry.git
cd llm-foundry

# Install core and GPU-specific dependencies
pip install -e ".[gpu]"
```

Sources: [setup.py:53-76](), [README.md:153-169]()

## Package Structure and Dependencies

### Core Dependencies

The `llm-foundry` package (aliased to the `llmfoundry` directory) has several mandatory dependencies defined in `install_requires`.

```mermaid
graph TD
    LLMF["llm-foundry Package"]
    
    subgraph "Core ML Frameworks"
        Composer["mosaicml[libcloud,wandb,oci,gcs,mlflow]<br/>>=0.32.1, <0.33"]
        Torch["torch >=2.7.0, <2.7.1"]
        HFTrans["transformers >=4.51.0, <4.52"]
        HFData["datasets >=3.3.2, <3.7"]
        Streaming["mosaicml-streaming >=0.12.0, <0.13"]
    end
    
    subgraph "Utilities"
        OmegaConf["omegaconf >=2.2.3"]
        Einops["einops == 0.8.1"]
        SentencePiece["sentencepiece == 0.2.0"]
        FSSpec["fsspec == 2023.6.0"]
    end
    
    LLMF --> Composer
    LLMF --> Torch
    LLMF --> HFTrans
    LLMF --> HFData
    LLMF --> Streaming
    LLMF --> OmegaConf
    LLMF --> Einops
    LLMF --> SentencePiece
    LLMF --> FSSpec
```

*Note: `fsspec` is pinned to `2023.6.0` specifically to avoid a bug in the `datasets` library that can cause data duplication.*

Sources: [setup.py:12-15](), [setup.py:53-76]()

### Optional Dependency Groups

LLM Foundry uses `extras_require` to manage optional features and hardware-specific optimizations.

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `[gpu]` | Flash Attention support | `flash-attn==2.7.4.post1` |
| `[peft]` | Parameter-efficient fine-tuning | `mosaicml[peft]` |
| `[megablocks]` | Mixture-of-Experts (MoE) support | `megablocks`, `grouped-gemm` |
| `[te]` | H100 FP8 support | `transformer-engine[pytorch]` |
| `[databricks]` | Databricks integration | `databricks-sql-connector`, `databricks-connect` |
| `[dev]` | Development & Testing | `pytest`, `pyright`, `pre-commit`, `coverage` |
| `[all]` | Complete Installation | Includes all groups except `te` and `gpu-flash2` |

Sources: [setup.py:78-146]()

## Component Registration and CLI

LLM Foundry uses a registry system to manage models, callbacks, and other components. The package provides a CLI entry point for interacting with these entities.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "llmfoundry.cli.cli:app"
    participant Registry as "catalogue registry"
    
    User->>CLI: llmfoundry registry get
    CLI->>Registry: Query available components
    Registry-->>CLI: List of MPT, HF, Callbacks
    CLI-->>User: Display components
```

The CLI is registered via the `console_scripts` entry point in `setup.py`.

Sources: [setup.py:167-169](), [setup.py:73]()

## Development and Testing Tools

For developers contributing to the codebase, several tools are used to maintain code quality, as defined in `pyproject.toml` and `.pre-commit-config.yaml`.

*   **Linting**: `ruff` is used for fast linting and code transformation [pyproject.toml:15-33]().
*   **Formatting**: `yapf` is used for Python code formatting [pyproject.toml:132-150]().
*   **Type Checking**: `pyright` (version 1.1.256) provides static type analysis [pyproject.toml:67-101]().
*   **Testing**: `pytest` is configured to skip GPU tests by default unless the `-m gpu` flag is provided [pyproject.toml:104-106]().

Sources: [pyproject.toml:15-132](), [.pre-commit-config.yaml:4-31](), [setup.py:80-91]()

## Verification

After installation, you can verify the environment using the provided `Makefile` or by checking the version.

```bash
# Verify version
python -c "import llmfoundry; print(llmfoundry.__version__)"

# Run CPU tests
make test

# Run GPU tests (requires GPU)
make test-gpu
```

Sources: [Makefile:10-15](), [setup.py:17-25]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/callbacks/run_timeout_callback.py](llmfoundry/callbacks/run_timeout_callback.py)
- [llmfoundry/command_utils/data_prep/convert_text_to_mds.py](llmfoundry/command_utils/data_prep/convert_text_to_mds.py)
- [llmfoundry/data/__init__.py](llmfoundry/data/__init__.py)
- [llmfoundry/data/contrastive_pairs/dataloader.py](llmfoundry/data/contrastive_pairs/dataloader.py)
- [llmfoundry/data/data.py](llmfoundry/data/data.py)
- [llmfoundry/data/dataloader.py](llmfoundry/data/dataloader.py)
- [llmfoundry/data/text_data.py](llmfoundry/data/text_data.py)
- [llmfoundry/utils/data_prep_utils.py](llmfoundry/utils/data_prep_utils.py)
- [scripts/data_prep/README.md](scripts/data_prep/README.md)
- [scripts/data_prep/convert_dataset_hf.py](scripts/data_prep/convert_dataset_hf.py)
- [scripts/data_prep/convert_dataset_json.py](scripts/data_prep/convert_dataset_json.py)
- [scripts/data_prep/convert_delta_to_json.py](scripts/data_prep/convert_delta_to_json.py)
- [scripts/data_prep/convert_text_to_mds.py](scripts/data_prep/convert_text_to_mds.py)
- [tests/a_scripts/data_prep/test_convert_text_to_mds.py](tests/a_scripts/data_prep/test_convert_text_to_mds.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)

</details>



## Purpose and Scope

This document covers the data processing pipeline in LLM Foundry, from raw data sources through conversion, formatting, and validation to training-ready datasets. This includes both pretraining data (continuous text) and finetuning data (prompt-response or chat format).

For information about dataloaders, streaming mechanisms, and batch construction, see [Dataloaders and Streaming](#2.3). For data packing optimization, see [Data Packing and Optimization](#2.4). For the actual conversion scripts and commands, see [Data Preparation and Conversion](#2.1).

---

## Overview: Data Processing Architecture

The data processing system in LLM Foundry handles two primary data types:

1. **Pretraining Data**: Continuous text tokenized and concatenated into fixed-length sequences.
2. **Finetuning Data**: Structured prompt-response pairs or multi-turn conversations.
3. **Contrastive Data**: Pairs or groups of queries and responses for contrastive training [llmfoundry/data/contrastive_pairs/dataloader.py:5-28]().

Both data types are typically converted to MosaicML's StreamingDataset (MDS) format for efficient distributed training.

```mermaid
graph TB
    subgraph Sources["Data Sources"]
        HF["HuggingFace Hub"]
        Delta["Databricks Delta Tables"]
        Cloud["Cloud Storage<br/>(S3, OCI, Azure)"]
        Local["Local Files<br/>(JSONL, TXT, Parquet)"]
    end
    
    subgraph Conversion["Conversion Layer"]
        ConvHF["convert_dataset_hf.py<br/>Tokenizes & Concatenates"]
        ConvDelta["convert_delta_to_json.py<br/>Delta → JSONL"]
        ConvText["convert_text_to_mds.py<br/>Text → MDS"]
        ConvFT["convert_finetuning_dataset.py<br/>Format & Tokenize"]
    end
    
    subgraph Storage["MDS Format Storage"]
        MDS["StreamingDataset Shards<br/>.mds files"]
    end
    
    subgraph Datasets["Dataset Classes"]
        TextDS["StreamingTextDataset<br/>Pretraining"]
        FineTuneDS["StreamingFinetuningDataset<br/>Instruction Tuning"]
        PairDS["StreamingPairsDataset<br/>Contrastive"]
    end
    
    subgraph Processing["Preprocessing & Validation"]
        TaskReg["DatasetConstructor<br/>Task Registry"]
        Tokenize["tokenize_formatted_example"]
        Concat["ConcatTokensFromFilesDataset"]
    end
    
    HF --> ConvHF
    HF --> ConvFT
    Delta --> ConvDelta
    Cloud --> MDS
    Local --> ConvText
    Local --> ConvFT
    
    ConvHF --> MDS
    ConvDelta --> Local
    ConvText --> MDS
    ConvFT --> MDS
    
    MDS --> TextDS
    MDS --> FineTuneDS
    MDS --> PairDS
    
    TaskReg --> FineTuneDS
    Tokenize --> FineTuneDS
    Concat --> ConvText
```

**Sources:** [llmfoundry/data/text_data.py:38-110](), [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-118](), [llmfoundry/data/contrastive_pairs/dataloader.py:62-90](), [scripts/data_prep/convert_delta_to_json.py:1-92]()

---

## Data Sources and Formats

LLM Foundry supports multiple data source types:

### Supported Source Formats

| Source Type | Format | Use Case | Conversion Tool |
|------------|--------|----------|-----------------|
| HuggingFace Datasets | Arrow/Parquet | Pretraining, Finetuning | `convert_dataset_hf.py` |
| Databricks Delta Tables | Delta Lake | Enterprise data | `convert_delta_to_json.py` |
| Raw Text | `.txt` files | Custom pretraining | `convert_text_to_mds.py` |
| Local Files | JSONL, CSV, Parquet | Local development | `convert_dataset_json.py` |

**File Processing**: For raw text, the `ConcatTokensFromFilesDataset` reads files in 1MB chunks to avoid memory issues while tokenizing [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:75-77]().

**Sources:** [scripts/data_prep/README.md:7-53](), [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-118](), [scripts/data_prep/convert_delta_to_json.py:1-92]()

---

## Dataset Types and Classes

### StreamingTextDataset (Pretraining)

The `StreamingTextDataset` is a generic text dataset class using MosaicML's `StreamingDataset` [llmfoundry/data/text_data.py:38-39](). It handles on-the-fly tokenization of text samples or reading pre-tokenized binary data.

**Key Features:**
- **On-the-fly Tokenization**: Uses a HuggingFace tokenizer to process raw text fields [llmfoundry/data/text_data.py:42-43]().
- **Legacy Support**: Handles datasets written directly as bytes using `token_encoding_type` [llmfoundry/data/text_data.py:45-47]().
- **Multi-Stream**: Supports multiple `Stream` objects for upsampling or downsampling different data sources [llmfoundry/data/text_data.py:48-50]().

**Sources:** [llmfoundry/data/text_data.py:38-110]()

### StreamingPairsDataset (Contrastive Training)

Used for training models on pairs of queries and responses (e.g., embedding models or reward models) [llmfoundry/data/contrastive_pairs/dataloader.py:3-6]().

```mermaid
graph LR
    Sample["Sample"]
    TypeCheck["_get_contrastive_sample_type"]
    
    OneQueryOne["one_query_one_response<br/>(text_a, text_b)"]
    OneQueryMulti["one_query_multiple_responses<br/>(query, positive, negatives)"]
    
    Tokenize["_tokenize()"]
    
    Sample --> TypeCheck
    TypeCheck --> OneQueryOne
    TypeCheck --> OneQueryMulti
    OneQueryOne --> Tokenize
    OneQueryMulti --> Tokenize
```

**Key Features:**
- Supports query-response pairs (`text_a`, `text_b`) or query with multiple hard negatives [llmfoundry/data/contrastive_pairs/dataloader.py:49-52]().
- Handles prepending text to queries or passages and appending EOS tokens [llmfoundry/data/contrastive_pairs/dataloader.py:69-72]().
- Can shuffle and limit the number of hard negatives via `max_hard_negatives` [llmfoundry/data/contrastive_pairs/dataloader.py:66-68]().

**Sources:** [llmfoundry/data/contrastive_pairs/dataloader.py:31-162]()

---

## Data Conversion and Preparation

### Text to MDS Conversion

The `convert_text_to_mds.py` script provides a high-performance way to convert local or remote text files into MDS shards.

**Processing Pipeline:**
1. **Discovery**: `get_object_names` finds `.txt` files in local or remote (S3, OCI, etc.) folders [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:120-148]().
2. **Parallelization**: Tasks are split into groups for multi-process execution [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:150-201]().
3. **Tokenization**: `ConcatTokensFromFilesDataset` tokenizes text, prepending `bos_text` and appending `eos_text` [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-62]().
4. **Writing**: `MDSWriter` creates shards in temporary subdirectories [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:236-250]().
5. **Merging**: `merge_shard_groups` renames shards and creates a unified `index.json` [llmfoundry/utils/data_prep_utils.py:37-82]().

**Sources:** [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:1-250](), [llmfoundry/utils/data_prep_utils.py:37-82]()

### Delta Table to JSONL

For enterprise data residing in Databricks, `convert_delta_to_json.py` facilitates downloading Delta tables to local JSONL files for further conversion [scripts/data_prep/convert_delta_to_json.py:21-25]().

**Key Arguments:**
- `--delta_table_name`: Full UC path (`catalog.schema.table`) [scripts/data_prep/convert_delta_to_json.py:27-31]().
- `--batch_size`: Controls row chunks to avoid OOM during transmission [scripts/data_prep/convert_delta_to_json.py:45-50]().
- `--use_serverless`: Option to use Databricks serverless compute [scripts/data_prep/convert_delta_to_json.py:66-72]().

**Sources:** [scripts/data_prep/convert_delta_to_json.py:1-92]()

---

## Dataloader Construction

The `build_dataloader` function serves as the central entry point for creating data specifications from configuration [llmfoundry/data/dataloader.py:18-22]().

```mermaid
graph TD
    Config["YAML Config"]
    Registry["llmfoundry.registry.dataloaders"]
    
    Build["build_dataloader()"]
    
    Text["build_text_dataloader"]
    FT["build_finetuning_dataloader"]
    Pairs["build_pairs_dataloader"]
    
    Config --> Build
    Build --> Registry
    Registry --> Text
    Registry --> FT
    Registry --> Pairs
```

**Registry Mappings:**
- `text`: `build_text_dataloader` [llmfoundry/data/__init__.py:40]()
- `finetuning`: `build_finetuning_dataloader` [llmfoundry/data/__init__.py:41]()
- `contrastive_pairs`: `build_pairs_dataloader` [llmfoundry/data/__init__.py:42]()

**Sources:** [llmfoundry/data/dataloader.py:18-45](), [llmfoundry/data/__init__.py:1-51]()

---

## Summary: Core Components Reference

| Component | Purpose | Key File |
|-----------|---------|----------|
| `StreamingTextDataset` | Generic text streaming dataset | [llmfoundry/data/text_data.py:38-110]() |
| `StreamingPairsDataset` | Contrastive training dataset | [llmfoundry/data/contrastive_pairs/dataloader.py:62-90]() |
| `ConcatTokensFromFilesDataset` | Tokenizes and concatenates raw files | [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-118]() |
| `merge_shard_groups` | Merges parallel MDS output | [llmfoundry/utils/data_prep_utils.py:37-82]() |
| `build_dataloader` | Registry-based dataloader builder | [llmfoundry/data/dataloader.py:18-45]() |
| `convert_dataset_hf.py` | HF to MDS conversion script | [scripts/data_prep/convert_dataset_hf.py:1-64]() |

**Sources:** All files listed in table above.

---

# Page: Data Preparation and Conversion

# Data Preparation and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/callbacks/run_timeout_callback.py](llmfoundry/callbacks/run_timeout_callback.py)
- [llmfoundry/command_utils/data_prep/convert_dataset_hf.py](llmfoundry/command_utils/data_prep/convert_dataset_hf.py)
- [llmfoundry/command_utils/data_prep/convert_dataset_json.py](llmfoundry/command_utils/data_prep/convert_dataset_json.py)
- [llmfoundry/command_utils/data_prep/convert_delta_to_json.py](llmfoundry/command_utils/data_prep/convert_delta_to_json.py)
- [llmfoundry/command_utils/data_prep/convert_finetuning_dataset.py](llmfoundry/command_utils/data_prep/convert_finetuning_dataset.py)
- [llmfoundry/command_utils/data_prep/convert_text_to_mds.py](llmfoundry/command_utils/data_prep/convert_text_to_mds.py)
- [llmfoundry/data/data.py](llmfoundry/data/data.py)
- [llmfoundry/utils/data_prep_utils.py](llmfoundry/utils/data_prep_utils.py)
- [llmfoundry/utils/exceptions.py](llmfoundry/utils/exceptions.py)
- [llmfoundry/utils/logging_utils.py](llmfoundry/utils/logging_utils.py)
- [scripts/data_prep/README.md](scripts/data_prep/README.md)
- [scripts/data_prep/convert_dataset_hf.py](scripts/data_prep/convert_dataset_hf.py)
- [scripts/data_prep/convert_dataset_json.py](scripts/data_prep/convert_dataset_json.py)
- [scripts/data_prep/convert_delta_to_json.py](scripts/data_prep/convert_delta_to_json.py)
- [scripts/data_prep/convert_text_to_mds.py](scripts/data_prep/convert_text_to_mds.py)
- [scripts/data_prep/delta_to_contrastive_mds.py](scripts/data_prep/delta_to_contrastive_mds.py)
- [tests/a_scripts/data_prep/test_convert_delta_to_json.py](tests/a_scripts/data_prep/test_convert_delta_to_json.py)
- [tests/a_scripts/data_prep/test_convert_text_to_mds.py](tests/a_scripts/data_prep/test_convert_text_to_mds.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)
- [tests/utils/test_exceptions.py](tests/utils/test_exceptions.py)

</details>



Data preparation is a critical step in the LLM Foundry workflow, providing tools and scripts to convert various data formats into Mosaic Dataset Storage (MDS) format. This standardized format enables efficient streaming during model training, reducing I/O bottlenecks and improving training performance. This page covers the data preparation tooling available in LLM Foundry, including conversion utilities for text files, HuggingFace datasets, JSON files, and Databricks Delta tables.

For information about finetuning-specific dataset processing, see [Finetuning Datasets and Chat Templates](./2.2).

## Overview of Data Preparation in LLM Foundry

The data preparation system in LLM Foundry provides several conversion utilities that transform raw data into the optimized MDS format. These tools support various input formats and processing options, allowing for flexible data pipeline creation.

### Data Flow from Source to MDS
The following diagram bridges the natural language data sources to the specific code entities responsible for conversion.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        TextFiles["Raw Text Files (*.txt)"]
        HFDatasets["HuggingFace Datasets"]
        JSONFiles["JSON/JSONL Files"]
        DeltaTables["Databricks Delta Tables"]
    end

    subgraph "Code Entity Space: Scripts & Command Utils"
        Text2MDS["scripts/data_prep/convert_text_to_mds.py"]
        HF2MDS["scripts/data_prep/convert_dataset_hf.py"]
        JSON2MDS["scripts/data_prep/convert_dataset_json.py"]
        Delta2JSON["scripts/data_prep/convert_delta_to_json.py"]
        
        CmdHF["convert_dataset_hf_from_args"]
        CmdJSON["convert_dataset_json_from_args"]
        CmdText["convert_text_to_mds_from_args"]
        CmdDelta["convert_delta_to_json_from_args"]
    end

    subgraph "Output Format"
        MDS["StreamingDataset (MDS)"]
    end

    TextFiles --> Text2MDS
    HFDatasets --> HF2MDS
    JSONFiles --> JSON2MDS
    DeltaTables --> Delta2JSON

    Text2MDS -.-> CmdText
    HF2MDS -.-> CmdHF
    JSON2MDS -.-> CmdJSON
    Delta2JSON -.-> CmdDelta

    CmdText --> MDS
    CmdHF --> MDS
    CmdJSON --> MDS
    CmdDelta --> JSONFiles
```

Sources: [scripts/data_prep/convert_text_to_mds.py:9-135](), [scripts/data_prep/convert_dataset_hf.py:48-64](), [scripts/data_prep/convert_dataset_json.py:158-225](), [scripts/data_prep/convert_delta_to_json.py:12-91]()

## MDS Format

MDS (Mosaic Dataset Storage) is a streaming dataset format that optimizes data loading during training. It organizes data into shards for efficient parallel access and provides built-in support for compression and metadata.

Key advantages of MDS format include:
- Efficient streaming during training from local or cloud storage.
- Support for distributed training with deterministic shuffling.
- Built-in compression (e.g., zstd, gzip).
- High performance for multi-node, large-scale model training.

Sources: [scripts/data_prep/README.md:1-21]()

## Text to MDS Conversion

The most commonly used data preparation tool converts raw text files to MDS format, with optional tokenization and concatenation.

### Command-line Usage

```bash
python scripts/data_prep/convert_text_to_mds.py \
    --input_folder /path/to/text/files \
    --output_folder /path/to/output/mds \
    --tokenizer <tokenizer_name> \
    --concat_tokens <sequence_length> \
    --compression zstd
```

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--input_folder` | Directory containing text files (*.txt) to process. |
| `--output_folder` | Directory to write MDS output. |
| `--tokenizer` | HuggingFace tokenizer name (e.g., "mosaicml/mpt-7b"). |
| `--concat_tokens` | Maximum sequence length for concatenation. |
| `--bos_text` | Text to prepend to each example (optional). |
| `--eos_text` | Text to append to each example (optional). |
| `--use_tokenizer_eos` | Use the EOS token from the tokenizer. |
| `--no_wrap` | Prevent text examples from wrapping across training examples. |
| `--compression` | Compression algorithm (default: "zstd"). |
| `--processes` | Number of parallel processes to use. |

Sources: [scripts/data_prep/convert_text_to_mds.py:22-115]()

### Implementation Details: ConcatTokensFromFilesDataset

The text-to-MDS conversion utilizes the `ConcatTokensFromFilesDataset` class, which inherits from `AbstractConcatTokensDataset`. It reads files in 1MB chunks to maintain a low memory footprint while tokenizing.

```mermaid
flowchart TB
    subgraph "llmfoundry.command_utils.data_prep.convert_text_to_mds"
        DS["ConcatTokensFromFilesDataset"]
        DS -- "__iter__" --> ReadChunks["Read 1MB Chunk"]
        ReadChunks --> Tokenize["Tokenizer()"]
        Tokenize --> Buffer["Token Buffer"]
        Buffer --> CheckLen{"Buffer >= max_length?"}
        CheckLen -- "Yes" --> Yield["Yield {'tokens': ndarray}"]
        CheckLen -- "No" --> ReadChunks
    end
```

Sources: [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-118]()

## HuggingFace Dataset to MDS Conversion

This utility converts HuggingFace datasets (specifically optimized for C4 and The Pile) to MDS format.

### Command-line Usage

```bash
python scripts/data_prep/convert_dataset_hf.py \
  --dataset allenai/c4 --data_subset en \
  --out_root my-copy-c4 --splits train_small val_small \
  --concat_tokens 2048 --tokenizer EleutherAI/gpt-neox-20b \
  --compression zstd
```

### Implementation Logic
The script uses `convert_dataset_hf_from_args` to orchestrate the download and sharding. It handles specific HuggingFace dataset structures and allows for subset selection (e.g., "en" for C4).

Sources: [scripts/data_prep/convert_dataset_hf.py:9-64](), [scripts/data_prep/README.md:14-21]()

## JSON to MDS Conversion

This utility converts local JSON or JSONL files to MDS format. It supports two modes: `NO_CONCAT` (stores raw text) and `CONCAT_TOKENS` (stores tokenized sequences).

### ConcatMode Selection
- **NO_CONCAT**: The output MDS will have a `text` column of type `str`.
- **CONCAT_TOKENS**: The output MDS will have a `tokens` column of type `ndarray:int32`.

Sources: [llmfoundry/command_utils/data_prep/convert_dataset_json.py:18-129]()

## Delta Table to JSON Conversion

For data stored in Databricks, LLM Foundry provides a utility to fetch Delta Tables and convert them to JSONL format. This acts as an intermediate step before MDS conversion.

### Conversion Logic
The conversion uses either `dbconnect` or `dbsql` methods to interface with Databricks. It supports fetching via presigned URLs ("Cloud Fetch") for high-performance data transfer.

```mermaid
flowchart LR
    subgraph "Databricks Environment"
        DT["Delta Table"]
        Cluster["Databricks Cluster"]
    end

    subgraph "llmfoundry.command_utils.data_prep.convert_delta_to_json"
        FetchDT["fetch_DT()"]
        CollectCF["collect_as_cf()"]
        Download["download()"]
    end

    DT --> FetchDT
    FetchDT --> CollectCF
    CollectCF -- "Presigned URLs" --> Download
    Download --> JSONL["Local JSONL Files"]
```

### Key Functions
- `fetch_DT`: Entry point for downloading a Delta Table [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:433]().
- `collect_as_cf`: Monkey-patches `pyspark.sql.DataFrame` to support fetching results as presigned URLs [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:174-192]().
- `iterative_combine_jsons`: Merges partitioned JSONL files into a single final file [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:201-236]().

Sources: [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:80-192](), [scripts/data_prep/convert_delta_to_json.py:22-91]()

## Utility Components

### Shard Merging
When using multiple processes for conversion, each process writes to a subdirectory. The `merge_shard_groups` function is used to combine these into a single MDS dataset by renaming shards and updating the `index.json`.

Sources: [llmfoundry/utils/data_prep_utils.py:37-81]()

### Error Handling
The data preparation pipeline includes specific exceptions to handle common failures:
- `InputFolderMissingDataError`: Raised when the input folder is empty [llmfoundry/utils/exceptions.py:27]().
- `OutputFolderNotEmptyError`: Raised to prevent overwriting existing data [llmfoundry/utils/exceptions.py:28]().
- `DeltaTableNotFoundError`: Raised when the specified UC table cannot be found [llmfoundry/utils/exceptions.py:34]().
- `CannotUnicodeDecodeFile`: Raised when a text file contains invalid characters [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:104]().

Sources: [llmfoundry/utils/exceptions.py:22-35]()

---

# Page: Finetuning Datasets and Chat Templates

# Finetuning Datasets and Chat Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [llmfoundry/data/finetuning/dataloader.py](llmfoundry/data/finetuning/dataloader.py)
- [llmfoundry/data/finetuning/tasks.py](llmfoundry/data/finetuning/tasks.py)
- [scripts/data_prep/convert_finetuning_dataset.py](scripts/data_prep/convert_finetuning_dataset.py)
- [scripts/eval/yamls/hf_8bit_eval.yaml](scripts/eval/yamls/hf_8bit_eval.yaml)
- [scripts/eval/yamls/hf_eval.yaml](scripts/eval/yamls/hf_eval.yaml)
- [scripts/eval/yamls/hf_lora_eval.yml](scripts/eval/yamls/hf_lora_eval.yml)
- [scripts/eval/yamls/mpt_eval.yaml](scripts/eval/yamls/mpt_eval.yaml)
- [scripts/train/yamls/finetune/1b_local_data_sft.yaml](scripts/train/yamls/finetune/1b_local_data_sft.yaml)
- [scripts/train/yamls/finetune/7b_dolly_sft.yaml](scripts/train/yamls/finetune/7b_dolly_sft.yaml)
- [scripts/train/yamls/finetune/mpt-30b-instruct.yaml](scripts/train/yamls/finetune/mpt-30b-instruct.yaml)
- [scripts/train/yamls/finetune/mpt-7b_dolly_sft.yaml](scripts/train/yamls/finetune/mpt-7b_dolly_sft.yaml)
- [scripts/train/yamls/finetune/t5-small_dolly_sft.yaml](scripts/train/yamls/finetune/t5-small_dolly_sft.yaml)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_template_tokenization.py](tests/data/test_template_tokenization.py)

</details>



## Overview

The Finetuning Datasets system in LLM Foundry provides a comprehensive framework for preparing, processing, and loading datasets specifically designed for finetuning large language models. This system handles various dataset formats, provides efficient data loading mechanisms, and supports advanced optimizations like data packing to improve training efficiency.

The system is specifically focused on Supervised FineTuning (SFT), including instruction tuning and multi-turn chat finetuning. It bridges raw text data from sources like HuggingFace or local JSONL files into tokenized, training-ready batches.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        HF["HuggingFace Datasets"]
        JSONL["JSONL / CSV / Parquet"]
        MDS["Streaming MDS Files"]
    end

    subgraph "Code Entity Space: llmfoundry.data.finetuning"
        Task["tasks.py: dataset_constructor"]
        Prep["tasks.py: _get_example_type"]
        Tokenize["tasks.py: tokenize_formatted_example"]
        Collator["collator.py: Seq2SeqFinetuningCollator"]
        Pack["packing.py: BinPackCollator"]
    end

    HF --> Task
    JSONL --> Task
    MDS --> Task
    Task --> Prep
    Prep --> Tokenize
    Tokenize --> Collator
    Collator --> Pack
    Pack --> Training["Model Training Loop"]
```

Sources: [llmfoundry/data/finetuning/tasks.py:3-31](), [llmfoundry/data/finetuning/dataloader.py:56-143]()

## Dataset Formats

LLM Foundry supports two primary data schemas for finetuning: `prompt_response` and `chat`. The system automatically detects the format using `_get_example_type` [llmfoundry/data/finetuning/tasks.py:131-160]().

### Prompt-Response Format
This format consists of a single instruction (prompt) and its corresponding output (response). It is the standard for basic instruction tuning.

| Entity | Allowed Keys |
| :--- | :--- |
| **Prompt** | `prompt`, `input`, `instruction`, `question` |
| **Response** | `response`, `output`, `answer`, `completion` |

Sources: [llmfoundry/data/finetuning/tasks.py:115-118](), [llmfoundry/utils/exceptions.py:71-72]() (referenced in [llmfoundry/data/finetuning/tasks.py:69-92]())

### Chat Format
The chat format supports multi-turn conversations. Each example is a list of message dictionaries.

```mermaid
classDiagram
    class ChatExample {
        +list messages
    }
    class Message {
        +str role
        +str content
    }
    ChatExample *-- Message : contains
    note for Message "Roles: system, user, assistant, tool"
```

**Validation Rules:**
- The list of messages must contain at least 2 entries [llmfoundry/data/finetuning/tasks.py:190-191]().
- The last message role must be `assistant` [llmfoundry/data/finetuning/tasks.py:196-200]().
- Roles must alternate; consecutive messages cannot have the same role [llmfoundry/data/finetuning/tasks.py:222-226]().

Sources: [llmfoundry/data/finetuning/tasks.py:184-230]()

## Chat Templates and Tokenization

When using the `chat` format, the system must convert the structured message list into a single string for the model. This is handled by `tokenize_formatted_example` [llmfoundry/data/finetuning/tasks.py:433]().

### The Default Template
If the tokenizer does not have a native `chat_template`, LLM Foundry uses a default Jinja2 template based on the ChatML format:
`[llmfoundry/data/finetuning/tasks.py:121-128]()`
```jinja
{% for message in messages %}
{{'<|im_start|>' + message['role'] + '\n' + message['content'] + '<|im_end|>' + '\n'}}
{% endfor %}
{% if add_generation_prompt %}
{{ '<|im_start|>assistant\n' }}
{% endif %}
```

### Multi-turn Slicing
For multi-turn conversations, the function `_slice_chat_formatted_example` breaks the conversation into "turns" where each turn ends with an assistant response [llmfoundry/data/finetuning/tasks.py:364-430](). This allows the model to be trained on every assistant response in a long dialogue, rather than just the final one.

Sources: [llmfoundry/data/finetuning/tasks.py:121-128](), [llmfoundry/data/finetuning/tasks.py:364-430](), [llmfoundry/data/finetuning/tasks.py:433-465]()

## Data Collation and Loss Masking

The `Seq2SeqFinetuningCollator` [llmfoundry/data/finetuning/collator.py:196]() prepares the tokenized examples for the model. Its most critical role is managing the `labels` tensor for loss calculation.

### Target Settings
You can control which tokens contribute to the loss via two parameters:
1.  **`target_prompts`**: Determines if the model should learn to predict the prompt tokens. Defaults to `"none"` [llmfoundry/data/finetuning/tasks.py:113]().
2.  **`target_responses`**: Determines which responses in a multi-turn chat are trained. Defaults to `"last"` [llmfoundry/data/finetuning/tasks.py:112]().

Tokens that are not targets are masked with `CROSS_ENTROPY_IGNORE_INDEX` (-100), so they do not contribute to the gradient [llmfoundry/data/finetuning/collator.py:449-453]().

### Decoder-Only vs. Encoder-Decoder
- **Decoder-only**: The prompt and response are concatenated. Loss is typically calculated only on the response tokens [llmfoundry/data/finetuning/collator.py:633-705]().
- **Encoder-Decoder**: The prompt is fed to the encoder, and the response is the target for the decoder [llmfoundry/data/finetuning/collator.py:708-768]().

Sources: [llmfoundry/data/finetuning/collator.py:196-250](), [llmfoundry/data/finetuning/collator.py:449-453](), [llmfoundry/data/finetuning/tasks.py:112-113]()

## Data Packing Optimization

To maximize hardware utilization, LLM Foundry supports **Packing**. Instead of padding every sequence to `max_seq_len`, multiple short examples are concatenated into a single sequence.

```mermaid
flowchart LR
    subgraph "Standard Batching"
        S1["Seq 1 (512) + Pad (1536)"]
        S2["Seq 2 (1024) + Pad (1024)"]
    end

    subgraph "Packed Batching (BinPackCollator)"
        P1["Seq 1 (512) + Seq 2 (1024) + Seq 3 (512)"]
    end

    S1 --> Waste["High Padding Waste"]
    P1 --> Efficiency["Minimal Padding"]
```

### BinPackCollator
The `BinPackCollator` [llmfoundry/data/packing.py:171]() uses a "First Fit Decreasing" algorithm to pack examples into "bins" of size `max_seq_len`. 

### Auto Packing
Setting `packing_ratio: 'auto'` in the config triggers `auto_packing_ratio` [llmfoundry/data/packing.py:364](). This function profiles a subset of the dataset to find the highest ratio that results in zero or minimal wasted tokens.

Sources: [llmfoundry/data/packing.py:171-250](), [llmfoundry/data/packing.py:364-415](), [llmfoundry/data/finetuning/dataloader.py:124-143]()

## Building the Dataloader

The entry point for finetuning data is `build_finetuning_dataloader` [llmfoundry/data/finetuning/dataloader.py:56](). It orchestrates the entire flow:

1.  **Dataset Construction**: Calls `dataset_constructor` to load data from HuggingFace or a `StreamingDataset` [llmfoundry/data/finetuning/dataloader.py:215-273]().
2.  **Preprocessing**: Applies the `preprocessing_fn` specified in the YAML [llmfoundry/data/finetuning/dataloader.py:89-99]().
3.  **Collation Setup**: Initializes `Seq2SeqFinetuningCollator` [llmfoundry/data/finetuning/dataloader.py:295-310]().
4.  **Packing Wrapper**: If `packing_ratio` is set, wraps the collator in a `BinPackCollator` [llmfoundry/data/finetuning/dataloader.py:312-340]().

### YAML Configuration Example
```yaml
train_loader:
  name: finetuning
  dataset:
    hf_name: mosaicml/dolly_hhrlhf
    split: train
    max_seq_len: 2048
    decoder_only_format: true
    target_responses: last
    target_prompts: none
    packing_ratio: auto
```

Sources: [llmfoundry/data/finetuning/dataloader.py:56-173](), [scripts/train/yamls/finetune/mpt-7b_dolly_sft.yaml:32-53]()

---

# Page: Dataloaders and Streaming

# Dataloaders and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [llmfoundry/data/__init__.py](llmfoundry/data/__init__.py)
- [llmfoundry/data/contrastive_pairs/dataloader.py](llmfoundry/data/contrastive_pairs/dataloader.py)
- [llmfoundry/data/dataloader.py](llmfoundry/data/dataloader.py)
- [llmfoundry/data/finetuning/dataloader.py](llmfoundry/data/finetuning/dataloader.py)
- [llmfoundry/data/finetuning/tasks.py](llmfoundry/data/finetuning/tasks.py)
- [llmfoundry/data/text_data.py](llmfoundry/data/text_data.py)
- [llmfoundry/metrics/token_acc.py](llmfoundry/metrics/token_acc.py)
- [llmfoundry/tokenizers/__init__.py](llmfoundry/tokenizers/__init__.py)
- [llmfoundry/tokenizers/tiktoken.py](llmfoundry/tokenizers/tiktoken.py)
- [llmfoundry/tokenizers/utils.py](llmfoundry/tokenizers/utils.py)
- [llmfoundry/utils/huggingface_hub_utils.py](llmfoundry/utils/huggingface_hub_utils.py)
- [scripts/data_prep/convert_finetuning_dataset.py](scripts/data_prep/convert_finetuning_dataset.py)
- [scripts/misc/update_hub_code.py](scripts/misc/update_hub_code.py)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_template_tokenization.py](tests/data/test_template_tokenization.py)
- [tests/metrics/test_token_acc.py](tests/metrics/test_token_acc.py)
- [tests/tokenizers/test_registry.py](tests/tokenizers/test_registry.py)
- [tests/tokenizers/test_tiktoken.py](tests/tokenizers/test_tiktoken.py)
- [tests/tokenizers/test_tokenizer.py](tests/tokenizers/test_tokenizer.py)
- [tests/utils/test_huggingface_hub_utils.py](tests/utils/test_huggingface_hub_utils.py)

</details>



This page explains how LLM Foundry constructs dataloaders for training and evaluation, focusing on the `StreamingDataset` architecture, distributed data loading strategies, and configuration options. For information about converting raw data into streaming format, see [Data Preparation and Conversion](#2.1). For details on chat templates and finetuning data formatting, see [Finetuning Datasets and Chat Templates](#2.2). For data packing optimizations, see [Data Packing and Optimization](#2.4).

## Overview

LLM Foundry uses [MosaicML Streaming](https://github.com/mosaicml/streaming) as the foundation for all dataloaders, enabling efficient streaming from remote storage (S3, GCS, Azure, etc.) to local compute, with support for distributed training, shuffling, and deterministic resumption. The system provides two primary dataset types:

1. **`StreamingTextDataset`** - for pretraining on raw text data [llmfoundry/data/text_data.py:38-110]()
2. **`StreamingFinetuningDataset`** - for instruction tuning with prompt/call-and-response or chat-formatted data [llmfoundry/data/finetuning/tasks.py:546-651]()

Both inherit from the `streaming.StreamingDataset` base class and integrate with PyTorch's `DataLoader` via Composer's `DataSpec` abstraction.

Sources: [llmfoundry/data/text_data.py:38-110](), [llmfoundry/data/finetuning/tasks.py:546-651]()

## Dataloader Construction Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        BuildDataloader["build_dataloader()<br/>(dataloader.py:18)"]
        Registry["registry.dataloaders<br/>(Registry System)"]
    end
    
    subgraph "Builder Functions"
        BuildText["build_text_dataloader()<br/>(text_data.py:304)"]
        BuildFinetuning["build_finetuning_dataloader()<br/>(finetuning/dataloader.py:56)"]
        BuildPairs["build_pairs_dataloader()<br/>(contrastive_pairs/dataloader.py:185)"]
    end
    
    subgraph "Dataset Classes"
        StreamingText["StreamingTextDataset<br/>(text_data.py:38)"]
        StreamingFT["StreamingFinetuningDataset<br/>(finetuning/tasks.py:546)"]
        StreamingPairs["StreamingPairsDataset<br/>(contrastive_pairs/dataloader.py:62)"]
    end
    
    subgraph "Base Infrastructure"
        StreamingBase["streaming.StreamingDataset<br/>(External Library)"]
        PyTorchDL["torch.utils.data.DataLoader"]
        DataSpec["composer.DataSpec"]
    end
    
    BuildDataloader --> Registry
    Registry --> BuildText
    Registry --> BuildFinetuning
    Registry --> BuildPairs
    
    BuildText --> StreamingText
    BuildFinetuning --> StreamingFT
    BuildPairs --> StreamingPairs
    
    StreamingText --> StreamingBase
    StreamingFT --> StreamingBase
    StreamingPairs --> StreamingBase
    
    BuildText --> PyTorchDL
    BuildFinetuning --> PyTorchDL
    BuildPairs --> PyTorchDL
    
    PyTorchDL --> DataSpec
```

**Figure 1: Dataloader Construction Flow**

The construction follows a registry-based pattern where `build_dataloader` dispatches to specific builder functions based on the `name` field in the configuration [llmfoundry/data/dataloader.py:31-45](). Each builder function instantiates the appropriate dataset class and wraps it in a PyTorch `DataLoader`, then returns a `DataSpec` for Composer integration [llmfoundry/data/text_data.py:304-402]().

Sources: [llmfoundry/data/dataloader.py:18-46](), [llmfoundry/data/text_data.py:304-402](), [llmfoundry/data/finetuning/dataloader.py:56-66]()

## StreamingTextDataset

### Purpose and Usage

`StreamingTextDataset` is designed for **pretraining** on large corpora of tokenized text. It expects data in MDS (MosaicML Dataset Streaming) format with either:
- `text` field (raw text, tokenized on-the-fly) [llmfoundry/data/text_data.py:198-210]()
- `tokens` field (pre-tokenized sequences) [llmfoundry/data/text_data.py:212-227]()

Sources: [llmfoundry/data/text_data.py:38-110]()

### Key Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tokenizer` | `PreTrainedTokenizerBase` | HuggingFace tokenizer for processing text [llmfoundry/data/text_data.py:114]() |
| `max_seq_len` | `int` | Maximum sequence length for samples [llmfoundry/data/text_data.py:115]() |
| `remote` | `str` | Remote path to stream data from [llmfoundry/data/text_data.py:118]() |
| `local` | `str` | Local directory for caching shards [llmfoundry/data/text_data.py:119]() |
| `streams` | `Sequence[Stream]` | Multiple streams for multi-dataset training [llmfoundry/data/text_data.py:117]() |
| `replication` | `int` | Consecutive devices receiving same samples (for TP/SP) [llmfoundry/data/text_data.py:104-106]() |

Sources: [llmfoundry/data/text_data.py:112-132]()

### Data Format Requirements

```mermaid
graph LR
    subgraph "MDS Shard Format"
        Shard["MDS Shard File"]
    end
    
    subgraph "Sample Content Options"
        TextField["{'text': str}<br/>Raw text"]
        TokensField["{'tokens': bytes/ndarray}<br/>Pre-tokenized"]
    end
    
    subgraph "Processing"
        Tokenize["_tokenize()<br/>(text_data.py:198)"]
        ReadBinary["_read_binary_tokenized_sample()<br/>(text_data.py:212)"]
    end
    
    subgraph "Output"
        TokenSample["{'input_ids': Tensor,<br/>'attention_mask': Tensor,<br/>...}"]
    end
    
    Shard --> TextField
    Shard --> TokensField
    
    TextField --> Tokenize
    TokensField --> ReadBinary
    
    Tokenize --> TokenSample
    ReadBinary --> TokenSample
```

**Figure 2: StreamingTextDataset Data Flow**

The `__getitem__` method checks for `text` or `tokens` keys and processes accordingly [llmfoundry/data/text_data.py:230-241](). Pre-tokenized data can be stored as numpy arrays or legacy bytes format [llmfoundry/data/text_data.py:212-227]().

Sources: [llmfoundry/data/text_data.py:230-241](), [llmfoundry/data/text_data.py:198-210](), [llmfoundry/data/text_data.py:212-227]()

## StreamingFinetuningDataset

### Purpose and Usage

`StreamingFinetuningDataset` is designed for **instruction tuning** and supports two data formats:
1. **Prompt-response pairs**: `{'prompt': str, 'response': str}` [llmfoundry/data/finetuning/tasks.py:152-157]()
2. **Chat format**: `{'messages': [{'role': str, 'content': str}, ...]}` [llmfoundry/data/finetuning/tasks.py:145-151]()

Sources: [llmfoundry/data/finetuning/tasks.py:546-741]()

### Data Processing Flow

```mermaid
graph TB
    subgraph "Input Formats"
        RawFormat["Raw Format:<br/>{'prompt': str, 'response': str}<br/>or<br/>{'messages': [...]"}
        PreTokenized["Pre-tokenized:<br/>{'turns': [{<br/>  'input_ids': list,<br/>  'labels': list<br/>}]}"]
        LegacyFormat["Legacy Format:<br/>{'input_ids': bytes/ndarray,<br/>'labels': bytes/ndarray}"]
    end
    
    subgraph "Processing"
        GetItem["__getitem__(idx)<br/>(tasks.py:702)"]
        Tokenize["tokenize_example()<br/>(tasks.py:698)"]
        ConvertLegacy["Convert to turns format<br/>(tasks.py:728)"]
    end
    
    subgraph "Output"
        TurnsFormat["{'turns': [{<br/>  'input_ids': list[int],<br/>  'labels': list[int]<br/>}]}"]
    end
    
    RawFormat --> GetItem
    PreTokenized --> GetItem
    LegacyFormat --> GetItem
    
    GetItem --> Tokenize
    GetItem --> ConvertLegacy
    
    Tokenize --> TurnsFormat
    ConvertLegacy --> TurnsFormat
    PreTokenized --> TurnsFormat
```

**Figure 3: StreamingFinetuningDataset Processing**

The `__getitem__` method handles three input formats and normalizes them to a consistent `turns` representation for downstream collation [llmfoundry/data/finetuning/tasks.py:702-730]().

Sources: [llmfoundry/data/finetuning/tasks.py:702-730]()

### Tokenization with Chat Templates

For chat-formatted data, the dataset applies the tokenizer's chat template:

1. **`_get_example_type`**: Detects if input is prompt-response or chat format [llmfoundry/data/finetuning/tasks.py:131-160]().
2. **`_validate_chat_formatted_example`**: Validates chat structure (roles, content, ordering) [llmfoundry/data/finetuning/tasks.py:184-219]().
3. **`_slice_chat_formatted_example`**: Splits multi-turn conversations into prompt-response pairs using `tokenizer.apply_chat_template` [llmfoundry/data/finetuning/tasks.py:221-311]().
4. **`_tokenize_chat_formatted_example`**: Tokenizes each turn without special tokens (already in template) [llmfoundry/data/finetuning/tasks.py:363-393]().

Sources: [llmfoundry/data/finetuning/tasks.py:131-393]()

## Multi-Stream Support

Both dataset types support **multi-stream configurations** for training on multiple datasets simultaneously with different sampling weights.

```mermaid
graph TB
    subgraph "Configuration"
        StreamsConfig["streams:<br/>  stream_a:<br/>    remote: s3://bucket-a<br/>    local: /tmp/a<br/>    proportion: 0.7<br/>  stream_b:<br/>    remote: s3://bucket-b<br/>    local: /tmp/b<br/>    proportion: 0.3"]
    end
    
    subgraph "Stream Construction"
        BuildStreams["build_streams()<br/>(text_data.py:293)"]
        StreamObjects["[Stream(...),<br/> Stream(...)]"]
    end
    
    subgraph "Dataset"
        Dataset["StreamingDataset<br/>(streams=streams)"]
        Sampling["Sampling Logic:<br/>- balanced<br/>- fixed"]
    end
    
    subgraph "Iteration"
        Iterator["Dataset Iterator"]
        Sample1["Sample from stream_a"]
        Sample2["Sample from stream_b"]
    end
    
    StreamsConfig --> BuildStreams
    BuildStreams --> StreamObjects
    StreamObjects --> Dataset
    Dataset --> Sampling
    Sampling --> Iterator
    Iterator --> Sample1
    Iterator --> Sample2
```

**Figure 4: Multi-Stream Architecture**

The `build_streams` function converts stream configurations into `streaming.Stream` objects [llmfoundry/data/text_data.py:293-301]().

Sources: [llmfoundry/data/text_data.py:293-301](), [llmfoundry/data/text_data.py:332-358]()

## Distributed Training Strategies

### Partitioning and Replication

LLM Foundry handles distributed data loading through mechanisms like `replication`, which determines how many consecutive devices will receive the same samples [llmfoundry/data/text_data.py:104-106](). This is critical for training with tensor or sequence parallelism [llmfoundry/data/text_data.py:106-107]().

```mermaid
graph TB
    subgraph "World Size = 8, Replication = 2"
        Dataset["Full Dataset<br/>(1000 samples)"]
    end
    
    subgraph "Partitioning (4 partitions)"
        P0["Partition 0<br/>(250 samples)"]
        P1["Partition 1<br/>(250 samples)"]
        P2["Partition 2<br/>(250 samples)"]
        P3["Partition 3<br/>(250 samples)"]
    end
    
    subgraph "Device Assignment"
        D0["Device 0<br/>(replica 0)"]
        D1["Device 1<br/>(replica 0)"]
        D2["Device 2<br/>(replica 1)"]
        D3["Device 3<br/>(replica 1)"]
        D4["Device 4<br/>(replica 2)"]
        D5["Device 5<br/>(replica 2)"]
        D6["Device 6<br/>(replica 3)"]
        D7["Device 7<br/>(replica 3)"]
    end
    
    Dataset --> P0
    Dataset --> P1
    Dataset --> P2
    Dataset --> P3
    
    P0 --> D0
    P0 --> D1
    P1 --> D2
    P1 --> D3
    P2 --> D4
    P2 --> D5
    P3 --> D6
    P3 --> D7
```

**Figure 5: Data Partitioning with Replication**

Sources: [llmfoundry/data/text_data.py:104-109](), [llmfoundry/data/finetuning/tasks.py:607-609]()

## Streaming from Remote Storage

### Remote-to-Local Flow

```mermaid
graph TB
    subgraph "Remote Storage"
        S3["S3/GCS/Azure<br/>MDS Shards"]
    end
    
    subgraph "Local Cache"
        Cache["local path<br/>(e.g., /tmp/cache)"]
        Eviction["LRU Eviction<br/>(cache_limit)"]
    end
    
    subgraph "StreamingDataset"
        Predownload["Predownload Logic<br/>(predownload param)"]
        ShardFetch["Shard Fetching"]
        Iterator["Sample Iterator"]
    end
    
    subgraph "Training"
        Batch["Training Batch"]
    end
    
    S3 --> ShardFetch
    ShardFetch --> Cache
    Cache --> Eviction
    Cache --> Iterator
    Predownload --> ShardFetch
    Iterator --> Batch
    
    Eviction -.manages.-> Cache
```

**Figure 6: Streaming Data Pipeline**

The `StreamingDataset` automatically downloads shards from remote storage to local cache [llmfoundry/data/text_data.py:54-56]().

Sources: [llmfoundry/data/text_data.py:112-196]()

## Collation and Batching

### ConcatenatedSequenceCollatorWrapper

For pretraining with concatenated sequences, a special wrapper adds `sequence_id` to batches to mark sequence boundaries [llmfoundry/data/text_data.py:244-250]().

Sources: [llmfoundry/data/text_data.py:244-291]()

## DataSpec Integration

All dataloader builders return a `composer.DataSpec` object, which wraps the PyTorch `DataLoader` with additional metadata like `get_num_tokens_in_batch` [llmfoundry/data/text_data.py:394-402]().

```mermaid
graph TB
    subgraph "Builder Output"
        DataSpec["DataSpec<br/>(Composer abstraction)"]
    end
    
    subgraph "DataSpec Contents"
        DataLoader["dataloader:<br/>PyTorch DataLoader"]
        GetNumTokens["get_num_tokens_in_batch:<br/>Callable (optional)"]
        DeviceTxfm["device_transforms:<br/>List (optional)"]
        Split["split_batch:<br/>Callable (optional)"]
    end
    
    subgraph "Usage in Training"
        Trainer["Composer Trainer"]
        TrainLoop["Training Loop"]
    end
    
    DataSpec --> DataLoader
    DataSpec --> GetNumTokens
    DataSpec --> DeviceTxfm
    DataSpec --> Split
    
    DataSpec --> Trainer
    Trainer --> TrainLoop
```

**Figure 7: DataSpec Wrapper**

Sources: [llmfoundry/data/text_data.py:394-402](), [llmfoundry/data/finetuning/dataloader.py:359-367]()

## Resumption and State Management

### State Dictionary Structure

`StreamingFinetuningDataset` overrides `state_dict` to account for `packing_ratio` [llmfoundry/data/finetuning/tasks.py:732-740]().

```python
def state_dict(self, num_samples: int, from_beginning: bool) -> dict[str, Any]:
    if self.packing_ratio is not None:
        num_samples = int(self.packing_ratio * num_samples)
    
    return super().state_dict(
        num_samples=num_samples,
        from_beginning=from_beginning,
    )
```

Sources: [llmfoundry/data/finetuning/tasks.py:732-740]()

---

# Page: Data Packing and Optimization

# Data Packing and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/data/finetuning/collator.py](llmfoundry/data/finetuning/collator.py)
- [llmfoundry/data/finetuning/dataloader.py](llmfoundry/data/finetuning/dataloader.py)
- [llmfoundry/data/finetuning/tasks.py](llmfoundry/data/finetuning/tasks.py)
- [llmfoundry/data/packing.py](llmfoundry/data/packing.py)
- [llmfoundry/data/utils.py](llmfoundry/data/utils.py)
- [scripts/data_prep/convert_finetuning_dataset.py](scripts/data_prep/convert_finetuning_dataset.py)
- [scripts/misc/profile_packing.py](scripts/misc/profile_packing.py)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_packing.py](tests/data/test_packing.py)
- [tests/data/test_template_tokenization.py](tests/data/test_template_tokenization.py)

</details>



## Purpose and Scope

This page covers the data packing system in LLM Foundry, which reduces padding waste and improves training efficiency by combining multiple short examples into fixed-size bins. The system uses a first-fit bin packing algorithm implemented in `BinPackCollator` and provides automatic packing ratio selection via `auto_packing_ratio`. For general information about dataloaders and streaming datasets, see [2.3](). For information about the base collators that packing wraps, see [2.2]().

**Sources:** [llmfoundry/data/packing.py:1-21](), [llmfoundry/data/finetuning/dataloader.py:124-143]()

---

## Overview of Data Packing

### Problem Statement

In language model training, examples have varying lengths. When batching examples together, shorter sequences must be padded to match the longest sequence in the batch. This padding creates two types of inefficiency:

1. **Padding tokens**: Tokens that don't contribute to training but consume memory and computation.
2. **Wasted opportunities**: Short examples could be combined to better utilize the `max_seq_len`.

### Solution: Bin Packing

Packing solves this by combining multiple short examples into "bins" of size `max_seq_len`. Each bin contains one or more complete examples concatenated together, separated by `sequence_id` markers to prevent attention across example boundaries [llmfoundry/data/packing.py:101-107]().

### Key Metrics

The packing system tracks three metrics:

| Metric | Formula | Meaning |
|--------|---------|---------|
| **Efficiency** | `n_packed_tokens / (max_seq_len × n_packed_examples)` | Percentage of bin capacity actually used [llmfoundry/data/packing.py:82-85]() |
| **Padding** | `1 - efficiency` | Percentage of tokens that are padding. |
| **Waste** | `1 - (n_packed_tokens / n_total_tokens)` | Percentage of input tokens not included in output bins [llmfoundry/data/packing.py:78-79]() |

**Sources:** [llmfoundry/data/packing.py:78-85]()

---

## BinPackCollator Architecture

### Class Structure

```mermaid
graph TB
    BaseCollator["Base Collator<br/>(e.g., Seq2SeqFinetuningCollator)"]
    BinPackCollator["BinPackCollator<br/>llmfoundry.data.packing"]
    LossWrapper["LossGeneratingTokensCollatorWrapper<br/>llmfoundry.data.utils"]
    DataLoader["torch.utils.data.DataLoader"]
    
    BaseCollator --> BinPackCollator
    BinPackCollator --> LossWrapper
    LossWrapper --> DataLoader
    
    BinPackCollator -.properties.-> Metrics["Metrics:<br/>- efficiency<br/>- waste<br/>- n_packed_tokens<br/>- n_packed_examples"]
    BinPackCollator -.internal.-> LeftoverBins["_leftover_bins<br/>Partial bins carried forward"]
```

**Diagram: BinPackCollator wrapping hierarchy and key properties**

**Sources:** [llmfoundry/data/packing.py:24-112](), [llmfoundry/data/utils.py:23-42]()

### Core Initialization Parameters

The `BinPackCollator` constructor [llmfoundry/data/packing.py:40-49]() accepts:

- `collator`: The base collator to use.
- `target_batch_size`: The number of bins to produce.
- `max_seq_len`: The maximum sequence length of a bin.
- `pad_token_id`: The padding token id.
- `padding_side`: The side to pad on.
- `max_leftover_bins_to_keep`: The number of leftover bins to keep for future batches.
- `is_profiling`: Whether the collator is being used for profiling mode.

**Sources:** [llmfoundry/data/packing.py:40-49]()

### Packing Pipeline

```mermaid
flowchart TD
    Input["Input: Raw batch<br/>from base collator"]
    Trim["_trim_batch()<br/>Remove padding,<br/>extract sizes"]
    Pack["_pack_trimmed_examples()<br/>Combine examples into bins"]
    FirstFit["_first_fit_bin_packing()<br/>Bin packing logic"]
    Repad["_convert_to_batch()<br/>Re-pad bins to max_seq_len"]
    Output["Output: Packed batch"]
    
    Input --> Trim
    Trim --> Pack
    Pack --> FirstFit
    FirstFit --> Repad
    Repad --> Output
    
    Leftovers["_leftover_bins<br/>(carried to next batch)"]
    FirstFit --> Leftovers
    Leftovers -.reused.-> FirstFit
```

**Diagram: BinPackCollator processing pipeline**

**Sources:** [llmfoundry/data/packing.py:94-152]()

---

## First-Fit Bin Packing Algorithm

### Algorithm Overview

The `_first_fit_bin_packing` method [llmfoundry/data/packing.py:173-279]() implements a classic first-fit decreasing algorithm:

1. **Sort examples** by size in descending order [llmfoundry/data/packing.py:189-193]().
2. **For each example**, attempt to add it to the first existing bin that has room [llmfoundry/data/packing.py:236-250]().
3. **If no bin has room**, create a new bin if the target batch size hasn't been reached [llmfoundry/data/packing.py:252-254]().
4. **Return** the bins, token counts, and updated leftovers [llmfoundry/data/packing.py:273-279]().

**Sources:** [llmfoundry/data/packing.py:173-279]()

### Bin Combination Logic

When combining examples into a bin, the `_combine_in_place` function [llmfoundry/data/packing.py:323-340]() handles the following:

- `input_ids`: Concatenated.
- `labels`: Concatenated, but the first token of the new example is set to `CROSS_ENTROPY_IGNORE_INDEX` to prevent loss calculation across boundaries [llmfoundry/data/packing.py:333-335]().
- `sequence_id`: Incremented to distinguish unique sequences within the same bin [llmfoundry/data/packing.py:337-338]().

**Sources:** [llmfoundry/data/packing.py:323-340]()

---

## Automatic Packing Ratio Selection

### The Packing Ratio Concept

The **packing ratio** is the multiplier applied to `device_batch_size` to determine how many raw examples to fetch [llmfoundry/data/finetuning/dataloader.py:124-129]().

### auto_packing_ratio Function

The `auto_packing_ratio` function [llmfoundry/data/packing.py:364-449]() automates the selection of this ratio:

1. **Profile multiple ratios**: Calls `profile_packing` for a range of ratios [llmfoundry/data/packing.py:428-435]().
2. **Select optimal**: Chooses the highest packing ratio that results in zero waste [llmfoundry/data/packing.py:436]().
3. **Synchronize**: In distributed training, it takes the minimum ratio across all ranks to ensure consistency [llmfoundry/data/packing.py:438-444]().

**Sources:** [llmfoundry/data/packing.py:364-449](), [tests/data/test_packing.py:118-134]()

---

## profile_packing Function

### Workflow

The `profile_packing` function [llmfoundry/data/packing.py:452-596]() simulates the packing process to evaluate efficiency:

1. **Setup**: Builds a temporary dataloader with packing disabled [llmfoundry/data/packing.py:488-548]().
2. **Fetch**: Collects a large sample of raw examples [llmfoundry/data/packing.py:554-566]().
3. **Simulate**: Iterates through a range of packing ratios, using `BinPackCollator` in `is_profiling` mode to calculate padding and waste without tensor concatenation [llmfoundry/data/packing.py:576-596]().

**Sources:** [llmfoundry/data/packing.py:452-596]()

---

## Integration with Training Pipeline

### Collator Wrapping Hierarchy

```mermaid
graph TB
    Seq2Seq["Seq2SeqFinetuningCollator<br/>llmfoundry.data.finetuning.collator"]
    BinPack["BinPackCollator<br/>llmfoundry.data.packing"]
    LossWrapper["LossGeneratingTokensCollatorWrapper<br/>llmfoundry.data.utils"]
    DataLoader["torch.utils.data.DataLoader"]
    
    Seq2Seq -->|wrapped by| BinPack
    BinPack -->|wrapped by| LossWrapper
    LossWrapper -->|collate_fn| DataLoader
    
    BinPack -.configuration.-> PackConfig["Configuration:<br/>- packing_ratio<br/>- max_leftover_bins_to_keep"]
    LossWrapper -.adds to batch.-> TokenCounts["Batch fields:<br/>- total_tokens<br/>- loss_generating_tokens"]
```

**Diagram: Complete collator wrapping for packed dataloaders**

**Sources:** [llmfoundry/data/finetuning/dataloader.py:254-282](), [llmfoundry/data/utils.py:23-42]()

### Token Counting

The `LossGeneratingTokensCollatorWrapper` [llmfoundry/data/utils.py:23-70]() ensures that throughput metrics remain accurate when examples are packed. It uses `get_tokens_per_batch_func` [llmfoundry/data/utils.py:134-196]() to count non-padding and loss-generating tokens.

**Sources:** [llmfoundry/data/utils.py:23-70](), [llmfoundry/data/utils.py:134-196]()

---

## Usage and Configuration

### YAML Configuration

In the training YAML, packing is configured under the `dataset` section of the dataloader:

```yaml
train_loader:
  dataset:
    packing_ratio: auto  # Or a float value like 2.0
    max_seq_len: 2048
    max_leftover_bins_to_keep: 10
```

**Sources:** [llmfoundry/data/finetuning/dataloader.py:45-53](), [llmfoundry/data/finetuning/dataloader.py:124-143]()

### Manual Profiling

The script `scripts/misc/profile_packing.py` allows users to manually inspect the trade-offs between different packing ratios for their specific dataset and configuration [scripts/misc/profile_packing.py:1-114]().

**Sources:** [scripts/misc/profile_packing.py:1-114]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfoundry/command_utils/data_prep/convert_delta_to_contrastive_mds.py](llmfoundry/command_utils/data_prep/convert_delta_to_contrastive_mds.py)
- [llmfoundry/data/contrastive_pairs/__init__.py](llmfoundry/data/contrastive_pairs/__init__.py)
- [llmfoundry/models/__init__.py](llmfoundry/models/__init__.py)
- [llmfoundry/models/hf/hf_base.py](llmfoundry/models/hf/hf_base.py)
- [llmfoundry/models/hf/hf_causal_lm.py](llmfoundry/models/hf/hf_causal_lm.py)
- [llmfoundry/models/hf/hf_fsdp.py](llmfoundry/models/hf/hf_fsdp.py)
- [llmfoundry/models/layers/attention.py](llmfoundry/models/layers/attention.py)
- [llmfoundry/models/layers/blocks.py](llmfoundry/models/layers/blocks.py)
- [llmfoundry/models/llm_embed/README.md](llmfoundry/models/llm_embed/README.md)
- [llmfoundry/models/llm_embed/__init__.py](llmfoundry/models/llm_embed/__init__.py)
- [llmfoundry/models/mpt/configuration_mpt.py](llmfoundry/models/mpt/configuration_mpt.py)
- [llmfoundry/models/mpt/modeling_mpt.py](llmfoundry/models/mpt/modeling_mpt.py)
- [setup.py](setup.py)
- [tests/models/hf/test_hf_base.py](tests/models/hf/test_hf_base.py)
- [tests/models/hf/test_hf_config.py](tests/models/hf/test_hf_config.py)
- [tests/models/test_model.py](tests/models/test_model.py)

</details>



This page provides an overview of the model architectures and implementations available in LLM Foundry. It focuses on the core MPT (Mosaic Pretrained Transformer) architecture and HuggingFace model integrations, detailing their structures, configurations, and capabilities.

## Model Architecture Overview

LLM Foundry primarily supports two types of model architectures:

1.  **MPT (Mosaic Pretrained Transformer)** - A transformer-based architecture developed by MosaicML with optimizations like ALiBi, Flash Attention, and MoE support [llmfoundry/models/mpt/modeling_mpt.py:3-6]().
2.  **HuggingFace Models** - Integration with popular model architectures from the HuggingFace transformers library, wrapped for use with Composer [llmfoundry/models/hf/hf_causal_lm.py:3-25]().

### Natural Language to Code Entity Mapping

The following diagram maps high-level model concepts to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Concept_MPT["MPT Model Family"]
        Concept_HF["HF Integration"]
        Concept_PEFT["Parameter Efficiency"]
    end

    subgraph "Code Entity Space (llmfoundry/models/)"
        MPT_Core["MPTForCausalLM"]
        MPT_Cfg["MPTConfig"]
        HF_Causal["ComposerHFCausalLM"]
        HF_Base["BaseHuggingFaceModel"]
        HF_FSDP["prepare_hf_model_for_fsdp"]
    end

    Concept_MPT -- "Defined in" --> MPT_Core
    Concept_MPT -- "Configured by" --> MPT_Cfg
    Concept_HF -- "Implements" --> HF_Causal
    HF_Causal -- "Inherits" --> HF_Base
    Concept_PEFT -- "Managed via" --> HF_Base
    HF_Base -- "Distributed via" --> HF_FSDP
```

Sources:
- [llmfoundry/models/mpt/modeling_mpt.py:373-508]()
- [llmfoundry/models/mpt/configuration_mpt.py:25-57]()
- [llmfoundry/models/hf/hf_causal_lm.py:30-110]()
- [llmfoundry/models/hf/hf_base.py:54-154]()
- [llmfoundry/models/hf/hf_fsdp.py:131-145]()

## MPT Architecture

The MPT (Mosaic Pretrained Transformer) architecture is a GPT-style model optimized for training stability and efficiency. It is the backbone for models like MPT-7B and DBRX [README.md:43-73]().

### MPT Model Structure

```mermaid
flowchart TD
    subgraph "MPTForCausalLM [modeling_mpt.py]"
        MPTModel["MPTModel (Backbone)"]
        LMHead["lm_head (Linear)"]
    end
    
    subgraph "MPTModel"
        TokenEmb["wte (SharedEmbedding)"]
        Blocks["blocks (nn.ModuleList of MPTBlock)"]
        Norm["norm_f (LayerNorm)"]
    end
    
    subgraph "MPTBlock [blocks.py]"
        direction TB
        B_Norm1["norm_1"]
        B_Attn["attn (Attention)"]
        B_Norm2["norm_2"]
        B_FFN["ffn (FFN)"]
    end
    
    MPTModel --> TokenEmb
    MPTModel --> Blocks
    Blocks --> MPTBlock
    MPTBlock --> B_Norm1 --> B_Attn --> B_Norm2 --> B_FFN
    MPTModel --> Norm
    MPTForCausalLM --> MPTModel
    MPTForCausalLM --> LMHead
```

Sources:
- [llmfoundry/models/mpt/modeling_mpt.py:373-466]()
- [llmfoundry/models/layers/blocks.py:33-144]()

### MPT Configuration
The `MPTConfig` class handles hyperparameters including model dimensions, attention implementation, and MoE settings [llmfoundry/models/mpt/configuration_mpt.py:25-112]().

For details, see [MPT Architecture](#3.1).

## HuggingFace Model Integration

LLM Foundry provides a wrapper system to bring HuggingFace models into the Composer ecosystem, enabling features like FSDP sharding and optimized dataloading for standard architectures (LLaMA, Mistral, etc.) [llmfoundry/models/hf/hf_base.py:54-75]().

### Integration Components

| Class/Function | Role |
| :--- | :--- |
| `ComposerHFCausalLM` | Standard wrapper for HF Causal Language Models [llmfoundry/models/hf/hf_causal_lm.py:30-62](). |
| `BaseHuggingFaceModel` | Base class handling metrics, PEFT, and model transformation [llmfoundry/models/hf/hf_base.py:54-97](). |
| `prepare_hf_model_for_fsdp` | Utility to wrap HF layers for Fully Sharded Data Parallel [llmfoundry/models/hf/hf_fsdp.py:131-145](). |

For details, see [HuggingFace Model Integration](#3.2).

## Model Layers and Components

Models are built using a registry-based system for modular components. This allows users to swap attention implementations or FFN types via configuration [llmfoundry/models/layers/blocks.py:12-20]().

### Component Building Blocks

```mermaid
graph LR
    subgraph "Layer Registry [layers_registry.py]"
        AttnReg["attention_classes"]
        NormReg["norms"]
        FFNReg["ffns_with_megablocks"]
    end

    subgraph "Implementations"
        MHA["MultiheadAttention"]
        MQA["MultiQueryAttention"]
        GQA["GroupedQueryAttention"]
        MPTMLP["MPTMLP / MPTGLU"]
        LPLN["LPLayerNorm"]
    end

    AttnReg --> MHA & MQA & GQA
    NormReg --> LPLN
    FFNReg --> MPTMLP
```

- **Attention**: Supports Multi-Head, Multi-Query, and Grouped-Query Attention with Flash Attention v2 integration [llmfoundry/models/layers/attention.py:26-33]().
- **FFN**: Includes support for standard MLPs, Gated Linear Units (GLU), and MegaBlocks-based Mixture of Experts (MoE) [llmfoundry/models/layers/blocks.py:132-139]().
- **Normalization**: Features "Low Precision LayerNorm" for improved training stability [llmfoundry/models/mpt/modeling_mpt.py:78]().

For details, see [Model Layers and Components](#3.3).

Sources:
- [llmfoundry/models/layers/attention.py:26-33]()
- [llmfoundry/models/layers/blocks.py:132-139]()
- [llmfoundry/models/mpt/configuration_mpt.py:102-103]()
- [llmfoundry/models/mpt/modeling_mpt.py:29-30]()

---

# Page: MPT Architecture

# MPT Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/callbacks/eval_output_logging_callback.py](llmfoundry/callbacks/eval_output_logging_callback.py)
- [llmfoundry/models/layers/attention.py](llmfoundry/models/layers/attention.py)
- [llmfoundry/models/layers/blocks.py](llmfoundry/models/layers/blocks.py)
- [llmfoundry/models/mpt/configuration_mpt.py](llmfoundry/models/mpt/configuration_mpt.py)
- [llmfoundry/models/mpt/modeling_mpt.py](llmfoundry/models/mpt/modeling_mpt.py)
- [llmfoundry/models/utils/config_defaults.py](llmfoundry/models/utils/config_defaults.py)
- [llmfoundry/models/utils/meta_init_context.py](llmfoundry/models/utils/meta_init_context.py)
- [llmfoundry/models/utils/param_init_fns.py](llmfoundry/models/utils/param_init_fns.py)
- [scripts/misc/convert_examples_ckpt.py](scripts/misc/convert_examples_ckpt.py)
- [scripts/train/yamls/pretrain/mpt-125m.yaml](scripts/train/yamls/pretrain/mpt-125m.yaml)
- [scripts/train/yamls/pretrain/mpt-13b.yaml](scripts/train/yamls/pretrain/mpt-13b.yaml)
- [scripts/train/yamls/pretrain/mpt-1b.yaml](scripts/train/yamls/pretrain/mpt-1b.yaml)
- [scripts/train/yamls/pretrain/mpt-30b.yaml](scripts/train/yamls/pretrain/mpt-30b.yaml)
- [scripts/train/yamls/pretrain/mpt-350m.yaml](scripts/train/yamls/pretrain/mpt-350m.yaml)
- [scripts/train/yamls/pretrain/mpt-3b.yaml](scripts/train/yamls/pretrain/mpt-3b.yaml)
- [scripts/train/yamls/pretrain/mpt-70b.yaml](scripts/train/yamls/pretrain/mpt-70b.yaml)
- [scripts/train/yamls/pretrain/mpt-760m.yaml](scripts/train/yamls/pretrain/mpt-760m.yaml)
- [tests/callbacks/test_eval_output_logging_callback.py](tests/callbacks/test_eval_output_logging_callback.py)
- [tests/models/layers/test_attention.py](tests/models/layers/test_attention.py)
- [tests/models/layers/test_flash_attn.py](tests/models/layers/test_flash_attn.py)
- [tests/models/layers/test_flash_torch.py](tests/models/layers/test_flash_torch.py)
- [tests/models/test_model.py](tests/models/test_model.py)
- [tests/models/test_mpt_gen.py](tests/models/test_mpt_gen.py)
- [tests/models/test_rope_dail_vs_hf.py](tests/models/test_rope_dail_vs_hf.py)
- [tests/models/test_rope_scaling.py](tests/models/test_rope_scaling.py)
- [tests/models/utils/test_meta_init_context.py](tests/models/utils/test_meta_init_context.py)
- [tests/models/utils/test_param_init_fns.py](tests/models/utils/test_param_init_fns.py)
- [tests/tp/test_tp_strategies.py](tests/tp/test_tp_strategies.py)

</details>



This page describes the Mosaic Pretrained Transformer (MPT) architecture, which is the core transformer model architecture implemented in LLM Foundry. This document covers the model architecture, configuration, attention mechanisms, and block-level customization that make up the MPT model family.

## Overview

MPT is a transformer-based architecture designed for efficient pre-training and inference of large language models. It builds on the standard transformer architecture with several enhancements for training stability, speed, and memory efficiency, such as ALiBi and Flash Attention integration.

```mermaid
graph TD
    subgraph "MPT Model Architecture (Natural Language to Code)"
        InputEmbed["Word Embeddings (SharedEmbedding)"]
        PosEmbed["Positional Encoding (nn.Embedding)"]
        Blocks["MPT Blocks (MPTBlock x n_layers)"]
        FinalNorm["Final LayerNorm (build_norm)"]
        LMHead["LM Head (nn.Linear)"]
    end

    InputEmbed --> AddEmbeddings
    PosEmbed --> AddEmbeddings
    AddEmbeddings --> EmbDropout["Embedding Dropout (nn.Dropout)"]
    EmbDropout --> Blocks
    Blocks --> FinalNorm
    FinalNorm --> LMHead
```

Sources: [llmfoundry/models/mpt/modeling_mpt.py:374-454](), [llmfoundry/models/mpt/configuration_mpt.py:26-93]()

## Model Configuration

The MPT architecture is configured using the `MPTConfig` class, which defines all parameters needed to construct the model. It inherits from HuggingFace's `PretrainedConfig`.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `d_model` | Model dimension (embedding size) | 2048 |
| `n_heads` | Number of attention heads | 16 |
| `n_layers` | Number of transformer layers | 24 |
| `expansion_ratio` | FFN expansion ratio | 4 |
| `max_seq_len` | Maximum sequence length | 2048 |
| `vocab_size` | Vocabulary size | 50368 |
| `attn_config` | Attention configuration (dict) | `attn_config_defaults` |
| `ffn_config` | Feed-forward network configuration (dict) | `ffn_config_defaults` |
| `learned_pos_emb` | Use learned positional embeddings | True |
| `no_bias` | Whether to use bias in all layers | False |
| `fc_type` | Type of linear layers (torch, te, etc.) | 'torch' |

Sources: [llmfoundry/models/mpt/configuration_mpt.py:25-132](), [llmfoundry/models/utils/config_defaults.py:5-56]()

## Model Components

### Core Classes

The implementation follows the HuggingFace Transformers pattern:
- `MPTPreTrainedModel`: Base class for MPT models handling configuration and weight initialization [llmfoundry/models/mpt/modeling_mpt.py:357-367]().
- `MPTModel`: The core transformer implementation containing the embedding layers and `MPTBlock` sequence [llmfoundry/models/mpt/modeling_mpt.py:373-454]().
- `MPTForCausalLM`: A wrapper around `MPTModel` that adds a language modeling head for token prediction [llmfoundry/models/mpt/modeling_mpt.py:734-754]().

```mermaid
classDiagram
    PreTrainedModel <|-- MPTPreTrainedModel
    MPTPreTrainedModel <|-- MPTModel
    MPTPreTrainedModel <|-- MPTForCausalLM

    class MPTPreTrainedModel {
        +config_class: MPTConfig
        +base_model_prefix: "model"
    }

    class MPTModel {
        +wte: SharedEmbedding
        +wpe: Embedding
        +emb_drop: Dropout
        +blocks: ModuleList~MPTBlock~
        +norm_f: LayerNorm
        +rotary_embedding: Optional
        +forward()
    }

    class MPTForCausalLM {
        +model: MPTModel
        +lm_head: Linear
        +forward()
        +prepare_inputs_for_generation()
    }
```

Sources: [llmfoundry/models/mpt/modeling_mpt.py:357-754]()

### MPT Block Structure

The `MPTBlock` implements a standard transformer layer with optional fused normalization. It supports both standard sequential `Norm -> Attn -> Norm -> FFN` and fused `FusedNormAttentionNorm` paths [llmfoundry/models/layers/blocks.py:78-94]().

```mermaid
graph TD
    subgraph "MPTBlock (Code Entity Space)"
        In["Input (torch.Tensor)"] --> Norm1["norm_1 (build_norm)"]
        Norm1 --> Attn["attn (build_attention_layer)"]
        Attn --> ResidAttn["resid_attn_dropout (nn.Dropout)"]
        ResidAttn --> Norm2["norm_2 (build_norm)"] 
        Norm2 --> FFN["ffn (build_ffn)"]
        FFN --> ResidFFN["resid_ffn_dropout (nn.Dropout)"]
        ResidFFN --> Out["Output (torch.Tensor)"]
    end
```

Sources: [llmfoundry/models/layers/blocks.py:33-258]()

## Attention Mechanisms

MPT supports multiple attention variants configured via `attn_config`:

- **MultiheadAttention (MHA)**: Standard attention with equal number of Q, K, and V heads.
- **MultiQueryAttention (MQA)**: Multiple query heads share a single K and V head.
- **GroupedQueryAttention (GQA)**: Multiple query heads share a group of K and V heads [llmfoundry/models/layers/attention.py:157-162]().

### Attention Implementations
- `torch`: Uses `scaled_multihead_dot_product_attention` for standard PyTorch operations [llmfoundry/models/layers/attention.py:117-239]().
- `flash`: Uses optimized kernels via `flash_attn_fn`. Requires `flash-attn` package [llmfoundry/models/layers/attention.py:25-30]().

### Positional Embeddings
- **ALiBi**: Linear biases added to attention scores. Supported in Flash Attention v2.4.2+ [llmfoundry/models/layers/attention.py:57-60]().
- **RoPE**: Rotary Positional Embeddings. MPT supports `dail` (Flash Attention) and `hf` (Transformers) implementations [llmfoundry/models/mpt/modeling_mpt.py:136-172]().

Sources: [llmfoundry/models/layers/attention.py:24-134](), [llmfoundry/models/mpt/modeling_mpt.py:136-172]()

## Feed-Forward Networks (FFN)

The FFN layer is built via `build_ffn` and supports several types:
- `mptmlp`: Standard MLP with `up_proj` and `down_proj`.
- `mptglu`: Gated Linear Unit variant using `gate_proj`.
- `te_ln_mlp`: Transformer Engine optimized MLP.
- `mb_moe`: MegaBlocks-based Mixture of Experts [llmfoundry/models/mpt/configuration_mpt.py:103-111]().

Sources: [llmfoundry/models/layers/blocks.py:132-139](), [llmfoundry/models/mpt/configuration_mpt.py:102-111]()

## Advanced Features

### Block Overrides
The `block_overrides` parameter in `MPTConfig` allows per-layer customization. This can be used to vary `sliding_window_size` or attention implementations across the stack [llmfoundry/models/mpt/configuration_mpt.py:128-152]().

### Parameter Initialization
MPT uses a flexible initialization system. `generic_param_init_fn_` handles standard layers, while `fused_param_init_helper` specifically manages layers where QKV projections are fused into a single matrix [llmfoundry/models/utils/param_init_fns.py:174-212]().

### Tensor Parallelism (TP)
MPT supports Tensor Parallelism for FFN and Attention layers. `build_tp_strategies` defines how weights are partitioned (e.g., `ColwiseParallel` for `up_proj` and `RowwiseParallel` for `down_proj`) [tests/tp/test_tp_strategies.py:49-69]().

Sources: [llmfoundry/models/mpt/configuration_mpt.py:128-152](), [llmfoundry/models/utils/param_init_fns.py:174-212](), [tests/tp/test_tp_strategies.py:32-102]()

---

# Page: HuggingFace Model Integration

# HuggingFace Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfoundry/models/consts.py](llmfoundry/models/consts.py)
- [llmfoundry/models/hf/hf_base.py](llmfoundry/models/hf/hf_base.py)
- [llmfoundry/models/hf/hf_causal_lm.py](llmfoundry/models/hf/hf_causal_lm.py)
- [llmfoundry/models/hf/hf_fsdp.py](llmfoundry/models/hf/hf_fsdp.py)
- [llmfoundry/models/hf/hf_t5.py](llmfoundry/models/hf/hf_t5.py)
- [llmfoundry/models/llm_embed/finetune_embedding_model.py](llmfoundry/models/llm_embed/finetune_embedding_model.py)
- [scripts/train/yamls/pretrain/gpt-neo-125m.yaml](scripts/train/yamls/pretrain/gpt-neo-125m.yaml)
- [scripts/train/yamls/pretrain/gpt-neo-125m_eval.yaml](scripts/train/yamls/pretrain/gpt-neo-125m_eval.yaml)
- [scripts/train/yamls/pretrain/gpt2-small.yaml](scripts/train/yamls/pretrain/gpt2-small.yaml)
- [scripts/train/yamls/pretrain/hf-llama-3.1-8B.yaml](scripts/train/yamls/pretrain/hf-llama-3.1-8B.yaml)
- [scripts/train/yamls/pretrain/opt-3b.yaml](scripts/train/yamls/pretrain/opt-3b.yaml)
- [setup.py](setup.py)
- [tests/models/hf/test_fsdp_weight_tying.py](tests/models/hf/test_fsdp_weight_tying.py)
- [tests/models/hf/test_hf_base.py](tests/models/hf/test_hf_base.py)
- [tests/models/hf/test_hf_codellama_gen.py](tests/models/hf/test_hf_codellama_gen.py)
- [tests/models/hf/test_hf_config.py](tests/models/hf/test_hf_config.py)
- [tests/models/hf/test_hf_fsdp_meta.py](tests/models/hf/test_hf_fsdp_meta.py)
- [tests/models/hf/test_hf_peft_wrapping.py](tests/models/hf/test_hf_peft_wrapping.py)
- [tests/models/layers/test_huggingface_flash.py](tests/models/layers/test_huggingface_flash.py)
- [tests/models/test_fsdp_act_checkpoint.py](tests/models/test_fsdp_act_checkpoint.py)

</details>



This document describes how LLM Foundry integrates HuggingFace Transformers models for training and evaluation using Composer. It covers the wrapper classes, configuration system, PEFT support, and FSDP preparation for distributed training.

**Scope**: This page focuses on using pretrained HuggingFace models (GPT, LLaMA, Mistral, T5, etc.) with LLM Foundry. For custom MPT models, see [MPT Architecture](#3.1). For details on the underlying layer components, see [Model Layers and Components](#3.3).

---

## Overview

LLM Foundry wraps HuggingFace models in Composer-compatible classes that enable distributed training, FSDP sharding, PEFT fine-tuning, and seamless integration with the training pipeline. The integration supports both decoder-only models (causal LMs) and encoder-decoder models (T5).

**Architecture Diagram: HuggingFace Integration Components**

```mermaid
graph TB
    subgraph "User Configuration"
        YAML["YAML Config<br/>pretrained_model_name_or_path<br/>config_overrides<br/>peft_config"]
    end
    
    subgraph "Wrapper Classes"
        Base["BaseHuggingFaceModel<br/>llmfoundry/models/hf/hf_base.py"]
        CausalLM["ComposerHFCausalLM<br/>AutoModelForCausalLM"]
        T5["ComposerHFT5<br/>AutoModelForSeq2SeqLM"]
        
        Base --> CausalLM
        Base --> T5
    end
    
    subgraph "HuggingFace Models"
        HFModels["GPT2, LLaMA, Mistral<br/>CodeLlama, DBRX, etc."]
        HFT5["T5, BART, Pegasus"]
    end
    
    subgraph "Enhancement Layers"
        PEFT["PEFT Integration<br/>LoraConfig<br/>PeftModel"]
        FSDP["FSDP Preparation<br/>prepare_hf_model_for_fsdp"]
        FlashAttn["Flash Attention 2<br/>attn_implementation"]
    end
    
    YAML --> Base
    CausalLM --> HFModels
    T5 --> HFT5
    
    Base --> PEFT
    Base --> FSDP
    Base --> FlashAttn
```

Sources: [llmfoundry/models/hf/hf_base.py:54-153](), [llmfoundry/models/hf/hf_causal_lm.py:30-110](), [llmfoundry/models/hf/hf_t5.py:27-118]()

---

## Core Classes

### BaseHuggingFaceModel

The `BaseHuggingFaceModel` class is the foundation for all HuggingFace model integrations. It extends Composer's `HuggingFaceModel` with LLM Foundry-specific features.

**Class Structure:**

```mermaid
graph LR
    HFModel["composer.models.HuggingFaceModel"]
    BaseHF["BaseHuggingFaceModel"]
    CausalLM["ComposerHFCausalLM"]
    T5Model["ComposerHFT5"]
    
    HFModel --> BaseHF
    BaseHF --> CausalLM
    BaseHF --> T5Model
```

**Key Attributes:**
- `model_cls`: The HuggingFace auto class to use (e.g., `AutoModelForCausalLM`) [llmfoundry/models/hf/hf_base.py:70-71]().
- `subselect_config_attr`: Optional config subselection for multimodal models (e.g., `'text_config'`) [llmfoundry/models/hf/hf_base.py:72]().
- `default_train_metrics`: Default metrics for training [llmfoundry/models/hf/hf_base.py:73]().
- `default_eval_metrics`: Default metrics for evaluation [llmfoundry/models/hf/hf_base.py:74]().

Sources: [llmfoundry/models/hf/hf_base.py:54-74]()

### ComposerHFCausalLM

Wrapper for decoder-only causal language models from HuggingFace Hub.

**Supported Models:**
- GPT-2, GPT-J, GPT-NeoX
- LLaMA, LLaMA 2, LLaMA 3, CodeLlama
- Mistral, Mixtral
- Qwen, DBRX
- Any model compatible with `AutoModelForCausalLM` [llmfoundry/models/hf/hf_causal_lm.py:61-62]().

**Configuration Example:**

```yaml
model:
  name: hf_causal_lm
  pretrained_model_name_or_path: meta-llama/Meta-Llama-3-8B
  pretrained: true
  config_overrides:
    num_hidden_layers: 32
    hidden_size: 4096
  use_flash_attention_2: true
  peft_config:
    peft_type: LORA
    task_type: CAUSAL_LM
    r: 16
    lora_alpha: 32
```

Sources: [llmfoundry/models/hf/hf_causal_lm.py:30-110](), [tests/models/hf/test_hf_config.py:149-171]()

### ComposerHFT5

Wrapper for encoder-decoder models like T5, BART, and Pegasus.

**Note**: This class is marked as experimental [llmfoundry/models/hf/hf_t5.py:26](). T5 support has different configuration handling than causal LMs, specifically requiring `is_encoder_decoder` to be `True` [llmfoundry/models/hf/hf_t5.py:114-116]().

Sources: [llmfoundry/models/hf/hf_t5.py:27-118]()

---

## Model Instantiation Process

**Model Building Flow:**

```mermaid
flowchart TD
    Start["build_composer_model<br/>name='hf_causal_lm'"]
    Init["ComposerHFCausalLM.__init__"]
    BuildInner["build_inner_model<br/>class method"]
    BuildConfig["build_config<br/>AutoConfig.from_pretrained"]
    LoadModel["Load from HF Hub<br/>or local path"]
    Transform["transform_model<br/>hook for customization"]
    PrepFSDP["prepare_inner_model<br/>prepare_hf_model_for_fsdp"]
    WrapPEFT["Wrap with PeftModel<br/>if peft_config provided"]
    
    Start --> Init
    Init --> BuildInner
    BuildInner --> BuildConfig
    BuildConfig --> LoadModel
    LoadModel --> Transform
    LoadModel --> WrapPEFT
    Transform --> PrepFSDP
    WrapPEFT --> PrepFSDP
```

**Key Methods:**

1. **`build_config()`** [llmfoundry/models/hf/hf_base.py:176-209]()
   - Loads configuration from pretrained model or path using `AutoConfig.from_pretrained`.
   - Applies config overrides via `set_config_overrides`.
   - Handles `subselect_config_attr` for multimodal models.
   - Sets `use_cache=False` to ensure compatibility with training.

2. **`build_inner_model()`** [llmfoundry/models/hf/hf_base.py:246-523]()
   - Resolves init device (`cpu`, `meta`, or `mixed`).
   - Handles distributed model loading with a background download synchronization thread.
   - Supports pretrained weights or random initialization based on the `pretrained` flag.
   - Loads LORA adapters if `pretrained_lora_id_or_path` is provided.

3. **`prepare_inner_model()`** [llmfoundry/models/hf/hf_base.py:544-597]()
   - Prepares model for FSDP wrapping using `prepare_hf_model_for_fsdp`.
   - Sets custom parameter initialization function (`param_init_fn`).
   - Handles special cases for LayerNorm/RMSNorm initialization and Transformer Engine modules.

Sources: [llmfoundry/models/hf/hf_base.py:76-153](), [llmfoundry/models/hf/hf_causal_lm.py:71-110]()

---

## Configuration System

### Config Overrides

Configuration overrides allow modifying the default HuggingFace model configuration without changing the pretrained model's architecture.

**Override Mechanism:**

```mermaid
graph LR
    PretrainedConfig["HF Pretrained Config<br/>from Hub"]
    Overrides["config_overrides dict<br/>user-specified"]
    FinalConfig["Final Config<br/>set_config_overrides"]
    
    PretrainedConfig --> FinalConfig
    Overrides --> FinalConfig
```

**Examples:**

| Override Type | Example | Use Case |
|---------------|---------|----------|
| Architecture size | `num_hidden_layers: 2` | Testing with smaller model |
| Attention dropout | `attention_dropout: 0.1` | Regularization tuning |
| RoPE scaling | `rope_scaling: {type: 'dynamic', factor: 0.5}` | Extended context length |
| Nested config | `ffn_config: {ffn_hidden_size: 500}` | MoE parameter tuning |

**Implementation:**
- Uses `set_config_overrides()` utility [llmfoundry/models/hf/hf_base.py:207]().
- Preserves nested config objects (e.g., `PretrainedConfig` subconfigs) [tests/models/hf/test_hf_config.py:214-241]().
- Validates override keys exist in original config [llmfoundry/models/hf/hf_t5.py:96-101]().

Sources: [llmfoundry/models/hf/hf_base.py:176-209](), [tests/models/hf/test_hf_config.py:103-172](), [tests/models/hf/test_hf_config.py:214-241]()

### Config Subselection for Multimodal Models

For multimodal models (e.g., LLaMA 4), the config may contain separate sections for text and vision components. The `subselect_config_attr` allows selecting the relevant config.

**Subselection Process:**

```mermaid
flowchart LR
    AutoConfig["AutoConfig.from_pretrained<br/>returns Llama4Config"]
    Check{{"subselect_config_attr<br/>is set?"}}
    SubSelect["getattr(config, 'text_config')<br/>returns Llama4TextConfig"]
    UseOriginal["Use original config"]
    Forward["Forward overrides<br/>to subconfig"]
    
    AutoConfig --> Check
    Check -->|Yes| SubSelect
    Check -->|No| UseOriginal
    SubSelect --> Forward
```

**Example:**
- `ComposerHFCausalLM` sets `subselect_config_attr = 'text_config'` [llmfoundry/models/hf/hf_causal_lm.py:67]().
- For LLaMA 4, this extracts `Llama4TextConfig` from `Llama4Config` [tests/models/hf/test_hf_config.py:18]().

Sources: [llmfoundry/models/hf/hf_base.py:196-206](), [llmfoundry/models/hf/hf_causal_lm.py:64-67]()

---

## PEFT Integration

LLM Foundry supports Parameter-Efficient Fine-Tuning (PEFT) through integration with the HuggingFace PEFT library, primarily focusing on LoRA.

### PEFT Configuration

**PEFT Config Structure:**

```mermaid
graph TB
    PEFTDict["peft_config dict"]
    PEFTType["peft_type: 'LORA'"]
    TaskType["task_type: 'CAUSAL_LM'"]
    LoRAParams["LoRA Parameters<br/>r: rank<br/>lora_alpha: scaling<br/>lora_dropout: dropout<br/>target_modules: layers"]
    LoRAConfig["peft.LoraConfig"]
    PeftModel["peft.PeftModel"]
    
    PEFTDict --> PEFTType
    PEFTDict --> TaskType
    PEFTDict --> LoRAParams
    PEFTDict --> LoRAConfig
    LoRAConfig --> PeftModel
```

**Example Configuration:**

```yaml
peft_config:
  peft_type: LORA
  task_type: CAUSAL_LM
  r: 16
  lora_alpha: 32
  lora_dropout: 0.05
  target_modules:
    - q_proj
    - k_proj
    - v_proj
```

**Implementation:**
- `get_peft_config()` creates the configuration object [llmfoundry/models/hf/hf_base.py:525-542]().
- Requires `peft` extra to be installed [llmfoundry/models/hf/hf_base.py:130-133]().
- Model is wrapped in `PeftModel` by Composer's `HuggingFaceModel` [llmfoundry/models/hf/hf_base.py:139-149]().

Sources: [llmfoundry/models/hf/hf_base.py:130-149](), [tests/models/hf/test_hf_peft_wrapping.py:32-50]()

---

## FSDP Preparation

Preparing HuggingFace models for Fully Sharded Data Parallel (FSDP) training requires special handling of weight tying, wrapping policies, and PEFT layers.

### FSDP Wrapping Strategy

**Wrapping Function Hierarchy:**

```mermaid
flowchart TD
    Entry["prepare_hf_model_for_fsdp<br/>entry point"]
    Check{{"is_encoder_decoder?"}}
    CausalLM["prepare_hf_causal_lm_model_for_fsdp"]
    EncDec["prepare_hf_enc_dec_model_for_fsdp"]
    
    GetBase["Get base model<br/>hf_get_causal_base_model"]
    GetLayers["Get hidden layers<br/>hf_get_hidden_layers"]
    SetWrap["Set fsdp_wrap_fn<br/>based on block_type"]
    HandleTying["Handle weight tying<br/>_fsdp_wrap = False"]
    HandlePEFT["Wrap PEFT layers<br/>_fsdp_wrap = True"]
    
    Entry --> Check
    Check -->|False| CausalLM
    Check -->|True| EncDec
    CausalLM --> GetBase
    GetBase --> GetLayers
    GetLayers --> HandleTying
    HandleTying --> HandlePEFT
    HandlePEFT --> SetWrap
```

### Decoder-Only Models (Causal LM)

**Key Components Identified:**
- **Base model**: Transformer backbone (e.g., `transformer`, `model.decoder`, `gpt_neox`) [llmfoundry/models/hf/hf_fsdp.py:78-83]().
- **Model blocks**: Hidden layers (e.g., `layers`, `block`, `blocks`, `h`) [llmfoundry/models/hf/hf_fsdp.py:103-109]().
- **LM head**: Output projection layer [llmfoundry/models/hf/hf_fsdp.py:163]().
- **Tied embeddings**: Input embeddings [llmfoundry/models/hf/hf_fsdp.py:166-169]().

**Helper Functions:**
- `hf_get_causal_base_model()`: Finds decoder backbone [llmfoundry/models/hf/hf_fsdp.py:64-89]().
- `hf_get_hidden_layers()`: Finds hidden layer list [llmfoundry/models/hf/hf_fsdp.py:92-115]().
- `rgetattr()`, `rhasattr()`: Recursive attribute access [llmfoundry/models/hf/hf_fsdp.py:25-54]().

**Wrapping Rules:**

| Component | Wrapping Strategy | Reason |
|-----------|------------------|---------|
| Base model | `_fsdp_wrap = False` (if tied) | Keep with tied weights [llmfoundry/models/hf/hf_fsdp.py:193]() |
| Model blocks | Wrapped individually | Each block is an FSDP unit [llmfoundry/models/hf/hf_fsdp.py:184]() |
| Tied embeddings | `_fsdp_wrap = False` | Must be in same FSDP unit as LM head [llmfoundry/models/hf/hf_fsdp.py:194]() |
| LM head | `_fsdp_wrap = False` (if tied) | Must be in same FSDP unit as embeddings [llmfoundry/models/hf/hf_fsdp.py:195]() |
| PEFT layers | `_fsdp_wrap = True` | Individual FSDP units for trainable adapters [llmfoundry/models/hf/hf_fsdp.py:214]() |

Sources: [llmfoundry/models/hf/hf_fsdp.py:147-222](), [llmfoundry/models/hf/hf_fsdp.py:64-115]()

### Weight Tying Handling

Weight tying requires special FSDP handling to ensure tied parameters remain in the same FSDP shard.

**Weight Tying Flow:**

```mermaid
graph TB
    CheckTying{{"config.tie_word_embeddings<br/>== True?"}}
    GetEmbed["tied_embeddings =<br/>get_input_embeddings()"]
    GetLMHead["lm_head =<br/>get_output_embeddings()"]
    SetFlags["Set _fsdp_wrap = False<br/>for all tied components"]
    ManualTie["model.tie_weights()<br/>if init_device == 'meta'"]
    
    CheckTying -->|Yes| GetEmbed
    GetEmbed --> GetLMHead
    GetLMHead --> SetFlags
    SetFlags --> ManualTie
```

**Implementation Details:**
- Checks `model.config.tie_word_embeddings` flag [llmfoundry/models/hf/hf_fsdp.py:192]().
- Sets `_fsdp_wrap = False` on base model, embeddings, and LM head [llmfoundry/models/hf/hf_fsdp.py:193-195]().
- Manually calls `tie_weights()` for meta device initialization to ensure parameters are shared before FSDP sharding [llmfoundry/models/hf/hf_base.py:503-506]().

Sources: [llmfoundry/models/hf/hf_fsdp.py:192-195](), [llmfoundry/models/hf/hf_base.py:503-506](), [tests/models/hf/test_fsdp_weight_tying.py:15-115]()

---

## Advanced Features

### Flash Attention 2

LLM Foundry supports Flash Attention 2 for efficient attention computation.

**Configuration:**

```yaml
model:
  name: hf_causal_lm
  use_flash_attention_2: true
  # OR
  attn_implementation: flash_attention_2
```

**Implementation Details:**
- `use_flash_attention_2=True` overrides `attn_implementation` to `'flash_attention_2'` [llmfoundry/models/hf/hf_base.py:98-105]().
- Checks if Flash Attention 2 is installed via `is_flash_v2_installed()` [llmfoundry/models/hf/hf_base.py:307-312]().
- Raises error if requested but not installed [llmfoundry/models/hf/hf_base.py:311-312]().

Sources: [llmfoundry/models/hf/hf_base.py:98-105](), [llmfoundry/models/hf/hf_base.py:283-312](), [tests/models/layers/test_huggingface_flash.py:14-97]()

### Device Initialization Strategies

LLM Foundry supports three initialization strategies for large models:

| Init Device | Description | Code Pointer |
|-------------|-------------|--------------|
| `cpu` | Standard initialization on CPU | [llmfoundry/models/hf/hf_base.py:435]() |
| `meta` | Initialize on meta device (no memory allocated) | [llmfoundry/models/hf/hf_base.py:445]() |
| `mixed` | Rank 0 on CPU, others on meta | [llmfoundry/models/hf/hf_fsdp.py:121-124]() |

Sources: [llmfoundry/models/hf/hf_fsdp.py:118-126](), [llmfoundry/models/hf/hf_base.py:434-465]()

### Distributed Download Synchronization

For distributed training, LLM Foundry uses a background thread to synchronize model downloads across ranks.

**Download Synchronization Flow:**

```mermaid
sequenceDiagram
    participant R0 as Rank 0
    participant Workers as Other Ranks
    participant Thread as Background Thread
    participant HFHub as HuggingFace Hub
    
    Note over R0,Workers: Barrier 1: Cache transformers modules
    R0->>HFHub: Download config and generation config
    Note over R0,Workers: Barrier 2: All ranks ready
    
    par Download Thread
        Thread->>Thread: Wait for completion signal
        Thread->>Workers: Broadcast status via NCCL
    and Main Thread
        R0->>HFHub: Download model weights
        R0->>Thread: Signal completion (queue.put)
    end
    
    Thread->>Workers: Broadcast "download complete"
    Workers->>Workers: Proceed with initialization
```

Sources: [llmfoundry/models/hf/hf_base.py:324-489](), [tests/models/hf/test_hf_base.py:57-97]()

---

## Usage Examples

### LoRA Fine-tuning

```yaml
model:
  name: hf_causal_lm
  pretrained_model_name_or_path: mistralai/Mistral-7B-v0.1
  pretrained: true
  peft_config:
    peft_type: LORA
    task_type: CAUSAL_LM
    r: 64
    lora_alpha: 16
    lora_dropout: 0.1
    target_modules:
      - q_proj
      - k_proj
      - v_proj
```

Sources: [tests/models/hf/test_hf_peft_wrapping.py:54-92](), [llmfoundry/models/hf/hf_causal_lm.py:103]()

### Flash Attention 2 with Mixed Init

```yaml
model:
  name: hf_causal_lm
  pretrained_model_name_or_path: codellama/CodeLlama-7b-hf
  pretrained: true
  init_device: mixed
  attn_implementation: flash_attention_2
```

Sources: [tests/models/layers/test_huggingface_flash.py:19-64](), [llmfoundry/models/hf/hf_base.py:109-120]()

---

# Page: Model Layers and Components

# Model Layers and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/layers_registry.py](llmfoundry/layers_registry.py)
- [llmfoundry/models/layers/__init__.py](llmfoundry/models/layers/__init__.py)
- [llmfoundry/models/layers/custom_embedding.py](llmfoundry/models/layers/custom_embedding.py)
- [llmfoundry/models/layers/dmoe.py](llmfoundry/models/layers/dmoe.py)
- [llmfoundry/models/layers/fc.py](llmfoundry/models/layers/fc.py)
- [llmfoundry/models/layers/ffn.py](llmfoundry/models/layers/ffn.py)
- [llmfoundry/models/layers/layer_builders.py](llmfoundry/models/layers/layer_builders.py)
- [llmfoundry/models/layers/norm.py](llmfoundry/models/layers/norm.py)
- [llmfoundry/models/utils/__init__.py](llmfoundry/models/utils/__init__.py)
- [llmfoundry/models/utils/act_ckpt.py](llmfoundry/models/utils/act_ckpt.py)
- [llmfoundry/models/utils/config_moe_args.py](llmfoundry/models/utils/config_moe_args.py)
- [llmfoundry/registry.py](llmfoundry/registry.py)
- [llmfoundry/utils/registry_utils.py](llmfoundry/utils/registry_utils.py)
- [tests/models/layers/test_dmoe.py](tests/models/layers/test_dmoe.py)
- [tests/models/test_rmsnorm.py](tests/models/test_rmsnorm.py)
- [tests/models/utils/test_config_moe_args.py](tests/models/utils/test_config_moe_args.py)
- [tests/test_registry.py](tests/test_registry.py)

</details>



This page describes the layer-level building blocks used to construct models in LLM Foundry. These components include attention mechanisms, feed-forward networks, normalization layers, and transformer blocks that can be composed to create custom model architectures.

For information about complete model architectures using these components, see [MPT Architecture](#3.1) and [HuggingFace Model Integration](#3.2). For model configuration and initialization, see [Training Configuration and Workflows](#4.1).

---

## Component Architecture Overview

The following diagram shows how individual layer components compose into transformer blocks, which in turn form complete models:

```mermaid
graph TB
    subgraph "Layer Components"
        Attention["Attention Layers<br/>GroupedQueryAttention<br/>MultiheadAttention<br/>MultiQueryAttention"]
        FFN["FFN Layers<br/>MPTMLP<br/>MPTGLU<br/>dMoE"]
        Norm["Normalization<br/>LayerNorm<br/>RMSNorm<br/>LPLayerNorm"]
        Embedding["Embeddings<br/>SharedEmbedding"]
    end
    
    subgraph "Transformer Block"
        MPTBlock["MPTBlock<br/>norm_1 -> attn -> norm_2 -> ffn"]
        FusedBlock["FusedNormAttentionNorm<br/>Fused operations"]
    end
    
    subgraph "Complete Models"
        MPTModel["MPTModel<br/>embedding + blocks + norm_f"]
        HFModels["HF Models<br/>GPT, LLaMA, etc."]
    end
    
    Attention --> MPTBlock
    FFN --> MPTBlock
    Norm --> MPTBlock
    Attention --> FusedBlock
    Norm --> FusedBlock
    
    MPTBlock --> MPTModel
    FusedBlock --> MPTModel
    Embedding --> MPTModel
    
    Attention --> HFModels
    FFN --> HFModels
    Norm --> HFModels
```

**Sources:** [llmfoundry/models/layers/__init__.py:4-59](), [llmfoundry/models/layers/blocks.py:15-15]()

---

## Attention Layers

Attention layers implement various attention mechanisms with support for different head configurations, position encodings, and optimization strategies.

### Attention Types and Class Hierarchy

```mermaid
graph TB
    BaseAttention["Attention Base<br/>nn.Module"]
    
    MHA["MultiheadAttention<br/>n_heads == kv_n_heads"]
    MQA["MultiQueryAttention<br/>kv_n_heads == 1"]
    GQA["GroupedQueryAttention<br/>1 < kv_n_heads < n_heads"]
    
    BaseAttention --> MHA
    BaseAttention --> MQA
    BaseAttention --> GQA
    
    subgraph "Attention Features"
        FlashAttn["Flash Attention 2<br/>flash_attn_fn"]
        TorchAttn["Torch Attention<br/>scaled_multihead_dot_product_attention"]
        
        ALiBi["ALiBi Bias<br/>build_alibi_bias"]
        RoPE["Rotary Embeddings"]
    end
    
    GQA -.implements.-> FlashAttn
    GQA -.implements.-> TorchAttn
    GQA -.supports.-> ALiBi
    GQA -.supports.-> RoPE
```

**Sources:** [llmfoundry/models/layers/attention.py:447-807](), [llmfoundry/models/layers/attention.py:4-14]()

### GroupedQueryAttention Configuration

The `GroupedQueryAttention` class serves as the primary attention implementation, generalizing both multi-head and multi-query attention. It is constructed via `build_attention_layer` [llmfoundry/models/layers/layer_builders.py:93-102]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `d_model` | int | Model dimension |
| `n_heads` | int | Number of query heads |
| `kv_n_heads` | int | Number of key/value heads |
| `attn_impl` | str | Implementation: 'flash' or 'torch' |
| `sliding_window_size` | int | Window size for local attention |
| `attn_logit_softcapping` | Optional[float] | Softcapping threshold for logits |

**Sources:** [llmfoundry/models/layers/attention.py:459-512]()

### Attention Implementations

#### Flash Attention
Flash Attention provides an optimized implementation. The `flash_attn_fn` [llmfoundry/models/layers/attention.py:271-444]() handles padding and calls Flash Attention kernels.

#### Torch Attention
The standard PyTorch implementation is provided by `scaled_multihead_dot_product_attention` [llmfoundry/models/layers/attention.py:117-255]().

---

## Feed-Forward Networks (FFN)

FFN layers implement the feed-forward transformation within transformer blocks.

### FFN Type Hierarchy

```mermaid
graph TB
    FFNBase["FFN Base Interface"]
    
    MPTMLP["MPTMLP<br/>up_proj -> act -> down_proj"]
    MPTGLU["MPTGLU<br/>gate_proj -> act * up_proj -> down_proj"]
    
    dMoE["dMoE<br/>Dropless MoE<br/>LearnedRouter + DroplessMLP"]
    MBMoE["mb_moe<br/>MegaBlocks MoE"]
    
    FFNBase --> MPTMLP
    FFNBase --> MPTGLU
    FFNBase --> dMoE
    FFNBase --> MBMoE
```

**Sources:** [llmfoundry/models/layers/ffn.py:43-52](), [llmfoundry/layers_registry.py:53-123]()

### MPTMLP and MPTGLU

`MPTMLP` [llmfoundry/models/layers/ffn.py:145-188]() is a standard MLP using an `up_proj` and `down_proj`. `MPTGLU` [llmfoundry/models/layers/ffn.py:191-223]() extends this with a `gate_proj`.

### Mixture of Experts (MoE)

#### Dropless MoE (dMoE)
A native MoE implementation. It uses a `LearnedRouter` [llmfoundry/models/layers/dmoe.py:36-108]() to assign tokens to experts defined in `DroplessMLP` [llmfoundry/models/layers/dmoe.py:224-315]().

#### MegaBlocks MoE
Configured via `config_megablocks_moe_args` [llmfoundry/models/utils/config_moe_args.py:102-207](), this integration uses the `megablocks` library for expert parallelism. It can utilize a `DeviceMesh` for sharding [llmfoundry/models/utils/config_moe_args.py:67-99]().

---

## Normalization Layers

LLM Foundry provides multiple normalization variants registered in the `norms` registry [llmfoundry/layers_registry.py:10-29]().

| Class | Description |
|-------|-------------|
| `LPLayerNorm` | Low-precision LayerNorm handling autocast [llmfoundry/models/layers/norm.py:34-68]() |
| `LPRMSNorm` | Low-precision RMSNorm handling autocast [llmfoundry/models/layers/norm.py:71-101]() |
| `TritonRMSNorm` | Optimized RMSNorm using Triton kernels [llmfoundry/models/layers/norm.py:104-145]() |
| `RMSNorm` | Standard PyTorch RMSNorm [llmfoundry/models/layers/norm.py:19-19]() |

---

## Transformer Blocks

The `MPTBlock` [llmfoundry/models/layers/blocks.py:33-273]() is the primary container for these layers.

```mermaid
graph TD
    Input["Input x"]
    
    Norm1["norm_1<br/>LPLayerNorm/RMSNorm"]
    Attn["attn<br/>GroupedQueryAttention"]
    ResidAttn["+ residual"]
    
    Norm2["norm_2<br/>LPLayerNorm/RMSNorm"]
    FFN["ffn<br/>MPTMLP/MPTGLU/MoE"]
    ResidFFN["+ residual"]
    
    Output["Output"]
    
    Input --> Norm1
    Norm1 --> Attn
    Input --> ResidAttn
    Attn --> ResidAttn
    
    ResidAttn --> Norm2
    Norm2 --> FFN
    ResidAttn --> ResidFFN
    FFN --> ResidFFN
    
    ResidFFN --> Output
```

**Sources:** [llmfoundry/models/layers/blocks.py:159-229]()

---

## Registry and Builders

Layers are constructed using a unified registry system.

### Registry Map

| Registry Name | Code Entity | Purpose |
|---------------|-------------|---------|
| `attention_classes` | `registry.attention_classes` | Classes like `GroupedQueryAttention` [llmfoundry/registry.py:18-28]() |
| `ffns` | `registry.ffns` | Builders like `build_mptmlp` [llmfoundry/registry.py:18-28]() |
| `norms` | `registry.norms` | Classes like `LPRMSNorm` [llmfoundry/registry.py:18-28]() |
| `fcs` | `registry.fcs` | Fully connected layer types [llmfoundry/registry.py:18-28]() |

### Layer Builders

Builder functions in `llmfoundry/models/layers/layer_builders.py` use `construct_from_registry` [llmfoundry/utils/registry_utils.py:109-171]() to instantiate components.

- `build_norm`: [llmfoundry/models/layers/layer_builders.py:26-43]()
- `build_ffn`: [llmfoundry/models/layers/layer_builders.py:46-90]()
- `build_attention_layer`: [llmfoundry/models/layers/layer_builders.py:93-102]()
- `build_fc`: [llmfoundry/models/layers/layer_builders.py:105-124]()

**Sources:** [llmfoundry/models/layers/layer_builders.py:1-125](), [llmfoundry/registry.py:18-28]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/command_utils/train.py](llmfoundry/command_utils/train.py)
- [llmfoundry/utils/builders.py](llmfoundry/utils/builders.py)
- [llmfoundry/utils/config_utils.py](llmfoundry/utils/config_utils.py)
- [scripts/eval/eval.py](scripts/eval/eval.py)
- [scripts/train/train.py](scripts/train/train.py)
- [tests/utils/test_builders.py](tests/utils/test_builders.py)
- [tests/utils/test_mlflow_logging.py](tests/utils/test_mlflow_logging.py)

</details>



## Overview

This page provides an overview of the LLM Foundry training system, which orchestrates the end-to-end process of training and evaluating large language models. The training system handles configuration parsing, component construction, distributed training setup, and execution of the training loop using the [Composer](https://github.com/mosaicml/composer) framework.

**Scope**: This page covers the overall training architecture, configuration system, component builders, and training execution flow. For specific subsections:
- For detailed training configuration and YAML structure, see [Training Configuration and Workflows](#4.1)
- For distributed training setup (FSDP, TP), see [Distributed Training with FSDP](#4.2)
- For callbacks and monitoring, see [Callbacks and Monitoring](#4.3)
- For the registry and builder system details, see [Component Builders and Registry System](#4.4)
- For evaluation specifics, see [Evaluation System](#5.1)
- For data pipeline details, see [Data Processing](#2)

## Training Pipeline Overview

The training system follows a structured pipeline from configuration to trained model:

```mermaid
graph TB
    YAMLConfig["YAML Configuration File"]
    EntryPoint["scripts/train/train.py<br/>train_from_yaml()"]
    ConfigParse["llmfoundry/command_utils/train.py<br/>make_dataclass_and_log_config()"]
    TrainConfig["TrainConfig Dataclass"]
    Validate["validate_config()"]
    
    BuildPhase["Component Building Phase"]
    BuildTokenizer["build_tokenizer()"]
    BuildModel["build_composer_model()"]
    BuildOptim["build_optimizer()"]
    BuildSched["build_scheduler()"]
    BuildCallbacks["build_callback()"]
    BuildLoggers["build_logger()"]
    BuildDataloaders["build_dataloader()"]
    
    InitContext["process_init_device()<br/>FSDP/TP Context"]
    
    CreateTrainer["Composer Trainer<br/>Construction"]
    
    Execute["trainer.fit()<br/>Training Execution"]
    
    YAMLConfig --> EntryPoint
    EntryPoint --> ConfigParse
    ConfigParse --> TrainConfig
    TrainConfig --> Validate
    Validate --> BuildPhase
    
    BuildPhase --> BuildTokenizer
    BuildPhase --> InitContext
    BuildPhase --> BuildModel
    BuildPhase --> BuildOptim
    BuildPhase --> BuildSched
    BuildPhase --> BuildCallbacks
    BuildPhase --> BuildLoggers
    BuildPhase --> BuildDataloaders
    
    BuildTokenizer --> BuildModel
    BuildTokenizer --> BuildDataloaders
    InitContext --> BuildModel
    
    BuildModel --> CreateTrainer
    BuildOptim --> CreateTrainer
    BuildSched --> CreateTrainer
    BuildCallbacks --> CreateTrainer
    BuildLoggers --> CreateTrainer
    BuildDataloaders --> CreateTrainer
    
    CreateTrainer --> Execute
```

**Sources**: [scripts/train/train.py:1-10](), [llmfoundry/command_utils/train.py:211-667]()

## Configuration System

Training is configured through YAML files that are parsed into a type-safe `TrainConfig` dataclass.

### TrainConfig Dataclass

The `TrainConfig` dataclass defines all training parameters with type annotations:

```mermaid
classDiagram
    class TrainConfig {
        +dict model
        +dict tokenizer
        +dict optimizer
        +dict scheduler
        +dict train_loader
        +Union[int, float] device_train_batch_size
        +Union[int, float] device_eval_batch_size
        +Union[int, str] max_duration
        +int max_seq_len
        +int seed
        +str precision
        +dict fsdp_config
        +dict tp_config
        +dict eval_loader
        +list icl_tasks
        +dict callbacks
        +dict loggers
        +str save_folder
        +Union[str, int] save_interval
        +str load_path
        +int n_gpus
        +Union[str, int] device_train_grad_accum
    }
    
    class ConfigUtils {
        +make_dataclass_and_log_config()
        +update_batch_size_info()
        +process_init_device()
        +validate_config()
    }
    
    ConfigUtils --> TrainConfig: creates
```

**Key Configuration Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `model` | dict | Model architecture and initialization config |
| `tokenizer` | dict | Tokenizer name and kwargs |
| `optimizer` | dict | Optimizer name and hyperparameters |
| `scheduler` | dict | Learning rate scheduler config |
| `train_loader` | dict | Training data loader configuration |
| `device_train_batch_size` | int/float | Per-device batch size |
| `max_duration` | int/str | Training duration (e.g., "10ep", "1000ba") |
| `fsdp_config` | dict | FSDP distributed training settings |
| `callbacks` | dict | Dictionary of callback configurations |
| `save_folder` | str | Checkpoint save directory |

**Sources**: [llmfoundry/utils/config_utils.py:98-203]()

### Configuration Parsing Flow

```mermaid
sequenceDiagram
    participant YAML as YAML File
    participant Entry as train_from_yaml()
    participant OmegaConf
    participant Parser as make_dataclass_and_log_config()
    participant Transforms as Config Transforms
    participant DataClass as TrainConfig
    participant Validator as validate_config()
    
    YAML->>Entry: Read YAML file
    Entry->>OmegaConf: om.load()
    Entry->>OmegaConf: Merge CLI overrides
    Entry->>Parser: Pass DictConfig
    Parser->>Parser: Flatten union types
    Parser->>Transforms: apply_transforms_to_config()
    Transforms->>Parser: Transformed config
    Parser->>DataClass: Create structured config
    DataClass->>Parser: Type-checked config
    Parser->>Validator: validate_config()
    Validator->>Validator: Check model/dataloader compatibility
```

The configuration pipeline uses OmegaConf to load and merge YAML configs with CLI overrides, then converts to a type-safe dataclass:

1. **Load**: YAML file loaded via `om.load()` [llmfoundry/command_utils/train.py:658-665]()
2. **Merge**: CLI arguments merged using `om.merge()` 
3. **Transform**: Config transforms applied (e.g., `update_batch_size_info`) [llmfoundry/utils/config_utils.py:255-299]()
4. **Parse**: Converted to `TrainConfig` dataclass [llmfoundry/utils/config_utils.py:302-376]()
5. **Validate**: Compatibility checks performed [llmfoundry/command_utils/train.py:68-157]()

**Sources**: [llmfoundry/command_utils/train.py:653-667](), [llmfoundry/utils/config_utils.py:302-376]()

## Component Builder System

The training system uses a registry-based builder pattern to construct components from configuration dictionaries. All builders follow a consistent interface.

### Builder Functions and Registry

```mermaid
graph TB
    subgraph "Registry System"
        ModelReg["registry.models"]
        OptimizerReg["registry.optimizers"]
        SchedulerReg["registry.schedulers"]
        CallbackReg["registry.callbacks"]
        LoggerReg["registry.loggers"]
        DataloaderReg["registry.dataloaders"]
        TokenizerReg["registry.tokenizers"]
    end
    
    subgraph "Builder Functions"
        BuildModel["build_composer_model()<br/>line 228"]
        BuildOpt["build_optimizer()<br/>line 453"]
        BuildSched["build_scheduler()<br/>line 479"]
        BuildCallback["build_callback()<br/>line 281"]
        BuildLogger["build_logger()<br/>line 308"]
        BuildDataloader["build_dataloader()"]
        BuildTokenizer["build_tokenizer()<br/>line 493"]
    end
    
    subgraph "Components"
        Model["ComposerModel"]
        Optimizer["torch.optim.Optimizer"]
        Scheduler["ComposerScheduler"]
        Callback["Composer Callback"]
        Logger["LoggerDestination"]
        Dataloader["DataSpec"]
        Tokenizer["PreTrainedTokenizerBase"]
    end
    
    ModelReg --> BuildModel
    OptimizerReg --> BuildOpt
    SchedulerReg --> BuildSched
    CallbackReg --> BuildCallback
    LoggerReg --> BuildLogger
    DataloaderReg --> BuildDataloader
    TokenizerReg --> BuildTokenizer
    
    BuildModel --> Model
    BuildOpt --> Optimizer
    BuildSched --> Scheduler
    BuildCallback --> Callback
    BuildLogger --> Logger
    BuildDataloader --> Dataloader
    BuildTokenizer --> Tokenizer
```

**Sources**: [llmfoundry/utils/builders.py:40-53](), [llmfoundry/utils/builders.py:228-724]()

### Key Builder Functions

| Builder Function | Registry | Returns | Config Key |
|------------------|----------|---------|------------|
| `build_composer_model()` | `registry.models` | `ComposerModel` | `model['name']` |
| `build_optimizer()` | `registry.optimizers` | `Optimizer` | `optimizer['name']` |
| `build_scheduler()` | `registry.schedulers` | `ComposerScheduler` | `scheduler['name']` |
| `build_tokenizer()` | `registry.tokenizers` | `PreTrainedTokenizerBase` | `tokenizer['name']` |
| `build_callback()` | `registry.callbacks` | `Callback` | callback name |
| `build_logger()` | `registry.loggers` | `LoggerDestination` | logger name |
| `build_dataloader()` | `registry.dataloaders` | `DataSpec` | `train_loader['name']` |

**Example: Building the Optimizer**

The optimizer builder extracts parameter groups and constructs the optimizer:

```python
# From config:
# optimizer:
#   name: decoupled_adamw
#   lr: 1e-3
#   weight_decay: 0.01
#   param_groups:
#     - param_str_match: 'norm'
#       lr: 1e-4
#       weight_decay: 0.0

optimizer = build_optimizer(
    model=model,
    name='decoupled_adamw',
    optimizer_config={'lr': 1e-3, 'weight_decay': 0.01, ...}
)
```

The `_extract_param_groups()` helper function [llmfoundry/utils/builders.py:350-451]() handles:
- **Parameter freezing**: Via `disable_grad` config
- **Parameter groups**: Via `param_groups` config with regex matching
- **Custom hyperparameters**: Per-group learning rates, weight decay, etc.

**Sources**: [llmfoundry/utils/builders.py:228-279](), [llmfoundry/utils/builders.py:453-491]()

## Training Execution Flow

The `train()` function in [llmfoundry/command_utils/train.py:211-651]() orchestrates the complete training workflow:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Init as Initialization
    participant Build as Component Building
    participant Trainer as Composer Trainer
    participant Fit as Training Loop
    
    Config->>Init: Set seed, logging, dist
    Init->>Init: reproducibility.seed_all()
    Init->>Init: dist.initialize_dist()
    
    Init->>Build: Build tokenizer
    Build->>Build: build_tokenizer()
    
    Init->>Build: Build model
    Build->>Build: process_init_device()<br/>(FSDP/meta context)
    Build->>Build: build_composer_model()
    
    Build->>Build: Build optimizer
    Build->>Build: build_optimizer()
    
    Build->>Build: Build scheduler
    Build->>Build: build_scheduler()
    
    Build->>Build: Build dataloaders
    Build->>Build: build_dataloader()
    
    Build->>Build: Build callbacks & loggers
    Build->>Build: build_callback()<br/>build_logger()
    
    Build->>Build: Build evaluators
    Build->>Build: build_evaluators()
    
    Build->>Trainer: Create Trainer
    Trainer->>Trainer: Configure FSDP/TP
    Trainer->>Trainer: Setup checkpointing
    
    Trainer->>Fit: trainer.fit()
    Fit->>Fit: Training loop
    Fit->>Config: Save checkpoints
    Fit->>Config: Run callbacks
    Fit->>Config: Evaluate
```

**Sources**: [llmfoundry/command_utils/train.py:211-651]()

### Key Execution Steps

**1. Environment Setup** [llmfoundry/command_utils/train.py:224-278]()
- Set Python logging level
- Initialize distributed training with `dist.initialize_dist()`
- Configure CUDA memory allocation
- Set random seed via `reproducibility.seed_all()`

**2. Component Construction** [llmfoundry/command_utils/train.py:334-556]()

The components are built in a specific order due to dependencies:

```mermaid
graph LR
    Tokenizer["1. Tokenizer<br/>build_tokenizer()"]
    InitContext["2. Init Context<br/>process_init_device()"]
    Model["3. Model<br/>build_composer_model()"]
    Optimizer["4. Optimizer<br/>build_optimizer()"]
    Scheduler["5. Scheduler<br/>build_scheduler()"]
    Dataloaders["6. Dataloaders<br/>build_dataloader()"]
    Callbacks["7. Callbacks<br/>build_callback()"]
    Loggers["8. Loggers<br/>build_logger()"]
    Evaluators["9. Evaluators<br/>build_evaluators()"]
    
    Tokenizer --> Model
    Tokenizer --> Dataloaders
    InitContext --> Model
    Model --> Optimizer
    Scheduler -.-> Trainer
    Optimizer -.-> Trainer
    Model -.-> Trainer
    Dataloaders -.-> Trainer
    Callbacks -.-> Trainer
    Loggers -.-> Trainer
    Evaluators -.-> Trainer
    
    Trainer["Composer Trainer"]
```

**3. Trainer Construction** [llmfoundry/command_utils/train.py:560-603]()

The Composer `Trainer` is initialized with all components:

```python
trainer = Trainer(
    run_name=run_name,
    seed=seed,
    model=model,
    train_dataloader=train_loader,
    eval_dataloader=evaluators,
    optimizers=optimizer,
    schedulers=scheduler,
    max_duration=train_cfg.max_duration,
    eval_interval=train_cfg.eval_interval,
    callbacks=callbacks,
    loggers=loggers,
    precision=train_cfg.precision,
    parallelism_config={'fsdp': fsdp_config, 'tp': tp_config},
    save_folder=train_cfg.save_folder,
    save_interval=train_cfg.save_interval,
    load_path=train_cfg.load_path,
    autoresume=train_cfg.autoresume,
    device_train_microbatch_size=train_cfg.device_train_microbatch_size,
    # ... more params
)
```

**4. Training Loop Execution** [llmfoundry/command_utils/train.py:642-647]()

```python
# Optional: Eval before training
if train_cfg.eval_first and trainer.state.timestamp.batch.value == 0:
    trainer.eval()

# Main training loop
trainer.fit()
```

**Sources**: [llmfoundry/command_utils/train.py:560-647]()

## Model Initialization and FSDP Context

Model initialization requires special handling for distributed training:

```mermaid
graph TB
    Config["model_cfg['init_device']"]
    Decision{"init_device value?"}
    
    Config --> Decision
    
    Decision -->|"'cpu'"| CPUInit["CPU Initialization<br/>Standard torch init"]
    Decision -->|"'meta'"| MetaInit["Meta Device<br/>init_empty_weights()"]
    Decision -->|"'mixed'"| MixedInit["Mixed Initialization<br/>Rank 0: CPU<br/>Others: Meta"]
    
    MetaInit --> FSDPCheck{"FSDP enabled?"}
    FSDPCheck -->|No| Error["Error: Meta only<br/>valid with FSDP"]
    FSDPCheck -->|Yes| BuildModel["build_composer_model()<br/>with init_context"]
    
    CPUInit --> BuildModel
    MixedInit --> FSDPSyncCheck{"sync_module_states?"}
    FSDPSyncCheck -->|No| SetSync["Set sync_module_states=True"]
    SetSync --> BuildModel
    FSDPSyncCheck -->|Yes| BuildModel
    
    BuildModel --> FSDPWrap["FSDP wraps model<br/>Shards parameters"]
```

The `process_init_device()` function [llmfoundry/utils/config_utils.py:512-625]() handles:

- **`init_device='meta'`**: Uses `init_empty_weights()` context to create tensors on meta device (no memory allocation). Only valid with FSDP.
- **`init_device='cpu'`**: Standard initialization on CPU, then moved to GPU during FSDP wrapping.
- **`init_device='mixed'`**: Rank 0 initializes on CPU, other ranks on meta device. FSDP then syncs weights from rank 0.

**Sources**: [llmfoundry/utils/config_utils.py:512-625](), [llmfoundry/command_utils/train.py:334-336]()

## Batch Size Configuration

The training system automatically calculates batch size parameters based on global batch size and world size:

```mermaid
graph LR
    GlobalBatch["global_train_batch_size<br/>(User Config)"]
    WorldSize["World Size<br/>dist.get_world_size()"]
    Microbatch["device_train_microbatch_size<br/>(User Config)"]
    
    GlobalBatch --> Calc["calculate_batch_size_info()"]
    WorldSize --> Calc
    Microbatch --> Calc
    
    Calc --> DeviceBatch["device_train_batch_size<br/>= global / world_size"]
    Calc --> GradAccum["device_train_grad_accum<br/>= device_batch / microbatch"]
    
    DeviceBatch --> Update["update_config_with_batch_size_info()"]
    GradAccum --> Update
    
    Update --> TrainConfig["Updated TrainConfig"]
```

**Calculation**:
```
device_train_batch_size = global_train_batch_size / world_size
device_train_grad_accum = ceil(device_train_batch_size / device_train_microbatch_size)
```

If `device_train_microbatch_size='auto'`, Composer automatically determines it based on GPU memory.

**Sources**: [llmfoundry/utils/config_utils.py:425-509]()

## Callback System Integration

Callbacks are constructed and sorted before training begins:

```mermaid
graph TB
    CallbackConfigs["callbacks config dict"]
    
    BuildCB["For each callback:<br/>build_callback()"]
    
    CallbackConfigs --> BuildCB
    
    BuildCB --> CheckAsyncEval{"AsyncEval<br/>callback?"}
    CheckAsyncEval -->|Yes| DisableEvalFirst["Disable eval_first<br/>Not supported"]
    CheckAsyncEval -->|No| Continue
    
    DisableEvalFirst --> TrainerInit
    Continue --> TrainerInit
    
    TrainerInit["Trainer initialization<br/>with callbacks list"]
    
    TrainerInit --> SortCB["_sort_callbacks()<br/>Checkpoint callbacks first"]
    
    SortCB --> Order1["1. CheckpointSaver"]
    SortCB --> Order2["2. HuggingFaceCheckpointer"]
    SortCB --> Order3["3. Other callbacks"]
```

**Callback Sorting**: The `_sort_callbacks()` function [llmfoundry/command_utils/train.py:193-209]() orders callbacks so checkpoint savers run first, minimizing blocking time while async uploads happen.

**Special Callbacks**:
- **HuggingFaceCheckpointer**: Requires `train_config` parameter, uses `registry.callbacks_with_config` [llmfoundry/utils/builders.py:286-297]()
- **AsyncEval**: Incompatible with `eval_first=True` [llmfoundry/command_utils/train.py:474-480]()
- **EvalGauntlet**: Auto-added when `eval_gauntlet_config` is specified [llmfoundry/command_utils/train.py:495-496]()

**Sources**: [llmfoundry/command_utils/train.py:437-496](), [llmfoundry/callbacks/__init__.py:1-87]()

## Evaluator Construction

Evaluators are built from multiple sources and combined:

```mermaid
graph TB
    EvalLoaderCfg["eval_loader /<br/>eval_loaders config"]
    ICLTasks["icl_tasks config"]
    EvalGauntlet["eval_gauntlet config"]
    
    BuildEval["build_evaluators()"]
    
    EvalLoaderCfg --> BuildEval
    ICLTasks --> BuildEval
    EvalGauntlet --> BuildEval
    
    BuildEval --> BuildEvalLoaders["build_eval_loaders()<br/>Standard eval dataloaders"]
    BuildEval --> BuildICL["build_icl_evaluators()<br/>In-context learning tasks"]
    BuildEval --> BuildGauntlet["EvalGauntlet callback<br/>(if configured)"]
    
    BuildEvalLoaders --> EvalList["List of Evaluators"]
    BuildICL --> EvalList
    
    BuildGauntlet --> CallbackList["Callbacks list"]
    
    EvalList --> AddMetrics["add_metrics_to_eval_loaders()<br/>Add model.get_metrics()"]
    
    AddMetrics --> FinalEvalList["Final Evaluator List"]
    
    FinalEvalList --> Trainer["Composer Trainer<br/>eval_dataloader param"]
    CallbackList --> Trainer
```

**Evaluator Types**:

1. **Standard Eval Loaders** [llmfoundry/utils/builders.py:98-132]()
   - Built from `eval_loader` or `eval_loaders` config
   - Uses `build_dataloader()` for each config
   - Labeled as `'eval'` or `'eval/{label}'`

2. **ICL Evaluators** [llmfoundry/utils/builders.py:550-706]()
   - Built from `icl_tasks` config (YAML file or list)
   - Uses `get_icl_task_dataloader()` for each task
   - Labeled as `'{task_label}/{num_fewshot}-shot'`

3. **Eval Gauntlet** [llmfoundry/utils/builders.py:150-185]()
   - Optional callback for aggregating ICL metrics
   - Requires `icl_tasks` to be configured
   - Tracks benchmark sizes and logger keys

**Metrics Assignment**:
After model construction, standard eval loaders get model metrics added via `add_metrics_to_eval_loaders()` [llmfoundry/utils/builders.py:134-148](), which adds all non-ICL metrics from `model.get_metrics(is_train=False)`.

**Sources**: [llmfoundry/utils/builders.py:56-96](), [llmfoundry/utils/builders.py:550-706](), [llmfoundry/command_utils/train.py:483-556]()

## Error Handling

Training uses structured exceptions for better debugging:

```mermaid
graph TB
    Try["try: build_dataloader()"]
    Catch["except BaseContextualError"]
    
    Try -->|Success| Continue["Continue training"]
    Try -->|Error| Catch
    
    Catch --> SetLocation["e.location = TrainDataLoaderLocation"]
    SetLocation --> Reraise["raise e"]
    
    Reraise --> Display["Error shows:<br/>- What failed<br/>- Where (train/eval dataloader)<br/>- Attribution (user/network/internal)"]
```

The training code wraps dataloader construction in try-except blocks to add context:

```python
try:
    train_loader = build_dataloader(...)
except BaseContextualError as e:
    e.location = TrainDataLoaderLocation
    raise e
```

This adds `FailureLocation` information to exceptions, making it clear whether the error occurred in the train dataloader, eval dataloader, or elsewhere. For more on the exception system, see [Error Handling and Exception System](#7.2).

**Sources**: [llmfoundry/command_utils/train.py:460-468](), [llmfoundry/command_utils/train.py:483-499]()

## Key Classes and Functions Reference

### Entry Points

| Function | Location | Description |
|----------|----------|-------------|
| `train_from_yaml()` | [llmfoundry/command_utils/train.py:653-667]() | CLI entry point, loads YAML and calls `train()` |
| `train()` | [llmfoundry/command_utils/train.py:211-651]() | Main training orchestration function |

### Configuration

| Class/Function | Location | Description |
|----------------|----------|-------------|
| `TrainConfig` | [llmfoundry/utils/config_utils.py:98-202]() | Type-safe training configuration dataclass |
| `make_dataclass_and_log_config()` | [llmfoundry/utils/config_utils.py:302-376]() | Converts DictConfig to dataclass |
| `validate_config()` | [llmfoundry/command_utils/train.py:68-157]() | Validates model/dataloader compatibility |
| `update_batch_size_info()` | [llmfoundry/utils/config_utils.py:496-509]() | Calculates distributed batch size params |
| `process_init_device()` | [llmfoundry/utils/config_utils.py:512-625]() | Sets up FSDP initialization context |

### Component Builders

| Function | Location | Returns |
|----------|----------|---------|
| `build_composer_model()` | [llmfoundry/utils/builders.py:228-279]() | `ComposerModel` |
| `build_optimizer()` | [llmfoundry/utils/builders.py:453-477]() | `Optimizer` |
| `build_scheduler()` | [llmfoundry/utils/builders.py:479-491]() | `ComposerScheduler` |
| `build_tokenizer()` | [llmfoundry/utils/builders.py:493-547]() | `PreTrainedTokenizerBase` |
| `build_callback()` | [llmfoundry/utils/builders.py:281-306]() | `Callback` |
| `build_logger()` | [llmfoundry/utils/builders.py:308-321]() | `LoggerDestination` |
| `build_evaluators()` | [llmfoundry/utils/builders.py:56-96]() | `tuple[list[Evaluator], list[str], Optional[EvalGauntlet]]` |

### Utilities

| Function | Location | Description |
|----------|----------|-------------|
| `_initialize_dist_with_barrier()` | [llmfoundry/command_utils/train.py:180-191]() | Initialize distributed training |
| `_log_num_params()` | [llmfoundry/command_utils/train.py:159-178]() | Log model parameter counts |
| `_sort_callbacks()` | [llmfoundry/command_utils/train.py:193-209]() | Sort callbacks for optimal checkpoint timing |
| `_extract_param_groups()` | [llmfoundry/utils/builders.py:350-451]() | Create optimizer parameter groups |

**Sources**: [llmfoundry/command_utils/train.py:1-667](), [llmfoundry/utils/builders.py:1-724](), [llmfoundry/utils/config_utils.py:1-888]()

---

# Page: Training Configuration and Workflows

# Training Configuration and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [llmfoundry/__init__.py](llmfoundry/__init__.py)
- [llmfoundry/command_utils/train.py](llmfoundry/command_utils/train.py)
- [llmfoundry/utils/builders.py](llmfoundry/utils/builders.py)
- [llmfoundry/utils/config_utils.py](llmfoundry/utils/config_utils.py)
- [scripts/eval/eval.py](scripts/eval/eval.py)
- [scripts/eval/yamls/hf_8bit_eval.yaml](scripts/eval/yamls/hf_8bit_eval.yaml)
- [scripts/eval/yamls/hf_eval.yaml](scripts/eval/yamls/hf_eval.yaml)
- [scripts/eval/yamls/hf_lora_eval.yml](scripts/eval/yamls/hf_lora_eval.yml)
- [scripts/eval/yamls/mpt_eval.yaml](scripts/eval/yamls/mpt_eval.yaml)
- [scripts/train/README.md](scripts/train/README.md)
- [scripts/train/finetune_example/README.md](scripts/train/finetune_example/README.md)
- [scripts/train/finetune_example/gpt2-arc-easy--cpu.yaml](scripts/train/finetune_example/gpt2-arc-easy--cpu.yaml)
- [scripts/train/train.py](scripts/train/train.py)
- [scripts/train/yamls/finetune/README.md](scripts/train/yamls/finetune/README.md)
- [scripts/train/yamls/finetune/mpt-7b_dolly_sft.yaml](scripts/train/yamls/finetune/mpt-7b_dolly_sft.yaml)
- [tests/utils/test_builders.py](tests/utils/test_builders.py)
- [tests/utils/test_mlflow_logging.py](tests/utils/test_mlflow_logging.py)

</details>



This document describes how to configure and orchestrate training runs in LLM Foundry using YAML configuration files. The system provides a flexible pipeline to set up all aspects of model training, from model architecture to optimization parameters, data loading, distributed training, and monitoring.

## Configuration Overview

Training in LLM Foundry is driven by a YAML configuration file processed by `scripts/train/train.py` [scripts/train/train.py:7-9](). This script serves as the entry point, calling `train_from_yaml` which manages the lifecycle of a training run [llmfoundry/command_utils/train.py:653-667]().

### Natural Language to Code Entity Mapping: Training Pipeline

The following diagram bridges the high-level configuration concepts to the specific code entities that implement them.

```mermaid
flowchart TD
    subgraph "Configuration Orchestration"
        YAML["YAML Config File"]
        train_py["scripts/train/train.py"]
        train_from_yaml["llmfoundry.command_utils.train_from_yaml"]
        TrainConfig["llmfoundry.utils.config_utils.TrainConfig"]
    end
    
    subgraph "Component Builders (llmfoundry.utils.builders)"
        build_model["build_composer_model"]
        build_tokenizer["build_tokenizer"]
        build_loader["build_dataloader"]
        build_opt["build_optimizer"]
        build_sched["build_scheduler"]
    end
    
    subgraph "Core Training Engine"
        Trainer["composer.Trainer"]
        ComposerModel["composer.ComposerModel"]
    end
    
    YAML --> train_py
    train_py --> train_from_yaml
    train_from_yaml --> TrainConfig
    TrainConfig --> build_model
    TrainConfig --> build_tokenizer
    TrainConfig --> build_loader
    
    build_model --> ComposerModel
    ComposerModel --> Trainer
    build_loader --> Trainer
    build_opt --> Trainer
    build_sched --> Trainer
```

Sources:
- [scripts/train/train.py:7-9]()
- [llmfoundry/command_utils/train.py:35-57]()
- [llmfoundry/utils/config_utils.py:99-201]()

## Training Configuration Structure

The `TrainConfig` dataclass defines the schema for training configurations [llmfoundry/utils/config_utils.py:99-201](). Key sections include:

| Configuration Section | Dataclass Field | Purpose |
|-----------------------|-----------------|---------|
| **Model** | `model` | Architecture details (e.g., `mpt_causal_lm`, `hf_causal_lm`) [llmfoundry/utils/config_utils.py:103]() |
| **Tokenizer** | `tokenizer` | Tokenizer name and kwargs [llmfoundry/utils/config_utils.py:104]() |
| **Dataloader** | `train_loader` | Dataset source, split, and shuffle settings [llmfoundry/utils/config_utils.py:107]() |
| **Optimization** | `optimizer`, `scheduler` | Optimization algorithm and learning rate schedule [llmfoundry/utils/config_utils.py:105-106]() |
| **Distributed** | `fsdp_config`, `tp_config` | Sharding and parallelism strategies [llmfoundry/utils/config_utils.py:129-130]() |
| **System** | `precision`, `max_seq_len` | Numerical precision (e.g., `amp_bf16`) and sequence limits [llmfoundry/utils/config_utils.py:111-117]() |

Sources:
- [llmfoundry/utils/config_utils.py:99-201]()

## Training Orchestration through train.py

The `train_from_yaml` function performs several critical steps to initialize the `composer.Trainer`:

1.  **Configuration Loading**: Loads the YAML and applies command-line overrides using OmegaConf [llmfoundry/command_utils/train.py:211-230]().
2.  **Validation**: `validate_config` ensures compatibility between model types and dataloaders (e.g., preventing ICL evaluation on Encoder-Decoder models like T5) [llmfoundry/command_utils/train.py:68-157]().
3.  **Batch Size Calculation**: `update_batch_size_info` automatically calculates gradient accumulation steps if `device_train_microbatch_size` is set to `auto` [llmfoundry/utils/config_utils.py:44-45]().
4.  **Component Building**: Uses builder functions to instantiate the model, tokenizer, and loaders [llmfoundry/command_utils/train.py:284-315]().
5.  **Distributed Initialization**: Initializes the process group via `dist.initialize_dist` [llmfoundry/command_utils/train.py:180-190]().

### Component Building Flow

```mermaid
sequenceDiagram
    participant TS as train_from_yaml
    participant B as llmfoundry.utils.builders
    participant R as llmfoundry.registry
    
    TS->>B: build_tokenizer(tokenizer_cfg)
    B->>TS: Tokenizer Instance
    
    TS->>B: build_composer_model(model_cfg)
    B->>R: registry.models.get(name)
    R-->>B: Model Class
    B->>TS: ComposerModel Instance
    
    TS->>B: build_dataloader(train_loader_cfg)
    B->>TS: Dataloader Instance
```

Sources:
- [llmfoundry/command_utils/train.py:284-315]()
- [llmfoundry/utils/builders.py:49-50]()
- [llmfoundry/utils/registry_utils.py:35]()

## Advanced Configuration Features

### Variable Interpolation
LLM Foundry YAMLs often use a `variables` block to centralize hyperparameters, which are then referenced using `${variables.NAME}` syntax [scripts/train/yamls/finetune/mpt-7b_dolly_sft.yaml:1-11]().

### Evaluation Suites
The configuration supports complex evaluation workflows, including standard validation loaders and In-Context Learning (ICL) tasks.
*   **Eval Loaders**: Built via `build_eval_loaders` [llmfoundry/utils/builders.py:98-131]().
*   **ICL Tasks**: Configured via `icl_tasks` and evaluated using `EvalGauntlet` [llmfoundry/utils/builders.py:150-185]().
*   **Metrics**: Metrics are dynamically added to eval loaders after model initialization via `add_metrics_to_eval_loaders` [llmfoundry/utils/builders.py:134-148]().

### Checkpointing and Resumption
*   **Auto-resumption**: If `autoresume: true` is set, the trainer attempts to find the latest checkpoint in `save_folder` [llmfoundry/utils/config_utils.py:190]().
*   **Checkpointers**: Specialized callbacks like `HuggingFaceCheckpointer` allow saving models in HuggingFace format during training [llmfoundry/command_utils/train.py:26]().

Sources:
- [llmfoundry/utils/builders.py:56-95]()
- [llmfoundry/utils/config_utils.py:158-171]()
- [scripts/eval/yamls/hf_eval.yaml:50-51]()

## Example Workflows

### Pretraining Workflow
Typically uses `StreamingTextDataset` with `concat_tokens` to maximize throughput. Configurations are located in `scripts/train/yamls/pretrain/` [scripts/train/README.md:31]().

### Finetuning Workflow
Uses `StreamingFinetuningDataset` or HuggingFace datasets. Supports "packing" to reduce padding waste via `packing_ratio` [scripts/train/yamls/finetune/mpt-7b_dolly_sft.yaml:32-47]().

Sources:
- [scripts/train/README.md:1-47]()
- [scripts/train/yamls/finetune/mpt-7b_dolly_sft.yaml:32-70]()

---

# Page: Distributed Training with FSDP

# Distributed Training with FSDP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/command_utils/train.py](llmfoundry/command_utils/train.py)
- [llmfoundry/models/hf/hf_base.py](llmfoundry/models/hf/hf_base.py)
- [llmfoundry/models/hf/hf_fsdp.py](llmfoundry/models/hf/hf_fsdp.py)
- [llmfoundry/models/utils/meta_init_context.py](llmfoundry/models/utils/meta_init_context.py)
- [llmfoundry/tp/__init__.py](llmfoundry/tp/__init__.py)
- [llmfoundry/tp/ffn_tp_strategy.py](llmfoundry/tp/ffn_tp_strategy.py)
- [llmfoundry/utils/config_utils.py](llmfoundry/utils/config_utils.py)
- [scripts/train/yamls/pretrain/hf-llama-3.1-8B.yaml](scripts/train/yamls/pretrain/hf-llama-3.1-8B.yaml)
- [tests/models/hf/test_fsdp_weight_tying.py](tests/models/hf/test_fsdp_weight_tying.py)
- [tests/models/hf/test_hf_base.py](tests/models/hf/test_hf_base.py)
- [tests/models/hf/test_hf_codellama_gen.py](tests/models/hf/test_hf_codellama_gen.py)
- [tests/models/hf/test_hf_config.py](tests/models/hf/test_hf_config.py)
- [tests/models/hf/test_hf_fsdp_meta.py](tests/models/hf/test_hf_fsdp_meta.py)
- [tests/models/hf/test_hf_peft_wrapping.py](tests/models/hf/test_hf_peft_wrapping.py)
- [tests/models/layers/test_huggingface_flash.py](tests/models/layers/test_huggingface_flash.py)
- [tests/models/test_fsdp_act_checkpoint.py](tests/models/test_fsdp_act_checkpoint.py)
- [tests/models/utils/test_meta_init_context.py](tests/models/utils/test_meta_init_context.py)
- [tests/tp/__init__.py](tests/tp/__init__.py)
- [tests/utils/test_mlflow_logging.py](tests/utils/test_mlflow_logging.py)

</details>



## Purpose and Scope

This page covers the configuration and usage of Fully Sharded Data Parallel (FSDP) training in LLM Foundry. FSDP is PyTorch's native distributed training strategy that shards model parameters, gradients, and optimizer states across multiple GPUs to enable training of large models that don't fit on a single device.

This page focuses on:
- FSDP configuration options
- Model initialization strategies for FSDP
- FSDP wrapping and weight tying mechanics
- Activation checkpointing with FSDP
- Mixed precision configuration
- FSDP with PEFT/LoRA

For general training configuration, see [Training Configuration and Workflows](#4.1).

---

## Overview of FSDP

FSDP (Fully Sharded Data Parallel) shards model parameters, gradients, and optimizer states across all GPUs in a training job. During forward and backward passes, FSDP:
1. **All-gathers** parameters needed for computation
2. Performs the computation
3. **Discards** parameters to free memory
4. **Reduces-scatters** gradients

FSDP is enabled in LLM Foundry by providing a `fsdp_config` dictionary in the training configuration YAML, which is then processed by `train.py` and passed to the Composer `Trainer`.

Sources: [llmfoundry/command_utils/train.py:284-336]()

---

## FSDP Configuration Structure

### Configuration Processing Flow

The following diagram shows how configuration flows from the YAML file through LLM Foundry's utility functions into the final `Trainer` object.

```mermaid
graph TB
    YAMLConfig["Training YAML Config<br/>(fsdp_config dict)"]
    TrainFunc["train()<br/>llmfoundry/command_utils/train.py"]
    ProcessInit["process_init_device()<br/>llmfoundry/utils/config_utils.py:512-625"]
    BuildModel["build_composer_model()<br/>llmfoundry/utils/builders.py:35-48"]
    TrainerInit["Trainer()<br/>parallelism_config={'fsdp': fsdp_config}"]
    
    YAMLConfig --> TrainFunc
    TrainFunc --> ProcessInit
    ProcessInit --> BuildModel
    BuildModel --> TrainerInit
    
    ProcessInit -.validates.-> InitDevice["init_device<br/>('cpu', 'meta', 'mixed')"]
    ProcessInit -.adjusts.-> MixedPrec["mixed_precision settings"]
    ProcessInit -.configures.-> MoEMesh["MoE device_mesh"]
```

**Diagram: FSDP Configuration Flow from YAML to Trainer**

Sources: [llmfoundry/command_utils/train.py:211-336](), [llmfoundry/utils/config_utils.py:512-625](), [llmfoundry/utils/builders.py:35-48]()

---

## Key FSDP Configuration Options

### Sharding Strategy
LLM Foundry supports standard FSDP sharding strategies including `FULL_SHARD`, `SHARD_GRAD_OP`, `NO_SHARD`, and `HYBRID_SHARD`.

### Mixed Precision Settings
The `mixed_precision` parameter controls the precision of parameters, gradients, and buffers. LLM Foundry automatically adjusts these based on the `precision` setting in the training config. For instance, if `master_weights_dtype` is a "small" type (like `bf16`), it sets `param_dtype` to `None` to avoid redundant casting.

```python
# Logic in llmfoundry/utils/config_utils.py:601-623
if fsdp_config and master_dtype in small_dtypes:
    fsdp_config['mixed_precision'] = {
        'param_dtype': None,
        'reduce_dtype': reduce_dtype,
        'buffer_dtype': buffer_dtype,
        'keep_low_precision_grads': True,
    }
```

Sources: [llmfoundry/utils/config_utils.py:601-623]()

### Activation Checkpointing
Activation checkpointing is validated against specific layer types. For example, `te.Linear` (Transformer Engine) layers do not support reentrant activation checkpointing.

```python
# Validation in llmfoundry/command_utils/train.py:120-128
if fsdp_config is not None and act_ckpt == True and act_ckpt_reentrant == True:
    warnings.warn(
        '`te.Linear` layers do not support activation_checkpointing with '
        + '`activation_checkpointing_reentrant = True`. ' +
        'Setting cfg.fsdp_config.activation_checkpointing_reentrant=False.',
    )
    train_config.fsdp_config['activation_checkpointing_reentrant'] = False
```

Sources: [llmfoundry/command_utils/train.py:120-128]()

---

## Model Initialization Strategies

### The `init_device` Parameter
The `init_device` parameter controls where model parameters are initially allocated.

| Value | Description | Memory Impact |
|-------|-------------|---------------|
| `cpu` | Initialize on CPU with full weights | High |
| `meta` | Initialize on meta device (no memory) | Minimal |
| `mixed` | Rank 0 on CPU, others on meta | Moderate |

### Initialization Flow by Device

```mermaid
graph TB
    subgraph "init_device='cpu'"
        CPU1["All ranks: torch.nn.Module()"]
        CPU2["Parameters allocated on CPU"]
        CPU3["Weights loaded (if pretrained)"]
        CPU1 --> CPU2 --> CPU3
    end
    
    subgraph "init_device='meta'"
        META1["All ranks: with init_empty_weights()"]
        META2["Parameters on meta device<br/>(no memory allocation)"]
        META3["FSDP materializes params<br/>during wrapping"]
        META1 --> META2 --> META3
    end
    
    subgraph "init_device='mixed'"
        MIX1["Rank 0: Initialize on CPU<br/>with full weights"]
        MIX2["Other ranks: Initialize on meta"]
        MIX3["FSDP sync_module_states=True<br/>broadcasts from rank 0"]
        MIX1 --> MIX3
        MIX2 --> MIX3
    end
```

**Diagram: Model Initialization Strategies**

Sources: [llmfoundry/utils/config_utils.py:512-625](), [llmfoundry/models/hf/hf_base.py:109-153](), [llmfoundry/models/hf/hf_fsdp.py:118-125]()

---

## FSDP Model Wrapping

### Wrapping Strategy Overview

LLM Foundry automatically prepares models for FSDP by setting wrapping attributes. The `BaseHuggingFaceModel` calls `prepare_inner_model` after initialization to configure these.

```mermaid
graph TB
    BuildModel["build_composer_model()"]
    BaseHFModel["BaseHuggingFaceModel.__init__()"]
    PrepareForFSDP["prepare_inner_model()"]
    PrepareHF["prepare_hf_model_for_fsdp()<br/>llmfoundry/models/hf/hf_fsdp.py"]
    
    BuildModel --> BaseHFModel
    BaseHFModel --> PrepareForFSDP
    PrepareForFSDP --> PrepareHF
    
    PrepareHF --> WrapFn["Set model.fsdp_wrap_fn"]
    PrepareHF --> ActFn["Set model.activation_checkpointing_fn"]
```

Sources: [llmfoundry/models/hf/hf_base.py:151-153](), [llmfoundry/models/hf/hf_fsdp.py:131-144]()

### Module Discovery
LLM Foundry uses recursive attribute lookup to find transformer blocks across different HF architectures (e.g., `h`, `layers`, `blocks`).

```python
# Example from llmfoundry/models/hf/hf_fsdp.py:103-109
hidden_layers_attrs = (
    'h',  # BLOOM, GPT2, GPTJ
    'decoder.layers',  # OPT
    'layers',  # GPTNeoX, Llama
    'block',  # T5, BART
    'blocks',  # MPT
)
```

Sources: [llmfoundry/models/hf/hf_fsdp.py:103-109]()

---

## Weight Tying and FSDP

With FSDP, tied weights (like input embeddings and the LM head) must remain in the same FSDP unit. LLM Foundry handles this by setting `_fsdp_wrap = False` on these modules to prevent them from being sharded separately.

```python
# In llmfoundry/models/hf/hf_fsdp.py:192-195
if model.config.tie_word_embeddings:
    causal_base_model._fsdp_wrap = False
    tied_embeddings._fsdp_wrap = False
    lm_head._fsdp_wrap = False
```

Additionally, for `meta` device initialization, LLM Foundry manually triggers `model.tie_weights()` because standard HF initialization may skip it on meta tensors.

Sources: [llmfoundry/models/hf/hf_fsdp.py:192-195](), [llmfoundry/models/hf/hf_base.py:184-194]()

---

## FSDP with PEFT/LoRA

When using PEFT (LoRA), adapter layers are individually wrapped to ensure they are properly sharded and trainable.

```python
# In llmfoundry/models/hf/hf_fsdp.py:197-214
if hasattr(model, 'peft_type') and model.peft_type is not None:
    # ... logic to find lora modules ...
    for name, module in model.named_modules():
        if peft_type in name.lower():
            if has_parameters or has_buffers:
                module._fsdp_wrap = True
```

Sources: [llmfoundry/models/hf/hf_fsdp.py:197-214](), [tests/models/hf/test_hf_peft_wrapping.py:19-30]()

---

## Load and Save Planners

LLM Foundry allows specifying custom FSDP load/save planners via `fsdp_config`. These are built using builder functions that look up registered planners.

```python
# In llmfoundry/command_utils/train.py:349-353
fsdp_config['load_planner'] = build_load_planner(
    load_planner_name,
    **load_planner_config,
)
```

Sources: [llmfoundry/command_utils/train.py:338-361](), [llmfoundry/utils/builders.py:41-44]()

---

# Page: Callbacks and Monitoring

# Callbacks and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/callbacks/__init__.py](llmfoundry/callbacks/__init__.py)
- [llmfoundry/callbacks/async_eval_callback.py](llmfoundry/callbacks/async_eval_callback.py)
- [llmfoundry/callbacks/curriculum_learning_callback.py](llmfoundry/callbacks/curriculum_learning_callback.py)
- [llmfoundry/callbacks/dataset_swap_callback.py](llmfoundry/callbacks/dataset_swap_callback.py)
- [llmfoundry/callbacks/env_logging_callback.py](llmfoundry/callbacks/env_logging_callback.py)
- [llmfoundry/callbacks/hf_checkpointer.py](llmfoundry/callbacks/hf_checkpointer.py)
- [llmfoundry/callbacks/kill_loss_spike_callback.py](llmfoundry/callbacks/kill_loss_spike_callback.py)
- [llmfoundry/callbacks/log_mbmoe_tok_per_expert_callback.py](llmfoundry/callbacks/log_mbmoe_tok_per_expert_callback.py)
- [llmfoundry/callbacks/loss_perp_v_len_callback.py](llmfoundry/callbacks/loss_perp_v_len_callback.py)
- [llmfoundry/callbacks/resumption_callbacks.py](llmfoundry/callbacks/resumption_callbacks.py)
- [llmfoundry/callbacks/scheduled_gc_callback.py](llmfoundry/callbacks/scheduled_gc_callback.py)
- [llmfoundry/models/utils/mpt_param_count.py](llmfoundry/models/utils/mpt_param_count.py)
- [llmfoundry/optim/scheduler.py](llmfoundry/optim/scheduler.py)
- [tests/a_scripts/inference/test_convert_composer_to_hf.py](tests/a_scripts/inference/test_convert_composer_to_hf.py)
- [tests/callbacks/test_async_eval_callback.py](tests/callbacks/test_async_eval_callback.py)
- [tests/callbacks/test_curriculum_learning_callback.py](tests/callbacks/test_curriculum_learning_callback.py)
- [tests/callbacks/test_dataset_swap_callback.py](tests/callbacks/test_dataset_swap_callback.py)
- [tests/callbacks/test_kill_loss_spike_callback.py](tests/callbacks/test_kill_loss_spike_callback.py)
- [tests/callbacks/test_loss_perp_v_len_callback.py](tests/callbacks/test_loss_perp_v_len_callback.py)
- [tests/callbacks/test_mbmoe_tok_per_expert_callback.py](tests/callbacks/test_mbmoe_tok_per_expert_callback.py)
- [tests/optim/test_scheduler.py](tests/optim/test_scheduler.py)

</details>



This document covers the callback system and training utilities in LLM Foundry, focusing on the custom callbacks implemented for monitoring, curriculum learning, checkpointing, and other functionality. These components enhance the core training loop with additional capabilities such as dataset swapping, asynchronous evaluation, and specialized learning rate scheduling.

## Callback System Overview

LLM Foundry's callback system extends the Composer callback system with specialized callbacks for large language model training. Callbacks are objects that respond to specific events during the training loop, such as the start/end of training, iterations, epochs, or before/after loading checkpoints.

Title: Callback System Architecture
```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Trainer["ComposerTrainer"]
        TrainingEvents["Training Events"]
    end
    
    subgraph "Callback System"
        CallbackRegistry["callbacks registry"]
        
        subgraph "Core Callbacks"
            MonitoringCallbacks["LRMonitor, SpeedMonitor"]
            CheckpointCallbacks["CheckpointSaver"]
            EvaluationCallbacks["Generate"]
        end
        
        subgraph "Custom LLM Callbacks"
            CurriculumCallbacks["CurriculumLearning"]
            EvalCallbacks["AsyncEval"]
            DatasetCallbacks["DatasetSwap"]
            ModelCallbacks["HuggingFaceCheckpointer"]
            ResumeCallbacks["GlobalLRScaling"]
        end
    end
    
    Trainer --> TrainingEvents
    TrainingEvents --> CallbackRegistry
    CallbackRegistry --> MonitoringCallbacks
    CallbackRegistry --> CheckpointCallbacks
    CallbackRegistry --> EvaluationCallbacks
    CallbackRegistry --> CurriculumCallbacks
    CallbackRegistry --> EvalCallbacks
    CallbackRegistry --> DatasetCallbacks
    CallbackRegistry --> ModelCallbacks
    CallbackRegistry --> ResumeCallbacks
```
Sources: [llmfoundry/callbacks/__init__.py:4-41](), [llmfoundry/callbacks/__init__.py:73-86]()

### Callback Registry

LLM Foundry uses a registry system to make callbacks available for use in training configurations. There are two types of callback registrations:

1. `callbacks`: Standard callbacks that don't require additional configuration. [llmfoundry/callbacks/__init__.py:44-67]()
2. `callbacks_with_config`: Callbacks that require additional configuration through the training YAML. [llmfoundry/callbacks/__init__.py:69-71]()

The registry allows these callbacks to be referenced by name in YAML configuration files.

Title: Registry to Code Entity Mapping
```mermaid
classDiagram
    class Registry {
        +register(name, func)
    }
    
    class callbacks {
        <<Registry>>
        hf_checkpointer : HuggingFaceCheckpointer
        mono_checkpoint_saver : MonolithicCheckpointSaver
        kill_loss_spike : KillLossSpike
        nan_monitor : NaNMonitor
    }
    
    class callbacks_with_config {
        <<Registry>>
        async_eval : AsyncEval
        curriculum_learning : CurriculumLearning
        dataset_swap : DatasetSwap
    }
    
    Registry <|-- callbacks
    Registry <|-- callbacks_with_config
```
Sources: [llmfoundry/callbacks/__init__.py:42-71]()

## Key Custom Callbacks

### Curriculum Learning

The `CurriculumLearning` callback enables training on different datasets according to a predetermined schedule. It allows for dynamic dataset switching based on a predefined sequence of `StreamingDataset` configurations. [llmfoundry/callbacks/curriculum_learning_callback.py:5-7]()

Title: CurriculumLearning Execution Flow
```mermaid
sequenceDiagram
    participant Trainer as "ComposerTrainer"
    participant CL as "CurriculumLearning"
    participant DataLoader as "DataLoader"
    
    Note over CL: Initialize with schedule of datamixes
    
    Trainer->>CL: before_load()
    CL->>CL: _validate_dataloader()
    Note over CL: Ensure state.train_dataloader is DataLoader with StreamingDataset
    
    Trainer->>CL: after_load()
    CL->>CL: Adjust schedule_index if resuming
    
    Trainer->>CL: iteration_start()
    alt schedule_index > 0
        CL->>CL: clean_stale_shared_memory()
        CL->>DataLoader: _build_train_loader()
        CL->>Trainer: state.set_dataloader()
    end
    CL->>Trainer: state._iteration_length = duration
    
    Trainer->>CL: iteration_end()
    CL->>CL: self._schedule_index += 1
```
Sources: [llmfoundry/callbacks/curriculum_learning_callback.py:106-182]()

### Asynchronous Evaluation (AsyncEval)

The `AsyncEval` callback runs the evaluation loop asynchronously as part of a MosaicML platform run. [llmfoundry/callbacks/async_eval_callback.py:3-6]() It monitors for new checkpoints and launches separate `mcli` runs to evaluate them. [llmfoundry/callbacks/async_eval_callback.py:193-215]()

Key features:
- Launches evaluation runs at specified intervals. [llmfoundry/callbacks/async_eval_callback.py:199-202]()
- Automatically constructs parameters for `scripts/eval/eval.py`. [llmfoundry/callbacks/async_eval_callback.py:209-210]()
- Validates interval compatibility with checkpoint saving. [llmfoundry/callbacks/async_eval_callback.py:142-162]()

Sources: [llmfoundry/callbacks/async_eval_callback.py:1-215]()

### Dataset Swap

The `DatasetSwap` callback allows resuming training with a different dataset by starting a new epoch with the new data. [llmfoundry/callbacks/dataset_swap_callback.py:33-34]()

- `before_load`: Saves the current `StreamingDataset` state. [llmfoundry/callbacks/dataset_swap_callback.py:50-72]()
- `after_load`: If the `dataset_index` has been incremented, it loads the saved state into the new dataset and calls `state.timestamp.to_next_epoch()`. [llmfoundry/callbacks/dataset_swap_callback.py:74-104]()

Sources: [llmfoundry/callbacks/dataset_swap_callback.py:50-110]()

### HuggingFace Checkpointer

The `HuggingFaceCheckpointer` saves model checkpoints in HuggingFace format. [llmfoundry/callbacks/hf_checkpointer.py:62-143]() It supports:
- Converting Composer/FSDP models to standard HF `PreTrainedModel` format. [llmfoundry/callbacks/hf_checkpointer.py:381-420]()
- Uploading checkpoints to remote URIs or the HuggingFace Hub. [llmfoundry/callbacks/hf_checkpointer.py:545-560]()
- Logging models to MLflow with multi-process support to avoid blocking the main training loop. [llmfoundry/callbacks/hf_checkpointer.py:134-149]()

Sources: [llmfoundry/callbacks/hf_checkpointer.py:62-560]()

### Kill Loss Spike

The `KillLossSpike` callback monitors training loss and terminates the run if a spike or persistently high loss is detected. [llmfoundry/callbacks/kill_loss_spike_callback.py:28-34]()
- It maintains a rolling `loss_window`. [llmfoundry/callbacks/kill_loss_spike_callback.py:67]()
- It raises `LossSpikeError` if loss exceeds the `outlier_multiplier` for `patience` steps. [llmfoundry/callbacks/kill_loss_spike_callback.py:72-92]()
- It raises `HighLossError` if more than half of the window exceeds `loss_cap`. [llmfoundry/callbacks/kill_loss_spike_callback.py:94-109]()

Sources: [llmfoundry/callbacks/kill_loss_spike_callback.py:28-109]()

## Training Utilities

### InverseSquareRootWithWarmupScheduler

The `InverseSquareRootWithWarmupScheduler` provides an inverse square root LR decay with warmup and an optional linear cooldown. [llmfoundry/optim/scheduler.py:40-41]()

Phases:
1. **Warmup**: Linear increase to maximum LR. [llmfoundry/optim/scheduler.py:137-138]()
2. **Decay**: LR decays proportional to `1/sqrt(t)`. [llmfoundry/optim/scheduler.py:155-159]()
3. **Cooldown**: Linear decay to `alpha_f_cooldown`. [llmfoundry/optim/scheduler.py:170-175]()

Sources: [llmfoundry/optim/scheduler.py:40-178]()

### LossPerpVsContextLengthLogger

The `LossPerpVsContextLengthLogger` logs average loss and perplexity for every context length. [llmfoundry/callbacks/loss_perp_v_len_callback.py:22-23]()
- It currently only supports the `MLFlowLogger`. [llmfoundry/callbacks/loss_perp_v_len_callback.py:58-64]()
- It uses a specialized `LossPerpVLen` metric to aggregate data across context positions. [llmfoundry/callbacks/loss_perp_v_len_callback.py:47]()
- It handles label shifting internally if the model requires it. [llmfoundry/callbacks/loss_perp_v_len_callback.py:71-73]()

Sources: [llmfoundry/callbacks/loss_perp_v_len_callback.py:22-108]()

---

# Page: Component Builders and Registry System

# Component Builders and Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/algorithms/__init__.py](llmfoundry/algorithms/__init__.py)
- [llmfoundry/callbacks/hf_checkpointer.py](llmfoundry/callbacks/hf_checkpointer.py)
- [llmfoundry/interfaces/__init__.py](llmfoundry/interfaces/__init__.py)
- [llmfoundry/interfaces/callback_with_config.py](llmfoundry/interfaces/callback_with_config.py)
- [llmfoundry/layers_registry.py](llmfoundry/layers_registry.py)
- [llmfoundry/loggers/__init__.py](llmfoundry/loggers/__init__.py)
- [llmfoundry/models/layers/layer_builders.py](llmfoundry/models/layers/layer_builders.py)
- [llmfoundry/models/utils/act_ckpt.py](llmfoundry/models/utils/act_ckpt.py)
- [llmfoundry/optim/__init__.py](llmfoundry/optim/__init__.py)
- [llmfoundry/optim/adaptive_lion.py](llmfoundry/optim/adaptive_lion.py)
- [llmfoundry/optim/lion.py](llmfoundry/optim/lion.py)
- [llmfoundry/optim/no_op.py](llmfoundry/optim/no_op.py)
- [llmfoundry/optim/scheduler.py](llmfoundry/optim/scheduler.py)
- [llmfoundry/registry.py](llmfoundry/registry.py)
- [llmfoundry/utils/builders.py](llmfoundry/utils/builders.py)
- [llmfoundry/utils/registry_utils.py](llmfoundry/utils/registry_utils.py)
- [scripts/eval/eval.py](scripts/eval/eval.py)
- [scripts/train/train.py](scripts/train/train.py)
- [tests/a_scripts/inference/test_convert_composer_to_hf.py](tests/a_scripts/inference/test_convert_composer_to_hf.py)
- [tests/loggers/test_mosaic_ml_logger.py](tests/loggers/test_mosaic_ml_logger.py)
- [tests/optim/test_no_op.py](tests/optim/test_no_op.py)
- [tests/optim/test_scheduler.py](tests/optim/test_scheduler.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/utils/test_builders.py](tests/utils/test_builders.py)

</details>



## Purpose and Scope

This document describes the component builder functions and registry system that enable flexible, configuration-driven construction of training components in LLM Foundry. The registry system provides a mechanism for mapping string names in YAML configurations to concrete implementations of models, optimizers, callbacks, and other components. For information about the overall training configuration system, see [Training Configuration and Workflows](#4.1). For details on specific callbacks, see [Callbacks and Monitoring](#4.3).

## Architecture Overview

The registry system consists of three layers:

1.  **TypedRegistry**: Type-safe registries that map string names to constructors, typically created using `create_registry` [llmfoundry/utils/registry_utils.py:20-43]().
2.  **Builder Functions**: High-level functions in `llmfoundry/utils/builders.py` that use registries to construct components from configs [llmfoundry/utils/builders.py:40-53]().
3.  **`construct_from_registry`**: Core utility that performs registry lookup and instantiation [llmfoundry/utils/registry_utils.py:107-167]().

This design allows users to specify components by name in YAML files while maintaining extensibility through registration of custom implementations.

**Diagram: Registry System Architecture**

```mermaid
graph TB
    subgraph "User Configuration"
        YAMLConfig["YAML Config<br/>model:<br/>  name: mpt_causal_lm<br/>  d_model: 768"]
    end
    
    subgraph "Builder Layer"
        BuildModel["build_composer_model()<br/>llmfoundry/utils/builders.py"]
        BuildOptimizer["build_optimizer()<br/>llmfoundry/utils/builders.py"]
        BuildCallback["build_callback()<br/>llmfoundry/utils/builders.py"]
        BuildTokenizer["build_tokenizer()<br/>llmfoundry/utils/builders.py"]
    end
    
    subgraph "Registry Layer"
        ConstructFunc["construct_from_registry()<br/>llmfoundry/utils/registry_utils.py"]
        
        ModelsReg["registry.models<br/>TypedRegistry[ComposerModel]"]
        OptimizersReg["registry.optimizers<br/>TypedRegistry[Optimizer]"]
        CallbacksReg["registry.callbacks<br/>TypedRegistry[Callback]"]
        CallbacksConfigReg["registry.callbacks_with_config<br/>TypedRegistry[CallbackWithConfig]"]
        TokenizersReg["registry.tokenizers<br/>TypedRegistry[PreTrainedTokenizerBase]"]
    end
    
    subgraph "Implementation Layer"
        MPTModel["MPTForCausalLM<br/>llmfoundry/models/mpt"]
        DecoupledAdamW["DecoupledAdamW<br/>composer.optim"]
        HFCheckpointer["HuggingFaceCheckpointer<br/>llmfoundry/callbacks"]
        HFTokenizer["AutoTokenizer<br/>transformers"]
    end
    
    YAMLConfig --> BuildModel
    YAMLConfig --> BuildOptimizer
    YAMLConfig --> BuildCallback
    YAMLConfig --> BuildTokenizer
    
    BuildModel --> ConstructFunc
    BuildOptimizer --> ConstructFunc
    BuildCallback --> ConstructFunc
    BuildTokenizer --> ConstructFunc
    
    ConstructFunc --> ModelsReg
    ConstructFunc --> OptimizersReg
    ConstructFunc --> CallbacksReg
    ConstructFunc --> CallbacksConfigReg
    ConstructFunc --> TokenizersReg
    
    ModelsReg --> MPTModel
    OptimizersReg --> DecoupledAdamW
    CallbacksReg --> HFCheckpointer
    CallbacksConfigReg --> HFCheckpointer
    TokenizersReg --> HFTokenizer
```

Sources: [llmfoundry/utils/builders.py:1-53](), [llmfoundry/registry.py:1-210](), [llmfoundry/utils/registry_utils.py:107-167]()

## Core Registry Mechanism

### construct_from_registry

The `construct_from_registry` function is the core of the system, providing a unified interface for component instantiation [llmfoundry/utils/registry_utils.py:107-167]().

**Diagram: construct_from_registry Flow**

```mermaid
flowchart TD
    Start["construct_from_registry()"] --> CheckName["Check if name in registry"]
    CheckName -->|Not found| RaiseError["Raise ValueError:<br/>Name not in registry"]
    CheckName -->|Found| GetConstructor["Get constructor from registry"]
    
    GetConstructor --> PreValidate["Pre-validation<br/>(optional)"]
    PreValidate --> CheckPartial{"partial_function?"}
    
    CheckPartial -->|True| CreatePartial["functools.partial()<br/>with kwargs"]
    CheckPartial -->|False| CallConstructor["Call constructor<br/>with kwargs"]
    
    CreatePartial --> PostValidate["Post-validation<br/>(optional)"]
    CallConstructor --> PostValidate
    
    PostValidate --> Return["Return constructed object"]
    
    RaiseError --> End["End"]
    Return --> End
```

Sources: [llmfoundry/utils/registry_utils.py:107-167]()

### TypedRegistry

Each registry is defined using `TypedRegistry`, which uses the `catalogue` library for namespace management [llmfoundry/utils/registry_utils.py:46-104]().

| Feature | Description |
| :--- | :--- |
| **Type Safety** | Generic type parameter ensures registered components match expected interface [llmfoundry/utils/registry_utils.py:46]() |
| **Registration** | `.register(name, func)` method to add new components [llmfoundry/utils/registry_utils.py:75-87]() |
| **Entry Points** | Support for loading from Python entry points [llmfoundry/utils/registry_utils.py:65-73]() |

Sources: [llmfoundry/utils/registry_utils.py:46-104]()

## Available Registries

LLM Foundry maintains a comprehensive list of registries in `llmfoundry/registry.py` and `llmfoundry/layers_registry.py`.

**Diagram: Registry Ecosystem**

```mermaid
graph TB
    subgraph "Model Components"
        ModelsReg["registry.models<br/>ComposerModel"]
        MetricsReg["registry.metrics<br/>Metric"]
    end
    
    subgraph "Training Components"
        OptimizersReg["registry.optimizers<br/>Optimizer"]
        SchedulersReg["registry.schedulers<br/>ComposerScheduler"]
        AlgorithmsReg["registry.algorithms<br/>Algorithm"]
    end
    
    subgraph "Monitoring Components"
        CallbacksReg["registry.callbacks<br/>Callback"]
        CallbacksConfigReg["registry.callbacks_with_config<br/>CallbackWithConfig"]
        LoggersReg["registry.loggers<br/>LoggerDestination"]
    end
    
    subgraph "Data Components"
        DataloadersReg["registry.dataloaders<br/>DataSpec"]
        CollatorsReg["registry.collators<br/>Collator"]
        TokenizersReg["registry.tokenizers<br/>PreTrainedTokenizerBase"]
    end
    
    subgraph "Distributed Training"
        LoadPlannersReg["registry.load_planners<br/>LoadPlanner"]
        SavePlannersReg["registry.save_planners<br/>SavePlanner"]
        TPStrategiesReg["registry.tp_strategies<br/>ParallelStyle"]
    end
```

Sources: [llmfoundry/registry.py:31-210](), [llmfoundry/layers_registry.py:10-210](), [tests/test_registry.py:23-51]()

## Builder Functions

### Model Builder

**Function**: `build_composer_model(name, cfg, tokenizer, init_context, master_weights_dtype)` [llmfoundry/utils/builders.py:240-290]().

Constructs a `ComposerModel` from configuration with support for initialization context and dtype conversion.

**Diagram: Model Building Flow**

```mermaid
flowchart LR
    Start["build_composer_model()"] --> InitContext{"init_context<br/>provided?"}
    InitContext -->|No| NullContext["contextlib.nullcontext()"]
    InitContext -->|Yes| UseContext["Use provided context"]
    
    NullContext --> Construct["construct_from_registry()<br/>registry=registry.models"]
    UseContext --> Construct
    
    Construct --> CheckDtype{"master_weights_dtype<br/>specified?"}
    CheckDtype -->|No| Return["Return model"]
    CheckDtype -->|Yes| ConvertDtype["model.to(dtype=torch_dtype)"]
    ConvertDtype --> Return
```

Sources: [llmfoundry/utils/builders.py:240-290]()

### Optimizer Builder

**Function**: `build_optimizer(model, name, optimizer_config)` [llmfoundry/utils/builders.py:362-488]().

Constructs an optimizer with support for parameter groups and gradient disabling.

**Key Features**:
- **Gradient Disabling**: Sets `requires_grad=False` for parameters matching regex in `disable_grad` [llmfoundry/utils/builders.py:392-404]().
- **Parameter Groups**: Allows custom settings (LR, weight decay) for specific parameter sets via `param_groups` [llmfoundry/utils/builders.py:406-444]().

Sources: [llmfoundry/utils/builders.py:362-488]()

### Callback Builder

**Function**: `build_callback(name, kwargs, train_config)` [llmfoundry/utils/builders.py:293-317]().

Constructs callbacks, checking both `registry.callbacks` and `registry.callbacks_with_config`. If a callback is in the latter, it receives the full `train_config` [llmfoundry/utils/builders.py:302-309]().

Sources: [llmfoundry/utils/builders.py:293-317]()

### Tokenizer Builder

**Function**: `build_tokenizer(tokenizer_name, tokenizer_kwargs)` [llmfoundry/utils/builders.py:505-559]().

Constructs tokenizers with a fallback to HuggingFace's `AutoTokenizer` if the name is not found in `registry.tokenizers` [llmfoundry/utils/builders.py:531-534]().

**Diagram: Tokenizer Builder with Fallback**

```mermaid
flowchart TD
    Start["build_tokenizer()"] --> CheckRegistry{"tokenizer_name in<br/>registry.tokenizers?"}
    
    CheckRegistry -->|Yes| UseRegistry["construct_from_registry()<br/>registry=registry.tokenizers"]
    CheckRegistry -->|No| UseHF["AutoTokenizer.from_pretrained()"]
    
    UseRegistry --> CheckEOS{"Has eos_token?"}
    UseHF --> CheckEOS
    
    CheckEOS -->|No| RaiseError["Raise ValueError:<br/>Must have eos_token"]
    CheckEOS -->|Yes| Return["Return tokenizer"]
```

Sources: [llmfoundry/utils/builders.py:505-559]()

### Evaluator Builders

**Function**: `build_evaluators(...)` [llmfoundry/utils/builders.py:56-95]().

Orchestrates the creation of standard evaluators and In-Context Learning (ICL) evaluators.

**Key Components**:
- **`build_eval_loaders`**: Creates standard evaluation dataloaders from configuration [llmfoundry/utils/builders.py:98-131]().
- **`build_icl_data_and_gauntlet`**: Builds ICL task evaluators and an optional `EvalGauntlet` callback [llmfoundry/utils/builders.py:150-185]().
- **`add_metrics_to_eval_loaders`**: Post-hoc addition of metrics to evaluators after the model is initialized [llmfoundry/utils/builders.py:134-148]().

Sources: [llmfoundry/utils/builders.py:56-185]()

## Activation Checkpointing Builder

The function `build_act_ckpt_mod_to_blocks` handles the mapping of module types to specific block indices for activation checkpointing [llmfoundry/models/utils/act_ckpt.py:144-170]().

| Target Format | Behavior |
| :--- | :--- |
| **String** | Applies checkpointing to all instances of the named module [llmfoundry/models/utils/act_ckpt.py:153-155]() |
| **List** | Applies checkpointing to multiple module types [llmfoundry/models/utils/act_ckpt.py:156-159]() |
| **Dict** | Maps module types to specific block IDs (e.g., `{'MPTBlock': 'first-12'}`) [llmfoundry/models/utils/act_ckpt.py:160-164]() |

Sources: [llmfoundry/models/utils/act_ckpt.py:144-170]()

## Learning Rate Schedulers

LLM Foundry provides custom schedulers like `InverseSquareRootWithWarmupScheduler` [llmfoundry/optim/scheduler.py:40-105](), which are registered in `registry.schedulers` [llmfoundry/registry.py:152-157]().

Sources: [llmfoundry/optim/scheduler.py:40-105](), [llmfoundry/registry.py:152-157]()

---

# Page: Evaluation and Inference

# Evaluation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/command_utils/eval.py](llmfoundry/command_utils/eval.py)
- [llmfoundry/eval/__init__.py](llmfoundry/eval/__init__.py)
- [llmfoundry/eval/datasets/__init__.py](llmfoundry/eval/datasets/__init__.py)
- [llmfoundry/eval/datasets/in_context_learning_evaluation.py](llmfoundry/eval/datasets/in_context_learning_evaluation.py)
- [llmfoundry/eval/datasets/utils.py](llmfoundry/eval/datasets/utils.py)
- [llmfoundry/eval/metrics/__init__.py](llmfoundry/eval/metrics/__init__.py)
- [llmfoundry/eval/metrics/nlp.py](llmfoundry/eval/metrics/nlp.py)
- [llmfoundry/metrics/__init__.py](llmfoundry/metrics/__init__.py)
- [scripts/eval/README.md](scripts/eval/README.md)
- [scripts/eval/local_data/programming/human_eval.jsonl](scripts/eval/local_data/programming/human_eval.jsonl)
- [scripts/eval/yamls/eval_gauntlet.yaml](scripts/eval/yamls/eval_gauntlet.yaml)
- [scripts/eval/yamls/eval_gauntlet_v0.1.yaml](scripts/eval/yamls/eval_gauntlet_v0.1.yaml)
- [scripts/eval/yamls/tasks.yaml](scripts/eval/yamls/tasks.yaml)
- [scripts/inference/README.md](scripts/inference/README.md)
- [scripts/inference/convert_hf_mpt_to_ft.py](scripts/inference/convert_hf_mpt_to_ft.py)
- [scripts/inference/convert_hf_to_onnx.py](scripts/inference/convert_hf_to_onnx.py)
- [scripts/inference/hf_chat.py](scripts/inference/hf_chat.py)
- [scripts/inference/hf_generate.py](scripts/inference/hf_generate.py)
- [scripts/inference/run_mpt_with_ft.py](scripts/inference/run_mpt_with_ft.py)
- [tests/eval/test_nlp_metrics.py](tests/eval/test_nlp_metrics.py)

</details>



This page documents the evaluation and inference systems in LLM Foundry. The evaluation system is designed for measuring model performance using in-context learning (ICL) tasks, while the inference tools support text generation, chat interfaces, and model conversion utilities for deploying trained models.

## System Overview

LLM Foundry provides comprehensive tools for both evaluation and inference, allowing users to:
- Evaluate models on a diverse set of benchmarks with the Evaluation Gauntlet.
- Generate text with trained models through interactive scripts.
- Create chat interfaces for conversational models.
- Convert models between different formats for deployment.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EvalScript["eval.py"]
        ICLTasks["ICL Task Datasets"]
        EvalGauntlet["Evaluation Gauntlet"]
        EvalMetrics["Metrics"]
    end
    
    subgraph "Inference Tools"
        HFGenerate["hf_generate.py"]
        HFChat["hf_chat.py"]
        ModelConversion["Conversion Utilities"]
    end
    
    subgraph "Model Formats"
        ComposerCP["Composer Checkpoints"]
        HFModel["HuggingFace Models"]
        ONNXModel["ONNX"]
        FTModel["FasterTransformer"]
    end
    
    EvalScript --> ICLTasks
    EvalScript --> EvalGauntlet
    ICLTasks --> EvalMetrics
    
    ModelConversion -->|"convert_composer_to_hf.py"| HFModel
    ComposerCP --> ModelConversion
    HFModel --> HFGenerate
    HFModel --> HFChat
    HFModel -->|"convert_hf_to_onnx.py"| ONNXModel
    HFModel -->|"convert_hf_mpt_to_ft.py"| FTModel
```

Sources: [scripts/eval/README.md:1-154](), [scripts/inference/README.md:1-238]()

## Evaluation System

The evaluation system centers around In-Context Learning (ICL) evaluation, which measures a model's ability to solve problems without specific fine-tuning by using few-shot examples provided in the prompt context [scripts/eval/README.md:1-3](). For details, see [Evaluation System](#5.1).

### In-Context Learning (ICL) Evaluation

ICL evaluation assesses a language model's ability to perform tasks by providing examples in context, testing its capacity to learn from examples and generalize to new instances [llmfoundry/eval/datasets/in_context_learning_evaluation.py:51-68]().

```mermaid
flowchart TD
    subgraph "ICL Evaluation Flow"
        Config["Evaluation Config<br>(YAML)"]
        Tasks["ICL Tasks<br>(tasks.yaml)"]
        EvalGauntlet["Eval Gauntlet<br>(eval_gauntlet.yaml)"]
        
        Model["Model"]
        Tokenizer["Tokenizer"]
        
        TaskEvaluator["Task Evaluator"]
        Results["Evaluation Results<br>(Accuracies & Scores)"]
    end
    
    Config --> Tasks
    Config --> EvalGauntlet
    Tasks --> TaskEvaluator
    Model --> TaskEvaluator
    Tokenizer --> TaskEvaluator
    
    TaskEvaluator --> Results
    EvalGauntlet --> Results
```

Sources: [scripts/eval/README.md:1-45](), [llmfoundry/command_utils/eval.py:43-129]()

### Evaluation Gauntlet

The Evaluation Gauntlet is a collection of ICL benchmarks organized into broad categories of competency, such as world knowledge, commonsense reasoning, and language understanding [scripts/eval/README.md:3-3](). For details, see [In-Context Learning Evaluation](#5.2).

| Category | Description | Example Benchmarks |
|----------|-------------|-------------------|
| World Knowledge | Facts about the world | Jeopardy, MMLU, ARC [scripts/eval/yamls/tasks.yaml:3-32]() |
| Commonsense Reasoning | Common sense understanding | COPA, PIQA, OpenBookQA [scripts/eval/yamls/tasks.yaml:39-68]() |
| Language Understanding | Understanding language | LAMBADA, HellaSwag, Winograd [scripts/eval/yamls/tasks.yaml:70-103]() |
| Symbolic Problem Solving | Math and logic tasks | Elementary Math QA, Simple Arithmetic [scripts/eval/yamls/tasks.yaml:105-153]() |
| Reading Comprehension | Understanding text | SQuAD, PubMedQA, BoolQ [scripts/eval/yamls/tasks.yaml:156-175]() |

Sources: [scripts/eval/README.md:3-3](), [scripts/eval/yamls/tasks.yaml:1-240](), [scripts/eval/yamls/eval_gauntlet.yaml:1-261]()

### ICL Task Types

The evaluation system supports several specialized dataset classes defined in `llmfoundry/eval/datasets/in_context_learning_evaluation.py`:

- `InContextLearningLMTaskDataset`: For predicting continuations [llmfoundry/eval/datasets/in_context_learning_evaluation.py:43-43]().
- `InContextLearningMultipleChoiceTaskDataset`: For selecting from choices via perplexity [llmfoundry/eval/datasets/in_context_learning_evaluation.py:44-44]().
- `InContextLearningSchemaTaskDataset`: For schema-based evaluation [llmfoundry/eval/datasets/in_context_learning_evaluation.py:45-45]().
- `InContextLearningGenerationTaskWithAnswersDataset`: For free-form generation tasks [llmfoundry/eval/datasets/in_context_learning_evaluation.py:46-46]().

Sources: [llmfoundry/eval/datasets/in_context_learning_evaluation.py:41-48]()

## Inference Tools

LLM Foundry provides several tools for interacting with and deploying trained models. For details, see [Text Generation and Chat](#5.3).

### Text Generation and Chat

The `hf_generate.py` script enables text completions using standard HuggingFace parameters like `temperature`, `top_k`, and `top_p` [scripts/inference/hf_generate.py:81-83](). For conversational models, `hf_chat.py` manages `Conversation` history and applies chat templates via the tokenizer [scripts/inference/hf_chat.py:48-182]().

```mermaid
flowchart TD
    subgraph "Chat Logic: scripts/inference/hf_chat.py"
        User["User Input"]
        Conv["Conversation Class"]
        History["history: List[ChatMessage]"]
        Template["tokenizer.apply_chat_template"]
        Gen["model.generate"]
    end
    
    User --> Conv
    Conv --> History
    History --> Template
    Template --> Gen
    Gen --> Conv
```

Sources: [scripts/inference/hf_generate.py:1-151](), [scripts/inference/hf_chat.py:48-182]()

## Model Conversion and Export

LLM Foundry includes utilities for converting models between formats to facilitate deployment. For details, see [Model Conversion and Export](#5.4).

1. **Composer to HuggingFace**: `convert_composer_to_hf.py` extracts the model and tokenizer into a standard HF checkpoint folder [scripts/inference/README.md:19-40]().
2. **HuggingFace to ONNX**: `convert_hf_to_onnx.py` exports models for optimized inference runtimes [scripts/inference/convert_hf_to_onnx.py:81-143]().
3. **MPT to FasterTransformer**: `convert_hf_mpt_to_ft.py` converts MPT models for use with NVIDIA's FasterTransformer [scripts/inference/convert_hf_mpt_to_ft.py:32-117]().

```mermaid
flowchart TD
    subgraph "Conversion Code Entities"
        C2HF["convert_composer_to_hf.py"]
        HF2ONNX["convert_hf_to_onnx.py"]
        MPT2FT["convert_hf_mpt_to_ft.py"]
    end
    
    subgraph "Output Formats"
        HFDir["HuggingFace Folder"]
        ONNX["model.onnx"]
        FT["FasterTransformer Binary"]
    end
    
    C2HF --> HFDir
    HFDir --> HF2ONNX
    HFDir --> MPT2FT
    HF2ONNX --> ONNX
    MPT2FT --> FT
```

Sources: [scripts/inference/README.md:13-238](), [scripts/inference/convert_hf_mpt_to_ft.py:1-174](), [scripts/inference/convert_hf_to_onnx.py:1-244]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/callbacks/monolithic_ckpt_callback.py](llmfoundry/callbacks/monolithic_ckpt_callback.py)
- [llmfoundry/command_utils/eval.py](llmfoundry/command_utils/eval.py)
- [llmfoundry/eval/__init__.py](llmfoundry/eval/__init__.py)
- [llmfoundry/eval/datasets/__init__.py](llmfoundry/eval/datasets/__init__.py)
- [llmfoundry/eval/datasets/in_context_learning_evaluation.py](llmfoundry/eval/datasets/in_context_learning_evaluation.py)
- [llmfoundry/eval/datasets/utils.py](llmfoundry/eval/datasets/utils.py)
- [llmfoundry/eval/metrics/__init__.py](llmfoundry/eval/metrics/__init__.py)
- [llmfoundry/eval/metrics/nlp.py](llmfoundry/eval/metrics/nlp.py)
- [llmfoundry/metrics/__init__.py](llmfoundry/metrics/__init__.py)
- [llmfoundry/models/inference_api_wrapper/__init__.py](llmfoundry/models/inference_api_wrapper/__init__.py)
- [llmfoundry/models/inference_api_wrapper/fmapi.py](llmfoundry/models/inference_api_wrapper/fmapi.py)
- [llmfoundry/models/inference_api_wrapper/interface.py](llmfoundry/models/inference_api_wrapper/interface.py)
- [llmfoundry/models/inference_api_wrapper/openai_causal_lm.py](llmfoundry/models/inference_api_wrapper/openai_causal_lm.py)
- [scripts/eval/README.md](scripts/eval/README.md)
- [scripts/eval/local_data/programming/human_eval.jsonl](scripts/eval/local_data/programming/human_eval.jsonl)
- [scripts/eval/yamls/eval_gauntlet.yaml](scripts/eval/yamls/eval_gauntlet.yaml)
- [scripts/eval/yamls/eval_gauntlet_v0.1.yaml](scripts/eval/yamls/eval_gauntlet_v0.1.yaml)
- [scripts/eval/yamls/lm_tasks_v0.2.yaml](scripts/eval/yamls/lm_tasks_v0.2.yaml)
- [scripts/eval/yamls/openai_eval.yaml](scripts/eval/yamls/openai_eval.yaml)
- [scripts/eval/yamls/tasks.yaml](scripts/eval/yamls/tasks.yaml)
- [tests/a_scripts/data_prep/test_convert_dataset_hf.py](tests/a_scripts/data_prep/test_convert_dataset_hf.py)
- [tests/a_scripts/eval/test_eval.py](tests/a_scripts/eval/test_eval.py)
- [tests/a_scripts/train/test_train.py](tests/a_scripts/train/test_train.py)
- [tests/assets/text_data.jsonl](tests/assets/text_data.jsonl)
- [tests/callbacks/test_eval_gauntlet_callback.py](tests/callbacks/test_eval_gauntlet_callback.py)
- [tests/data_utils.py](tests/data_utils.py)
- [tests/eval/test_nlp_metrics.py](tests/eval/test_nlp_metrics.py)
- [tests/models/inference_api_wrapper/test_fmapi.py](tests/models/inference_api_wrapper/test_fmapi.py)
- [tests/models/inference_api_wrapper/test_inference_api_eval_wrapper.py](tests/models/inference_api_wrapper/test_inference_api_eval_wrapper.py)

</details>



## Purpose and Scope

This document describes the evaluation system in LLM Foundry, which provides infrastructure for assessing model performance during and after training. The evaluation system is designed to be "blazingly fast," multi-GPU enabled, and natively compatible with FSDP [scripts/eval/README.md:3-3]().

The system supports two primary use cases:
1. **Standalone evaluation** - Running evaluation jobs independently via `eval.py` [llmfoundry/command_utils/eval.py:43-67]().
2. **Integrated evaluation** - Continuous evaluation during training via the Trainer [scripts/eval/README.md:33-41]().

This page focuses on the core evaluation infrastructure: configuration, dataloader construction, evaluator building, and metrics collection.

---

## Overview

The evaluation system is built around Composer's `Evaluator` abstraction, which encapsulates an evaluation dataloader and associated metrics. LLM Foundry extends this with specialized builders for two types of evaluation:
- **Standard evaluation loaders** - Traditional supervised evaluation on held-out datasets.
- **ICL (In-Context Learning) evaluators** - Few-shot prompting tasks for capability assessment [scripts/eval/README.md:1-3]().

### Evaluation Entry Point

```mermaid
graph LR
    YAMLConfig["YAML Config File"]
    EvalScript["eval.py"]
    EvaluateModel["evaluate_model()"]
    BuildEvaluators["build_evaluators()"]
    Trainer["Composer Trainer"]
    Eval["trainer.eval()"]
    
    YAMLConfig --> EvalScript
    EvalScript --> EvaluateModel
    EvaluateModel --> BuildEvaluators
    BuildEvaluators --> Trainer
    Trainer --> Eval
```

**Standalone Evaluation Flow**
Sources: [llmfoundry/command_utils/eval.py:43-67](), [llmfoundry/command_utils/eval.py:146-173]()

---

## Configuration System

Evaluation is configured through YAML files or CLI overrides. The system allows users to use the same syntax in `eval.py` as in `train.py` through the `allow_toplevel_keys` transformation [llmfoundry/command_utils/eval.py:182-207]().

### Eval Configuration Keys
The system expects specific keys in the configuration to manage evaluation logic [llmfoundry/utils/config_utils.py:32-33]():

| Field | Description |
|-------|-------------|
| `models` | List of model configurations to evaluate [llmfoundry/command_utils/eval.py:200-206](). |
| `icl_tasks` | Path to a YAML or a list of task dictionaries [scripts/eval/README.md:51-55](). |
| `eval_gauntlet` | Configuration for aggregating results into composite scores [scripts/eval/README.md:81-85](). |
| `icl_subset_num_batches` | Truncate evaluation to a random subset of batches [scripts/eval/README.md:128-129](). |
| `icl_seq_len` | Maximum sequence length for ICL tasks [scripts/eval/README.md:135-135](). |

Sources: [llmfoundry/command_utils/eval.py:43-67](), [scripts/eval/README.md:46-85]()

---

## Evaluator Types and Construction

The system supports two categories of evaluators, constructed through `build_evaluators` [llmfoundry/utils/builders.py:27-27]().

```mermaid
graph TB
    subgraph "Code Entity Space"
    BuildEvaluators["build_evaluators()"]
    BuildEvalLoaders["build_eval_loaders()"]
    BuildICLData["build_icl_data_and_gauntlet()"]
    AddMetrics["add_metrics_to_eval_loaders()"]
    end

    subgraph "Natural Language Space"
    StandardEval["Standard Evaluation"]
    ICLTasks["In-Context Learning Tasks"]
    Gauntlet["Eval Gauntlet Aggregator"]
    end

    BuildEvaluators --> BuildEvalLoaders
    BuildEvaluators --> BuildICLData
    BuildEvalLoaders -.-> StandardEval
    BuildICLData -.-> ICLTasks
    BuildICLData -.-> Gauntlet
    StandardEval --> AddMetrics
```

**Evaluator Construction Pipeline**
Sources: [llmfoundry/command_utils/eval.py:75-83](), [llmfoundry/utils/builders.py:24-27]()

### Standard Evaluation Loaders
Standard loaders are built using `build_eval_loaders`. Metrics for these loaders are often added dynamically after the model is built using `add_metrics_to_eval_loaders` [llmfoundry/command_utils/eval.py:123-128]().

### ICL Evaluators
ICL evaluators are specialized for few-shot tasks. They support several task types [llmfoundry/eval/datasets/in_context_learning_evaluation.py:42-47]():
- `multiple_choice`: Evaluation based on choosing the correct continuation [scripts/eval/README.md:60-60]().
- `language_modeling`: Evaluation based on token-level likelihood [scripts/eval/README.md:68-68]().
- `schema`: Winograd-style schema tasks [scripts/eval/yamls/tasks.yaml:83-83]().
- `generation_task_with_answers`: Tasks requiring exact match generation [llmfoundry/eval/datasets/in_context_learning_evaluation.py:46-46]().

Sources: [llmfoundry/eval/datasets/in_context_learning_evaluation.py:51-111](), [scripts/eval/README.md:51-69]()

---

## Metrics System

The evaluation system uses specialized metrics, primarily inheriting from `InContextLearningMetric` [llmfoundry/eval/metrics/nlp.py:29-29]().

### Common Evaluation Metrics
| Metric Class | Task Type | Description |
|--------------|-----------|-------------|
| `InContextLearningLMAccuracy` | `language_modeling` | Token-level accuracy [llmfoundry/eval/metrics/nlp.py:21-21](). |
| `InContextLearningMultipleChoiceAccuracy` | `multiple_choice` | Choice selection accuracy [llmfoundry/eval/metrics/nlp.py:22-22](). |
| `InContextLearningGenerationExactMatchAccuracy` | `generation_task_with_answers` | Exact string match after normalization [llmfoundry/eval/metrics/nlp.py:88-90](). |

### Normalization Logic
For generation tasks, `InContextLearningGenerationExactMatchAccuracy` performs normalization including [llmfoundry/eval/metrics/nlp.py:129-156]():
- Lowercasing and punctuation removal.
- Article removal (a, an, the).
- Whitespace fixing and underscore replacement.

Sources: [llmfoundry/eval/metrics/nlp.py:19-26](), [llmfoundry/eval/metrics/nlp.py:129-156]()

---

## Eval Gauntlet System

The Eval Gauntlet aggregates individual benchmark results into composite scores across competency categories [scripts/eval/README.md:3-3]().

### Aggregation Strategies
The `eval_gauntlet` config supports three weighting and scaling flags [scripts/eval/README.md:87-91]():
1. **Weighting**: `EQUAL` (all tasks equal), `SAMPLE_SZ` (weighted by dataset size), or `LOG_SAMPLE_SZ` [scripts/eval/README.md:88-88]().
2. **Subtract Random Baseline**: If `true`, the random baseline accuracy is subtracted before averaging [scripts/eval/README.md:89-89]().
3. **Rescale Accuracy**: If `true`, the result is rescaled to be $\le 1$ [scripts/eval/README.md:90-91]().

### Category Structure
Benchmarks are grouped into categories like `world_knowledge`, `language_understanding`, and `symbolic_problem_solving` [scripts/eval/yamls/eval_gauntlet.yaml:26-122]().

Sources: [scripts/eval/README.md:81-115](), [scripts/eval/yamls/eval_gauntlet.yaml:1-25]()

---

## Inference API Wrappers

LLM Foundry provides wrappers to evaluate models hosted behind APIs (e.g., OpenAI) using the same ICL infrastructure [llmfoundry/models/inference_api_wrapper/openai_causal_lm.py:3-4]().

```mermaid
graph TD
    subgraph "API Wrapper Classes"
    Interface["InferenceAPIEvalWrapper"]
    OpenAIInterface["OpenAIEvalInterface"]
    OpenAIChat["OpenAIChatAPIEvalWrapper"]
    OpenAICausal["OpenAICausalLMEvalWrapper"]
    end

    Interface --> OpenAIInterface
    OpenAIInterface --> OpenAIChat
    OpenAIInterface --> OpenAICausal
```

**Inference API Class Hierarchy**
Sources: [llmfoundry/models/inference_api_wrapper/openai_causal_lm.py:19-26](), [llmfoundry/models/inference_api_wrapper/interface.py:22-22]()

**Key API Features:**
- **Retries**: Automatically retries on `RateLimitError` or `APITimeoutError` up to `MAX_RETRIES=10` [llmfoundry/models/inference_api_wrapper/openai_causal_lm.py:33-98]().
- **Retokenization**: The `OpenAIChatAPIEvalWrapper` handles specific chat API behaviors, such as removing word-initial spaces that the API might strip [llmfoundry/models/inference_api_wrapper/openai_causal_lm.py:146-184]().

Sources: [llmfoundry/models/inference_api_wrapper/openai_causal_lm.py:33-116](), [llmfoundry/models/inference_api_wrapper/interface.py:65-103]()

---

## Integration with Training

Evaluation can be triggered during training by adding `icl_tasks` and `eval_gauntlet` to the training YAML [scripts/eval/README.md:126-129]().

**Workflow during training:**
1. Trainer initializes with `eval_dataloader` containing the evaluators [llmfoundry/command_utils/eval.py:146-160]().
2. `trainer.eval()` is called at specified intervals [llmfoundry/command_utils/eval.py:170-173]().
3. Results are logged to configured destinations (e.g., `InMemoryLogger`, `MosaicMLLogger`) [llmfoundry/command_utils/eval.py:151-157]().

Sources: [llmfoundry/command_utils/eval.py:146-173](), [tests/a_scripts/train/test_train.py:34-93]()

---

# Page: In-Context Learning Evaluation

# In-Context Learning Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/callbacks/eval_gauntlet_callback.py](llmfoundry/callbacks/eval_gauntlet_callback.py)
- [llmfoundry/utils/checkpoint_conversion_helpers.py](llmfoundry/utils/checkpoint_conversion_helpers.py)
- [scripts/eval/README.md](scripts/eval/README.md)
- [scripts/eval/local_data/EVAL_GAUNTLET.md](scripts/eval/local_data/EVAL_GAUNTLET.md)
- [scripts/eval/local_data/programming/human_eval.jsonl](scripts/eval/local_data/programming/human_eval.jsonl)
- [scripts/eval/local_data/symbolic_problem_solving/aqua.jsonl](scripts/eval/local_data/symbolic_problem_solving/aqua.jsonl)
- [scripts/eval/local_data/symbolic_problem_solving/gsm8k_prepended_8shot.jsonl](scripts/eval/local_data/symbolic_problem_solving/gsm8k_prepended_8shot.jsonl)
- [scripts/eval/local_data/symbolic_problem_solving/math.jsonl](scripts/eval/local_data/symbolic_problem_solving/math.jsonl)
- [scripts/eval/local_data/symbolic_problem_solving/math_complex_soln.jsonl](scripts/eval/local_data/symbolic_problem_solving/math_complex_soln.jsonl)
- [scripts/eval/local_data/symbolic_problem_solving/math_simple_soln.jsonl](scripts/eval/local_data/symbolic_problem_solving/math_simple_soln.jsonl)
- [scripts/eval/yamls/copa.yaml](scripts/eval/yamls/copa.yaml)
- [scripts/eval/yamls/eval_gauntlet.yaml](scripts/eval/yamls/eval_gauntlet.yaml)
- [scripts/eval/yamls/eval_gauntlet_long_context_length.yaml](scripts/eval/yamls/eval_gauntlet_long_context_length.yaml)
- [scripts/eval/yamls/eval_gauntlet_long_context_section.yaml](scripts/eval/yamls/eval_gauntlet_long_context_section.yaml)
- [scripts/eval/yamls/eval_gauntlet_v0.2.yaml](scripts/eval/yamls/eval_gauntlet_v0.2.yaml)
- [scripts/eval/yamls/eval_gauntlet_v0.3.yaml](scripts/eval/yamls/eval_gauntlet_v0.3.yaml)
- [scripts/eval/yamls/long_context_tasks.yaml](scripts/eval/yamls/long_context_tasks.yaml)
- [scripts/eval/yamls/tasks.yaml](scripts/eval/yamls/tasks.yaml)
- [scripts/eval/yamls/tasks_light.yaml](scripts/eval/yamls/tasks_light.yaml)
- [scripts/eval/yamls/tasks_v0.1.yaml](scripts/eval/yamls/tasks_v0.1.yaml)
- [scripts/eval/yamls/tasks_v0.2.yaml](scripts/eval/yamls/tasks_v0.2.yaml)
- [scripts/eval/yamls/tasks_v0.3.yaml](scripts/eval/yamls/tasks_v0.3.yaml)
- [scripts/inference/convert_composer_mpt_to_ft.py](scripts/inference/convert_composer_mpt_to_ft.py)
- [scripts/inference/convert_composer_to_hf.py](scripts/inference/convert_composer_to_hf.py)
- [tests/data/test_tasks.yaml](tests/data/test_tasks.yaml)
- [tests/eval/test_in_context_learning_datasets.py](tests/eval/test_in_context_learning_datasets.py)
- [tests/fixtures/data.py](tests/fixtures/data.py)
- [tests/fixtures/models.py](tests/fixtures/models.py)
- [tests/models/llm_embed/test_embedding_finetune.py](tests/models/llm_embed/test_embedding_finetune.py)

</details>



**Purpose**: This page describes how to configure and execute In-Context Learning (ICL) evaluation tasks in LLM Foundry. ICL evaluation measures a model's ability to perform tasks by providing examples in the prompt context, without parameter updates. This includes configuring individual ICL tasks, using the Eval Gauntlet system for benchmark aggregation, and understanding the supported task types and metrics.

For general evaluation setup and the evaluation pipeline, see [Evaluation System](#5.1). For text generation and interactive inference, see [Text Generation and Chat](#5.3).

## Overview

In-Context Learning evaluation assesses models by providing task examples directly in the input prompt. The system is designed to be "blazingly fast" and multi-GPU enabled with native FSDP compatibility [scripts/eval/README.md:1-3](). It supports multiple task types, configurable few-shot settings, and automatic aggregation of results across benchmark suites. ICL evaluation integrates with the Composer training loop as `Evaluator` objects that run at specified intervals.

**Key Components**:
- **ICL Task Types**: Language modeling, multiple choice, schema tasks, and generation tasks [scripts/eval/README.md:55-68]().
- **Eval Gauntlet**: Aggregates ICL results across multiple benchmarks with configurable weighting (EQUAL, SAMPLE_SZ, LOG_SAMPLE_SZ) [llmfoundry/callbacks/eval_gauntlet_callback.py:18-21]().
- **Builder Functions**: Construct ICL evaluators from configuration dictionaries or local YAML files [llmfoundry/utils/builders.py:41]().
- **Metrics**: Task-specific accuracy metrics that integrate with Composer's evaluation system [tests/eval/test_in_context_learning_datasets.py:36-40]().

Sources: [scripts/eval/README.md:1-43](), [llmfoundry/callbacks/eval_gauntlet_callback.py:1-22]()

## ICL Task Types

LLM Foundry supports four primary ICL task types, each with corresponding metrics and dataset formats.

### Task Type Overview

```mermaid
graph TB
    subgraph "Natural Language Space"
        P["Prompt with Examples"]
        Q["Question/Premise"]
        C["Choices/Continuation"]
    end

    subgraph "Code Entity Space (ICL Task Types)"
        LM["InContextLearningLMAccuracy<br/>(language_modeling)"]
        MC["InContextLearningMultipleChoiceAccuracy<br/>(multiple_choice)"]
        Schema["InContextLearningMultipleChoiceAccuracy<br/>(schema)"]
        Gen["InContextLearningGenerationExactMatchAccuracy<br/>(generation_task_with_answers)"]
    end
    
    subgraph "Dataset Configuration"
        Config["icl_tasks config"]
        Config --> TaskType["icl_task_type"]
        Config --> URI["dataset_uri"]
        Config --> NumFS["num_fewshot"]
    end
    
    TaskType --> LM
    TaskType --> MC
    TaskType --> Schema
    TaskType --> Gen
    
    subgraph "Evaluation Pipeline"
        Dataloader["get_icl_task_dataloader()"]
        Eval["composer.Evaluator"]
        MetricCalc["Metric Computation"]
    end
    
    LM --> Dataloader
    MC --> Dataloader
    Schema --> Dataloader
    Gen --> Dataloader
    
    Dataloader --> Eval
    Eval --> MetricCalc
```

Sources: [llmfoundry/utils/builders.py:41](), [tests/eval/test_in_context_learning_datasets.py:22-40](), [scripts/eval/README.md:51-69]()

### Task Type Specifications

| Task Type | Default Metric | Description | Use Case |
|-----------|---------------|-------------|----------|
| `language_modeling` | `InContextLearningLMAccuracy` | Next-token prediction accuracy | Perplexity, Lambada, Jeopardy [scripts/eval/yamls/tasks.yaml:2-13]() |
| `multiple_choice` | `InContextLearningMultipleChoiceAccuracy` | Selection among fixed choices | MMLU, ARC, PIQA [scripts/eval/yamls/tasks.yaml:15-32]() |
| `schema` | `InContextLearningMultipleChoiceAccuracy` | Structured multiple choice | Winograd, Winogrande [scripts/eval/yamls/tasks.yaml:80-88]() |
| `generation_task_with_answers` | `InContextLearningGenerationExactMatchAccuracy` | Free-form generation with exact match | QA tasks like SQuAD [tests/eval/test_in_context_learning_datasets.py:24-37]() |

Sources: [scripts/eval/README.md:51-80](), [tests/eval/test_in_context_learning_datasets.py:36-40]()

## Configuration Structure

ICL tasks are configured via YAML. The configuration specifies benchmarks, formatting delimiters, and aggregation logic.

### Required Configuration Fields

Each ICL task requires specific configuration fields:

```yaml
icl_tasks:
  - label: piqa                        # Unique identifier
    dataset_uri: path/to/dataset       # Local or remote URI
    num_fewshot: [5]                   # List of few-shot settings
    icl_task_type: multiple_choice     # Task type
    continuation_delimiter: ' '        # Delimiter between prompt and continuation
    example_delimiter: "\n"            # Delimiter between few-shot examples
    prompt_string: ''                  # Optional prefix for the entire prompt
```

If delimiters are omitted, they default to a single space for `continuation_delimiter` and a newline for `example_delimiter` [scripts/eval/README.md:73-79]().

### Eval Gauntlet Configuration

The `eval_gauntlet` section specifies how to aggregate individual results into composite scores [scripts/eval/README.md:81-92]().

```yaml
eval_gauntlet:
  weighting: EQUAL                    # EQUAL, SAMPLE_SZ, or LOG_SAMPLE_SZ
  subtract_random_baseline: true      # Subtract chance accuracy
  rescale_accuracy: true              # Rescale result to [0, 1] after subtraction
  categories:
  - name: world_knowledge
    benchmarks:
    - name: mmlu
      num_fewshot: 10
      random_baseline: 0.25
```

Sources: [scripts/eval/README.md:93-118](), [scripts/eval/yamls/eval_gauntlet.yaml:1-25]()

## Eval Gauntlet System

The `EvalGauntlet` callback aggregates results across categories like World Knowledge, Language Understanding, and Symbolic Problem Solving [scripts/eval/local_data/EVAL_GAUNTLET.md:12-21]().

### Gauntlet Aggregation Architecture

```mermaid
graph TB
    subgraph "Config Space (YAML)"
        C["categories"]
        W["weighting"]
        B["benchmarks"]
    end

    subgraph "Code Space (llmfoundry/callbacks/eval_gauntlet_callback.py)"
        Callback["EvalGauntlet(Callback)"]
        Extract["extract_metrics_from_state()"]
        Calc["calculate_named_averages()"]
    end

    subgraph "Aggregation Logic"
        Sub["Subtract Baseline"]
        Rescale["Rescale Accuracy"]
        Weighted["Apply Weighting"]
    end

    C --> Callback
    W --> Callback
    B --> Callback
    
    Callback --> Extract
    Extract --> Sub
    Sub --> Rescale
    Rescale --> Weighted
    Weighted --> Calc
```

Sources: [llmfoundry/callbacks/eval_gauntlet_callback.py:53-145](), [scripts/eval/local_data/EVAL_GAUNTLET.md:23-28]()

### Weighting Schemes

The `EvalGauntlet` supports three weighting schemes for combining benchmarks [llmfoundry/callbacks/eval_gauntlet_callback.py:18-21]():

1. **EQUAL**: All benchmarks within a category are weighted equally.
2. **SAMPLE_SZ**: Weight proportional to the number of samples in the benchmark dataset.
3. **LOG_SAMPLE_SZ**: Weight proportional to the logarithm of the dataset size [llmfoundry/callbacks/eval_gauntlet_callback.py:65-68]().

### Baseline Correction

To ensure composite scores are robust, the system can subtract the random baseline accuracy. For a multiple-choice task with 4 options, the baseline is 0.25. The rescaled accuracy is calculated as:
`rescaled = (accuracy - baseline) / (1 - baseline)` [scripts/eval/local_data/EVAL_GAUNTLET.md:23-25]().

Sources: [llmfoundry/callbacks/eval_gauntlet_callback.py:82-99](), [scripts/eval/local_data/EVAL_GAUNTLET.md:23-28]()

## Execution Workflows

### Offline Evaluation
Run the evaluation script on a model checkpoint using `composer eval/eval.py`.

```bash
composer eval/eval.py eval/yamls/hf_eval.yaml \
    model_name_or_path=mosaicml/mpt-7b
```
Sources: [scripts/eval/README.md:21-28]()

### Evaluation During Training
Add `icl_tasks` and `eval_gauntlet` to the training YAML. You can limit evaluation time by setting `icl_subset_num_batches` to evaluate on a subset of each benchmark [scripts/eval/README.md:128-136]().

```yaml
icl_tasks: eval/yamls/tasks.yaml
icl_subset_num_batches: 100 
eval_gauntlet: 'eval/yamls/eval_gauntlet_v0.2.yaml'
icl_seq_len: 1024
```
Sources: [scripts/eval/README.md:46-50](), [scripts/eval/README.md:126-136]()

## Dataset Construction and Utilities

The evaluation system includes utilities for prompt preparation and tokenization.

### Key Dataset Functions
- `get_icl_task_dataloader`: Primary entry point for creating ICL dataloaders [tests/eval/test_in_context_learning_datasets.py:30]().
- `trim_context`: Truncates the prompt if `context + continuation` exceeds `max_seq_len`, prioritizing the continuation [tests/eval/test_in_context_learning_datasets.py:73-82]().
- `get_fewshot_sample_idxs`: Randomly selects indices for few-shot examples while excluding the current target example [tests/eval/test_in_context_learning_datasets.py:195-201]().
- `make_padded_input`: Handles left or right padding for ICL batches [tests/eval/test_in_context_learning_datasets.py:123-130]().

### Checkpoint Conversion
When evaluating models across different frameworks, checkpoints may need conversion:
- `convert_composer_to_hf.py`: Converts Composer checkpoints to HuggingFace format, including extraction of the tokenizer from the state dict [scripts/inference/convert_composer_to_hf.py:28-34]().
- `convert_composer_mpt_to_ft.py`: Specifically for FasterTransformer format [scripts/inference/convert_composer_mpt_to_ft.py:71-79]().

Sources: [tests/eval/test_in_context_learning_datasets.py:22-35](), [scripts/inference/convert_composer_to_hf.py:117-123](), [llmfoundry/utils/checkpoint_conversion_helpers.py:46-62]()

---

# Page: Text Generation and Chat

# Text Generation and Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/utils/model_download_utils.py](llmfoundry/utils/model_download_utils.py)
- [llmfoundry/utils/prompt_files.py](llmfoundry/utils/prompt_files.py)
- [scripts/inference/README.md](scripts/inference/README.md)
- [scripts/inference/benchmarking/README.md](scripts/inference/benchmarking/README.md)
- [scripts/inference/benchmarking/benchmark.py](scripts/inference/benchmarking/benchmark.py)
- [scripts/inference/benchmarking/yamls/1b.yaml](scripts/inference/benchmarking/yamls/1b.yaml)
- [scripts/inference/benchmarking/yamls/7b.yaml](scripts/inference/benchmarking/yamls/7b.yaml)
- [scripts/inference/convert_hf_mpt_to_ft.py](scripts/inference/convert_hf_mpt_to_ft.py)
- [scripts/inference/convert_hf_to_onnx.py](scripts/inference/convert_hf_to_onnx.py)
- [scripts/inference/endpoint_generate.py](scripts/inference/endpoint_generate.py)
- [scripts/inference/hf_chat.py](scripts/inference/hf_chat.py)
- [scripts/inference/hf_generate.py](scripts/inference/hf_generate.py)
- [scripts/inference/run_mpt_with_ft.py](scripts/inference/run_mpt_with_ft.py)
- [scripts/misc/download_model.py](scripts/misc/download_model.py)
- [tests/utils/test_model_download_utils.py](tests/utils/test_model_download_utils.py)

</details>



This page documents the inference tools available in LLM Foundry for text generation and chat applications. These tools allow you to generate text completions and have interactive conversations with your trained language models. For information about model conversion to optimized formats, see [Model Conversion and Export (5.4)](/path/to/5.4). For evaluation capabilities, see [Evaluation System (5.1)](/path/to/5.1).

## Overview

LLM Foundry provides two primary interfaces for inference with language models:

1.  **Text Generation** - A script for generating text completions from prompts.
2.  **Interactive Chat** - A script for having multi-turn conversations with models.

These tools are designed to work with models in HuggingFace format, which can be the result of training with LLM Foundry (after conversion) or pre-trained models from the HuggingFace Hub.

```mermaid
flowchart LR
    subgraph "Text Generation and Chat Tools"
        hf_generate["hf_generate.py"]
        hf_chat["hf_chat.py"]
        utils["Utility Modules"]
    end

    subgraph "Input Sources"
        prompt_text["Text Prompts"]
        prompt_files["Prompt Files"]
        user_input["Interactive User Input"]
    end

    subgraph "Model Sources"
        hf_model["HuggingFace Model"]
        composer_model["Composer Checkpoint"]
    end

    subgraph "Outputs"
        completions["Text Completions"]
        conversation["Interactive Conversation"]
    end

    prompt_text --> hf_generate
    prompt_files --> hf_generate
    user_input --> hf_chat
    
    composer_model -.->|convert_composer_to_hf.py| hf_model
    hf_model --> hf_generate
    hf_model --> hf_chat
    
    hf_generate --> completions
    hf_chat --> conversation
    
    utils --> hf_generate
    utils --> hf_chat
```

Sources: [scripts/inference/README.md:42-109](), [scripts/inference/hf_generate.py:53-151](), [scripts/inference/hf_chat.py:248-325]().

## Text Generation with hf_generate.py

The `hf_generate.py` script provides a flexible interface for generating text completions with a HuggingFace model. It can process multiple prompts, control generation parameters, and measure performance.

### Basic Usage

```bash
python scripts/inference/hf_generate.py \
    --name_or_path mosaicml/mpt-7b \
    --temperature 1.0 \
    --top_p 0.95 \
    --top_k 50 \
    --seed 1 \
    --max_new_tokens 256 \
    --prompts \
      "The answer to life, the universe, and happiness is" \
      "MosaicML is an ML training efficiency startup that is known for"
```

Sources: [scripts/inference/hf_generate.py:53-151](), [scripts/inference/README.md:44-100]().

### Generation Pipeline

```mermaid
flowchart TD
    subgraph "Initialization"
        load_config["AutoConfig.from_pretrained()"]
        load_model["AutoModelForCausalLM.from_pretrained()"]
        load_tokenizer["AutoTokenizer.from_pretrained()"]
    end
    
    subgraph "Input Processing"
        load_prompts["utils.load_prompts()"]
        tokenize["tokenizer() left padding"]
    end
    
    subgraph "Execution"
        warmup["Warmup Generation"]
        generate["model.generate()"]
    end
    
    subgraph "Output Processing"
        decode["tokenizer.batch_decode()"]
        measure_perf["Calculate Tokens/Sec"]
    end

    load_config --> load_model
    load_model --> load_tokenizer
    load_tokenizer --> load_prompts
    load_prompts --> tokenize
    tokenize --> warmup
    warmup --> generate
    generate --> decode
    decode --> measure_perf
```

Sources: [scripts/inference/hf_generate.py:182-396]().

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--name_or_path` | Model name on HF Hub or local path | (Required) |
| `--prompts` | List of prompts or `file::/path/to/prompt.txt` | Default prompts |
| `--max_new_tokens` | Maximum tokens to generate | 100 |
| `--temperature` | Sampling temperature | 1.0 |
| `--top_k` | Top-K sampling parameter | 50 |
| `--top_p` | Top-P (nucleus) sampling parameter | 1.0 |
| `--do_sample` | Whether to use sampling | True |
| `--model_dtype` | Precision: fp32, fp16, bf16 | None |
| `--device_map` | HF device mapping strategy | "auto" |

Sources: [scripts/inference/hf_generate.py:53-151]().

## Interactive Chat with hf_chat.py

The `hf_chat.py` script provides an interactive chat interface. It manages multi-turn conversations and formats them according to the model's chat template using `tokenizer.apply_chat_template`.

### Chat System Architecture

```mermaid
classDiagram
    class ChatMessage {
        +string role
        +string content
        +to_dict() dict
    }
    
    class Conversation {
        +PreTrainedModel model
        +PreTrainedTokenizerBase tokenizer
        +TextStreamer streamer
        +list history
        +turn(user_inp)
        +_history_to_chat_conversation()
        +__call__()
    }
    
    class StopOnTokens {
        +__call__(input_ids, scores) bool
    }

    Conversation "1" *-- "many" ChatMessage : maintains
    Conversation ..> StopOnTokens : uses for stopping_criteria
```

Sources: [scripts/inference/hf_chat.py:28-183]().

### Conversation Flow

1.  **Initialization**: Loads model and tokenizer, sets up `TextStreamer` for real-time output [scripts/inference/hf_chat.py:70-125]().
2.  **User Input**: The `__call__` method runs a loop, capturing user input from CLI [scripts/inference/hf_chat.py:184-209]().
3.  **Template Application**: `turn()` calls `tokenizer.apply_chat_template` to format the history [scripts/inference/hf_chat.py:147-163]().
4.  **Generation**: `model.generate` is called with `stopping_criteria` and `streamer` [scripts/inference/hf_chat.py:170-173]().
5.  **History Update**: The assistant's response is decoded and appended to the `history` list [scripts/inference/hf_chat.py:177-182]().

### Chat Commands

| Command | Description |
|---------|-------------|
| `clear` | Resets history (retains system prompt) |
| `history` | Prints the raw `ChatMessage` list |
| `history_fmt` | Prints the history as formatted by the chat template |
| `system` | Updates the system prompt for the next turn |
| `quit` | Exits the interactive loop |

Sources: [scripts/inference/hf_chat.py:119-125](), [scripts/inference/hf_chat.py:195-209]().

## Performance Benchmarking and Optimization

LLM Foundry provides dedicated benchmarking scripts to measure inference throughput (tokens/sec) and latency.

### Inference Benchmarking
The `scripts/inference/benchmarking/benchmark.py` script measures performance across two stages:
-   **Prefill**: Processing the input prompt (high MFU).
-   **Decode**: Autoregressive token generation (KV-cache dependent).

Latency grows linearly with the number of output tokens during the decode stage [scripts/inference/benchmarking/README.md:27-31]().

### Optimized Formats
For production deployments, models can be exported to specialized formats:
-   **ONNX**: Via `scripts/inference/convert_hf_to_onnx.py` [scripts/inference/convert_hf_to_onnx.py:81-144]().
-   **FasterTransformer**: Via `scripts/inference/convert_hf_mpt_to_ft.py`, enabling high-performance multi-GPU inference [scripts/inference/convert_hf_mpt_to_ft.py:32-117]().

### Model Download Utilities
The `llmfoundry/utils/model_download_utils.py` module provides robust functions for retrieving models before inference:
-   `download_from_hf_hub`: Downloads with support for `safetensors` preference and token authentication [llmfoundry/utils/model_download_utils.py:58-132]().
-   `download_from_http_fileserver`: Recursive download from custom HTTP endpoints [llmfoundry/utils/model_download_utils.py:148-200]().
-   `download_from_oras`: Support for OCI registries [llmfoundry/utils/model_download_utils.py:26]().

Sources: [scripts/inference/benchmarking/README.md:9-36](), [llmfoundry/utils/model_download_utils.py:1-48]().

---

# Page: Model Conversion and Export

# Model Conversion and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/callbacks/eval_gauntlet_callback.py](llmfoundry/callbacks/eval_gauntlet_callback.py)
- [llmfoundry/callbacks/hf_checkpointer.py](llmfoundry/callbacks/hf_checkpointer.py)
- [llmfoundry/models/llm_embed/modeling_llm_embed.py](llmfoundry/models/llm_embed/modeling_llm_embed.py)
- [llmfoundry/optim/scheduler.py](llmfoundry/optim/scheduler.py)
- [llmfoundry/utils/checkpoint_conversion_helpers.py](llmfoundry/utils/checkpoint_conversion_helpers.py)
- [scripts/inference/convert_composer_mpt_to_ft.py](scripts/inference/convert_composer_mpt_to_ft.py)
- [scripts/inference/convert_composer_to_hf.py](scripts/inference/convert_composer_to_hf.py)
- [tests/a_scripts/inference/test_convert_composer_to_hf.py](tests/a_scripts/inference/test_convert_composer_to_hf.py)
- [tests/models/llm_embed/test_llm_embedding.py](tests/models/llm_embed/test_llm_embedding.py)
- [tests/optim/test_scheduler.py](tests/optim/test_scheduler.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Overview

This page documents the model conversion and export utilities in LLM Foundry. These tools bridge the gap between training and deployment by enabling format transformations between Composer, HuggingFace, and specialized inference engines like FasterTransformer. Additionally, it covers integration with MLflow for experiment tracking and model versioning.

Key capabilities include:
1.  **Composer to HuggingFace**: Converting monolithic or sharded checkpoints into standard HF format.
2.  **MPT to FasterTransformer**: Exporting MPT architectures for high-performance C++ based inference.
3.  **MLflow Integration**: Automated logging and registration of models during training.
4.  **In-training Export**: Using callbacks to save HF-compatible checkpoints periodically.

## Supported Conversion Paths

| Source Format | Destination Format | Code Entity | Use Case |
| :--- | :--- | :--- | :--- |
| Composer Checkpoint | HuggingFace (HF) | `write_huggingface_pretrained_from_composer_checkpoint` | Standard deployment and HF Hub sharing |
| Composer (MPT) | FasterTransformer (FT) | `write_ft_checkpoint_from_composer_checkpoint` | High-throughput production inference |
| Training State | MLflow Model Registry | `HuggingFaceCheckpointer` | Lifecycle management and Databricks integration |

## Composer to HuggingFace Conversion

The script `convert_composer_to_hf.py` is the primary entry point for transforming a `.pt` Composer checkpoint into a directory containing `config.json`, `pytorch_model.bin`, and tokenizer files.

### Data Flow and Implementation
The conversion process involves extracting specific metadata stored within the Composer state dictionary under the `integrations` key.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Composer Checkpoint"]
        Output["HF Directory"]
    end

    subgraph "Code Entity Space"
        SD["composer_state_dict"]
        GetFile["composer.utils.get_file"]
        SafeLoad["composer.utils.safe_torch_load"]
        GetConfig["get_hf_config_from_composer_state_dict"]
        GetTok["get_hf_tokenizer_from_composer_state_dict"]
        EditHF["edit_files_for_hf_compatibility"]
    end

    Input -- "Path/URI" --> GetFile
    GetFile --> SD
    SD --> SafeLoad
    SafeLoad -- "Extract 'state'" --> GetConfig
    SafeLoad -- "Extract 'integrations'" --> GetTok
    GetConfig -- "Save" --> Output
    GetTok -- "Save" --> Output
    EditHF -- "Post-process MPT" --> Output
```
Sources: [scripts/inference/convert_composer_to_hf.py:28-152](), [llmfoundry/utils/checkpoint_conversion_helpers.py:46-117]()

### Key Functions
- `write_huggingface_pretrained_from_composer_checkpoint`: Downloads the checkpoint, loads it into CPU RAM, extracts weights, and maps them to the HF-expected `pytorch_model.bin` format [scripts/inference/convert_composer_to_hf.py:28-152]().
- `get_hf_tokenizer_from_composer_state_dict`: Reconstructs tokenizer files (JSON, TXT, or SentencePiece `.model`) from serialized content stored in the checkpoint [llmfoundry/utils/checkpoint_conversion_helpers.py:46-117]().

### Usage Example
```bash
python scripts/inference/convert_composer_to_hf.py \
  --composer_path s3://my-bucket/checkpoints/ep1.pt \
  --hf_output_path ./hf_model \
  --output_precision bf16 \
  --trust_remote_code
```
Sources: [scripts/inference/convert_composer_to_hf.py:155-182]()

## MLflow Integration and Callbacks

For automated export during training, LLM Foundry provides the `HuggingFaceCheckpointer`. This callback ensures that every time a checkpoint is saved, a corresponding HF-formatted model is logged to MLflow.

### HuggingFaceCheckpointer
This class manages the lifecycle of model artifacts during training. It handles:
- **Sharded Models**: Collecting weights from FSDP-sharded ranks using `get_model_state_dict` [llmfoundry/callbacks/hf_checkpointer.py:34-37]().
- **Process Isolation**: Logging models to MLflow via a separate `SpawnProcess` to avoid blocking training ranks [llmfoundry/callbacks/hf_checkpointer.py:134-149]().
- **License Handling**: Automatically fetching and attaching license files from the HF Hub if a `pretrained_model_name` is provided [llmfoundry/callbacks/hf_checkpointer.py:87-131]().

### Implementation Diagram
```mermaid
sequenceDiagram
    participant T as Trainer (Rank 0)
    participant C as HuggingFaceCheckpointer
    participant P as SpawnProcess
    participant M as MLflow Server

    T->>C: Event.BATCH_CHECKPOINT
    C->>C: get_model_state_dict()
    C->>C: tempfile.TemporaryDirectory()
    C->>P: start(_log_model_with_multi_process)
    Note over P: Removes duplicate tokenizers
    P->>M: mlflow.transformers.log_model()
    P-->>C: Process Exit
```
Sources: [llmfoundry/callbacks/hf_checkpointer.py:70-149](), [llmfoundry/callbacks/hf_checkpointer.py:341-410]()

## MPT to FasterTransformer Conversion

For deployment in high-performance environments, MPT models can be converted to the FasterTransformer (FT) format. This involves splitting weights for tensor parallelism and generating a `config.ini` file.

### Conversion Logic
- **Weight Remapping**: MPT layers (e.g., `norm_1`, `attn.Wqkv`) are mapped to FT-specific naming conventions (e.g., `input_layernorm`, `attention.query_key_value`) [llmfoundry/utils/checkpoint_conversion_helpers.py:313-407]().
- **Tensor Parallelism**: Weights are split across `infer_gpu_num` files. For example, the `Wqkv` weight is split along the output dimension to support multi-GPU inference [llmfoundry/utils/checkpoint_conversion_helpers.py:164-250]().
- **Zero Bias Injection**: Since MPT models often omit biases, the converter injects zero-filled bias tensors to satisfy FT's architectural requirements [llmfoundry/utils/checkpoint_conversion_helpers.py:138-162]().

### Configuration Export
The `save_ft_config` function translates `MPTConfig` attributes into a `.ini` format used by the FT C++ runtime [scripts/inference/convert_composer_mpt_to_ft.py:23-68]().

| FT Key | MPT Source |
| :--- | :--- |
| `head_num` | `composer_config['n_heads']` |
| `inter_size` | `d_model * mlp_ratio` |
| `use_attention_linear_bias` | `composer_config['alibi']` |

Sources: [scripts/inference/convert_composer_mpt_to_ft.py:32-61](), [llmfoundry/utils/checkpoint_conversion_helpers.py:313-407]()

## Special Architecture Handling

### Contrastive Embedding Models
Models like `ContrastiveModel` (used for vector embeddings) require specific handling during export as they wrap a base transformer [llmfoundry/models/llm_embed/modeling_llm_embed.py:80-102](). When converting these, the underlying `model` attribute is typically extracted to ensure the resulting HF checkpoint contains the transformer backbone rather than the contrastive wrapper [llmfoundry/models/llm_embed/modeling_llm_embed.py:147-160]().

### MPT Compatibility
When exporting MPT models to HuggingFace, the `edit_files_for_hf_compatibility` utility is called. This function modifies the generated `config.json` to include `auto_map` entries, allowing the models to be loaded via `AutoModel.from_pretrained` without requiring LLM Foundry to be installed on the inference server [scripts/inference/convert_composer_to_hf.py:24-25](), [llmfoundry/utils/huggingface_hub_utils.py:48-49]().

Sources: [llmfoundry/models/llm_embed/modeling_llm_embed.py:147-163](), [scripts/inference/convert_composer_to_hf.py:24-25]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [mcli/mcli-1b-eval.yaml](mcli/mcli-1b-eval.yaml)
- [mcli/mcli-1b-max-seq-len-8k.yaml](mcli/mcli-1b-max-seq-len-8k.yaml)
- [mcli/mcli-1b.yaml](mcli/mcli-1b.yaml)
- [mcli/mcli-benchmark-mpt.yaml](mcli/mcli-benchmark-mpt.yaml)
- [mcli/mcli-convert-composer-to-hf.yaml](mcli/mcli-convert-composer-to-hf.yaml)
- [mcli/mcli-hf-eval.yaml](mcli/mcli-hf-eval.yaml)
- [mcli/mcli-hf-generate.yaml](mcli/mcli-hf-generate.yaml)
- [mcli/mcli-llama3-70b-instruct-finetune.yaml](mcli/mcli-llama3-70b-instruct-finetune.yaml)
- [mcli/mcli-openai-eval.yaml](mcli/mcli-openai-eval.yaml)
- [mcli/mcli-pretokenize-oci-upload.yaml](mcli/mcli-pretokenize-oci-upload.yaml)

</details>



## Purpose and Scope

This page provides an overview of deployment options and infrastructure for running LLM Foundry workloads. It covers Docker images, MCLI (MosaicML Cloud) workflows, and the CI/CD pipeline. For detailed information about specific workflows, see:
- [MCLI Workflows](#6.1) — Using MosaicML Cloud (MCLI) YAML configurations for training, evaluation, and inference at scale
- [Docker Images and CI/CD](#6.2) — Understanding the Docker image structure, available variants, and the CI/CD pipeline for testing and releases
- [MosaicML Platform Integration](#6.3) — Integrating with MosaicML platform features including logging, model registry, and analytics

For training configuration details, see [Training Configuration and Workflows](#4.1). For model conversion and export, see [Model Conversion and Export](#5.4).

## Deployment Options Overview

LLM Foundry supports three primary deployment approaches:

| Deployment Method | Use Case | Infrastructure Required |
|------------------|----------|------------------------|
| **MCLI Workflows** | Production training/eval at scale | MosaicML Cloud access |
| **Docker Containers** | Standardized environments, local or cloud | Docker runtime, GPU support |
| **Direct Installation** | Development and experimentation | Python environment, manual dependency management |

The recommended approach is using Docker containers with MCLI for production workloads, as this provides consistent environments and seamless cloud orchestration.

**Sources:** [setup.py:1-171]()

## Docker Image Architecture

```mermaid
graph TB
    subgraph "Base Images"
        PyTorchBase["mosaicml/pytorch:2.7.0_cu128<br/>-python3.12-ubuntu22.04"]
    end
    
    subgraph "LLM Foundry Dockerfile"
        DF["Dockerfile"]
        Install["pip install ./llm-foundry[DEP_GROUPS]"]
        Uninstall["Optional: pip uninstall llm-foundry"]
    end
    
    subgraph "LLM Foundry Images"
        FoundryStandard["mosaicml/llm-foundry:2.7.0_cu128-latest<br/>Dependencies: [all]"]
    end
    
    PyTorchBase --> DF
    DF --> Install
    Install --> Uninstall
    Uninstall --> FoundryStandard
```

**Docker Image Variants**

The `mosaicml/llm-foundry` images extend base PyTorch images with LLM Foundry dependencies installed. The build process uses arguments like `DEP_GROUPS` to specify which extras to include [Dockerfile:8]().

| Image | PyTorch | CUDA | Purpose |
|-------|---------|------|---------|
| `mosaicml/llm-foundry:2.7.0_cu128-latest` | 2.7.0 | 12.8 | Default production/CI image [mcli/mcli-1b.yaml:24]() |

**Important:** The `mosaicml/llm-foundry` images are often built to cache dependencies. In many MCLI workflows, the actual source code is re-installed from a specific git branch via the `integrations` block [mcli/mcli-1b.yaml:1-7]().

**Sources:** [Dockerfile:1-27](), [mcli/mcli-1b.yaml:24]()

## MCLI YAML Configuration Structure

```mermaid
graph TB
    subgraph "MCLI YAML File Structure"
        TopLevel["Top-Level Fields"]
        
        Name["name: run-identifier"]
        Image["image: mosaicml/llm-foundry:tag"]
        Compute["compute:<br/>gpus, gpu_type, cluster"]
        
        Integrations["integrations:<br/>- git_repo<br/>- pip_packages"]
        Command["command: |<br/>shell commands to execute"]
        Parameters["parameters:<br/>injected as /mnt/config/parameters.yaml"]
    end
    
    subgraph "Code Entity Mapping"
        GitRepo["git_repo: mosaicml/llm-foundry"]
        TrainScript["train/train.py"]
        EvalScript["eval/eval.py"]
        DataPrep["data_prep/convert_dataset_hf.py"]
    end
    
    TopLevel --> Name
    TopLevel --> Image
    TopLevel --> Compute
    TopLevel --> Integrations
    TopLevel --> Command
    TopLevel --> Parameters
    
    Integrations --> GitRepo
    Command --> TrainScript
    Command --> EvalScript
    Command --> DataPrep
```

**Common MCLI Configuration Pattern**

All MCLI YAML files follow a consistent structure where `parameters` are injected as a file at `/mnt/config/parameters.yaml` [mcli/mcli-hf-eval.yaml:21-22]().

```yaml
# Unique run identifier
name: my-run-name

# Docker image to use
image: mosaicml/llm-foundry:2.7.0_cu128-latest

# Compute resources
compute:
  gpus: 8

# Code and dependencies
integrations:
- integration_type: git_repo
  git_repo: mosaicml/llm-foundry
  git_branch: v0.21.0
  pip_install: .[gpu]

# Commands to execute
command: |
  cd llm-foundry/scripts
  composer train/train.py /mnt/config/parameters.yaml
```

**Sources:** [mcli/mcli-1b.yaml:1-38](), [mcli/mcli-hf-eval.yaml:1-56]()

## Workload Types and MCLI Templates

### Training and Data Preparation

Training workloads often combine data conversion and model training in a single command block.

```bash
# Data conversion command pattern
python data_prep/convert_dataset_hf.py \
  --dataset allenai/c4 --data_subset en \
  --out_root ./my-copy-c4 --splits train_small val_small \
  --concat_tokens 2048 --tokenizer EleutherAI/gpt-neox-20b

# Training command pattern
composer train/train.py /mnt/config/parameters.yaml
```

**Sources:** [mcli/mcli-1b-max-seq-len-8k.yaml:13-19](), [mcli/mcli-1b.yaml:13-23]()

### Evaluation Workloads

Evaluation workloads support three model sources:
1. **HuggingFace Hub models**: Using `meta-llama/Meta-Llama-3-8B` [mcli/mcli-hf-eval.yaml:31]().
2. **Composer checkpoints**: Using custom MPT architectures [mcli/mcli-1b-eval.yaml:29]().
3. **OpenAI API models**: Using `openai_chat` or `openai_causal_lm` [mcli/mcli-openai-eval.yaml:30-39]().

All evaluation configs use the `eval/eval.py` script [mcli/mcli-hf-eval.yaml:11]().

**Sources:** [mcli/mcli-hf-eval.yaml:1-56](), [mcli/mcli-1b-eval.yaml:1-60](), [mcli/mcli-openai-eval.yaml:1-47]()

### Inference and Conversion Workloads

```mermaid
graph LR
    subgraph "Inference Scripts"
        Convert["convert_composer_to_hf.py"]
        Generate["hf_generate.py"]
        Bench["benchmarking/benchmark.py"]
    end
    
    subgraph "MCLI YAMLs"
        MCLI_Conv["mcli-convert-composer-to-hf.yaml"]
        MCLI_Gen["mcli-hf-generate.yaml"]
        MCLI_Bench["mcli-benchmark-mpt.yaml"]
    end
    
    MCLI_Conv --> Convert
    MCLI_Gen --> Generate
    MCLI_Bench --> Bench
```

- **Conversion**: Converts Composer `.pt` checkpoints to HuggingFace format [mcli/mcli-convert-composer-to-hf.yaml:11-14]().
- **Generation**: Runs inference on HF-formatted models, supporting cloud storage (S3/OCI) downloads [mcli/mcli-hf-generate.yaml:12-36]().
- **Benchmarking**: Measures latency and throughput for MPT models [mcli/mcli-benchmark-mpt.yaml:21]().

**Sources:** [mcli/mcli-convert-composer-to-hf.yaml:1-25](), [mcli/mcli-hf-generate.yaml:1-47](), [mcli/mcli-benchmark-mpt.yaml:1-22]()

## Compute Resource Configuration

**GPU Requirements by Workload:**

| Workload | GPUs | Example MCLI Config |
|----------|------|----------|
| MPT-1B training | 8 | `mcli-1b.yaml` [mcli/mcli-1b.yaml:28]() |
| Llama-3-8B eval | 8 | `mcli-hf-eval.yaml` [mcli/mcli-hf-eval.yaml:15]() |
| Llama-3.1-70B finetune | 16 | `mcli-llama3-70b-instruct-finetune.yaml` [mcli/mcli-llama3-70b-instruct-finetune.yaml:18]() |
| Pre-tokenization | 8 | `mcli-pretokenize-oci-upload.yaml` [mcli/mcli-pretokenize-oci-upload.yaml:4]() |

**MCLI Compute Configuration:**

```yaml
compute:
  gpus: 8                    # Number of GPUs [mcli/mcli-1b.yaml:28]
  gpu_type: a100_80gb       # Optional: GPU type [mcli/mcli-1b.yaml:32]
```

**Sources:** [mcli/mcli-1b.yaml:28-32](), [mcli/mcli-llama3-70b-instruct-finetune.yaml:18-21]()

---

# Page: MCLI Workflows

# MCLI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcli/mcli-1b-eval.yaml](mcli/mcli-1b-eval.yaml)
- [mcli/mcli-1b-max-seq-len-8k.yaml](mcli/mcli-1b-max-seq-len-8k.yaml)
- [mcli/mcli-1b.yaml](mcli/mcli-1b.yaml)
- [mcli/mcli-benchmark-mpt.yaml](mcli/mcli-benchmark-mpt.yaml)
- [mcli/mcli-convert-composer-to-hf.yaml](mcli/mcli-convert-composer-to-hf.yaml)
- [mcli/mcli-hf-eval.yaml](mcli/mcli-hf-eval.yaml)
- [mcli/mcli-hf-generate.yaml](mcli/mcli-hf-generate.yaml)
- [mcli/mcli-llama3-70b-instruct-finetune.yaml](mcli/mcli-llama3-70b-instruct-finetune.yaml)
- [mcli/mcli-llama3-finetune.yaml](mcli/mcli-llama3-finetune.yaml)
- [mcli/mcli-openai-eval.yaml](mcli/mcli-openai-eval.yaml)
- [mcli/mcli-pretokenize-oci-upload.yaml](mcli/mcli-pretokenize-oci-upload.yaml)
- [scripts/train/benchmarking/README.md](scripts/train/benchmarking/README.md)
- [scripts/train/benchmarking/collect_results.py](scripts/train/benchmarking/collect_results.py)
- [scripts/train/benchmarking/submit_benchmarks.py](scripts/train/benchmarking/submit_benchmarks.py)
- [scripts/train/benchmarking/sweep.py](scripts/train/benchmarking/sweep.py)
- [scripts/train/benchmarking/sweep.sh](scripts/train/benchmarking/sweep.sh)

</details>



## Purpose and Scope

This document describes how to use MosaicML Cloud (MCLI) YAML configurations to orchestrate training, evaluation, inference, and data preparation workflows in LLM Foundry. MCLI provides a declarative interface for running distributed workloads on cloud infrastructure with managed GPU clusters.

For information about the training system itself, see [Training Configuration and Workflows](#4.1). For details on Docker images used in MCLI workflows, see [6.2 Docker Images and CI/CD](). For broader platform integration features, see [6.3 MosaicML Platform Integration]().

---

## MCLI Workflow Architecture

MCLI workflows execute LLM Foundry scripts in containerized environments with integrated git repositories, managed compute resources, and parameter injection. The system handles distributed training orchestration, checkpoint management, and logging infrastructure.

### MCLI Workflow Execution Flow

```mermaid
graph TB
    subgraph "MCLI Configuration"
        YAMLFile["MCLI YAML File<br/>(e.g., mcli-1b.yaml)"]
        IntegrationsBlock["integrations:<br/>- git_repo<br/>- pip_packages"]
        ComputeBlock["compute:<br/>gpus, gpu_type, cluster"]
        CommandBlock["command:<br/>Shell script to execute"]
        ParametersBlock["parameters:<br/>Injected to /mnt/config/parameters.yaml"]
        ImageSpec["image:<br/>mosaicml/llm-foundry:version"]
    end
    
    subgraph "MCLI Platform"
        JobScheduler["Job Scheduler"]
        ClusterManager["Cluster Manager"]
        ContainerRuntime["Container Runtime"]
    end
    
    subgraph "Execution Environment"
        DockerContainer["Docker Container<br/>llm-foundry:2.7.0_cu128-latest"]
        GitRepo["Cloned Git Repo<br/>llm-foundry"]
        ParamFile["Parameter File<br/>/mnt/config/parameters.yaml"]
        EnvVars["Environment Variables<br/>RUN_NAME, HF_TOKEN, etc"]
    end
    
    subgraph "Workload Execution"
        DataPrep["Data Preparation<br/>convert_dataset_hf.py"]
        Training["Training<br/>composer train/train.py"]
        Evaluation["Evaluation<br/>composer eval/eval.py"]
        Inference["Inference<br/>hf_generate.py, convert_composer_to_hf.py"]
    end
    
    subgraph "Output Artifacts"
        Checkpoints["Checkpoints<br/>Local or S3/OCI"]
        Metrics["Metrics & Logs<br/>Console, W&B, MLflow"]
        GeneratedText["Generated Text<br/>Inference outputs"]
    end
    
    YAMLFile --> JobScheduler
    IntegrationsBlock --> JobScheduler
    ComputeBlock --> ClusterManager
    CommandBlock --> JobScheduler
    ParametersBlock --> JobScheduler
    ImageSpec --> JobScheduler
    
    JobScheduler --> ContainerRuntime
    ClusterManager --> ContainerRuntime
    
    ContainerRuntime --> DockerContainer
    DockerContainer --> GitRepo
    DockerContainer --> ParamFile
    DockerContainer --> EnvVars
    
    GitRepo --> DataPrep
    GitRepo --> Training
    GitRepo --> Evaluation
    GitRepo --> Inference
    
    ParamFile --> Training
    ParamFile --> Evaluation
    EnvVars --> Training
    
    DataPrep --> Training
    Training --> Checkpoints
    Training --> Metrics
    Evaluation --> Metrics
    Inference --> GeneratedText
```

Sources: [mcli/mcli-1b.yaml:1-38](), [mcli/mcli-hf-eval.yaml:1-56](), [mcli/mcli-hf-generate.yaml:1-47]()

---

## MCLI YAML Structure

All MCLI workflows follow a standard YAML structure with five main sections:

### Core Components

| Component | Purpose | Required |
|-----------|---------|----------|
| `integrations` | Specifies git repositories and pip packages to install | Yes |
| `command` | Shell commands to execute in the container | Yes |
| `image` | Docker image to use for the job | Yes |
| `name` or `run_name` | Job identifier for tracking | Yes |
| `compute` | GPU and cluster configuration | Yes |
| `parameters` | YAML config injected to `/mnt/config/parameters.yaml` | Optional |

```mermaid
graph LR
    subgraph "MCLI YAML Structure"
        Root["MCLI YAML"]
        Integrations["integrations:<br/>Array of integration configs"]
        Command["command:<br/>Multi-line shell script"]
        Image["image:<br/>Docker image tag"]
        Name["name/run_name:<br/>Job identifier"]
        Compute["compute:<br/>Resource specifications"]
        Parameters["parameters:<br/>Training/eval config"]
    end
    
    subgraph "Integration Types"
        GitRepo["git_repo:<br/>- git_repo: mosaicml/llm-foundry<br/>- git_branch: v0.21.0<br/>- pip_install: .[gpu]<br/>- ssh_clone: false"]
        PipPkg["pip_packages:<br/>- packages:<br/>  - oci-cli==3.23.2"]
    end
    
    subgraph "Compute Specifications"
        GPUs["gpus: 8"]
        GPUType["gpu_type: a100_80gb"]
        Cluster["cluster: my-cluster"]
    end
    
    subgraph "Command Execution"
        CDDir["cd llm-foundry/scripts"]
        DataPrepCmd["python data_prep/convert_dataset_hf.py"]
        TrainCmd["composer train/train.py <config>"]
        EvalCmd["composer eval/eval.py <config>"]
    end
    
    Root --> Integrations
    Root --> Command
    Root --> Image
    Root --> Name
    Root --> Compute
    Root --> Parameters
    
    Integrations --> GitRepo
    Integrations --> PipPkg
    
    Compute --> GPUs
    Compute --> GPUType
    Compute --> Cluster
    
    Command --> CDDir
    CDDir --> DataPrepCmd
    CDDir --> TrainCmd
    CDDir --> EvalCmd
```

Sources: [mcli/mcli-1b.yaml:1-37](), [mcli/mcli-hf-eval.yaml:1-21](), [mcli/mcli-pretokenize-oci-upload.yaml:1-37]()

### Integration Configuration

The `integrations` section specifies dependencies and code to install:

**Git Repository Integration**
```yaml
integrations:
- integration_type: git_repo
  git_repo: mosaicml/llm-foundry
  git_branch: v0.21.0       # Branch name
  # git_commit: abc123      # OR commit hash
  pip_install: .[gpu]       # Install with GPU dependencies
  ssh_clone: false          # Set true for private repos
```

**Pip Packages Integration**
```yaml
integrations:
- integration_type: pip_packages
  packages:
  - oci-cli==3.23.2
  - awscli
```

Sources: [mcli/mcli-1b.yaml:1-7](), [mcli/mcli-pretokenize-oci-upload.yaml:10-20]()

### Compute Configuration

The `compute` section defines GPU resources:

| Field | Description | Example |
|-------|-------------|---------|
| `gpus` or `gpu_num` | Number of GPUs to allocate | `8`, `16` |
| `gpu_type` | GPU model to request | `a100_80gb`, `h100_80gb` |
| `cluster` | Target cluster name | `my-cluster` |

```yaml
compute:
  gpus: 8
  gpu_type: a100_80gb
  cluster: production-cluster
```

Sources: [mcli/mcli-1b.yaml:27-32](), [mcli/mcli-llama3-70b-instruct-finetune.yaml:16-21](), [mcli/mcli-hf-eval.yaml:15-17]()

### Parameter Injection

The `parameters` section is injected as `/mnt/config/parameters.yaml`, allowing runtime configuration without modifying training scripts:

```yaml
parameters:
  max_seq_len: 8192
  global_seed: 17
  
  model:
    name: mpt_causal_lm
    d_model: 2048
    n_heads: 16
    # ... full model config
  
  train_loader:
    name: text
    dataset:
      local: ./my-copy-c4
      # ... dataloader config
```

Scripts access this via: `composer train/train.py /mnt/config/parameters.yaml` [mcli/mcli-1b-max-seq-len-8k.yaml:19]()

Sources: [mcli/mcli-1b-max-seq-len-8k.yaml:30-150](), [mcli/mcli-hf-eval.yaml:22-56]()

---

## Training Workflows

Training workflows execute `scripts/train/train.py` with Composer for distributed training.

### Training Workflow Types

```mermaid
graph TB
    subgraph "Pretraining Workflows"
        Pretrain1B["mcli-1b.yaml<br/>MPT-1B Pretraining<br/>8 GPUs, 2048 seq len"]
        Pretrain8K["mcli-1b-max-seq-len-8k.yaml<br/>MPT-1B 8K Context<br/>8 GPUs, 8192 seq len"]
        
        Pretrain1B --> DataConvert1["convert_dataset_hf.py<br/>C4 dataset, concat_tokens=2048"]
        Pretrain8K --> DataConvert2["convert_dataset_hf.py<br/>C4 dataset, concat_tokens=8192"]
        
        DataConvert1 --> TrainScript1["composer train/train.py<br/>train/yamls/pretrain/mpt-1b.yaml"]
        DataConvert2 --> TrainScript2["composer train/train.py<br/>/mnt/config/parameters.yaml"]
    end
    
    subgraph "Finetuning Workflows"
        FinetuneLlama["mcli-llama3-70b-instruct-finetune.yaml<br/>LLaMA 3.1 70B Finetuning<br/>16 GPUs, 4096 seq len"]
        
        FinetuneLlama --> TrainScript3["composer train/train.py<br/>/mnt/config/parameters.yaml<br/>hf_causal_lm + finetuning loader"]
    end
    
    subgraph "Training Configuration Sources"
        InlineYAML["Inline YAML<br/>train/yamls/pretrain/mpt-1b.yaml"]
        InjectedParams["Injected Parameters<br/>/mnt/config/parameters.yaml"]
        CLIOverrides["CLI Overrides<br/>train_loader.dataset.split=train_small"]
    end
    
    TrainScript1 --> InlineYAML
    TrainScript1 --> CLIOverrides
    TrainScript2 --> InjectedParams
    TrainScript3 --> InjectedParams
```

Sources: [mcli/mcli-1b.yaml:1-37](), [mcli/mcli-1b-max-seq-len-8k.yaml:1-150](), [mcli/mcli-llama3-70b-instruct-finetune.yaml:1-161]()

### MPT-1B Pretraining Workflow

The simplest training workflow combines data preparation and training:

**Command Structure** [mcli/mcli-1b.yaml:13-23]()
```bash
cd llm-foundry/scripts
python data_prep/convert_dataset_hf.py \
  --dataset allenai/c4 --data_subset en \
  --out_root ./my-copy-c4 --splits train_small val_small \
  --concat_tokens 2048 --tokenizer EleutherAI/gpt-neox-20b \
  --eos_text '<|endoftext|>'
composer train/train.py train/yamls/pretrain/mpt-1b.yaml \
  train_loader.dataset.split=train_small \
  eval_loader.dataset.split=val_small \
  max_duration=100ba \
  eval_interval=0
```

Sources: [mcli/mcli-1b.yaml:1-37]()

### Extended Context Training Workflow

For longer sequence lengths, full parameter injection is used to customize `max_seq_len` and attention implementations:

**Model Configuration** [mcli/mcli-1b-max-seq-len-8k.yaml:41-52]()
```yaml
parameters:
  max_seq_len: 8192
  
  model:
    name: mpt_causal_lm
    init_device: meta
    d_model: 2048
    n_heads: 16
    n_layers: 24
    expansion_ratio: 4
    max_seq_len: ${max_seq_len}
    vocab_size: 50368
    attn_config:
      attn_impl: flash
```

**FSDP Configuration** [mcli/mcli-1b-max-seq-len-8k.yaml:119-126]()
```yaml
  fsdp_config:
    sharding_strategy: FULL_SHARD
    mixed_precision: PURE
    activation_checkpointing: false
    activation_checkpointing_reentrant: false
    activation_cpu_offload: false
    limit_all_gathers: true
```

Sources: [mcli/mcli-1b-max-seq-len-8k.yaml:1-150]()

### LLaMA 3.1 70B Finetuning Workflow

Large model finetuning requires high-compute clusters and sharded checkpointing:

**Compute Requirements** [mcli/mcli-llama3-70b-instruct-finetune.yaml:16-21]()
```yaml
compute:
  gpus: 16  # Minimum for 70B model
  gpu_type: h100_80gb
```

**FSDP for Large Models** [mcli/mcli-llama3-70b-instruct-finetune.yaml:126-133]()
```yaml
  fsdp_config:
    state_dict_type: sharded  # Sharded checkpoints prevent GPU OOM
    sharding_strategy: FULL_SHARD
    mixed_precision: PURE
    activation_checkpointing: true
    activation_checkpointing_reentrant: false
    activation_cpu_offload: false
    limit_all_gathers: true
```

Sources: [mcli/mcli-llama3-70b-instruct-finetune.yaml:1-161]()

---

## Evaluation Workflows

Evaluation workflows execute `scripts/eval/eval.py` for model assessment using in-context learning (ICL) tasks.

### Evaluation Workflow Types

```mermaid
graph TB
    subgraph "Evaluation Targets"
        MPTEval["mcli-1b-eval.yaml<br/>MPT Model Evaluation<br/>Load from checkpoint"]
        HFEval["mcli-hf-eval.yaml<br/>HuggingFace Model Evaluation<br/>Load from HF Hub"]
        OpenAIEval["mcli-openai-eval.yaml<br/>OpenAI Model Evaluation<br/>API-based models"]
    end
    
    subgraph "Evaluation Configuration"
        MPTModel["models:<br/>- model_name: mpt1b<br/>  model: mpt_causal_lm<br/>  load_path: /path/to/checkpoint"]
        HFModel["models:<br/>- model_name: meta-llama/Meta-Llama-3-8B<br/>  model: hf_causal_lm<br/>  use_auth_token: true"]
        OpenAIModel["models:<br/>- model_name: openai/gpt-3.5-turbo<br/>  model: openai_chat<br/>  version: gpt-3.5-turbo"]
    end
    
    subgraph "Evaluation Tasks"
        ICLTasks["icl_tasks:<br/>eval/yamls/tasks_v0.3.yaml"]
        EvalGauntlet["eval_gauntlet:<br/>eval/yamls/eval_gauntlet_v0.3.yaml"]
    end
    
    subgraph "Execution"
        EvalScript["composer eval/eval.py<br/>/mnt/config/parameters.yaml"]
    end
    
    MPTEval --> MPTModel
    HFEval --> HFModel
    OpenAIEval --> OpenAIModel
    
    MPTModel --> EvalScript
    HFModel --> EvalScript
    OpenAIModel --> EvalScript
    
    EvalScript --> ICLTasks
    EvalScript --> EvalGauntlet
```

Sources: [mcli/mcli-1b-eval.yaml:1-60](), [mcli/mcli-hf-eval.yaml:1-56](), [mcli/mcli-openai-eval.yaml:1-47]()

### HuggingFace and OpenAI Evaluation

Evaluating models directly from HuggingFace Hub or via API:

**HF Model Setup** [mcli/mcli-hf-eval.yaml:29-45]()
```yaml
parameters:
  models:
  -
    model_name: meta-llama/Meta-Llama-3-8B
    model:
      name: hf_causal_lm
      pretrained_model_name_or_path: meta-llama/Meta-Llama-3-8B
      init_device: mixed
      pretrained: true
      use_auth_token: true
```

**OpenAI Model Setup** [mcli/mcli-openai-eval.yaml:26-45]()
```yaml
parameters:
  models:
  -
    model_name: openai/gpt-3.5-turbo
    model:
      name: openai_chat
      version: gpt-3.5-turbo
```

Sources: [mcli/mcli-hf-eval.yaml:1-56](), [mcli/mcli-openai-eval.yaml:1-47]()

---

## Inference and Generation Workflows

### HuggingFace Model Generation

The `mcli-hf-generate.yaml` workflow downloads a HuggingFace model and generates text:

**Command Structure** [mcli/mcli-hf-generate.yaml:9-36]()
```bash
cd llm-foundry/scripts/inference
# Optional: Download model from S3/OCI
python hf_generate.py \
  --name_or_path local_hf_folder \
  --temperature 1.0 \
  --top_p 0.95 \
  --top_k 50 \
  --seed 1 \
  --max_new_tokens 256 \
  --prompts "MosaicML is known for"
```

Sources: [mcli/mcli-hf-generate.yaml:1-47]()

### Model Benchmarking

The `mcli-benchmark-mpt.yaml` workflow runs performance benchmarks:

**Command Structure** [mcli/mcli-benchmark-mpt.yaml:18-21]()
```bash
cd llm-foundry/scripts/inference/benchmarking
python benchmark.py yamls/1b.yaml
```

Training benchmarks are also supported via `submit_benchmarks.py` to calculate Model FLOPs Utilization (MFU) and Hardware FLOPs Utilization (HFU) [scripts/train/benchmarking/README.md:26-56]().

Sources: [mcli/mcli-benchmark-mpt.yaml:1-22](), [scripts/train/benchmarking/README.md:1-60]()

---

## Model Conversion Workflows

### Composer to HuggingFace Conversion

The `mcli-convert-composer-to-hf.yaml` workflow converts checkpoints:

**Command Structure** [mcli/mcli-convert-composer-to-hf.yaml:9-14]()
```bash
cd llm-foundry/scripts/inference
python convert_composer_to_hf.py \
  --composer_path s3://bucket/folder/checkpoint-path.pt \
  --hf_output_path s3://bucket/folder/hf/ \
  --output_precision bf16
```

Sources: [mcli/mcli-convert-composer-to-hf.yaml:1-25]()

---

## Data Preparation Workflows

### Pre-tokenization and Upload

The `mcli-pretokenize-oci-upload.yaml` workflow tokenizes data and uploads to OCI Object Storage:

**Command Structure** [mcli/mcli-pretokenize-oci-upload.yaml:22-36]()
```bash
cd llm-foundry/scripts/data_prep/
python convert_dataset_hf.py \
  --dataset allenai/c4 --data_subset en \
  --out_root ./my-copy-c4 \
  --splits val_small val train_small train \
  --concat_tokens 2048 --tokenizer EleutherAI/gpt-neox-20b
  
oci os object bulk-upload \
  -bn YOUR_BUCKET_HERE --region BUCKET_REGION \
  --object-prefix c4/base/pretok-neox-2k/ \
  --src-dir my-copy-c4/
```

Sources: [mcli/mcli-pretokenize-oci-upload.yaml:1-37]()

---

## Workflow Lifecycle Management

```mermaid
graph TB
    subgraph "Job Submission"
        LocalYAML["Local MCLI YAML"]
        MCLICLI["mcli run -f workflow.yaml"]
        JobID["Job ID: abc-123"]
    end
    
    subgraph "Job Execution"
        Pending["Status: PENDING<br/>Waiting for resources"]
        Running["Status: RUNNING<br/>Container executing"]
        Success["Status: SUCCEEDED<br/>Job completed"]
        Failed["Status: FAILED<br/>Error occurred"]
    end
    
    subgraph "Monitoring"
        MCLILogs["mcli logs <job-id>"]
        MCLIStatus["mcli status <job-id>"]
        MCLIDescribe["mcli describe <job-id>"]
    end
    
    subgraph "Artifact Management"
        Checkpoints["Checkpoints<br/>S3/OCI paths"]
        Logs["Logs<br/>Console output"]
        Metrics["Metrics<br/>W&B, MLflow"]
    end
    
    LocalYAML --> MCLICLI
    MCLICLI --> JobID
    JobID --> Pending
    Pending --> Running
    Running --> Success
    Running --> Failed
    
    JobID --> MCLILogs
    JobID --> MCLIStatus
    JobID --> MCLIDescribe
    
    Success --> Checkpoints
    Success --> Logs
    Success --> Metrics
    Failed --> Logs
```

Sources: [mcli/mcli-1b.yaml:1-37](), [mcli/mcli-hf-eval.yaml:1-56]()

---

## Environment Variables and Secrets

MCLI automatically injects environment variables for job context:

| Variable | Description | Example |
|----------|-------------|---------|
| `RUN_NAME` | Unique run identifier with suffix | `mpt-1b-gpus-8-abc123` |
| `HF_TOKEN` | HuggingFace authentication token | Set via MCLI secrets |
| `HF_HUB_ENABLE_HF_TRANSFER` | Enable fast HF transfers | `1` [mcli/mcli-llama3-70b-instruct-finetune.yaml:11]() |

Sources: [mcli/mcli-llama3-70b-instruct-finetune.yaml:9-12](), [mcli/mcli-hf-eval.yaml:13-14]()

---

## Storage Integration Patterns

### Checkpoint Storage Patterns

**S3 Storage** [mcli/mcli-1b-max-seq-len-8k.yaml:141-149]()
```yaml
# Save to S3
save_folder: s3://my-bucket/my-folder/{run_name}/checkpoints
save_interval: 2000ba
save_num_checkpoints_to_keep: 1

# Load from S3
load_path: s3://my-bucket/my-folder/gpt-1b/checkpoints/latest-rank{rank}.pt
```

Sources: [mcli/mcli-1b-max-seq-len-8k.yaml:36-149]()

---

## Docker Image Specification

All workflows use versioned LLM Foundry Docker images:

**Standard Image** [mcli/mcli-1b.yaml:24]()
```yaml
image: mosaicml/llm-foundry:2.7.0_cu128-latest
```

Sources: [mcli/mcli-1b.yaml:24](), [mcli/mcli-hf-eval.yaml:19]()

---

## Workflow Configuration Best Practices

### Resource Allocation and Memory Optimization

**FSDP for Memory** [mcli/mcli-llama3-70b-instruct-finetune.yaml:126-133]()
```yaml
fsdp_config:
  state_dict_type: sharded  # Required for large model checkpointing
  activation_checkpointing: true
  mixed_precision: PURE
```

**Distributed Training Timeouts** [mcli/mcli-hf-eval.yaml:23]()
```yaml
parameters:
  dist_timeout: 6000  # Seconds to wait for distributed initialization
```

Sources: [mcli/mcli-hf-eval.yaml:23](), [mcli/mcli-llama3-70b-instruct-finetune.yaml:34-35](), [mcli/mcli-llama3-70b-instruct-finetune.yaml:126-133]()

### Logging and Monitoring

**Standard Callbacks** [mcli/mcli-1b-max-seq-len-8k.yaml:132-137]()
```yaml
callbacks:
  speed_monitor:
    window_size: 10
  lr_monitor: {}
  memory_monitor: {}
  runtime_estimator: {}
```

Sources: [mcli/mcli-1b-max-seq-len-8k.yaml:128-139]()

---

# Page: Docker Images and CI/CD

# Docker Images and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/---bug-report.md](.github/ISSUE_TEMPLATE/---bug-report.md)
- [.github/ISSUE_TEMPLATE/---feature-request.md](.github/ISSUE_TEMPLATE/---feature-request.md)
- [.github/ISSUE_TEMPLATE/---model-questions.md](.github/ISSUE_TEMPLATE/---model-questions.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [llmfoundry/callbacks/fdiff_callback.py](llmfoundry/callbacks/fdiff_callback.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the Docker image architecture and the continuous integration and deployment (CI/CD) infrastructure for LLM Foundry. The system is designed to provide pre-configured environments for training and evaluation while ensuring code quality through automated testing across CPU and multi-GPU configurations.

## Docker Image Architecture

LLM Foundry provides Docker images built on top of MosaicML's PyTorch base images. The images include all dependencies but offer flexibility in how the `llm-foundry` package itself is managed during the build process.

### Dockerfile Implementation

The `Dockerfile` uses multi-stage build arguments to configure the environment:

- **`BASE_IMAGE`**: Specifies the MosaicML PyTorch base (e.g., CUDA 12.x or CPU) [Dockerfile:4-5]().
- **`BRANCH_NAME`**: Determines which branch of `llm-foundry` to pull for dependency resolution [Dockerfile:7]().
- **`DEP_GROUPS`**: Specifies which optional dependency groups to install from `setup.py` [Dockerfile:8]().
- **`KEEP_FOUNDRY`**: A boolean flag. If `false` (default), the source code is removed after installing dependencies to keep the image slim. If `true`, the source code remains in `/llm-foundry` [Dockerfile:9, 23-26]().

### Image Hierarchy and Build Flow

```mermaid
graph TB
    subgraph "Base Layer (MosaicML PyTorch)"
        BASE["mosaicml/pytorch:2.x.x"]
    end
    
    subgraph "Build Process (Dockerfile)"
        DEP_CHECK["ADD setup.py (Cache Invalidation)"]
        CLONE["git clone -b $BRANCH_NAME"]
        INSTALL["pip install ./llm-foundry$DEP_GROUPS"]
        CLEANUP{"KEEP_FOUNDRY == true?"}
        RM["rm -rf /llm-foundry"]
    end
    
    subgraph "Output Images"
        LATEST["mosaicml/llm-foundry:latest"]
        SHA_TAG["mosaicml/llm-foundry:{SHA}"]
        AWS_TAG["mosaicml/llm-foundry:{SHA}_aws"]
    end
    
    BASE --> DEP_CHECK
    DEP_CHECK --> CLONE
    CLONE --> INSTALL
    INSTALL --> CLEANUP
    CLEANUP -- "No" --> RM
    CLEANUP -- "Yes" --> LATEST
    RM --> LATEST
    LATEST --> SHA_TAG
    LATEST --> AWS_TAG
```

**Sources:** [Dockerfile:4-27]()

## Dependency Management

The project uses `pyproject.toml` for tool configuration and `setup.py` for dependency definitions.

### Build and Linting Configuration
LLM Foundry utilizes several tools to maintain code health:
- **Ruff**: Global linter configured with specific rules like `C4` (comprehensions), `LOG` (logging), and `PERF` (performance) [pyproject.toml:15-33]().
- **Pyright**: Static type checking with strict rules for unused variables and duplicate imports [pyproject.toml:67-101]().
- **Yapf**: Code formatting with specific rules for bracket alignment and multiline dictionary keys [pyproject.toml:132-153]().

### Pre-commit Hooks
The `.pre-commit-config.yaml` file orchestrates these tools locally before commits are finalized:
- **Secret Scanning**: Uses `trufflehog` to prevent credential leaks [ .pre-commit-config.yaml:100-109]().
- **Formatting**: Runs `yapf`, `isort`, and `docformatter` [ .pre-commit-config.yaml:10-31, 75-79]().
- **Static Analysis**: Runs `ruff` and `pyright` [ .pre-commit-config.yaml:4-9, 89-99]().

**Sources:** [pyproject.toml:1-153](), [.pre-commit-config.yaml:1-110]()

## CI/CD Pipeline and Testing

The CI/CD pipeline ensures that changes do not break existing functionality across different hardware targets.

### Testing Framework
Testing is managed via `pytest` and a `Makefile` for standardized execution:
- **CPU Tests**: Run via `make test`, excluding GPU-marked tests [Makefile:10-11]().
- **GPU Tests**: Run via `make test-gpu`, specifically targeting GPU-enabled environments [Makefile:13-14]().
- **Distributed Tests**: Use the `composer.cli.launcher` to run tests across multiple ranks [Makefile:17-21]().

### Test Markers and Logic
Tests are categorized in `pyproject.toml` using markers:
- `gpu`: Requires NVIDIA hardware [pyproject.toml:115-116]().
- `world_size(val)`: For distributed testing validation [pyproject.toml:109-110]().
- `remote`: For tests requiring external data access or credentials [pyproject.toml:113-114]().

### CI/CD Flow and Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Requirement"
        REQ1["Verify Model Convergence"]
        REQ2["Ensure Type Safety"]
        REQ3["Multi-GPU FSDP Validation"]
    end

    subgraph "Code Entity Space (Implementation)"
        PYTEST_CFG["pyproject.toml (tool.pytest.ini_options)"]
        MAKE["Makefile (test-dist-gpu)"]
        DOCKER["Dockerfile (DEP_GROUPS)"]
        FDIFF["FDiffMetrics (callbacks/fdiff_callback.py)"]
    end

    subgraph "Execution Environment"
        ENV_CPU["GitHub Actions (CPU)"]
        ENV_GPU["MosaicML Cloud (GPU Cluster)"]
    end

    REQ1 --> FDIFF
    REQ2 --> PYTEST_CFG
    REQ3 --> MAKE

    FDIFF --> ENV_GPU
    PYTEST_CFG --> ENV_CPU
    MAKE --> ENV_GPU
    DOCKER --> ENV_GPU
```

**Sources:** [Makefile:1-24](), [pyproject.toml:104-130](), [llmfoundry/callbacks/fdiff_callback.py:13-18]()

## Monitoring and Regression

To ensure training stability during CI/CD or manual runs, LLM Foundry includes specific callbacks for monitoring.

### Metric Tracking
The `FDiffMetrics` callback tracks the rate of change for loss and other metrics. This is critical for identifying regressions in model convergence during automated testing.
- **`batch_end`**: Logs the numerical derivative of the training loss (`loss/train/total_fdiff`) [llmfoundry/callbacks/fdiff_callback.py:32-41]().
- **`eval_end`**: Tracks the difference in evaluation metrics across subsequent evaluation phases [llmfoundry/callbacks/fdiff_callback.py:54-73]().

### Issue Reporting
The repository maintains structured templates for maintaining the CI/CD ecosystem:
- **Bug Reports**: Requires environment details via `composer_collect_env` [.github/ISSUE_TEMPLATE/---bug-report.md:12-20]().
- **Feature Requests**: Encourages implementation sketches [.github/ISSUE_TEMPLATE/---feature-request.md:19-21]().

**Sources:** [llmfoundry/callbacks/fdiff_callback.py:1-73](), [.github/ISSUE_TEMPLATE/---bug-report.md:1-37]()

---

# Page: MosaicML Platform Integration

# MosaicML Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/algorithms/__init__.py](llmfoundry/algorithms/__init__.py)
- [llmfoundry/callbacks/hf_checkpointer.py](llmfoundry/callbacks/hf_checkpointer.py)
- [llmfoundry/command_utils/train.py](llmfoundry/command_utils/train.py)
- [llmfoundry/interfaces/__init__.py](llmfoundry/interfaces/__init__.py)
- [llmfoundry/interfaces/callback_with_config.py](llmfoundry/interfaces/callback_with_config.py)
- [llmfoundry/loggers/__init__.py](llmfoundry/loggers/__init__.py)
- [llmfoundry/optim/scheduler.py](llmfoundry/optim/scheduler.py)
- [llmfoundry/utils/__init__.py](llmfoundry/utils/__init__.py)
- [llmfoundry/utils/config_utils.py](llmfoundry/utils/config_utils.py)
- [llmfoundry/utils/mosaicml_logger_utils.py](llmfoundry/utils/mosaicml_logger_utils.py)
- [tests/a_scripts/inference/test_convert_composer_to_hf.py](tests/a_scripts/inference/test_convert_composer_to_hf.py)
- [tests/loggers/test_mosaic_ml_logger.py](tests/loggers/test_mosaic_ml_logger.py)
- [tests/optim/test_scheduler.py](tests/optim/test_scheduler.py)
- [tests/utils/test_mlflow_logging.py](tests/utils/test_mlflow_logging.py)

</details>



This document covers how to use LLM Foundry with the MosaicML Platform (now part of Databricks) for training, evaluating, and deploying large language models. The integration leverages MCLI (MosaicML Command Line Interface) to configure and run LLM Foundry workloads on MosaicML's managed infrastructure, while utilizing specialized loggers and checkpointers to sync with the platform's model registry and analytics.

## Platform Logging and Analytics

LLM Foundry provides deep integration with the MosaicML platform through specialized logging utilities. These utilities automatically detect if a run is executing on the MosaicML platform and enable enhanced telemetry.

### MosaicMLLogger and Telemetry

The `MosaicMLLogger` is the primary interface for sending metrics and metadata to the MosaicML platform. LLM Foundry includes helper functions to initialize and configure this logger based on environment variables.

```mermaid
graph TD
    subgraph "Natural Language Space"
        env["Environment Detection"]
        analytics["Training/Eval Analytics"]
        registry["Model Registry"]
    end

    subgraph "Code Entity Space"
        MMLogger["MosaicMLLogger"]
        InitFunc["maybe_create_mosaicml_logger"]
        TrainAnalytic["log_train_analytics"]
        EvalAnalytic["log_eval_analytics"]
    end

    InitFunc -->|Checks MOSAICML_PLATFORM_ENV_VAR| MMLogger
    TrainAnalytic -->|Sends JSON Metadata| MMLogger
    EvalAnalytic -->|Sends Model Configs| MMLogger
```

- **Detection**: `maybe_create_mosaicml_logger` checks for `MOSAICML_PLATFORM_ENV_VAR` and `MOSAICML_ACCESS_TOKEN_ENV_VAR` to decide whether to instantiate the logger [llmfoundry/utils/mosaicml_logger_utils.py:33-38]().
- **Training Analytics**: `log_train_analytics` captures critical training metadata including tokenizer names, callback lists, and task types (e.g., `PRETRAIN` vs `CONTINUED_PRETRAIN`) [llmfoundry/utils/mosaicml_logger_utils.py:84-128]().
- **Evaluation Analytics**: `log_eval_analytics` tracks model configurations and whether the Eval Gauntlet or ICL tasks were configured [llmfoundry/utils/mosaicml_logger_utils.py:50-81]().

Sources: [llmfoundry/utils/mosaicml_logger_utils.py:33-161](), [llmfoundry/command_utils/train.py:31-34]()

## MLflow Integration

As part of the Databricks ecosystem, LLM Foundry integrates heavily with MLflow for experiment tracking and model management.

### Dataset Tracking
LLM Foundry can automatically log dataset URIs to MLflow. It parses various data sources including Hugging Face datasets, Delta tables, and Unity Catalog (UC) volumes [llmfoundry/utils/config_utils.py:560-610]().

| Source Type | Configuration Key | MLflow Source Class |
| :--- | :--- | :--- |
| Hugging Face | `hf_name` | `HuggingFaceDatasetSource` |
| Delta Table | `source_dataset_train` | `DeltaDatasetSource` |
| UC Volume | `source_dataset_train` (dbfs path) | `UCVolumeDatasetSource` |
| HTTP/S | `remote` | `HTTPDatasetSource` |

Sources: [llmfoundry/utils/config_utils.py:560-645](), [tests/utils/test_mlflow_logging.py:23-75]()

### HuggingFaceCheckpointer
The `HuggingFaceCheckpointer` is a specialized callback that saves models in the Hugging Face format and can automatically register them to the MLflow Model Registry [llmfoundry/callbacks/hf_checkpointer.py:62-143]().

Key features include:
- **Multi-process Logging**: Uses a child process to log models to MLflow, preventing blocking of the main training loop [llmfoundry/callbacks/hf_checkpointer.py:134-149]().
- **License Management**: Automatically fetches and attaches model licenses from the Hugging Face Hub if a `pretrained_model_name` is provided [llmfoundry/callbacks/hf_checkpointer.py:87-131]().
- **Cleanup**: Patches the MLflow save process to remove duplicate tokenizer files, optimizing storage [llmfoundry/callbacks/hf_checkpointer.py:164-185]().

Sources: [llmfoundry/callbacks/hf_checkpointer.py:62-194]()

## MCLI Configuration Structure

MCLI uses YAML configuration files to define how LLM Foundry workloads run on the MosaicML Platform. These files specify the compute resources, container environment, code dependencies, and commands to execute.

```mermaid
graph TD
    subgraph "MCLI Configuration Components"
        config["MCLI YAML Config"]
        
        subgraph "Integrations Section"
            git["Git Repository"]
            pip["PIP Packages"]
        end
        
        subgraph "Execution Environment"
            image["Docker Image"]
            command["Command Block"]
            params["Parameters Section"]
        end
        
        subgraph "Resources"
            compute["Compute Section"]
            storage["Storage Integration"]
        end
    end
    
    config --> git
    config --> pip
    config --> image
    config --> command
    config --> params
    config --> compute
    
    git --> |"Clones repo"| llmf["LLM Foundry Code"]
    command --> |"Executes"| llmf
    params --> |"Configures"| llmf
```

Sources: [llmfoundry/command_utils/train.py:49-57](), [llmfoundry/utils/config_utils.py:98-203]()

### Basic Structure of MCLI YAML Files

Every MCLI configuration includes these core components:

```yaml
# 1. Name of the run
name: example-run-name

# 2. Docker image to use
image: mosaicml/llm-foundry:2.6.0_cu124-latest

# 3. Compute resources
compute:
  gpus: 8  # Number of GPUs

# 4. Code integrations
integrations:
- integration_type: git_repo
  git_repo: mosaicml/llm-foundry
  pip_install: .[gpu]

# 5. Command to execute
command: |
  cd llm-foundry/scripts
  composer train/train.py /mnt/config/parameters.yaml

# 6. Parameters (mapped to TrainConfig dataclass)
parameters:
  model:
    name: mpt_causal_lm
  # ... other TrainConfig fields
```

Sources: [llmfoundry/utils/config_utils.py:98-203](), [llmfoundry/command_utils/train.py:68-158]()

## Common Workflows

### Training Workflow

Training models on the MosaicML Platform involves using `train.py`, which validates the configuration against the `TrainConfig` dataclass [llmfoundry/command_utils/train.py:68-70]().

```mermaid
flowchart LR
    subgraph "Training Workflow"
        config["MCLI Config"]
        
        subgraph "Logic"
            Builder["build_composer_model"]
            Dist["initialize_dist_with_barrier"]
            Analytics["log_train_analytics"]
        end
        
        subgraph "Output"
            MMLog["MosaicMLLogger"]
            HFCheck["HuggingFaceCheckpointer"]
        end
    end
    
    config --> Builder
    Builder --> Dist
    Dist --> Analytics
    Analytics --> MMLog
    train.py --> HFCheck
```

The training script automatically logs the number of parameters (total, active, and trainable) to the platform loggers [llmfoundry/command_utils/train.py:159-178]().

Sources: [llmfoundry/command_utils/train.py:159-190](), [llmfoundry/utils/mosaicml_logger_utils.py:84-95]()

### Evaluation Workflow

The evaluation workflow uses `eval.py` and supports assessing models across ICL tasks and the Eval Gauntlet. When running on the platform, `log_eval_analytics` is called to record which benchmarks were executed [llmfoundry/utils/mosaicml_logger_utils.py:50-56]().

Sources: [llmfoundry/utils/mosaicml_logger_utils.py:50-81](), [llmfoundry/utils/config_utils.py:52-95]()

### Model Conversion

LLM Foundry provides scripts to convert between Composer checkpoints and Hugging Face formats. This is often used as a final step in a platform pipeline to prepare a model for deployment via the MLflow Model Registry [tests/a_scripts/inference/test_convert_composer_to_hf.py:48-48]().

Sources: [tests/a_scripts/inference/test_convert_composer_to_hf.py:48-68](), [llmfoundry/callbacks/hf_checkpointer.py:48-50]()

## Advanced Configuration

### FSDP and Platform Performance

For large-scale training on the platform, LLM Foundry uses FSDP. The `TrainConfig` handles complex FSDP settings like `activation_checkpointing` and `sharding_strategy` [llmfoundry/utils/config_utils.py:128-130](). The training script includes specific warnings and overrides for performance features like Transformer Engine (`te`) when used with FSDP [llmfoundry/command_utils/train.py:107-129]().

Sources: [llmfoundry/command_utils/train.py:107-137](), [llmfoundry/utils/config_utils.py:128-130]()

### Experimental Schedulers
The platform supports specialized learning rate schedules like `InverseSquareRootWithWarmupScheduler`, which is designed for continual learning where `max_duration` might change across platform runs [llmfoundry/optim/scheduler.py:40-80]().

Sources: [llmfoundry/optim/scheduler.py:40-105](), [tests/optim/test_scheduler.py:10-50]()

---

# Page: Development and Utilities

# Development and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [llmfoundry/callbacks/fdiff_callback.py](llmfoundry/callbacks/fdiff_callback.py)
- [llmfoundry/command_utils/data_prep/convert_delta_to_json.py](llmfoundry/command_utils/data_prep/convert_delta_to_json.py)
- [llmfoundry/utils/exceptions.py](llmfoundry/utils/exceptions.py)
- [llmfoundry/utils/logging_utils.py](llmfoundry/utils/logging_utils.py)
- [pyproject.toml](pyproject.toml)
- [tests/a_scripts/data_prep/test_convert_delta_to_json.py](tests/a_scripts/data_prep/test_convert_delta_to_json.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/__init__.py](tests/fixtures/__init__.py)
- [tests/fixtures/autouse.py](tests/fixtures/autouse.py)
- [tests/utils/test_exceptions.py](tests/utils/test_exceptions.py)

</details>



This page provides a high-level overview of the development resources, utility functions, and infrastructure that support LLM Foundry. These tools ensure code quality, simplify data processing, and provide a robust framework for handling errors in distributed training environments.

## Development Tools and Testing

LLM Foundry maintains high code quality through a rigorous suite of automated tools and a comprehensive testing framework. The project uses `pre-commit` to orchestrate various linters and formatters, ensuring that all contributions adhere to the project's standards.

### Tooling Overview
The development environment is configured via `pyproject.toml` and `.pre-commit-config.yaml` to include:
*   **Linting & Formatting**: `ruff` for fast linting [pyproject.toml:15-33](), `yapf` for code formatting [pyproject.toml:132-172](), and `isort` for import organization [pyproject.toml:7-13]().
*   **Type Checking**: `pyright` is used to enforce static type safety across the library [pyproject.toml:67-101]().
*   **Security**: `trufflehog` scans the filesystem for accidentally committed secrets [.pre-commit-config.yaml:100-109]().

### Testing Framework
The testing suite is built on `pytest` and supports diverse execution environments, including single-GPU and multi-GPU distributed settings.
*   **Markers**: Tests are categorized using markers such as `gpu`, `distributed`, and `world_size(val)` to control execution [pyproject.toml:108-117]().
*   **Fixtures**: Global fixtures manage distributed process group initialization [tests/fixtures/autouse.py:26-30]() and GPU memory cleanup [tests/fixtures/autouse.py:33-39]().
*   **Reproducibility**: The framework enforces deterministic mode and consistent seeding across tests [tests/conftest.py:16-17](), [tests/fixtures/autouse.py:52-54]().

For details on setting up your environment and running tests, see **[Development Tools and Testing (#7.1)]**.

## Error Handling and Exception System

LLM Foundry implements a structured exception hierarchy designed for clear error attribution in complex training pipelines. This system distinguishes between user configuration issues, network failures, and internal system errors.

### Exception Architecture
The core of the system is `BaseContextualError`, which allows exceptions to be pickled for propagation across multiple processes in distributed training [llmfoundry/utils/exceptions.py:48-79]().

```mermaid
graph TD
    subgraph "Exception Space"
        Base["BaseContextualError"]
        User["UserError"]
        Net["NetworkError"]
        Int["InternalError"]
    end

    subgraph "Code Entities"
        BaseClass["llmfoundry.utils.exceptions.BaseContextualError"]
        UserClass["llmfoundry.utils.exceptions.UserError"]
        NetClass["llmfoundry.utils.exceptions.NetworkError"]
        IntClass["llmfoundry.utils.exceptions.InternalError"]
    end

    BaseClass -.-> Base
    UserClass -.-> User
    NetClass -.-> Net
    IntClass -.-> Int

    Base --> User
    Base --> Net
    Base --> Int
```
*Sources: [llmfoundry/utils/exceptions.py:48-122]()*

### Attribution and Context
Errors are attributed to specific locations (e.g., `TrainDataloader` or `EvalDataloader`) and assigned an `error_attribution` type [llmfoundry/utils/exceptions.py:41-45](). This metadata helps developers quickly identify whether a crash was due to a malformed dataset (`UserError`) or a connection drop to a cloud provider (`NetworkError`).

For a full list of custom exceptions and debugging strategies, see **[Error Handling and Exception System (#7.2)]**.

## Utility Modules

Beyond development and error handling, the library includes several utility modules that support core workflows:

| Utility Category | Primary Function | Key Code Entities |
| :--- | :--- | :--- |
| **Data Prep** | Converting Delta Tables to JSONL | `fetch_DT`, `run_query` [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:25-30]() |
| **Logging** | Filtering noisy logs and MosaicML integration | `SpecificWarningFilter`, `get_mosaicml_logger` [llmfoundry/utils/logging_utils.py:18-42]() |
| **Callbacks** | Monitoring training health | `FDiffMetrics` [llmfoundry/callbacks/fdiff_callback.py:13-73]() |

### Data Conversion Workflow
The `convert_delta_to_json` utility provides a bridge between Databricks infrastructure and the local training environment, supporting both `dbconnect` and `dbsql` methods to extract data efficiently [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:25-30]().

```mermaid
sequenceDiagram
    participant User as CLI/Script
    participant DT as Delta Table
    participant Conv as convert_delta_to_json.py
    participant Local as Local JSONL

    User->>Conv: fetch_DT(delta_table_name, ...)
    Conv->>DT: run_query(SELECT *)
    DT-->>Conv: Data Chunks
    Conv->>Conv: iterative_combine_jsons()
    Conv->>Local: Final Dataset
```
*Sources: [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:201-240](), [tests/a_scripts/data_prep/test_convert_delta_to_json.py:152-162]()*

Sources: [llmfoundry/utils/exceptions.py:1-122](), [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:1-240](), [pyproject.toml:1-129](), [llmfoundry/callbacks/fdiff_callback.py:1-73]().

---

# Page: Development Tools and Testing

# Development Tools and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [llmfoundry/callbacks/fdiff_callback.py](llmfoundry/callbacks/fdiff_callback.py)
- [llmfoundry/cli/__init__.py](llmfoundry/cli/__init__.py)
- [llmfoundry/cli/cli.py](llmfoundry/cli/cli.py)
- [llmfoundry/cli/registry_cli.py](llmfoundry/cli/registry_cli.py)
- [llmfoundry/utils/warnings.py](llmfoundry/utils/warnings.py)
- [pyproject.toml](pyproject.toml)
- [tests/a_scripts/data_prep/test_convert_dataset_hf.py](tests/a_scripts/data_prep/test_convert_dataset_hf.py)
- [tests/a_scripts/eval/test_eval.py](tests/a_scripts/eval/test_eval.py)
- [tests/a_scripts/eval/test_eval_inputs.py](tests/a_scripts/eval/test_eval_inputs.py)
- [tests/a_scripts/train/test_train.py](tests/a_scripts/train/test_train.py)
- [tests/a_scripts/train/test_train_inputs.py](tests/a_scripts/train/test_train_inputs.py)
- [tests/assets/text_data.jsonl](tests/assets/text_data.jsonl)
- [tests/callbacks/test_callbacks.py](tests/callbacks/test_callbacks.py)
- [tests/cli/test_registry_cli.py](tests/cli/test_registry_cli.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/data_utils.py](tests/data_utils.py)
- [tests/fixtures/__init__.py](tests/fixtures/__init__.py)
- [tests/fixtures/autouse.py](tests/fixtures/autouse.py)

</details>



This document covers the development tooling ecosystem and testing infrastructure for LLM Foundry. It describes the pre-commit hooks, linting and formatting tools, type checking, testing framework, and CI/CD workflows used to maintain code quality. For information about error handling and the exception system, see [Error Handling and Exception System](#7.2). For CI/CD infrastructure and Docker images, see [Docker Images and CI/CD](#6.2).

## Overview

LLM Foundry uses a comprehensive suite of automated tools to maintain code quality:

- **Pre-commit hooks** that run locally before each commit.
- **Linting and formatting** tools (`ruff`, `yapf`, `isort`, `pycln`) to enforce code style.
- **Type checking** with `pyright` for static analysis.
- **Testing framework** using `pytest` with GPU and distributed support.
- **Makefile** for standardized test execution.

All tool configurations are centralized in [pyproject.toml:1-533]() and [.pre-commit-config.yaml:1-110]().

## Pre-Commit Hooks System

The pre-commit framework automatically runs quality checks before commits. Hooks are configured in [.pre-commit-config.yaml:1-110]() and execute in the following order:

```mermaid
flowchart TD
    Commit["git commit"]
    Ruff["ruff<br/>[id: ruff]"]
    Yapf["yapf<br/>[id: yapf]"]
    Pycln["pycln<br/>[id: pycln]"]
    Isort["isort<br/>[id: isort]"]
    PreCommit["pre-commit-hooks<br/>[check-ast, check-json, etc.]"]
    License["insert-license<br/>[.pre-commit/FILE_HEADER]"]
    Docformatter["docformatter<br/>[id: docformatter]"]
    Yamllint["yamllint<br/>[id: yamllint]"]
    Pyright["pyright<br/>[id: pyright]"]
    Trufflehog["trufflehog<br/>[secret scan]"]
    Success["Commit Allowed"]
    Fail["Commit Blocked"]
    
    Commit --> Ruff
    Ruff --> Yapf
    Yapf --> Pycln
    Pycln --> Isort
    Isort --> PreCommit
    PreCommit --> License
    License --> Docformatter
    Docformatter --> Yamllint
    Yamllint --> Pyright
    Pyright --> Trufflehog
    
    Trufflehog -->|All Pass| Success
    Trufflehog -->|Any Fail| Fail
    
    Ruff -.->|--fix| Commit
    Yapf -.->|-i| Commit
    Pycln -.->|--all| Commit
    Isort -.->|Fixes| Commit
```

**Sources:** [.pre-commit-config.yaml:1-110]()

### Installing Pre-Commit Hooks

Install the hooks using `pre-commit install`. The hooks will then run automatically on `git commit`. To run manually on all files: `pre-commit run --all-files`.

**Key Hooks:**

| Hook | Purpose | Auto-fix |
|------|---------|----------|
| `ruff` | Fast Python linter (replaces flake8, pylint, etc.) | Yes [args: --fix] |
| `yapf` | Google-style code formatter | Yes [args: -i] |
| `pycln` | Remove unused imports | Yes [args: --all] |
| `isort` | Sort and organize imports | Yes |
| `pyright` | Static type checker (local node entry) | No |
| `trufflehog` | Scan for secrets/credentials | No |
| `insert-license` | Enforce MosaicML license headers | Yes |

**Sources:** [.pre-commit-config.yaml:4-110]()

## Code Quality Tools

### Ruff Linter

Ruff is configured in [pyproject.toml:14-53](). It targets Python 3.9 and excludes specific directories like `build` and `docs`.

**Selected Rule Groups:**
- `C4`: Comprehension checks.
- `LOG`: Logging best practices.
- `PERF`: Performance anti-patterns.
- `PLE`: Pylint errors.
- `D`: pydocstyle (using `google` convention [pyproject.toml:52]()).
- `UP006`: Modern type annotations.

**Sources:** [pyproject.toml:14-53]()

### Type Checking with Pyright

Pyright configuration in [pyproject.toml:66-102]() defines strictness levels for static analysis.

**Strict Checks (Error Level):**
- `reportUnusedVariable`: Error [pyproject.toml:78]()
- `reportUnusedImport`: Error [pyproject.toml:75]()
- `reportDuplicateImport`: Error [pyproject.toml:79]()
- `reportUndefinedVariable`: Error [pyproject.toml:83]()
- `reportMissingParameterType`: Error [pyproject.toml:92]()

**Sources:** [pyproject.toml:66-102]()

## Testing Framework

### Pytest Configuration

Testing is powered by `pytest` with custom markers and configurations defined in [pyproject.toml:103-129]().

```mermaid
graph LR
    subgraph "Pytest Setup"
        Config["pyproject.toml<br/>[tool.pytest.ini_options]"]
        Markers["Markers"]
        Filters["Warning Filters"]
        
        Config --> Markers
        Config --> Filters
        
        Markers --> M1["gpu<br/>Requires GPU"]
        Markers --> M2["world_size(val)<br/>Distributed testing"]
        Markers --> M3["remote<br/>Remote data source"]
        Markers --> M4["daily<br/>Daily regression"]
        
        Filters --> F1["ignore:ExtraArgumentWarning"]
        Filters --> F2["ignore:NoDistributedWarning"]
        Filters --> F3["ignore:No optimizer:UserWarning"]
    end
```

**Sources:** [pyproject.toml:103-129]()

### Makefile and Execution

The `Makefile` provides standardized commands for running tests across different environments:

| Command | Action | Implementation |
|---------|--------|----------------|
| `make test` | Run CPU tests | `pytest -m 'not gpu'` [Makefile:10-11]() |
| `make test-gpu` | Run GPU tests | `pytest -m gpu` [Makefile:13-14]() |
| `make test-dist` | Run distributed CPU tests | `composer.cli.launcher -n $(WORLD_SIZE)` [Makefile:17-18]() |
| `make test-dist-gpu`| Run distributed GPU tests | `composer.cli.launcher -n $(WORLD_SIZE) -m gpu` [Makefile:20-21]() |

**Sources:** [Makefile:1-24]()

### Data and Model Utilities for Testing

LLM Foundry provides utilities to generate "tiny" datasets for rapid testing:
- `make_tiny_ft_dataset`: Creates small JSONL datasets for fine-tuning tests [tests/data_utils.py:23-96]().
- `make_tiny_conversation_ft_dataset`: Creates chat-formatted datasets [tests/data_utils.py:98-204]().
- `create_c4_dataset_xxsmall`: Generates a minimal C4 dataset [tests/a_scripts/train/test_train.py:40]().

**Sources:** [tests/data_utils.py:23-204](), [tests/a_scripts/train/test_train.py:40]()

### Functional Test Examples

The codebase includes comprehensive tests for core scripts:
- **Training**: `test_train_gauntlet` verifies the evaluation gauntlet during training [tests/a_scripts/train/test_train.py:34-120]().
- **Evaluation**: `test_icl_eval` checks In-Context Learning (ICL) metrics [tests/a_scripts/eval/test_eval.py:70-84]().
- **Input Validation**: `TestTrainingYAMLInputs` ensures that mandatory YAML keys (e.g., `train_loader`, `model`, `optimizer`) are present [tests/a_scripts/train/test_train_inputs.py:47-91]().

**Sources:** [tests/a_scripts/train/test_train.py:34-120](), [tests/a_scripts/eval/test_eval.py:70-84](), [tests/a_scripts/train/test_train_inputs.py:47-91]()

## Experimental Features and Warnings

LLM Foundry uses a structured warning system for experimental or deprecated features [llmfoundry/utils/warnings.py:1-98]():

- `VersionedDeprecationWarning`: Includes the version when a feature will be removed [llmfoundry/utils/warnings.py:15-38]().
- `ExperimentalWarning`: Marks features that may change in future versions [llmfoundry/utils/warnings.py:41-51]().
- `@experimental_function` and `@experimental_class`: Decorators to automatically issue warnings upon usage [llmfoundry/utils/warnings.py:58-98]().

**Sources:** [llmfoundry/utils/warnings.py:1-98]()

---

# Page: Error Handling and Exception System

# Error Handling and Exception System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/command_utils/data_prep/convert_delta_to_json.py](llmfoundry/command_utils/data_prep/convert_delta_to_json.py)
- [llmfoundry/utils/__init__.py](llmfoundry/utils/__init__.py)
- [llmfoundry/utils/exceptions.py](llmfoundry/utils/exceptions.py)
- [llmfoundry/utils/logging_utils.py](llmfoundry/utils/logging_utils.py)
- [llmfoundry/utils/mosaicml_logger_utils.py](llmfoundry/utils/mosaicml_logger_utils.py)
- [llmfoundry/utils/warnings.py](llmfoundry/utils/warnings.py)
- [tests/a_scripts/data_prep/test_convert_delta_to_json.py](tests/a_scripts/data_prep/test_convert_delta_to_json.py)
- [tests/callbacks/test_callbacks.py](tests/callbacks/test_callbacks.py)
- [tests/utils/test_exceptions.py](tests/utils/test_exceptions.py)

</details>



This page documents LLM Foundry's structured exception system that provides contextual error handling throughout the codebase. The system categorizes errors by attribution (user error, network error, or internal error) and ensures exceptions can be properly serialized across multiprocessing boundaries in distributed training.

For information about training callbacks that monitor and respond to errors, see [Callbacks and Monitoring](#4.3). For data pipeline validation, see [Data Preparation and Conversion](#2.1).

## Overview

LLM Foundry implements a hierarchical exception system built on `BaseContextualError` that adds structured metadata to Python exceptions. This system serves several purposes:

- **Error Attribution**: Categorizes failures as user errors, network issues, or internal bugs [llmfoundry/utils/exceptions.py:42-43]().
- **Multiprocessing Safety**: Enables exception propagation across process boundaries via custom pickling [llmfoundry/utils/exceptions.py:64-79]().
- **Rich Context**: Preserves detailed error context for debugging distributed training issues [llmfoundry/utils/exceptions.py:54-62]().
- **User Guidance**: Translates low-level errors into actionable messages [llmfoundry/utils/exceptions.py:128-131]().

The exception system is particularly important for:
- Databricks Delta table integration where low-level Spark/gRPC errors need translation [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:22-34]().
- Distributed training where exceptions must cross process boundaries [llmfoundry/utils/exceptions.py:69-70]().
- Chat data validation where structured error messages help users fix formatting issues [llmfoundry/utils/exceptions.py:195-207]().

Sources: [llmfoundry/utils/exceptions.py:1-123](), [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:22-34]()

## Exception Hierarchy

### Base Classes

```mermaid
graph TB
    BaseContextualError["BaseContextualError<br/>location: FailureLocation<br/>error_attribution: FailureAttribution<br/>serializable_attributes: list"]
    
    UserError["UserError<br/>error_attribution = 'UserError'"]
    NetworkError["NetworkError<br/>error_attribution = 'NetworkError'"]
    InternalError["InternalError<br/>error_attribution = 'InternalError'"]
    
    BaseContextualError --> UserError
    BaseContextualError --> NetworkError
    BaseContextualError --> InternalError
    
    FailureLocation["FailureLocation (Literal)<br/>'TrainDataloader'<br/>'EvalDataloader'"]
    FailureAttribution["FailureAttribution (Literal)<br/>'UserError'<br/>'NetworkError'<br/>'InternalError'"]
    
    BaseContextualError -.- FailureLocation
    BaseContextualError -.- FailureAttribution
```

**Base Exception Components**

`BaseContextualError` is the root exception class that adds contextual metadata to standard Python exceptions [llmfoundry/utils/exceptions.py:48-62]():

| Attribute | Type | Purpose |
|-----------|------|---------|
| `location` | `Optional[FailureLocation]` | Identifies where the error occurred (e.g., `TrainDataloader`, `EvalDataloader`) [llmfoundry/utils/exceptions.py:51]() |
| `error_attribution` | `Optional[FailureAttribution]` | Categorizes the root cause (`UserError`, `NetworkError`, `InternalError`) [llmfoundry/utils/exceptions.py:52]() |
| `serializable_attributes` | `list` | Tracks which attributes need pickling for multiprocessing [llmfoundry/utils/exceptions.py:56]() |
| `error` | `str` | The error message [llmfoundry/utils/exceptions.py:55]() |

The three attribution categories serve different purposes:

- **UserError**: Configuration mistakes, invalid inputs, or data format issues that users can fix [llmfoundry/utils/exceptions.py:82-85]().
- **NetworkError**: Connectivity problems, timeouts, or service unavailability requiring retry logic [llmfoundry/utils/exceptions.py:96-99]().
- **InternalError**: System bugs, unexpected states, or infrastructure failures needing investigation [llmfoundry/utils/exceptions.py:110-113]().

Sources: [llmfoundry/utils/exceptions.py:41-122]()

### Pickling Support

The `__reduce__` method enables exceptions to be pickled and unpickled correctly across process boundaries by capturing custom constructor arguments [llmfoundry/utils/exceptions.py:64-79]():

```python
def __reduce__(self):
    if self.__class__ == BaseContextualError:
        raise NotImplementedError(
            'BaseContextualError is a base class and cannot be pickled.',
        )
    tuple_of_args = tuple([
        getattr(self, key) for key in self.serializable_attributes
    ])
    return (self.__class__, tuple_of_args)
```

This is critical for distributed training where worker processes need to propagate exceptions back to the main process. Base classes (`UserError`, `NetworkError`, `InternalError`) are prevented from being pickled directly to enforce concrete subclass usage [llmfoundry/utils/exceptions.py:88-91]().

Sources: [llmfoundry/utils/exceptions.py:64-79](), [llmfoundry/utils/exceptions.py:87-93](), [tests/utils/test_exceptions.py:94-122]()

## Exception Categories by Subsystem

### Data Pipeline Exceptions

**Dataset Validation Errors**

```mermaid
graph TB
    UserError["UserError"]
    
    NotEnoughDatasetSamplesError["NotEnoughDatasetSamplesError<br/>dataset_name, split<br/>dataloader_batch_size, world_size"]
    MisconfiguredHfDatasetError["MisconfiguredHfDatasetError<br/>dataset_name, split"]
    DatasetTooSmallError["DatasetTooSmallError<br/>reason"]
    MissingHuggingFaceURLSplitError["MissingHuggingFaceURLSplitError"]
    
    UserError --> NotEnoughDatasetSamplesError
    UserError --> MisconfiguredHfDatasetError
    UserError --> DatasetTooSmallError
    UserError --> MissingHuggingFaceURLSplitError
```

| Exception | Parameters | Purpose |
|-----------|-----------|---------|
| `NotEnoughDatasetSamplesError` | `dataset_name`, `split`, `world_size`, `minimum_dataset_size` | Raised when the dataset is smaller than the total batch size across GPUs [llmfoundry/utils/exceptions.py:134-162]() |
| `MissingHuggingFaceURLSplitError` | None | Thrown when a URL is used for HF dataset without specifying a split [llmfoundry/utils/exceptions.py:125-132]() |
| `InputFolderMissingDataError` | None | Raised when the input folder for data prep is empty [llmfoundry/utils/exceptions.py:27]() |
| `OutputFolderNotEmptyError` | None | Raised when attempting to write to a non-empty output directory [llmfoundry/utils/exceptions.py:28]() |

Sources: [llmfoundry/utils/exceptions.py:125-163](), [llmfoundry/utils/exceptions.py:27-35]()

### Chat and Conversation Exceptions

Chat data validation raises detailed exceptions to help users fix formatting issues [llmfoundry/utils/exceptions.py:182-207]():

```mermaid
graph TB
    UserError["UserError"]
    
    UnknownExampleTypeError["UnknownExampleTypeError<br/>example_keys"]
    NotEnoughChatDataError["NotEnoughChatDataError<br/>Must have >= 2 messages"]
    ConsecutiveRepeatedChatRolesError["ConsecutiveRepeatedChatRolesError<br/>repeated_role"]
    InvalidLastChatMessageRoleError["InvalidLastChatMessageRoleError<br/>last_role, expected_roles"]
    IncorrectMessageKeyQuantityError["IncorrectMessageKeyQuantityError<br/>keys"]
    InvalidRoleError["InvalidRoleError<br/>role, valid_roles"]
    InvalidContentTypeError["InvalidContentTypeError<br/>content_type"]
    
    UserError --> UnknownExampleTypeError
    UserError --> NotEnoughChatDataError
    UserError --> ConsecutiveRepeatedChatRolesError
    UserError --> InvalidLastChatMessageRoleError
    UserError --> IncorrectMessageKeyQuantityError
    UserError --> InvalidRoleError
    UserError --> InvalidContentTypeError
```

**Prompt-Response Validation**

These exceptions reference the allowed keys defined at module level:
- `ALLOWED_RESPONSE_KEYS = {'response', 'completion'}` [llmfoundry/utils/exceptions.py:37]()
- `ALLOWED_PROMPT_KEYS = {'prompt'}` [llmfoundry/utils/exceptions.py:38]()
- `ALLOWED_MESSAGES_KEYS = {'messages'}` [llmfoundry/utils/exceptions.py:39]()

| Exception | Purpose |
|-----------|---------|
| `InvalidPromptTypeError` | Prompt is not a string [llmfoundry/utils/exceptions.py:19]() |
| `InvalidResponseTypeError` | Response is not a string [llmfoundry/utils/exceptions.py:20]() |
| `InvalidPromptResponseKeysError` | Missing "prompt" or "response" keys [llmfoundry/utils/exceptions.py:21]() |
| `UnknownExampleTypeError` | Keys in dataset don't match any supported format [llmfoundry/utils/exceptions.py:182-192]() |

Sources: [llmfoundry/utils/exceptions.py:37-39](), [llmfoundry/utils/exceptions.py:165-207]()

### Databricks Integration Exceptions

The Delta table conversion system translates low-level Spark and gRPC errors into user-friendly exceptions [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:22-34]():

```mermaid
graph TB
    subgraph "Low-Level Errors"
        AnalysisException["pyspark.errors.AnalysisException"]
        ServerOperationError["databricks.sql.exc.ServerOperationError"]
        GrpcError["grpc.RpcError"]
        SparkConnectGrpcException["pyspark.errors.exceptions.connect.SparkConnectGrpcException"]
    end
    
    subgraph "LLM Foundry Exceptions"
        UserError["UserError"]
        NetworkError["NetworkError"]
        
        InsufficientPermissionsError["InsufficientPermissionsError"]
        UCNotEnabledError["UCNotEnabledError"]
        MalformedUCTableError["MalformedUCTableError"]
        DeltaTableNotFoundError["DeltaTableNotFoundError"]
        ClusterDoesNotExistError["ClusterDoesNotExistError"]
        ClusterInvalidAccessMode["ClusterInvalidAccessMode"]
        FaultyDataPrepCluster["FaultyDataPrepCluster"]
        StoragePermissionError["StoragePermissionError"]
        FailedToCreateSQLConnectionError["FailedToCreateSQLConnectionError"]
        FailedToConnectToDatabricksError["FailedToConnectToDatabricksError"]
        TableDownloadError["TableDownloadError"]
        
        UserError --> InsufficientPermissionsError
        UserError --> UCNotEnabledError
        UserError --> MalformedUCTableError
        UserError --> DeltaTableNotFoundError
        UserError --> ClusterDoesNotExistError
        UserError --> ClusterInvalidAccessMode
        UserError --> FaultyDataPrepCluster
        UserError --> StoragePermissionError
        UserError --> TableDownloadError
        
        NetworkError --> FailedToCreateSQLConnectionError
        NetworkError --> FailedToConnectToDatabricksError
    end
    
    AnalysisException -.translates to.-> InsufficientPermissionsError
    AnalysisException -.translates to.-> UCNotEnabledError
    AnalysisException -.translates to.-> MalformedUCTableError
    AnalysisException -.translates to.-> DeltaTableNotFoundError
    ServerOperationError -.translates to.-> MalformedUCTableError
    GrpcError -.translates to.-> FaultyDataPrepCluster
    SparkConnectGrpcException -.translates to.-> FaultyDataPrepCluster
```

**Table Access Errors**

| Exception | Attribution | When Raised |
|-----------|-------------|-------------|
| `InsufficientPermissionsError` | UserError | User lacks privileges on the Schema/Table [tests/a_scripts/data_prep/test_convert_delta_to_json.py:73-109]() |
| `UCNotEnabledError` | UserError | Unity Catalog is not enabled for the workspace [llmfoundry/utils/exceptions.py:33]() |
| `DeltaTableNotFoundError` | UserError | Specified table does not exist [llmfoundry/utils/exceptions.py:34]() |
| `StoragePermissionError` | UserError | Permission denied at the storage level [llmfoundry/utils/exceptions.py:32]() |

Sources: [llmfoundry/utils/exceptions.py:23-35](), [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:22-34](), [tests/a_scripts/data_prep/test_convert_delta_to_json.py:73-109]()

## Warnings and Experimental Features

LLM Foundry uses a custom warning system to manage feature lifecycles:

- **VersionedDeprecationWarning**: Includes the version in which a feature will be removed [llmfoundry/utils/warnings.py:15-38]().
- **ExperimentalWarning**: Marks features that are subject to breaking changes [llmfoundry/utils/warnings.py:41-51]().

**Decorators**
- `@experimental_function(feature_name)`: Issues a warning when the function is called [llmfoundry/utils/warnings.py:58-79]().
- `@experimental_class(feature_name)`: Issues a warning when the class is instantiated and sets `is_experimental = True` [llmfoundry/utils/warnings.py:82-98]().

Sources: [llmfoundry/utils/warnings.py:1-99]()

## Validation and Testing

**Exception Serialization Testing**

The test suite ensures all custom exceptions can be pickled and unpickled correctly for distributed training [tests/utils/test_exceptions.py:94-122]():

```mermaid
graph LR
    TestFunc["test_exception_serialization"]
    
    CreateException["create_exception_object()<br/>Instantiate with mock args"]
    PickleDump["pickle.dumps(exception)"]
    PickleLoad["pickle.loads(pkl)"]
    ValidateAttrs["Assert:<br/>str(exc) == str(unpickled)<br/>location == location<br/>error_attribution == error_attribution"]
    
    TestFunc --> CreateException
    CreateException --> PickleDump
    PickleDump --> PickleLoad
    PickleLoad --> ValidateAttrs
```

The test `test_exception_serialization` dynamically discovers all subclasses of `BaseContextualError` and validates their serializability [tests/utils/test_exceptions.py:77-122]().

**Error Translation Testing**

Tests verify that specific low-level errors (like `AnalysisException`) are correctly caught and re-raised as Foundry-specific exceptions [tests/a_scripts/data_prep/test_convert_delta_to_json.py:73-109]().

Sources: [tests/utils/test_exceptions.py:1-122](), [tests/a_scripts/data_prep/test_convert_delta_to_json.py:73-109]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfoundry/callbacks/hf_checkpointer.py](llmfoundry/callbacks/hf_checkpointer.py)
- [llmfoundry/command_utils/train.py](llmfoundry/command_utils/train.py)
- [llmfoundry/data/finetuning/dataloader.py](llmfoundry/data/finetuning/dataloader.py)
- [llmfoundry/data/finetuning/tasks.py](llmfoundry/data/finetuning/tasks.py)
- [llmfoundry/layers_registry.py](llmfoundry/layers_registry.py)
- [llmfoundry/models/hf/hf_causal_lm.py](llmfoundry/models/hf/hf_causal_lm.py)
- [llmfoundry/models/layers/attention.py](llmfoundry/models/layers/attention.py)
- [llmfoundry/models/layers/blocks.py](llmfoundry/models/layers/blocks.py)
- [llmfoundry/models/layers/layer_builders.py](llmfoundry/models/layers/layer_builders.py)
- [llmfoundry/models/mpt/configuration_mpt.py](llmfoundry/models/mpt/configuration_mpt.py)
- [llmfoundry/models/mpt/modeling_mpt.py](llmfoundry/models/mpt/modeling_mpt.py)
- [llmfoundry/models/utils/act_ckpt.py](llmfoundry/models/utils/act_ckpt.py)
- [llmfoundry/optim/scheduler.py](llmfoundry/optim/scheduler.py)
- [llmfoundry/registry.py](llmfoundry/registry.py)
- [llmfoundry/utils/builders.py](llmfoundry/utils/builders.py)
- [llmfoundry/utils/config_utils.py](llmfoundry/utils/config_utils.py)
- [llmfoundry/utils/registry_utils.py](llmfoundry/utils/registry_utils.py)
- [mcli/mcli-1b-eval.yaml](mcli/mcli-1b-eval.yaml)
- [mcli/mcli-benchmark-mpt.yaml](mcli/mcli-benchmark-mpt.yaml)
- [mcli/mcli-convert-composer-to-hf.yaml](mcli/mcli-convert-composer-to-hf.yaml)
- [mcli/mcli-hf-eval.yaml](mcli/mcli-hf-eval.yaml)
- [mcli/mcli-hf-generate.yaml](mcli/mcli-hf-generate.yaml)
- [mcli/mcli-llama3-70b-instruct-finetune.yaml](mcli/mcli-llama3-70b-instruct-finetune.yaml)
- [mcli/mcli-openai-eval.yaml](mcli/mcli-openai-eval.yaml)
- [scripts/data_prep/convert_finetuning_dataset.py](scripts/data_prep/convert_finetuning_dataset.py)
- [scripts/eval/eval.py](scripts/eval/eval.py)
- [scripts/train/train.py](scripts/train/train.py)
- [setup.py](setup.py)
- [tests/a_scripts/inference/test_convert_composer_to_hf.py](tests/a_scripts/inference/test_convert_composer_to_hf.py)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_template_tokenization.py](tests/data/test_template_tokenization.py)
- [tests/models/test_model.py](tests/models/test_model.py)
- [tests/optim/test_scheduler.py](tests/optim/test_scheduler.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/utils/test_builders.py](tests/utils/test_builders.py)
- [tests/utils/test_mlflow_logging.py](tests/utils/test_mlflow_logging.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout LLM Foundry. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow within the repository.

## Core Concepts & Terms

### ALiBi (Attention with Linear Biases)
A positional embedding method that allows for context length extrapolation. Instead of adding positional embeddings to word embeddings, it adds a static, non-learned bias to the attention scores based on the distance between keys and queries.
*   **Implementation**: `build_alibi_bias` in [llmfoundry/models/layers/attention.py:31-31]().
*   **Usage**: Enabled via `attn_config` in `MPTConfig` [llmfoundry/models/mpt/configuration_mpt.py:108-112]().

### Composer Model
A wrapper class that integrates PyTorch models into the Composer training loop. It handles the forward pass, loss calculation, and metric updates.
*   **Base Class**: `ComposerModel` from the `composer` library.
*   **Foundry Implementation**: `BaseHuggingFaceModel` [llmfoundry/models/hf/hf_base.py:23-23]() and `MPTForCausalLM` [llmfoundry/models/mpt/modeling_mpt.py:45-45]().

### Eval Gauntlet
A suite of evaluation tasks designed to measure a model's performance across various categories (e.g., world knowledge, language understanding, reasoning).
*   **Implementation**: `EvalGauntlet` callback [llmfoundry/callbacks/eval_gauntlet.py:29-29]().
*   **Builder**: `build_icl_data_and_gauntlet` [llmfoundry/utils/builders.py:150-150]().

### MDS (MosaicML Data Storage)
The format used by the `streaming` library to store and efficiently load large datasets from cloud storage (S3, GCS, etc.) or local disk.
*   **Validation**: Supported encoding types are defined in `SUPPORTED_MDS_ENCODING_TYPES` [llmfoundry/data/finetuning/tasks.py:59-59]().

### MPT (Mosaic Pretrained Transformer)
A GPT-style causal language model architecture optimized for efficiency and stability. It includes features like Flash Attention, ALiBi, and specific weight initialization schemes.
*   **Config**: `MPTConfig` [llmfoundry/models/mpt/configuration_mpt.py:61-61]().
*   **Model**: `MPTForCausalLM` [llmfoundry/models/mpt/modeling_mpt.py:45-45]().

### Packing (Bin Packing)
An optimization technique where multiple short sequences are concatenated into a single fixed-length sequence (up to `max_seq_len`) to minimize padding and increase training throughput.
*   **Collator**: `BinPackCollator` [llmfoundry/data/packing.py:26-26]().
*   **Ratio Calculation**: `auto_packing_ratio` [llmfoundry/data/packing.py:26-26]().

---

## Technical Component Architecture

The following diagram illustrates how natural language configuration (YAML) maps to specific code entities and builders during the initialization of a training run.

### From Configuration to Code Entities
```mermaid
graph TD
    subgraph "YAML Configuration Space"
        A["train_loader"]
        B["model"]
        C["optimizer"]
        D["icl_tasks"]
    end

    subgraph "Builder Layer (llmfoundry/utils/builders.py)"
        E["build_dataloader()"]
        F["build_composer_model()"]
        G["build_optimizer()"]
        H["build_icl_data_and_gauntlet()"]
    end

    subgraph "Code Entity Space"
        I["StreamingFinetuningDataset"]
        J["MPTForCausalLM / ComposerHFCausalLM"]
        K["DecoupledAdamW"]
        L["EvalGauntlet (Callback)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    E --> I
    F --> J
    G --> K
    H --> L
```
**Sources**: [llmfoundry/utils/builders.py:40-53](), [llmfoundry/data/finetuning/dataloader.py:56-66](), [llmfoundry/models/hf/hf_causal_lm.py:30-30]()

---

## Data Flow & Processing

### Finetuning Data Pipeline
The data flow for instruction finetuning (IFT) involves converting raw text or chat formats into tokenized tensors.

```mermaid
graph LR
    subgraph "Raw Data"
        R1["Prompt/Response Pair"]
        R2["Chat (Messages List)"]
    end

    subgraph "Processing (tasks.py)"
        P1["_get_example_type()"]
        P2["_validate_chat_formatted_example()"]
    end

    subgraph "Tokenization & Collation"
        T1["tokenize_formatted_example()"]
        C1["Seq2SeqFinetuningCollator"]
    end

    R1 --> P1
    R2 --> P1
    P1 --> P2
    P2 --> T1
    T1 --> C1
    C1 --> OUT["Batch (input_ids, labels)"]
```
**Sources**: [llmfoundry/data/finetuning/tasks.py:131-160](), [llmfoundry/data/finetuning/tasks.py:184-212](), [llmfoundry/data/finetuning/collator.py:17-18]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Active Parameters** | In MoE models (like DBRX), the number of parameters used per token forward pass. | [llmfoundry/models/utils/mpt_param_count.py:69-69]() |
| **Attention Bias** | A tensor added to the attention matrix before softmax, used for masking or ALiBi. | [llmfoundry/models/layers/attention.py:29-30]() |
| **Cross Entropy Ignore Index** | The value (usually -100) used in labels to indicate tokens that should not contribute to the loss. | [llmfoundry/models/mpt/modeling_mpt.py:83-83]() |
| **FSDP** | Fully Sharded Data Parallel; a technique to shard model parameters, gradients, and optimizer states across GPUs. | [llmfoundry/callbacks/hf_checkpointer.py:38-38]() |
| **ICL** | In-Context Learning; evaluating a model's ability to learn from examples provided in the prompt. | [llmfoundry/eval/datasets/in_context_learning_evaluation.py:31-33]() |
| **PEFT** | Parameter-Efficient Fine-Tuning (e.g., LoRA); training only a small subset of parameters. | [llmfoundry/models/hf/hf_causal_lm.py:103-103]() |
| **Registry** | A central system used to map string names in config files to Python classes/functions. | [llmfoundry/registry.py:1-38]() |
| **StreamingDataset** | An iterable dataset that streams data from remote storage to local nodes on-the-fly. | [llmfoundry/data/finetuning/tasks.py:103-103]() |

---

## Implementation Details

### Registry System
The registry system allows users to extend LLM Foundry without modifying the core library. It uses `catalogue` to manage entry points for models, optimizers, and datasets.
*   **Location**: `llmfoundry/registry.py` [llmfoundry/registry.py:1-38]()
*   **Usage**: Builders call `construct_from_registry` to instantiate objects based on YAML strings [llmfoundry/utils/registry_utils.py:35-35]().

### Attention Implementations
Foundry supports multiple attention backends:
1.  **Flash Attention**: Highly optimized kernels for NVIDIA/AMD GPUs. [llmfoundry/models/layers/attention.py:25-25]()
2.  **Torch Attention**: Standard PyTorch `scaled_dot_product_attention`. [llmfoundry/models/layers/attention.py:117-134]()
3.  **Triton Attention**: Custom Triton-based implementations for specific hardware.

**Sources**: [llmfoundry/models/layers/attention.py:36-50](), [llmfoundry/layers_registry.py:16-19]()