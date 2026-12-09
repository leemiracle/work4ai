<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step · page 5 Training System · fetched 2026-12-09 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TRAIN_INSTRUCTION.md](TRAIN_INSTRUCTION.md)
- [config/zh_rap_lora_config.json](config/zh_rap_lora_config.json)
- [convert2hf_dataset.py](convert2hf_dataset.py)
- [trainer.py](trainer.py)

</details>



This page documents the training pipeline for the ACE-Step music generation foundation model. It covers the architecture, components, and workflow of the training system, focusing on LoRA (Low-Rank Adaptation) fine-tuning.

## Overview

The ACE-Step training system is built on PyTorch Lightning for efficient distributed training [trainer.py:1-12](). It implements a diffusion-based approach with flow matching techniques and leverages self-supervised learning (SSL) constraints to align semantic representations during training [trainer.py:143-219](). This enables rapid convergence and high-quality music generation.

```mermaid
flowchart TB
    subgraph "Training System Architecture"
        A["Text2MusicDataset"] --> |"Batches"| B["Pipeline (LightningModule)"]
        B --> C["Model Training Process"]
        C --> D["Checkpoint Saving"]
        
        subgraph "Model Components"
            E["ACEStepTransformer"] 
            F["Music DCAE"]
            G["Text Encoder"]
            H["SSL Models (MERT, HuBERT)"]
        end
        
        subgraph "Training Process"
            I["Data Preprocessing"]
            J["Diffusion Process"]
            K["Loss Calculation"]
            L["Optimization"]
        end
        
        B --> I
        I --> J
        J --> K
        K --> L
        
        E & F & G & H --- C
    end
```

Sources: [trainer.py:36-56](), [trainer.py:67-93](), [TRAIN_INSTRUCTION.md:121-135]()

## Core Components

### Pipeline Class
The `Pipeline` class ([trainer.py:36-632]()) is the central `LightningModule`. It orchestrates the loading of the `ACEStepPipeline` [trainer.py:67-68](), handles the initialization of LoRA adapters via the `peft` library [trainer.py:73-84](), and manages the training step logic.

### Dataset Preparation
Training data must follow a strict format consisting of three files per sample: an audio file (`.mp3`), a characteristics file (`_prompt.txt`), and a lyrics file (`_lyrics.txt`) [TRAIN_INSTRUCTION.md:5-18](). These are converted into a HuggingFace dataset using the `convert2hf_dataset.py` script [convert2hf_dataset.py:5-36]().

For details, see [Dataset Preparation](#5.1).

### LoRA Fine-tuning Process
The system utilizes LoRA to adapt the base model with minimal parameter updates. The process involves calculating standard diffusion losses alongside SSL projection losses from MERT and mHuBERT models to ensure semantic alignment [trainer.py:145-219]().

For details, see [LoRA Fine-tuning Process](#5.2).

## Training Configuration

The training behavior is governed by both command-line arguments and LoRA-specific JSON configurations.

### LoRA Configuration
LoRA parameters like rank (`r`) and `lora_alpha` are defined in a configuration file [config/zh_rap_lora_config.json:1-15](). Target modules typically include attention layers such as `to_q`, `to_k`, and `to_v` [config/zh_rap_lora_config.json:4-13]().

### Training Hyperparameters
Key hyperparameters include:
*   `--learning_rate`: Default `1e-4` [trainer.py:679]().
*   `--max_steps`: Default `2,000,000` [trainer.py:683]().
*   `--shift`: Flow matching shift, default `3.0` [trainer.py:678]().

For details, see [Training Configuration](#5.3).

## Bridging Natural Language to Code Space

The following diagrams illustrate how high-level training concepts map to specific code entities within the ACE-Step repository.

### Data Flow to Code Mapping
This diagram shows how user-provided text files are transformed into tensors used by the `Pipeline` class.

```mermaid
flowchart LR
    subgraph "Natural Language Files"
        A["filename_prompt.txt"]
        B["filename_lyrics.txt"]
    end

    subgraph "Code Entity Space"
        C["convert2hf_dataset.py"]
        D["Text2MusicDataset"]
        E["Pipeline.training_step"]
    end

    A & B --> C
    C --> |"HuggingFace Dataset"| D
    D --> |"tokenized_lyrics / tags"| E
```

Sources: [convert2hf_dataset.py:9-30](), [trainer.py:373-380](), [TRAIN_INSTRUCTION.md:5-18]()

### Model Architecture to LoRA Mapping
This diagram maps the LoRA configuration targets to the internal components of the transformer model.

```mermaid
flowchart TD
    subgraph "LoRA Configuration (JSON)"
        A["target_modules"]
    end

    subgraph "Code Entity Space"
        B["ACEStepTransformer2DModel"]
        C["linear_q / linear_k / linear_v"]
        D["to_q / to_k / to_v"]
        E["speaker_embedder"]
    end

    A --> |"targets"| B
    B --> C
    B --> D
    B --> E
```

Sources: [config/zh_rap_lora_config.json:4-13](), [trainer.py:83-86]()

## Example: Chinese Rap LoRA

The repository includes a case study for the `zh_rap_lora` model. This example demonstrates how to prepare a dataset of Chinese rap, configure the LoRA adapter with a rank of 256 [config/zh_rap_lora_config.json:2](), and execute the training script to produce a specialized style adapter.

For details, see [Example: Chinese Rap LoRA](#5.4).

Sources: [TRAIN_INSTRUCTION.md:100-101](), [config/zh_rap_lora_config.json:1-15]()

---

