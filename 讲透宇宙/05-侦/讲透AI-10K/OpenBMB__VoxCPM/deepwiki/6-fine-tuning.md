<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 6 Fine-tuning · fetched 2026-11-19 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/voxcpm_v2/voxcpm_finetune_all.yaml](conf/voxcpm_v2/voxcpm_finetune_all.yaml)
- [conf/voxcpm_v2/voxcpm_finetune_lora.yaml](conf/voxcpm_v2/voxcpm_finetune_lora.yaml)
- [scripts/train_voxcpm_finetune.py](scripts/train_voxcpm_finetune.py)
- [src/voxcpm/modules/locdit/unified_cfm.py](src/voxcpm/modules/locdit/unified_cfm.py)

</details>



This page provides technical documentation for adapting VoxCPM models through fine-tuning. Fine-tuning allows customization of VoxCPM's voice characteristics and prosody patterns for specific datasets, speakers, or domains.

**Scope**: This page covers data preparation, training configuration, and the complete fine-tuning workflow. For information about using already-trained LoRA adapters at inference time, see [LoRA Management](#7.1). For model architecture details, see [VoxCPMModel and VoxCPM2Model](#5.2) and [Language Model Backbone](#5.3).

---

## Overview

VoxCPM supports two fine-tuning approaches, each with distinct use cases and resource requirements. The system automatically detects the model architecture (e.g., `voxcpm2` or `voxcpm`) from the `config.json` in the `pretrained_path` [scripts/train_voxcpm_finetune.py:93-96]().

**Full Fine-tuning (SFT)**: Updates all model parameters. Suitable for large datasets requiring significant behavior modification. Produces complete model checkpoints that can be loaded independently.

**LoRA Fine-tuning**: Updates only low-rank adapter matrices. Parameter-efficient approach suitable for smaller datasets, limited compute resources, or scenarios requiring multiple voice styles with hot-swapping capability.

### Fine-tuning Comparison

| Aspect | Full Fine-tuning | LoRA Fine-tuning |
|--------|------------------|------------------|
| **Parameters Trained** | All parameters (~2B for VoxCPM2) | ~1-5M adapter parameters |
| **Memory Usage** | High (~40GB+ VRAM) | Moderate (~24GB VRAM) |
| **Training Speed** | Slower | Faster |
| **Learning Rate** | Lower (1e-5) | Higher (1e-4) |
| **Checkpoint Size** | ~8GB (VoxCPM2 full) | ~10-50MB (adapters only) |
| **Hot-swapping** | Not supported | Supported via `load_lora` |
| **Configuration File** | `voxcpm_finetune_all.yaml` | `voxcpm_finetune_lora.yaml` |

**Sources**: [scripts/train_voxcpm_finetune.py:44-72](), [scripts/train_voxcpm_finetune.py:93-102](), [conf/voxcpm_v2/voxcpm_finetune_all.yaml:1-24](), [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:1-33]()

---

## Training Pipeline Architecture

The following diagram illustrates the fine-tuning training pipeline, mapping high-level concepts to specific code entities:

### Training Data Flow
```mermaid
flowchart TB
    subgraph DataPrep["Data Preparation"]
        AudioFiles["Audio Files<br/>(WAV format)"]
        Transcripts["Text Transcripts"]
        JSONL["JSONL Manifest<br/>train_manifest"]
    end
    
    subgraph ConfigFiles["Configuration Files"]
        SFTConfig["voxcpm_finetune_all.yaml<br/>learning_rate: 1e-5"]
        LoRAConfigYAML["voxcpm_finetune_lora.yaml<br/>lora: {r: 32, alpha: 32}"]
    end
    
    subgraph TrainScript["scripts/train_voxcpm_finetune.py"]
        MainScript["train() function"]
        Accel["Accelerator(amp=True)"]
        ModelInit["VoxCPM2Model.from_local()"]
        LoRASetup["LoRAConfig(**lora)"]
    end
    
    subgraph TrainingLoop["Training Loop"]
        DataLoader["build_dataloader()"]
        BatchProc["BatchProcessor"]
        ForwardPass["model.forward_train()"]
        LossCalc["loss/diff + loss/stop"]
        BackwardPass["optimizer.step()"]
    end
    
    subgraph Checkpoints["Checkpoint Saving"]
        SFTCheckpoint["Full Checkpoint<br/>model.safetensors"]
        LoRACheckpoint["LoRA Weights<br/>lora_weights.safetensors"]
    end
    
    AudioFiles --> JSONL
    Transcripts --> JSONL
    
    JSONL --> MainScript
    SFTConfig --> MainScript
    LoRAConfigYAML --> MainScript
    
    MainScript --> Accel
    MainScript --> ModelInit
    MainScript --> LoRASetup
    
    ModelInit --> DataLoader
    DataLoader --> BatchProc
    BatchProc --> ForwardPass
    ForwardPass --> LossCalc
    LossCalc --> BackwardPass
    
    BackwardPass -->|save_interval| SFTCheckpoint
    BackwardPass -->|save_interval| LoRACheckpoint
```

**Sources**: [scripts/train_voxcpm_finetune.py:44-182](), [scripts/train_voxcpm_finetune.py:228-260]() (implied from loop structure and logic)

---

## Data Format and Requirements

Training data must be provided as a JSONL (JSON Lines) manifest file. The `load_audio_text_datasets` function handles the loading of these manifests [scripts/train_voxcpm_finetune.py:111-115]().

### JSONL Manifest Structure

Each line is a JSON object. While `audio` and `text` are primary, the system can also utilize `dataset_id` for multi-dataset training [scripts/train_voxcpm_finetune.py:129-129]().

```jsonl
{"audio": "path/to/audio1.wav", "text": "Transcript text."}
{"audio": "path/to/audio2.wav", "text": "Another transcript.", "dataset_id": 1}
```

### Filtering and Tokenization
The pipeline includes a filtering step using `compute_sample_lengths` to drop samples exceeding `max_batch_tokens` to prevent OOM [scripts/train_voxcpm_finetune.py:138-156](). Text is tokenized using the model's internal `text_tokenizer` [scripts/train_voxcpm_finetune.py:117-122]().

For details, see [Data Preparation](#6.1).

---

## Full Fine-tuning (SFT)

Full fine-tuning updates all parameters of the `VoxCPMModel` or `VoxCPM2Model`. It is triggered when the `lora` dictionary in the configuration is `None` [scripts/train_voxcpm_finetune.py:100-102]().

### Configuration: `voxcpm_finetune_all.yaml`
Key parameters in the training loop:
*   **Optimizer**: `AdamW` with weight decay [scripts/train_voxcpm_finetune.py:15]().
*   **Scheduler**: `get_cosine_schedule_with_warmup` [scripts/train_voxcpm_finetune.py:16]().
*   **Losses**: Combined `loss/diff` (Diffusion) and `loss/stop` (Stop token) via the `lambdas` dictionary [scripts/train_voxcpm_finetune.py:65-65]().

For details, see [Full Fine-tuning (SFT)](#6.2).

---

## LoRA Fine-tuning

LoRA adaptation is enabled by providing a `lora` configuration block. This initializes a `LoRAConfig` object which is passed to the model factory [scripts/train_voxcpm_finetune.py:97-102]().

### Code Entity Mapping: LoRA Adaptation
```mermaid
flowchart LR
    subgraph Model["VoxCPM2Model"]
        BaseLM["base_lm (MiniCPM)"]
        ResLM["residual_lm (MiniCPM)"]
        LocDiT["feat_decoder (LocDiT)"]
    end

    subgraph LoRA["LoRAConfig"]
        ELM["enable_lm: true"]
        EDIT["enable_dit: true"]
        EPROJ["enable_proj: false"]
        Rank["r: 32"]
    end

    ELM -->|Applies to| BaseLM
    ELM -->|Applies to| ResLM
    EDIT -->|Applies to| LocDiT
    Rank -->|Sets rank for| LoRA_Matrices
```

### Checkpoint Management
LoRA weights are saved separately using `save_file` (safetensors) if available [scripts/train_voxcpm_finetune.py:22-28](). If `distribute=True` is set, the `hf_model_id` is required to link the adapter to its base model [scripts/train_voxcpm_finetune.py:76-77]().

For details, see [LoRA Fine-tuning](#6.3).

---

## Inference with Fine-tuned Models

After training, models can be loaded for inference. The `VoxCPM` class provides the high-level interface for both full and LoRA checkpoints.

### Loading Mechanisms
*   **Full FT**: Loaded via `VoxCPM.from_pretrained(save_path)`.
*   **LoRA**: Loaded by providing the `lora_weights_path` or using internal model logic to handle `lora_config.json`.

The inference process utilizes `UnifiedCFM` for the diffusion stage, which employs an Euler solver to integrate the ODE from noise to latent speech [src/voxcpm/modules/locdit/unified_cfm.py:69-76]().

For details, see [Inference with Fine-tuned Models](#6.4).

**Sources**: [scripts/train_voxcpm_finetune.py:93-102](), [src/voxcpm/modules/locdit/unified_cfm.py:51-76](), [conf/voxcpm_v2/voxcpm_finetune_lora.yaml:34-38]()

---

