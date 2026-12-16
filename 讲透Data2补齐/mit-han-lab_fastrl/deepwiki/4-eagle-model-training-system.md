<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · page 4 Eagle Model Training System · fetched 2026-11-22 -->

# Eagle Model Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/.gitignore](eagle-train/.gitignore)
- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/__init__.py](eagle-train/__init__.py)

</details>



## Purpose and Scope

This page provides an overview of the Eagle model training system, which produces specialized lightweight draft models used for speculative decoding in FastRL. The Eagle training pipeline is a multi-phase process that operates independently from the main RL training workflow, allowing for modular development and optimization of draft models.

This document covers the high-level architecture, distinguishes between Eagle-2 and Eagle-3 model variants, and explains the end-to-end training workflow. For detailed information on specific components:
- Dataset preparation procedures: see [Dataset Preparation](#4.1)
- Eagle-2 model training specifics: see [Eagle-2 Training](#4.2)
- Eagle-3 model training with frequency mapping: see [Eagle-3 Training](#4.3)
- Model configuration details: see [Eagle Model Configurations](#4.4)

---

## Overview

The Eagle training system creates lightweight draft models that predict future tokens during speculative decoding. These models serve as efficient "lookahead" mechanisms that generate draft token sequences, which are then verified by the target model during inference. This architecture enables significant speedup (up to 3.5x) in RL training while maintaining mathematical correctness.

Key characteristics of Eagle models:
- **Single hidden layer architecture**: Unlike traditional language models, Eagle models use only one hidden layer, making them extremely lightweight
- **Trained on conversational data**: Uses a mixture of ShareGPT, UltraChat, and OpenThoughts datasets
- **Separate from RL training**: Eagle models are pre-trained offline before being integrated into the FastRL pipeline
- **Continuous alignment**: During RL training, Eagle models can be adaptively updated to track the evolving target model

Sources: [eagle-train/README.md:1-59]()

---

## Eagle Model Variants

The Eagle training system supports two distinct model architectures with different complexity and performance characteristics:

| Variant | Description | Training Complexity | Use Case |
|---------|-------------|---------------------|----------|
| **Eagle-2** | Single-layer prediction using only the final hidden layer from the base model | Lower | Faster training, suitable for models where last-layer features are sufficient |
| **Eagle-3** | Multi-layer prediction using hidden states from multiple strategic layers (layer 2, middle layer, second-to-last, final) with vocabulary frequency mapping | Higher | Better prediction quality, especially for models with complex intermediate representations |

**Eagle-2** is the simpler variant that caches hidden states only from the last layer of the base model. It trains faster and requires less preprocessing but may have lower acceptance rates during speculative decoding.

**Eagle-3** enhances prediction quality by leveraging hidden states from multiple layers of the base model. It additionally requires generating `d2t` (draft-to-target) and `t2d` (target-to-draft) vocabulary mappings to optimize token prediction. This variant is particularly effective for larger models (32B+) where intermediate layer representations contain valuable information.

Sources: [eagle-train/README.md:33-56]()

---

## Training Pipeline Architecture

The Eagle training system implements a four-phase pipeline that transforms raw conversational datasets into trained draft models:

### End-to-End Pipeline Diagram

```mermaid
graph TB
    subgraph Phase1["Phase 1: Dataset Creation"]
        DS1["ShareGPT_V4.3"]
        DS2["UltraChat_200k"]
        DS3["OpenThoughts2-1M"]
        SCRIPT1["create_mixed_dataset.py"]
        
        DS1 --> SCRIPT1
        DS2 --> SCRIPT1
        DS3 --> SCRIPT1
        SCRIPT1 --> OUTPUT1["eagle-mix dataset<br/>~250k samples"]
    end
    
    subgraph Phase2["Phase 2: Model-Specific Preprocessing"]
        OUTPUT1 --> BRANCH{"Model Type"}
        BRANCH -->|"Eagle-2"| DATAGEN2["eagle_datagen.py<br/>mode=eagle2"]
        BRANCH -->|"Eagle-3"| DATAGEN3["eagle_datagen.py<br/>mode=eagle3"]
        
        DATAGEN3 --> FREQ["generate_freq.py<br/>d2t & t2d mappings"]
    end
    
    subgraph Phase3["Phase 3: Hidden State Extraction"]
        DATAGEN2 --> CACHE2["Cached .pt files<br/>Last layer only"]
        FREQ --> CACHE3["Cached .pt files<br/>Multiple layers"]
        
        BASE["Base Model<br/>Llama/Qwen"] -.generates.-> DATAGEN2
        BASE -.generates.-> DATAGEN3
    end
    
    subgraph Phase4["Phase 4: Distributed Training"]
        CACHE2 --> TRAIN2["eagle_trainer.py<br/>DeepSpeed ZeRO-3"]
        CACHE3 --> TRAIN3["eagle3_trainer.py<br/>DeepSpeed ZeRO-3"]
        
        DS_CONFIG["ds_config.json"] --> TRAIN2
        DS_CONFIG --> TRAIN3
        
        TRAIN2 --> MODEL2["Eagle-2 Model<br/>LlamaForCausalLMEagle<br/>Qwen2ForCausalLMEagle"]
        TRAIN3 --> MODEL3["Eagle-3 Model<br/>LlamaModelEagle3<br/>Qwen2ModelEagle3"]
    end
    
    MODEL2 --> HF["HuggingFace Hub"]
    MODEL3 --> HF
```

Sources: [eagle-train/README.md:17-56]()

---

## Workflow Comparison: Eagle-2 vs Eagle-3

The training workflows diverge significantly after dataset creation, with Eagle-3 requiring additional preprocessing steps:

### Eagle-2 vs Eagle-3 Execution Flow

```mermaid
graph LR
    START["Mixed Dataset"] --> SPLIT{" "}
    
    subgraph Eagle2["Eagle-2 Workflow"]
        SPLIT -->|"Eagle-2"| E2_DATAGEN["scripts/datagen_eagle2.sh"]
        E2_DATAGEN --> E2_CACHE[".pt files<br/>input_ids<br/>hidden_states (last layer)<br/>loss_mask"]
        E2_CACHE --> E2_TRAIN["scripts/train_eagle2.sh"]
        E2_TRAIN --> E2_MODEL["Eagle-2 Checkpoint"]
    end
    
    subgraph Eagle3["Eagle-3 Workflow"]
        SPLIT -->|"Eagle-3"| E3_FREQ["freq_map/generate_freq.py<br/>Generate d2t/t2d"]
        E3_FREQ --> E3_DATAGEN["scripts/datagen_eagle3.sh"]
        E3_DATAGEN --> E3_CACHE[".pt files<br/>input_ids<br/>hidden_states (multi-layer)<br/>loss_mask<br/>freq_maps"]
        E3_CACHE --> E3_TRAIN["scripts/train_eagle3.sh"]
        E3_TRAIN --> E3_MODEL["Eagle-3 Checkpoint"]
    end
```

**Key Script Differences:**

| Component | Eagle-2 | Eagle-3 |
|-----------|---------|---------|
| Frequency Mapping | Not required | `freq_map/generate_freq.py` |
| Data Generation | `scripts/datagen_eagle2.sh` | `scripts/datagen_eagle3.sh` |
| Hidden State Layers | Last layer only | Multiple layers (2, middle, -2, -1) |
| Training Script | `scripts/train_eagle2.sh` | `scripts/train_eagle3.sh` |
| Trainer Module | `eagle_trainer.py` | `eagle3_trainer.py` |

Sources: [eagle-train/README.md:33-56]()

---

## Training Process Overview

### Phase 1: Dataset Creation (Optional)

The first phase aggregates multiple conversational datasets into a unified format. The `create_mixed_dataset.py` script combines:
- **ShareGPT_V4.3**: Multi-turn conversations
- **UltraChat_200k**: Instruction-following dialogues
- **OpenThoughts2-1M**: Chain-of-thought reasoning data

This phase is optional because pre-processed datasets can be downloaded directly from HuggingFace:

```bash
huggingface-cli download Qinghao/eagle-mix --repo-type dataset --local-dir /path/to/your/directory
```

See [Creating Mixed Datasets](#4.1.1) for detailed documentation on dataset creation and customization options.

### Phase 2: Model-Specific Preprocessing

**For Eagle-3 Only**: Generate vocabulary frequency mappings that optimize token prediction by creating bidirectional mappings between draft and target vocabularies:

```bash
python freq_map/generate_freq.py
```

This produces `d2t` (draft-to-target) and `t2d` (target-to-draft) mapping files used during training. See [Frequency Mapping for Eagle-3](#4.3.1) for implementation details.

### Phase 3: Hidden State Extraction

This phase caches hidden states from the base model (Llama or Qwen) by running forward passes on the conversational data. The process is distributed across compute nodes using Slurm:

```bash
# Eagle-2 example
srun -J datagen -N 1 --exclusive bash scripts/datagen_eagle2.sh
```

The output is a set of `.pt` (PyTorch) files containing:
- `input_ids`: Tokenized conversation sequences
- `hidden_states`: Cached activations from specified layers
- `loss_mask`: Masks indicating which tokens to compute loss on

See [Data Generation Pipeline](#4.1.2) for detailed configuration options and the structure of processed data files.

### Phase 4: Distributed Training

The final phase trains the Eagle model using DeepSpeed with ZeRO-3 optimization:

```bash
# Eagle-2 example
srun -J eagle -N 1 --exclusive bash scripts/train_eagle2.sh
```

Training uses:
- **DeepSpeed ZeRO-3**: For efficient distributed training with model parallelism
- **Mixed precision**: FP16/BF16 for faster computation
- **Gradient checkpointing**: To reduce memory footprint
- **Configurable epochs**: Pre-set to large values; users should stop when convergence is achieved

The trained model is saved as checkpoints that can be uploaded to HuggingFace Hub or used directly in FastRL training. See [DeepSpeed Configuration](#5.1) for optimization settings.

Sources: [eagle-train/README.md:17-56]()

---

## Script and Configuration Mapping

The following table maps high-level tasks to specific scripts and configuration files in the `eagle-train/` directory:

### Primary Scripts

```mermaid
graph TB
    subgraph Scripts["eagle-train/scripts/"]
        DATAGEN2["datagen_eagle2.sh"]
        DATAGEN3["datagen_eagle3.sh"]
        TRAIN2["train_eagle2.sh"]
        TRAIN3["train_eagle3.sh"]
    end
    
    subgraph Dataset["eagle-train/dataset/"]
        CREATE["create_mixed_dataset.py"]
    end
    
    subgraph FreqMap["eagle-train/freq_map/"]
        FREQ["generate_freq.py"]
    end
    
    subgraph Trainers["eagle-train/trainers/"]
        TRAINER2["eagle_trainer.py"]
        TRAINER3["eagle3_trainer.py"]
    end
    
    subgraph DataGen["eagle-train/datagen/"]
        DATAGEN["eagle_datagen.py"]
    end
    
    subgraph Config["eagle-train/config/"]
        DS["ds_config.json"]
        DATAGEN_CFG["datagen_config.yaml"]
    end
    
    CREATE -.creates.-> MIXED["eagle-mix dataset"]
    MIXED --> DATAGEN2
    MIXED --> DATAGEN3
    
    FREQ -.generates.-> MAPS["d2t/t2d mappings"]
    MAPS --> DATAGEN3
    
    DATAGEN2 --> DATAGEN
    DATAGEN3 --> DATAGEN
    DATAGEN -.produces.-> PT["cached .pt files"]
    
    PT --> TRAIN2
    PT --> TRAIN3
    
    TRAIN2 --> TRAINER2
    TRAIN3 --> TRAINER3
    
    DS -.configures.-> TRAINER2
    DS -.configures.-> TRAINER3
    DATAGEN_CFG -.configures.-> DATAGEN
```

### File Organization

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `eagle-train/dataset/` | Dataset preparation | `create_mixed_dataset.py` |
| `eagle-train/freq_map/` | Frequency mapping (Eagle-3) | `generate_freq.py` |
| `eagle-train/datagen/` | Hidden state extraction | `eagle_datagen.py` |
| `eagle-train/trainers/` | Model training | `eagle_trainer.py`, `eagle3_trainer.py` |
| `eagle-train/scripts/` | Execution scripts | `datagen_eagle2.sh`, `train_eagle2.sh`, etc. |
| `eagle-train/config/` | Configuration files | `ds_config.json`, `datagen_config.yaml` |
| `eagle-train/models/` | Model configurations | Eagle-Llama-3-8B, Eagle-Qwen2.5-32B, etc. |

Sources: [eagle-train/README.md:1-59]()

---

## Integration with FastRL

Once trained, Eagle models integrate into the FastRL ecosystem to accelerate RL training:

```mermaid
graph LR
    subgraph EagleTrain["Eagle Training System"]
        EAGLE_PIPE["4-Phase Training Pipeline"]
        EAGLE_PIPE --> CHECKPOINT["Eagle Model Checkpoint"]
    end
    
    subgraph FastRL["FastRL RL Training"]
        CHECKPOINT --> LOAD["Load Eagle Model<br/>in verl/"]
        LOAD --> ROLLOUT["Rollout Engine<br/>SGLang + Adaptive SD"]
        ROLLOUT --> TARGET["Target Model<br/>GRPO Training"]
        TARGET -.updates.-> DRAFTER["Adaptive Drafter Training"]
        DRAFTER -.realigns.-> LOAD
    end
    
    CHECKPOINT --> HF["HuggingFace Hub<br/>Qwen2.5-7B-Eagle-RL<br/>Qwen2.5-32B-Eagle-RL"]
    HF --> LOAD
```

**Integration Points:**

1. **Pre-trained Models**: Eagle models are loaded from HuggingFace Hub at the start of RL training
2. **Speculative Decoding**: During rollout generation, the Eagle model produces draft tokens that the target model verifies
3. **Adaptive Training**: As the target model evolves through RL updates, the Eagle model is continuously realigned using spare GPU resources
4. **Lossless Guarantee**: The speculative decoding mechanism never changes the token distribution, ensuring RL algorithm correctness

The separation between Eagle training and RL training allows:
- **Independent optimization**: Eagle models can be improved without modifying the RL pipeline
- **Reusable drafters**: A single Eagle model can be used across multiple RL experiments
- **Modular development**: Different teams can work on draft models and RL algorithms independently

For details on how Eagle models are used during RL training, see [Adaptive Rollout Engine](#3.2) and [Adaptive Drafter Training](#3.3).

Sources: [eagle-train/README.md:1-59]()

---

## Installation and Environment

The Eagle training system requires a separate Python environment with specific dependencies:

```bash
# Create environment
conda create --name eagle python=3.10
conda activate eagle

# Install eagle-train
pip install -e .

# Install flash_attn for efficient attention computation
pip install https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/flash_attn-2.7.4.post1+cu12torch2.6cxx11abiTRUE-cp310-cp310-linux_x86_64.whl
```

The system is designed to run in HPC environments with:
- **Slurm workload manager**: For distributed job scheduling
- **Multi-node support**: Data generation and training can span multiple nodes
- **GPU requirements**: CUDA-capable GPUs for training and hidden state extraction

For complete installation instructions, see [Installation](#2.1).

Sources: [eagle-train/README.md:3-14]()

---

## Next Steps

To proceed with Eagle model training:

1. **Set up the environment**: Follow the installation instructions in [Installation](#2.1)
2. **Prepare your dataset**: Review [Dataset Preparation](#4.1) for data processing steps
3. **Choose your variant**: Decide between Eagle-2 and Eagle-3 based on your model size and performance requirements
4. **Configure training**: Customize DeepSpeed and training parameters in [Configuration Reference](#5)
5. **Execute the pipeline**: Run the four-phase training process documented in child pages [4.1](#4.1) through [4.4](#4.4)

For multi-node training and advanced optimization techniques, see [Distributed Training](#8.1) and [Performance Optimization](#8.3).

---

