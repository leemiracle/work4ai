<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 6 LoRA Training System · fetched 2026-11-19 -->

# LoRA Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [acestep/core/generation/handler/lora/controls_test.py](acestep/core/generation/handler/lora/controls_test.py)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)
- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [docs/en/LoRA_Training_Tutorial.md](docs/en/LoRA_Training_Tutorial.md)
- [docs/ja/LoRA_Training_Tutorial.md](docs/ja/LoRA_Training_Tutorial.md)
- [docs/ko/LoRA_Training_Tutorial.md](docs/ko/LoRA_Training_Tutorial.md)
- [docs/zh/LoRA_Training_Tutorial.md](docs/zh/LoRA_Training_Tutorial.md)

</details>



This document provides a comprehensive overview of the LoRA training system in ACE-Step 1.5, which enables custom model personalization through efficient adapter training. The system follows a modular, three-stage pipeline designed for memory efficiency and high-performance training on consumer hardware.

For information about the broader system architecture, see [Core Architecture](#3). For training-specific configurations, see [Training Configuration](#6.4). For execution details, see [Training Execution & Monitoring](#6.5).

---

## Purpose and Architecture

The LoRA training system allows users to create custom music generation models by training Low-Rank Adaptation (LoRA) or Low-Rank Kronecker (LoKr) adapters on their own audio datasets. Unlike full model fine-tuning, adapter training is memory-efficient and produces small weights (typically 100-500MB) that can be hot-swapped at inference time.

The system is built around a **three-stage pipeline** that separates heavy compute from iterative training:

1.  **Dataset Building** - Scan audio files, auto-label with AI, and manage metadata.
2.  **Preprocessing** - Pre-compute VAE latents and condition embeddings into `.pt` tensor files.
3.  **Training** - Train adapters using pre-computed tensors via a Lightning Fabric-accelerated loop.

For details, see [Training Overview & Workflow](#6.1).

**Sources:** [acestep/training/trainer.py:1-6](), [acestep/training/dataset_builder.py:1-14](), [acestep/training/data_module.py:1-6]()

---

## Three-Stage Pipeline Overview

```mermaid
graph LR
    subgraph "Stage 1: Dataset Building"
        A1["Scan Audio<br/>Directory"] --> A2["DatasetBuilder"]
        A2 --> A3["Auto-Label<br/>with LLM"]
        A4["dataset.json"]
        A3 --> A4
    end
    
    subgraph "Stage 2: Preprocessing"
        B1["Load dataset.json"] --> B2["preprocess_audio_files()"]
        B2 --> B3["VAE Encode<br/>Audio → Latents"]
        B2 --> B4["Text/Cond Encoder<br/>→ Hidden States"]
        B3 --> B6["Save .pt<br/>Tensor Files"]
        B4 --> B6
        B6 --> B7["manifest.json"]
    end
    
    subgraph "Stage 3: Training"
        C1["Load Tensors"] --> C2["PreprocessedDataModule"]
        C2 --> C3["FixedLoRATrainer / LoRATrainer"]
        C3 --> C4["Flow-Matching Loop<br/>Logit-Normal Sampling"]
        C4 --> C5["Save Checkpoints"]
        C5 --> C6["Export .safetensors"]
    end
    
    A4 --> B1
    B7 --> C1
```

**Key Benefits:**
- **Decoupled Compute:** Stage 2 (encoding) is run once. Stage 3 (training) consumes tensors directly, bypassing the need to load the VAE or Text Encoder into VRAM during training [acestep/training/data_module.py:35-46]().
- **VRAM Efficiency:** Supports training on 16GB-24GB GPUs by offloading non-essential modules and using 8-bit Adam via `bitsandbytes` [acestep/training/trainer.py:33-40]().
- **Turbo Optimized:** Training uses the specific discrete timestep schedule required for ACE-Step Turbo models [acestep/training/configs.py:104-105]().

**Sources:** [acestep/training/data_module.py:35-46](), [acestep/training/trainer.py:33-40](), [acestep/training/configs.py:104-105]()

---

## Core Components and Classes

### Dataset Building & Metadata

The `DatasetBuilder` facilitates the creation and management of training datasets. It handles scanning audio files, associating them with metadata, and preparing them for preprocessing. For details, see [Dataset Building](#6.2).

| Class | File | Purpose |
|-------|------|---------|
| `DatasetBuilder` | [acestep/training/dataset_builder.py:7]() | Main orchestrator for scanning audio and managing the `dataset.json` lifecycle. |
| `AudioSample` | [acestep/training/dataset_builder.py:7]() | Dataclass representing a single audio file with its caption, lyrics, BPM, and key. |
| `DatasetMetadata` | [acestep/training/dataset_builder.py:7]() | Global settings for the dataset, including custom activation tags. |

**Sources:** [acestep/training/dataset_builder.py:1-14]()

### Training & Model Injection

The system supports two primary adapter types: LoRA (via PEFT) and LoKr (via LyCORIS). These adapters are injected into the DiT decoder of the ACE-Step model.

```mermaid
graph TB
    subgraph "Code Entity Space: Model Injection"
        DIT["AceStepConditionGenerationModel.decoder"]
        INJECT_LORA["inject_lora_into_dit()"]
        INJECT_LOKR["inject_lokr_into_dit()"]
        UNWRAP["_unwrap_decoder()"]
        
        DIT --> UNWRAP
        UNWRAP --> INJECT_LORA
        UNWRAP --> INJECT_LOKR
    end
    
    subgraph "Natural Language Space: Training Targets"
        TARGETS["Target Modules"]
        Q["q_proj"]
        K["k_proj"]
        V["v_proj"]
        O["o_proj"]
        
        TARGETS --> Q
        TARGETS --> K
        TARGETS --> V
        TARGETS --> O
    end
    
    INJECT_LORA -.-> TARGETS
    INJECT_LOKR -.-> TARGETS
```

| Function | File | Description |
|----------|------|-------------|
| `inject_lora_into_dit` | [acestep/training/lora_injection.py:168-180]() | Injects PEFT LoRA layers into the DiT attention projections. |
| `_unwrap_decoder` | [acestep/training/lora_injection.py:77-113]() | Recursively strips Fabric/PEFT/Compile wrappers to find the base DiT module. |
| `freeze_non_lora_parameters` | [acestep/training/lora_injection.py:136-166]() | Ensures only adapter weights are updated during the backward pass. |
| `merge_lora_weights` | [acestep/training/lora_utils.py:25-43]() | Permanently integrates LoRA adaptations into base model weights. |

**Sources:** [acestep/training/lora_injection.py:77-180](), [acestep/training/lora_utils.py:25-43](), [acestep/training/configs.py:12-38]()

---

## Preprocessing & Data Loading

The `PreprocessedTensorDataset` is the standard for high-speed training. It avoids the overhead of real-time audio decoding and encoding by loading pre-computed tensors directly. For details, see [Preprocessing & Data Loading](#6.3).

```mermaid
graph TB
    subgraph "Code Entity Space: Data Loading"
        PDM["PreprocessedDataModule"]
        PTD["PreprocessedTensorDataset"]
        COLLATE["collate_preprocessed_batch"]
        
        PDM --> PTD
        PTD --> COLLATE
    end
    
    subgraph "Tensor Data Keys"
        TL["target_latents: [T, 64]"]
        EHS["encoder_hidden_states: [L, D]"]
        CL["context_latents: [T, 65]"]
        AM["attention_mask: [T]"]
    end
    
    PTD -- "loads" --> TL
    PTD -- "loads" --> EHS
    PTD -- "loads" --> CL
    PTD -- "loads" --> AM
```

- **Padding:** `collate_preprocessed_batch` handles variable-length audio by padding to the longest sample in the batch [acestep/training/data_module.py:152-163]().
- **Safety:** `safe_path` validation is used to ensure dataset paths do not escape the authorized root [acestep/training/data_module.py:57-60]().

**Sources:** [acestep/training/data_module.py:35-163]()

---

## Training Configuration

Training is governed by primary dataclasses that define adapter structure and training loops. For comprehensive details on configuring your training run, see [Training Configuration](#6.4).

1.  **LoRAConfig:** Defines parameters for LoRA adapters, including rank (`r`), `alpha`, `dropout`, and `target_modules` [acestep/training/configs.py:12-38]().
2.  **LoKRConfig:** Specifies parameters for LoKr adapters, such as `linear_dim`, `factor`, and `weight_decompose` for Kronecker adaptation [acestep/training/configs.py:42-75]().
3.  **TrainingConfig:** Contains global training parameters like `learning_rate`, `batch_size`, and the Turbo-specific `shift=3.0` [acestep/training/configs.py:79-132]().

**Turbo Timestep Schedule:**
The original trainer uses 8 discrete timesteps derived from the `shift=3.0` schedule: `[1.0, 0.9545, 0.9, 0.8333, 0.75, 0.6429, 0.5, 0.3]` [acestep/training/trainer.py:61-70](). The Side-Step training system (training_v2) addresses issues with this discrete sampling and introduces continuous timestep sampling.

**Sources:** [acestep/training/configs.py:1-162](), [acestep/training/trainer.py:60-70]()

---

## Side-Step Training System (training_v2)

The `acestep.training_v2` module introduces the "Side-Step" training system, which is a corrected and enhanced version of the original LoRA trainer. This system addresses critical issues found in the original trainer, specifically regarding continuous timestep sampling and classifier-free guidance (CFG) dropout. It provides a robust CLI, an interactive wizard, and preset management for easier configuration. For a detailed guide, see [Side-Step Training System (training_v2)](#6.6).

**Key Improvements:**
-   **Continuous Timestep Sampling:** Correctly samples timesteps from a continuous distribution, aligning with the original model's training.
-   **CFG Dropout:** Implements proper CFG dropout during training, which was missing in the original trainer.
-   **CLI and Wizard:** Offers a user-friendly command-line interface (`train.py`) with an interactive wizard for configuring training runs [acestep/training_v2/cli/args.py:69-152]().
-   **Presets:** Supports saving and loading training configurations via presets, including several built-in options [acestep/training_v2/cli/args.py:300-301]().

**Sources:** [acestep/training_v2/cli/args.py:44-46](), [acestep/training_v2/cli/args.py:69-152](), [acestep/training_v2/cli/args.py:300-301]()

---

## Child Pages

For detailed guides on specific parts of the training system, refer to the following:

-   **[Training Overview & Workflow](#6.1)** — High-level concepts, LoRA vs LoKr, and the end-to-end lifecycle.
-   **[Dataset Building](#6.2)** — How to use `DatasetBuilder` to annotate audio and manage lyrics.
-   **[Preprocessing & Data Loading](#6.3)** — Offline tensor generation and the `PreprocessedDataModule`.
-   **[Training Configuration](#6.4)** — Deep dive into hyperparameters and hardware-specific precision (BF16/FP16).
-   **[Training Execution & Monitoring](#6.5)** — Managing the training loop, checkpointing, and real-time loss tracking.
-   **[Side-Step Training System (training_v2)](#6.6)** — Guide to the corrected Side-Step training system, its CLI, wizard, and fixed training loop.

**Sources:** [acestep/training/trainer.py](), [acestep/training/data_module.py](), [acestep/training_v2/cli/args.py]()

---

