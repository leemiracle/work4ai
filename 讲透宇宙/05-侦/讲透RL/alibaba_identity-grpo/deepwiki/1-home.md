<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 1 Home · fetched 2026-12-07 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



## Purpose and Scope

This wiki documents the Identity-GRPO system, a reinforcement learning pipeline for optimizing multi-human identity-preserving video generation. This page provides a high-level overview of the system architecture, key components, and workflow. For detailed setup instructions, see [Installation](#2.1). For understanding the core algorithms, see [Core Concepts](#3).

**Sources:** [README.md:1-20]()

---

## What is Identity-GRPO

Identity-GRPO is a human feedback-driven optimization framework that enhances video generation models (VACE, Phantom) to maintain consistent identities across multiple characters in dynamic interactions. The system combines:

- **Reward Model**: A vision-language model (`VideoVLMRewardInference`) trained on preference data to score identity consistency
- **GRPO Algorithm**: A Generalized Reinforcement Learning variant that optimizes video generation policies through PPO and KL divergence constraints
- **LoRA Adaptation**: Parameter-efficient fine-tuning that adapts pretrained models without full retraining

The system achieves up to **18.9% improvement** in human consistency metrics over baseline methods by iteratively generating videos, evaluating identity preservation, and updating the generation policy.

**Sources:** [README.md:19-20](), [README.md:102-105]()

---

## System Architecture

The Identity-GRPO system consists of three primary subsystems that interact through a reinforcement learning loop:

```mermaid
graph TB
    subgraph BaseModels["Foundation Models"]
        VACE["VACE 1.3B Base<br/>Wan-AI/Wan2.1-VACE-1.3B-diffusers"]
        QWEN["Qwen2.5-VL-3B<br/>Qwen/Qwen2.5-VL-3B-Instruct"]
    end
    
    subgraph RewardSystem["Reward System"]
        RewardInference["VideoVLMRewardInference<br/>vace_reward/inference.py"]
        RewardWeights["Reward Model Weights<br/>outputs/identity_reward/"]
        
        RewardWeights --> RewardInference
        QWEN -.foundation.-> RewardInference
    end
    
    subgraph TrainingPipeline["GRPO Training Pipeline"]
        TrainScript["train_wan2_1_vace.py"]
        TrainConfig["config/base.py<br/>config/dgx.py"]
        TrainData["train.csv<br/>dataset/generated_img/"]
        LoRAWeights["LoRA Weights<br/>outputs/identity_grpo/ckpt/vace/lora/"]
        
        TrainData --> TrainScript
        TrainConfig --> TrainScript
        VACE --> TrainScript
        RewardInference --> TrainScript
        TrainScript --> LoRAWeights
    end
    
    subgraph InferencePipeline["Video Generation"]
        TestScript["test_wan2_1_vace.py"]
        TestData["test.csv<br/>dataset/generated_img/"]
        OutputVideos["Generated Videos<br/>outputs/identity_grpo/save_video_test/"]
        
        TestData --> TestScript
        TrainConfig --> TestScript
        VACE --> TestScript
        LoRAWeights --> TestScript
        TestScript --> OutputVideos
    end
    
    style RewardSystem fill:#f5f5f5
    style TrainingPipeline fill:#f5f5f5
    style InferencePipeline fill:#f5f5f5
```

**Diagram: Identity-GRPO System Components and Data Flow**

This architecture separates video generation (VACE) from reward evaluation (Qwen2.5-VL), enabling independent optimization of each component. The training pipeline iteratively samples videos, scores them, and updates the policy through LoRA weights.

**Sources:** [README.md:38-64](), Diagram 1 from system architecture

---

## Key Components

### Core Modules and Scripts

| Component | File Path | Purpose |
|-----------|-----------|---------|
| **Reward Inference** | `vace_reward/inference.py` | `VideoVLMRewardInference` class for scoring identity consistency |
| **Training Script** | `train_wan2_1_vace.py` | GRPO training loop implementation |
| **Inference Script** | `test_wan2_1_vace.py` | Video generation with trained LoRA weights |
| **Training Config** | `config/base.py` | Hyperparameters (learning rate, PPO clip, KL beta) |
| **System Config** | `config/dgx.py` | Model paths, dataset locations, output directories |
| **GRPO Engine** | `flow_grpo/` | Data processing, reward models, diffusers patches |

**Sources:** [README.md:60-100](), [vace_reward/inference.py:30-67]()

### Reward Model Architecture

```mermaid
graph LR
    Input["Input Data"]
    RefImages["Reference Images<br/>reference_img001.jpg, reference_img002.jpg"]
    GenVideo["Generated Video<br/>.mp4 files"]
    Prompt["Text Prompt<br/>scene description"]
    
    Input --> RefImages
    Input --> GenVideo
    Input --> Prompt
    
    Processor["processor.apply_chat_template<br/>prepare_batch method"]
    RefImages --> Processor
    GenVideo --> Processor
    Prompt --> Processor
    
    VLMBackbone["Qwen2VLRewardModel<br/>32-layer vision encoder<br/>36-layer language model"]
    Processor --> VLMBackbone
    
    RewardHead["Reward Head<br/>model.call return_dict=True"]
    VLMBackbone --> RewardHead
    
    Score["Identity Score<br/>rewards[0].item"]
    RewardHead --> Score
```

**Diagram: VideoVLMRewardInference Processing Pipeline**

The `VideoVLMRewardInference` class ([vace_reward/inference.py:30-207]()) processes reference images and generated videos through the Qwen2.5-VL backbone to produce scalar identity consistency scores. The `prepare_batch` method ([vace_reward/inference.py:117-181]()) handles multimodal input formatting with configurable FPS, frame count, and resolution.

**Sources:** [vace_reward/inference.py:30-207](), Diagram 3 from system architecture

---

## Training and Inference Workflow

### GRPO Training Loop

The training process implemented in `train_wan2_1_vace.py` follows this sequence:

```mermaid
sequenceDiagram
    participant Config as "config/base.py<br/>config/dgx.py"
    participant TrainCSV as "train.csv"
    participant GRPO as "train_wan2_1_vace.py"
    participant Sampler as "VACE Model<br/>+ LoRA"
    participant Reward as "VideoVLMRewardInference"
    participant Checkpoint as "outputs/identity_grpo/ckpt/"
    
    Config->>GRPO: "Load hyperparameters<br/>lr, batch_size, epochs"
    TrainCSV->>GRPO: "Load ref_paths + prompts"
    
    loop "GRPO Optimization (num_epochs)"
        GRPO->>Sampler: "Generate video batch"
        Sampler-->>GRPO: "Generated videos + log_probs"
        
        GRPO->>Reward: "__call__(ref_paths, video_paths, prompts)"
        Reward-->>GRPO: "Identity scores (rewards)"
        
        GRPO->>GRPO: "Compute advantages<br/>PPO loss + KL loss"
        GRPO->>Sampler: "Update LoRA weights"
        
        alt "Every 5 epochs"
            GRPO->>Checkpoint: "Save LoRA checkpoint"
        end
    end
```

**Diagram: GRPO Training Workflow**

The training script loads configuration from `config/base.py` and `config/dgx.py`, then iteratively generates videos, evaluates them with `VideoVLMRewardInference.__call__()`, and updates the policy. Checkpoints are saved every 5 epochs to `outputs/identity_grpo/ckpt/vace/lora/`.

**Sources:** [README.md:92-100](), Diagram 2 from system architecture

### Inference Process

To generate videos using trained weights:

1. Set `train.lora_path` in `config/base.py` to the checkpoint directory ([README.md:74-78]())
2. Prepare test data in `dataset/generated_img/test.csv` ([README.md:69-71]())
3. Execute `test_wan2_1_vace.py` with Accelerate ([README.md:82-87]())
4. Videos are saved to `outputs/identity_grpo/save_video_test/vace/`

**Example command:**
```bash
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=1 --main_process_port 29501 \
  test_wan2_1_vace.py --config config/dgx.py:vace
```

**Sources:** [README.md:73-87]()

---

## Directory Structure

The system organizes models and outputs in a structured hierarchy:

```
identity_grpo/
├── config/
│   ├── base.py              # Training hyperparameters
│   └── dgx.py               # System paths and model locations
├── dataset/
│   └── generated_img/
│       ├── train.csv        # Training data manifest
│       └── test.csv         # Test data manifest
├── outputs/
│   ├── identity_grpo/
│   │   ├── ckpt/vace/lora/  # Trained LoRA weights
│   │   ├── logs/vace/       # TensorBoard logs
│   │   ├── save_video_train/# Training sample videos
│   │   └── save_video_test/ # Inference output videos
│   └── identity_reward/
│       ├── checkpoint-xxx/  # Reward model checkpoint
│       ├── config.json      # Data and training config
│       └── model_config.json# Model architecture config
├── vace_reward/
│   └── inference.py         # VideoVLMRewardInference class
├── flow_grpo/               # GRPO implementation modules
├── train_wan2_1_vace.py     # Training entrypoint
└── test_wan2_1_vace.py      # Inference entrypoint
```

**Sources:** [README.md:38-56]()

---

## Dataset Format

Training and test datasets use CSV format with the following structure:

| Column | Description | Example |
|--------|-------------|---------|
| `ref_paths` | List of reference image paths | `["dataset/generated_img/reference_img001.jpg", "dataset/generated_img/reference_img002.jpg"]` |
| `prompt` | Scene description for video generation | "Two people eating at a dining table..." |

The `VideoVLMRewardInference.prepare_batch()` method ([vace_reward/inference.py:117-181]()) processes these inputs along with generated video paths to create multimodal inputs for reward evaluation.

**Sources:** [README.md:68-71](), [vace_reward/inference.py:117-181]()

---

## Navigating This Documentation

This wiki is organized into the following main sections:

- **[Getting Started](#2)**: Environment setup, model downloads, and quick start tutorial
- **[Core Concepts](#3)**: System architecture, reward model design, and GRPO algorithm details
- **[User Guides](#4)**: Step-by-step instructions for inference, training, and data preparation
- **[Configuration Reference](#5)**: Complete documentation of all configuration parameters
- **[API Reference](#6)**: Detailed API documentation for key classes and functions
- **[Module Documentation](#7)**: Internal module structure and component details
- **[Advanced Topics](#8)**: Multi-GPU training, custom rewards, and system extensions
- **[Reference](#9)**: License, citation, and example assets

For immediate use, start with [Installation](#2.1) and [Quick Start Tutorial](#2.3). For understanding the system design, see [System Architecture](#3.1) and [GRPO Training Process](#3.3).

**Sources:** Table of contents from context

---

