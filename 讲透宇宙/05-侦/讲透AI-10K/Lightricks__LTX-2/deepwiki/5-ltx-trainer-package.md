<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 5 LTX-Trainer Package · fetched 2026-11-19 -->

# LTX-Trainer Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



The **ltx-trainer** package provides a complete training and fine-tuning infrastructure for LTX-2 audio-video generation models. It implements data preprocessing pipelines, configurable training strategies (LoRA, full fine-tuning, IC-LoRA), validation sampling, and memory optimization techniques that enable training 19B-parameter models on consumer GPUs.

This document covers the package architecture, core components, and system design. For step-by-step usage instructions, see the [Quick Start Guide](#5.1). For detailed configuration options, see the [Configuration System](#5.3). For information about the models being trained, see the [LTX-Core Package](#3).

## Package Structure and Dependencies

The ltx-trainer package is organized as a self-contained training framework within the LTX-2 monorepo. It depends on `ltx-core` for model definitions and components, and provides the foundation for fine-tuning models used in `ltx-pipelines`.

```mermaid
graph TB
    subgraph "ltx-trainer Package Structure"
        Scripts["scripts/<br/>━━━━━━━━━━━━━━<br/>train.py<br/>process_dataset.py<br/>process_videos.py<br/>process_captions.py<br/>decode_latents.py<br/>split_scenes.py<br/>caption_videos.py"]
        
        TrainerCore["ltx_trainer/<br/>━━━━━━━━━━━━━━<br/>trainer.py<br/>validation_runner.py"]
        
        Config["ltx_trainer/config/<br/>━━━━━━━━━━━━━━<br/>config.py<br/>training_strategy.py"]
        
        Strategies["ltx_trainer/training_strategies/<br/>━━━━━━━━━━━━━━<br/>flexible_training_strategy.py<br/>base_training_strategy.py"]
        
        DataLoading["ltx_trainer/datasets/<br/>━━━━━━━━━━━━━━<br/>precomputed.py"]
        
        ConfigFiles["configs/<br/>━━━━━━━━━━━━━━<br/>t2v_lora.yaml<br/>t2v_lora_low_vram.yaml<br/>v2v_ic_lora.yaml"]
    end
    
    subgraph "External Dependencies"
        LTXCore["ltx-core Package<br/>━━━━━━━━━━━━━━<br/>LTXModel<br/>VideoVAE<br/>AudioVAE<br/>Schedulers<br/>Guiders"]
        
        Accelerate["Accelerate Library<br/>━━━━━━━━━━━━━━<br/>DistributedDataParallel<br/>Mixed Precision<br/>Gradient Accumulation"]
        
        PEFT["PEFT Library<br/>━━━━━━━━━━━━━━<br/>LoraConfig<br/>get_peft_model"]
        
        Quanto["Optimum-Quanto<br/>━━━━━━━━━━━━━━<br/>INT8/INT4/FP8<br/>Quantization"]
    end
    
    Scripts --> TrainerCore
    Scripts --> Config
    Scripts --> DataLoading
    
    ConfigFiles --> Config
    Config --> Strategies
    TrainerCore --> Strategies
    TrainerCore --> DataLoading
    
    TrainerCore --> LTXCore
    TrainerCore --> Accelerate
    TrainerCore --> PEFT
    TrainerCore --> Quanto
    
    Strategies --> LTXCore
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:12-54](), [packages/ltx-trainer/docs/configuration-reference.md:8-21]()

## Training System Architecture

The trainer follows a three-phase workflow: data preparation (offline preprocessing), training execution (iterative optimization), and validation (periodic quality checks). The unified `FlexibleTrainingStrategy` allows all modes (T2V, I2V, IC-LoRA, etc.) to be expressed through configuration.

```mermaid
graph TB
    subgraph "Phase 1: Data Preparation"
        RawVideos["Raw Videos<br/>+ Captions"]
        
        ProcessDataset["scripts/process_dataset.py<br/>━━━━━━━━━━━━━━<br/>Orchestrator script"]
        
        ProcessCaptions["scripts/process_captions.py<br/>━━━━━━━━━━━━━━<br/>Text encoding with Gemma"]
        
        ProcessVideos["scripts/process_videos.py<br/>━━━━━━━━━━━━━━<br/>Video encoding with VideoVAE"]
        
        Precomputed[".precomputed/<br/>━━━━━━━━━━━━━━<br/>latents/<br/>conditions/<br/>audio_latents/<br/>metadata.jsonl"]
    end
    
    subgraph "Phase 2: Training Execution"
        TrainScript["scripts/train.py<br/>━━━━━━━━━━━━━━<br/>Entry point"]
        
        LtxvTrainer["trainer.LtxvTrainer<br/>━━━━━━━━━━━━━━<br/>Main training loop"]
        
        Strategy["FlexibleTrainingStrategy<br/>━━━━━━━━━━━━━━<br/>Conditioning Logic<br/>ModalityConfig"]
        
        DataLoader["datasets.PrecomputedDataset<br/>━━━━━━━━━━━━━━<br/>Precomputed latents"]
        
        ModelSetup["Model Initialization<br/>━━━━━━━━━━━━━━<br/>load_transformer()<br/>quantize_model()<br/>get_peft_model()"]
    end
    
    subgraph "Phase 3: Validation"
        ValRunner["validation_runner.ValidationRunner<br/>━━━━━━━━━━━━━━<br/>Generate test outputs"]
        
        SigmaTracker["sigma_tracker.SigmaBucketTracker<br/>━━━━━━━━━━━━━━<br/>Monitor loss per sigma"]
        
        SaveCheckpoints["Checkpoint Management<br/>━━━━━━━━━━━━━━<br/>save_file()<br/>ConfigFingerprint"]
    end
    
    RawVideos --> ProcessDataset
    ProcessDataset --> ProcessCaptions
    ProcessDataset --> ProcessVideos
    ProcessCaptions --> Precomputed
    ProcessVideos --> Precomputed
    
    TrainScript --> LtxvTrainer
    LtxvTrainer --> Strategy
    LtxvTrainer --> ModelSetup
    
    Precomputed --> DataLoader
    DataLoader --> Strategy
    
    Strategy --> ValRunner
    ValRunner --> SaveCheckpoints
    LtxvTrainer --> SigmaTracker
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-133](), [packages/ltx-trainer/docs/configuration-reference.md:23-42]()

## Core Training Components

The training system is built around several key classes that orchestrate the training process. The `LtxvTrainer` class serves as the main coordinator.

### LtxvTrainer Class

The `LtxvTrainer` class implements the main training loop, model initialization, and checkpoint management [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-133](). It coordinates between the configuration system, data loading, training strategies, and validation sampling.

Key responsibilities:
- **Model Loading:** Initializes the transformer and embeddings processor from local `.safetensors` files, supporting both unified and split layout checkpoints [packages/ltx-trainer/docs/configuration-reference.md:63-98]().
- **Quantization:** Applies model quantization (INT8, INT4, FP8) via `optimum-quanto` for memory efficiency, utilizing a block-by-block approach for large transformers [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]().
- **PEFT Integration:** Configures LoRA adapters including rank, alpha, and target modules (e.g., `to_q`, `to_k`, `to_v`) [packages/ltx-trainer/docs/configuration-reference.md:132-141]().
- **Loss Monitoring:** Tracks loss across different noise levels using `SigmaBucketTracker` [packages/ltx-trainer/src/ltx_trainer/trainer.py:131]().
- **State Management:** Uses `ConfigFingerprint` to ensure resume compatibility [packages/ltx-trainer/src/ltx_trainer/trainer.py:52]().

### Flexible Training Strategy

The `FlexibleTrainingStrategy` uses a `ModalityConfig` to define which modalities (video, audio) are generated (contribute to loss) and which act as conditioning [packages/ltx-trainer/src/ltx_trainer/config.py:8]().

- **Conditioning Types:** Supports `first_frame`, `prefix`, `suffix`, `mask`, `spatial_crop`, and `reference` [packages/ltx-trainer/src/ltx_trainer/config.py:36-128]().
- **Modality Control:** The `is_generated` flag determines if a modality is being trained or just providing context.
- **Unified Interface:** Allows switching from T2V to V2V (IC-LoRA) or A2V entirely through YAML configuration.

For details, see [Flexible Training Strategy](#5.8).

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:147-159](), [packages/ltx-trainer/docs/configuration-reference.md:27-41]()

### Validation Runner

The `ValidationRunner` manages sample generation during training. It loads model instances, caches prompt embeddings, and generates videos/audio to monitor progress [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:54]()

## Data Processing Pipeline

The preprocessing system transforms raw videos and captions into training-ready latents. This upfront computation enables efficient training by avoiding repeated encoding operations during the training loop.

- **Caption Processing:** Uses Gemma to encode text into embeddings via `process_captions.py`.
- **Video Processing:** Uses `VideoVAE` to encode pixels into latents via `process_videos.py`.
- **Audio Processing:** Extracts and encodes audio tracks into latents when enabled.
- **Resolution Bucketing:** Managed during the end-to-end `process_dataset.py` workflow.

For detailed preprocessing instructions, see [Dataset Preparation](#5.2).

## Configuration System

The trainer uses a hierarchical YAML configuration system based on Pydantic models [packages/ltx-trainer/src/ltx_trainer/config.py:4-10]().

- **ModelConfig:** Paths to checkpoints and training mode (LoRA vs Full) [packages/ltx-trainer/docs/configuration-reference.md:59-122]().
- **LoraConfig:** Rank, alpha, and target modules for adapters [packages/ltx-trainer/docs/configuration-reference.md:127-141]().
- **OptimizationConfig:** Learning rate, optimizer type (e.g., AdamW), and scheduler settings.
- **AccelerationConfig:** Quantization levels and 8-bit text encoder settings.
- **ValidationConfig:** Prompts, inference steps, and guidance scales.

For detailed configuration documentation, see [Configuration System](#5.3).

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:1-22]()

## Memory Optimization Architecture

The trainer implements a comprehensive multi-layered memory optimization strategy that enables training 19B-parameter models on consumer GPUs (e.g., 32GB VRAM).

### Optimization Techniques
- **Block-by-Block Quantization:** Quantizes transformer blocks one by one on GPU to minimize peak VRAM during setup [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-151]().
- **8-bit Text Encoder:** Optional loading of Gemma in 8-bit precision [packages/ltx-trainer/src/ltx_trainer/trainer.py:117]().
- **Model Quantization:** Supports `int8-quanto`, `int4-quanto`, and `fp8-quanto` [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]().
- **Optimizer State Management:** Ability to free GPU memory and manage optimizer states during validation cycles [packages/ltx-trainer/src/ltx_trainer/trainer.py:39]().

For details, see [Memory Optimization](#5.6).

## Utility Scripts

The package includes helper scripts for dataset preparation and debugging:

| Script | Purpose |
| :--- | :--- |
| `process_dataset.py` | End-to-end orchestration of latent and embedding computation. |
| `decode_latents.py` | Decodes precomputed latents to verify data quality. |
| `split_scenes.py` | Detects scenes and splits long videos. |
| `caption_videos.py` | Auto-generates captions for videos. |
| `train.py` | Main entry point for starting training runs. |

For details, see [Utility Scripts](#5.7).

---

