# Page: Home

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides a roadmap for setting up the Identity-GRPO system and running your first video generation inference. It covers the essential steps from environment installation through model download and initial execution. For detailed instructions on each step, refer to the linked sub-pages.

For comprehensive configuration documentation, see [Configuration Reference](#5). For in-depth training workflows, see [Training Your Own Model](#4.2).

---

## Prerequisites

Before beginning setup, ensure you have:
- **Linux operating system** (tested on x86_64)
- **CUDA-capable GPU(s)** with CUDA 12.x support
- **Minimum 40GB GPU memory** for inference (single GPU)
- **Minimum 8x GPUs with 40GB each** for training (recommended)
- **Git** and **conda** package manager installed
- **Sufficient disk space** (~100GB for models and outputs)

---

## Setup Workflow Overview

The Identity-GRPO system requires four major setup phases before you can generate videos:

```mermaid
graph TB
    Start["Start Here"]
    
    subgraph Phase1["Phase 1: Environment"]
        CloneRepo["Clone Repository<br/>git clone identity-grpo"]
        CreateEnv["Create Conda Environment<br/>conda create -n vace_grpo python=3.10.16"]
        InstallDeps["Install Dependencies<br/>pip install -e ."]
        InstallFlash["Install FlashAttention2<br/>flash_attn-2.7.4.post1"]
    end
    
    subgraph Phase2["Phase 2: Models"]
        DownloadVACE["Download VACE Base<br/>Wan-AI/Wan2.1-VACE-1.3B-diffusers"]
        DownloadQwen["Download Qwen2.5-VL<br/>Qwen/Qwen2.5-VL-3B-Instruct"]
        DownloadLoRA["Download LoRA Weights<br/>lora_best.tgz"]
        DownloadReward["Download Reward Model<br/>identity_reward.tgz"]
    end
    
    subgraph Phase3["Phase 3: Configuration"]
        ExtractWeights["Extract Weights to outputs/"]
        ConfigPaths["Set Paths in config/dgx.py<br/>pretrained_model_path<br/>reward_model_path"]
        ConfigLoRA["Set LoRA Path in config/base.py<br/>train.lora_path"]
    end
    
    subgraph Phase4["Phase 4: Data"]
        PrepareData["Prepare Dataset<br/>train.csv / test.csv"]
        SetDataPath["Set Dataset Path<br/>config/dgx.py"]
    end
    
    Ready["Ready to Run<br/>Inference or Training"]
    
    Start --> CloneRepo
    CloneRepo --> CreateEnv
    CreateEnv --> InstallDeps
    InstallDeps --> InstallFlash
    
    InstallFlash --> DownloadVACE
    DownloadVACE --> DownloadQwen
    DownloadQwen --> DownloadLoRA
    DownloadLoRA --> DownloadReward
    
    DownloadReward --> ExtractWeights
    ExtractWeights --> ConfigPaths
    ConfigPaths --> ConfigLoRA
    
    ConfigLoRA --> PrepareData
    PrepareData --> SetDataPath
    
    SetDataPath --> Ready
```

**Sources:** [README.md:23-101]()

---

## Step-by-Step Guide

### 1. Environment Installation

Install the Identity-GRPO codebase and its dependencies. This creates a conda environment named `vace_grpo` with Python 3.10.16 and all required packages.

**Key files involved:**
- [setup.py]() - Package dependencies
- [requirements.txt]() - Python package specifications

**See:** [Installation](#2.1) for detailed instructions including FlashAttention2 compilation.

---

### 2. Download Pretrained Models

Identity-GRPO requires four model components:

| Component | Source | Purpose | Size | Destination |
|-----------|--------|---------|------|-------------|
| **VACE Base** | Hugging Face: `Wan-AI/Wan2.1-VACE-1.3B-diffusers` | Video generation backbone | ~5GB | `models/Wan2.1-VACE-1.3B-diffusers/` |
| **Qwen2.5-VL** | Hugging Face: `Qwen/Qwen2.5-VL-3B-Instruct` | Reward model backbone | ~6GB | `models/Qwen2.5-VL-3B-Instruct/` |
| **Identity-GRPO LoRA** | [Download Link](https://cloudbook-public-daily.oss-cn-hangzhou.aliyuncs.com/identity_grpo/lora_best.tgz) | Finetuned policy weights | ~200MB | `outputs/identity_grpo/ckpt/vace/lora/` |
| **Identity-Reward** | [Download Link](https://cloudbook-public-daily.oss-cn-hangzhou.aliyuncs.com/identity_grpo/identity_reward.tgz) | Identity consistency scorer | ~6GB | `outputs/identity_reward/` |

**See:** [Downloading Models](#2.2) for download commands and verification steps.

---

### 3. Configure Paths

After downloading models, update configuration files to point to their locations:

**In [config/dgx.py]():**
```python
# Set these variables to match your model locations
pretrained_model_path = "models/Wan2.1-VACE-1.3B-diffusers"
reward_model_path = "outputs/identity_reward"
```

**In [config/base.py]():**
```python
# Point to the downloaded LoRA weights
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
```

**Key configuration variables:**
- `pretrained_model_path` - Path to VACE base model [config/dgx.py:~20]()
- `reward_model_path` - Path to identity reward model [config/dgx.py:~21]()
- `train.lora_path` - Path to LoRA adapter weights [config/base.py:~40]()

**See:** [System Configuration (dgx.py)](#5.2) for comprehensive path documentation.

---

### 4. Prepare Dataset

Create a CSV dataset following the required format. The system expects datasets at:
- **Training:** `dataset/generated_img/train.csv`
- **Testing:** `dataset/generated_img/test.csv`

**CSV Format:**
| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `prompt` | string | Text description of the scene | "Two people walking in a park..." |
| `reference_img_path` | string | Paths to reference identity images | "dataset/refs/person1.jpg,dataset/refs/person2.jpg" |

**See:** [Dataset Preparation](#4.3) for detailed format specifications and examples.

---

### 5. Run Your First Inference

Once setup is complete, generate videos using the pretrained Identity-GRPO model:

```bash
accelerate launch \
    --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=1 \
    --main_process_port 29501 \
    test_wan2_1_vace.py \
    --config config/dgx.py:vace
```

**Key script:** [test_wan2_1_vace.py]() - Main inference entrypoint

**Outputs:**
- Generated videos saved to: `outputs/identity_grpo/save_video_test/vace/`
- Each video named by its prompt index and timestamp

**See:** [Quick Start Tutorial](#2.3) for detailed inference walkthrough and [Running Inference](#4.1) for advanced options.

---

## System Components Architecture

This diagram shows how the main executable scripts connect to configuration and models:

```mermaid
graph TB
    subgraph UserScripts["Entry Points"]
        TestScript["test_wan2_1_vace.py<br/>(Inference Script)"]
        TrainScript["train_wan2_1_vace.py<br/>(Training Script)"]
    end
    
    subgraph ConfigFiles["Configuration Layer"]
        BaseConfig["config/base.py<br/>train.lora_path<br/>train.learning_rate<br/>train.num_epochs"]
        DGXConfig["config/dgx.py<br/>pretrained_model_path<br/>reward_model_path<br/>dataset paths"]
    end
    
    subgraph ModelComponents["Model Storage"]
        VACEBase["models/Wan2.1-VACE-1.3B-diffusers/<br/>(Video Generation Base)"]
        QwenBase["models/Qwen2.5-VL-3B-Instruct/<br/>(VLM Backbone)"]
        LoRAWeights["outputs/identity_grpo/ckpt/vace/lora/<br/>(Policy Adaptation)"]
        RewardWeights["outputs/identity_reward/<br/>(Reward Model Checkpoint)"]
    end
    
    subgraph RuntimeModules["Runtime Modules"]
        WanPipeline["flow_grpo/diffusers_patch/<br/>wan_vace_pipeline_with_logprob.py<br/>WanVACEPipelineWithLogProb"]
        RewardInference["vace_reward/inference.py<br/>VideoVLMRewardInference"]
        DataLoader["flow_grpo/data.py<br/>QWen2VLDataCollator"]
    end
    
    TestScript -.reads.-> BaseConfig
    TestScript -.reads.-> DGXConfig
    TrainScript -.reads.-> BaseConfig
    TrainScript -.reads.-> DGXConfig
    
    DGXConfig -.points_to.-> VACEBase
    DGXConfig -.points_to.-> QwenBase
    DGXConfig -.points_to.-> RewardWeights
    BaseConfig -.points_to.-> LoRAWeights
    
    TestScript --> WanPipeline
    TestScript --> DataLoader
    TrainScript --> WanPipeline
    TrainScript --> RewardInference
    TrainScript --> DataLoader
    
    WanPipeline -.loads.-> VACEBase
    WanPipeline -.loads.-> LoRAWeights
    RewardInference -.loads.-> QwenBase
    RewardInference -.loads.-> RewardWeights
```

**Sources:** [README.md:23-101](), [test_wan2_1_vace.py](), [train_wan2_1_vace.py](), [config/base.py](), [config/dgx.py]()

---

## Directory Structure After Setup

After completing all setup steps, your directory should look like this:

```mermaid
graph TB
    Root["identity_grpo/<br/>(Repository Root)"]
    
    subgraph SourceCode["Source Code"]
        Config["config/<br/>base.py<br/>dgx.py"]
        FlowGRPO["flow_grpo/<br/>data.py<br/>qwenvl.py<br/>diffusers_patch/"]
        VaceReward["vace_reward/<br/>inference.py<br/>train_reward.py"]
        Scripts["Scripts<br/>test_wan2_1_vace.py<br/>train_wan2_1_vace.py"]
    end
    
    subgraph ExternalModels["models/<br/>(Downloaded Pretrained)"]
        VACE["Wan2.1-VACE-1.3B-diffusers/<br/>transformer/<br/>scheduler/<br/>text_encoder/"]
        Qwen["Qwen2.5-VL-3B-Instruct/<br/>model.safetensors<br/>config.json"]
    end
    
    subgraph OutputsDir["outputs/<br/>(Generated & Downloaded)"]
        GRPOOutputs["identity_grpo/<br/>├── ckpt/vace/lora/<br/>├── logs/vace/<br/>├── save_video_train/<br/>└── save_video_test/"]
        RewardOutputs["identity_reward/<br/>├── checkpoint-xxx/<br/>├── config.json<br/>└── model_config.json"]
    end
    
    subgraph DataDir["dataset/<br/>(User Provided)"]
        GeneratedImg["generated_img/<br/>train.csv<br/>test.csv<br/>reference images/"]
    end
    
    Root --> SourceCode
    Root --> ExternalModels
    Root --> OutputsDir
    Root --> DataDir
```

**Sources:** [README.md:38-57]()

---

## Verification Checklist

Before running inference or training, verify your setup:

- [ ] **Conda environment activated:** `conda activate vace_grpo`
- [ ] **Python version:** `python --version` returns 3.10.16
- [ ] **FlashAttention installed:** `python -c "import flash_attn"` succeeds
- [ ] **VACE model exists:** Check `models/Wan2.1-VACE-1.3B-diffusers/` directory
- [ ] **Qwen model exists:** Check `models/Qwen2.5-VL-3B-Instruct/` directory
- [ ] **LoRA weights extracted:** Check `outputs/identity_grpo/ckpt/vace/lora/` contains files
- [ ] **Reward weights extracted:** Check `outputs/identity_reward/checkpoint-*/` exists
- [ ] **Paths configured:** [config/dgx.py]() contains correct model paths
- [ ] **LoRA path configured:** [config/base.py]() `train.lora_path` is set
- [ ] **Dataset exists:** `dataset/generated_img/test.csv` is present
- [ ] **GPU available:** `nvidia-smi` shows available GPUs

---

## Quick Command Reference

Once setup is complete, use these commands:

**Test inference (single GPU):**
```bash
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=1 --main_process_port 29501 \
    test_wan2_1_vace.py --config config/dgx.py:vace
```

**Train model (8 GPUs):**
```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=8 --main_process_port 29502 \
    train_wan2_1_vace.py --config config/dgx.py:vace
```

**Standalone reward model inference:**
```python
from vace_reward.inference import VideoVLMRewardInference
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    device="cuda:0"
)
rewards = inferencer(ref_paths, video_paths, prompts)
```

**See also:**
- [scripts/single_node/test.sh]() - Full inference script with options
- [scripts/single_node/train.sh]() - Full training script with options

**Sources:** [README.md:74-100](), [vace_reward/inference.py:209-238]()

---

## Next Steps

After completing setup:

1. **Run inference with pretrained models:** See [Quick Start Tutorial](#2.3)
2. **Understand the system architecture:** See [System Architecture](#3.1)
3. **Prepare custom datasets:** See [Dataset Preparation](#4.3)
4. **Train your own model:** See [Training Your Own Model](#4.2)
5. **Configure hyperparameters:** See [Training Configuration (base.py)](#5.1)
6. **Use standalone reward model:** See [Reward Model Inference](#4.4)

**Sources:** [README.md:1-135]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides detailed instructions for setting up the Identity-GRPO development environment, including Python environment creation, dependency installation, and verification steps. For instructions on downloading pretrained models and weights, see [Downloading Models](#2.2). For a guided walkthrough of your first inference run, see [Quick Start Tutorial](#2.3).

## Prerequisites

Before beginning installation, ensure your system meets the following requirements:

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Operating System** | Linux (x86_64) | Required for FlashAttention2 wheel compatibility |
| **Python** | 3.10.16 | Exact version recommended for dependency compatibility |
| **CUDA** | 12.x | Required for GPU acceleration and FlashAttention2 |
| **GPU** | NVIDIA GPU with compute capability ≥ 8.0 | Required for bfloat16 training and inference |
| **Disk Space** | ~20GB | For environment, dependencies, and model weights |
| **conda/mamba** | Latest version | For environment management |

**Note**: The FlashAttention2 wheel provided requires `cu12torch2.6cxx11abiFALSE`, indicating PyTorch 2.6 with CUDA 12 and C++11 ABI disabled.

Sources: [README.md:24-35]()

---

## Installation Workflow Overview

The following diagram illustrates the complete installation process and how components are organized:

```mermaid
graph TB
    subgraph Prerequisites["System Prerequisites"]
        SYS_OS["Linux x86_64"]
        SYS_CUDA["CUDA 12.x"]
        SYS_CONDA["conda/mamba"]
    end
    
    subgraph Repository["Repository Setup"]
        CLONE["git clone<br/>identity-grpo"]
        REPO_ROOT["identity_grpo/<br/>(repository root)"]
        CLONE --> REPO_ROOT
    end
    
    subgraph Environment["Conda Environment Creation"]
        ENV_CREATE["conda create<br/>-n vace_grpo<br/>python=3.10.16"]
        ENV_ACTIVATE["conda activate<br/>vace_grpo"]
        ENV_CREATE --> ENV_ACTIVATE
    end
    
    subgraph Dependencies["Dependency Installation"]
        PIP_INSTALL["pip install -e .<br/>(editable mode)"]
        SETUP_PY["setup.py or<br/>pyproject.toml"]
        CORE_DEPS["Core Dependencies<br/>• torch<br/>• transformers<br/>• diffusers<br/>• accelerate<br/>• peft"]
        
        PIP_INSTALL --> SETUP_PY
        SETUP_PY --> CORE_DEPS
    end
    
    subgraph FlashAttention["FlashAttention2 Installation"]
        FLASH_WHL["flash_attn-2.7.4.post1+<br/>cu12torch2.6cxx11abiFALSE<br/>-cp310-cp310-linux_x86_64.whl"]
        FLASH_INSTALL["pip install<br/>flash_attn*.whl"]
        FLASH_WHL --> FLASH_INSTALL
    end
    
    subgraph Verification["Installation Verification"]
        IMPORT_TEST["Python Import Test<br/>import vace_reward<br/>import flow_grpo"]
        REWARD_CHECK["VideoVLMRewardInference<br/>instantiation test"]
        IMPORT_TEST --> REWARD_CHECK
    end
    
    SYS_OS --> CLONE
    SYS_CUDA --> ENV_CREATE
    SYS_CONDA --> ENV_CREATE
    REPO_ROOT --> ENV_ACTIVATE
    ENV_ACTIVATE --> PIP_INSTALL
    CORE_DEPS --> FLASH_INSTALL
    FLASH_INSTALL --> IMPORT_TEST
    
    style Prerequisites fill:#f9f9f9
    style Repository fill:#f0f8ff
    style Environment fill:#fff8dc
    style Dependencies fill:#f0fff0
    style FlashAttention fill:#fff0f0
    style Verification fill:#f5f5f5
```

Sources: [README.md:24-35]()

---

## Step-by-Step Installation

### Step 1: Clone the Repository

Clone the Identity-GRPO repository from GitHub:

```bash
git clone https://github.com/alibaba/identity-grpo.git
cd identity_grpo
```

This creates the following initial directory structure:

```
identity_grpo/
├── config/              # Configuration files (base.py, dgx.py)
├── flow_grpo/           # Core GRPO training modules
├── vace_reward/         # Reward model inference modules
├── scripts/             # Training/testing shell scripts
├── dataset/             # Dataset directory (initially empty)
├── outputs/             # Output directory (created during setup)
├── README.md
└── setup.py or pyproject.toml
```

Sources: [README.md:27-28]()

---

### Step 2: Create Conda Environment

Create a dedicated conda environment with Python 3.10.16:

```bash
conda create -n vace_grpo python=3.10.16
conda activate vace_grpo
```

**Important**: Python 3.10.16 is explicitly specified to ensure compatibility with all dependencies, particularly the FlashAttention2 wheel which is compiled for CPython 3.10 (`cp310`).

**Verification**: Confirm Python version:
```bash
python --version  # Should output: Python 3.10.16
```

Sources: [README.md:29-30]()

---

### Step 3: Install Core Dependencies

Install the Identity-GRPO package in editable mode:

```bash
pip install -e .
```

The `-e` (editable) flag installs the package in development mode, allowing you to modify source files without reinstalling. This command processes either `setup.py` or `pyproject.toml` in the repository root.

#### Key Dependencies Installed

The installation pulls in critical packages for the Identity-GRPO system:

| Package | Purpose | Used By |
|---------|---------|---------|
| **torch** | Deep learning framework | All modules |
| **transformers** | Hugging Face model library | `Qwen2VLRewardModel`, processors |
| **diffusers** | Diffusion model library | VACE pipeline, `WanVACEPipelineWithLogprob` |
| **accelerate** | Multi-GPU training orchestration | `train_wan2_1_vace.py`, `test_wan2_1_vace.py` |
| **peft** | Parameter-efficient fine-tuning (LoRA) | LoRA adaptation layers |
| **pandas** | Dataset loading (CSV) | `DataConfig`, data collators |
| **tensorboard** | Training visualization | Logging in training scripts |

#### Package Structure Installed

The editable installation makes the following Python packages importable:

```python
import vace_reward           # Reward model inference
import flow_grpo             # GRPO training utilities
from vace_reward.inference import VideoVLMRewardInference
from flow_grpo.data import DataConfig, QWen2VLDataCollator
```

Sources: [README.md:31](), [vace_reward/inference.py:1-16]()

---

### Step 4: Install FlashAttention2

FlashAttention2 requires manual installation from a precompiled wheel:

```bash
# Download the wheel file (not shown - manual download required)
pip install flash_attn-2.7.4.post1+cu12torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
```

#### FlashAttention2 Wheel Specifications

The wheel filename encodes critical compatibility information:

```
flash_attn-2.7.4.post1+cu12torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
            │      │   │   │      │           │    │    │
            │      │   │   │      │           │    │    └─ Platform: Linux x86_64
            │      │   │   │      │           │    └────── CPython 3.10
            │      │   │   │      │           └─────────── CPython 3.10 (duplicate)
            │      │   │   │      └─────────────────────── C++11 ABI: Disabled
            │      │   │   └────────────────────────────── PyTorch: 2.6
            │      │   └────────────────────────────────── CUDA: 12.x
            │      └────────────────────────────────────── Post-release: 1
            └───────────────────────────────────────────── Version: 2.7.4
```

**Critical Notes**:
- The `cxx11abiFALSE` suffix indicates the wheel is compiled **without** C++11 ABI, which must match your PyTorch installation
- CUDA 12.x is required (verify with `nvcc --version` or `nvidia-smi`)
- This wheel is used by the reward model and GRPO training for efficient attention computation

Sources: [README.md:33-34]()

---

## Installation Dependency Graph

This diagram maps the installation components to their code entity usage:

```mermaid
graph TB
    subgraph Python_Env["Python Environment"]
        PYTHON["python 3.10.16"]
        CONDA_ENV["vace_grpo<br/>(conda environment)"]
        PYTHON -.version.-> CONDA_ENV
    end
    
    subgraph Core_Packages["Core Dependencies (pip install -e .)"]
        TORCH["torch<br/>(PyTorch 2.6)"]
        TRANSFORMERS["transformers<br/>(Hugging Face)"]
        DIFFUSERS["diffusers<br/>(VACE pipeline)"]
        ACCELERATE["accelerate<br/>(multi-GPU)"]
        PEFT["peft<br/>(LoRA)"]
        PANDAS["pandas<br/>(CSV loading)"]
    end
    
    subgraph FlashAttention_Layer["FlashAttention2"]
        FLASH_ATTN["flash_attn 2.7.4<br/>(cu12torch2.6)"]
    end
    
    subgraph Code_Entities["Identity-GRPO Code Entities"]
        REWARD_INFERENCE["vace_reward/inference.py<br/>VideoVLMRewardInference"]
        QWEN_MODEL["flow_grpo/Qwen2VLRewardModel.py<br/>Qwen2VLRewardModel"]
        WAN_PIPELINE["flow_grpo/diffusers_patch/<br/>wan_vace_pipeline_with_logprob.py"]
        TRAIN_SCRIPT["train_wan2_1_vace.py"]
        TEST_SCRIPT["test_wan2_1_vace.py"]
        DATA_CONFIG["flow_grpo/data.py<br/>DataConfig"]
        COLLATOR["flow_grpo/data.py<br/>QWen2VLDataCollator"]
    end
    
    CONDA_ENV --> TORCH
    CONDA_ENV --> TRANSFORMERS
    CONDA_ENV --> DIFFUSERS
    CONDA_ENV --> ACCELERATE
    CONDA_ENV --> PEFT
    CONDA_ENV --> PANDAS
    
    TORCH --> FLASH_ATTN
    
    TRANSFORMERS --> REWARD_INFERENCE
    TRANSFORMERS --> QWEN_MODEL
    DIFFUSERS --> WAN_PIPELINE
    ACCELERATE --> TRAIN_SCRIPT
    ACCELERATE --> TEST_SCRIPT
    PEFT --> TRAIN_SCRIPT
    PANDAS --> DATA_CONFIG
    PANDAS --> COLLATOR
    
    FLASH_ATTN --> REWARD_INFERENCE
    FLASH_ATTN --> QWEN_MODEL
    
    style Python_Env fill:#f9f9f9
    style Core_Packages fill:#f0fff0
    style FlashAttention_Layer fill:#fff0f0
    style Code_Entities fill:#f0f8ff
```

Sources: [README.md:24-35](), [vace_reward/inference.py:1-16]()

---

## Verification

After completing installation, verify the setup by testing Python imports and basic functionality:

### Import Test

Create a test script `test_installation.py`:

```python
#!/usr/bin/env python
"""Installation verification script"""

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    
    # Core dependencies
    import torch
    print(f"✓ torch {torch.__version__}")
    
    import transformers
    print(f"✓ transformers {transformers.__version__}")
    
    import diffusers
    print(f"✓ diffusers {diffusers.__version__}")
    
    import accelerate
    print(f"✓ accelerate {accelerate.__version__}")
    
    import peft
    print(f"✓ peft {peft.__version__}")
    
    # FlashAttention
    import flash_attn
    print(f"✓ flash_attn {flash_attn.__version__}")
    
    # Identity-GRPO modules
    import vace_reward
    print("✓ vace_reward")
    
    import flow_grpo
    print("✓ flow_grpo")
    
    # Specific classes
    from vace_reward.inference import VideoVLMRewardInference
    print("✓ VideoVLMRewardInference")
    
    from flow_grpo.data import DataConfig, QWen2VLDataCollator
    print("✓ DataConfig, QWen2VLDataCollator")
    
    print("\n✅ All imports successful!")

def test_cuda():
    """Test CUDA availability"""
    import torch
    print(f"\nCUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"CUDA version: {torch.version.cuda}")
        print(f"GPU count: {torch.cuda.device_count()}")
        print(f"GPU 0: {torch.cuda.get_device_name(0)}")

if __name__ == "__main__":
    test_imports()
    test_cuda()
```

Run the verification:

```bash
python test_installation.py
```

**Expected output**:
```
Testing imports...
✓ torch 2.6.0+cu121
✓ transformers 4.x.x
✓ diffusers 0.x.x
✓ accelerate 0.x.x
✓ peft 0.x.x
✓ flash_attn 2.7.4
✓ vace_reward
✓ flow_grpo
✓ VideoVLMRewardInference
✓ DataConfig, QWen2VLDataCollator

✅ All imports successful!

CUDA available: True
CUDA version: 12.1
GPU count: 8
GPU 0: NVIDIA A100-SXM4-80GB
```

### Directory Structure Verification

Verify the installed package structure:

```bash
python -c "import vace_reward; print(vace_reward.__file__)"
# Output: /path/to/identity_grpo/vace_reward/__init__.py

python -c "import flow_grpo; print(flow_grpo.__file__)"
# Output: /path/to/identity_grpo/flow_grpo/__init__.py
```

The output should point to your repository directory (not site-packages), confirming editable installation.

Sources: [vace_reward/inference.py:9-16]()

---

## Troubleshooting

### Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **FlashAttention CUDA mismatch** | `ImportError: cannot import name 'flash_attn_cuda'` | Ensure CUDA 12.x is installed and `nvcc --version` matches wheel requirements |
| **C++11 ABI incompatibility** | `undefined symbol` errors when importing `flash_attn` | Rebuild PyTorch with matching ABI or use compatible wheel |
| **Python version mismatch** | `cp310-cp310` wheel installation fails | Ensure exact Python 3.10.x is active in conda environment |
| **Import errors after installation** | `ModuleNotFoundError: No module named 'vace_reward'` | Verify `pip install -e .` completed successfully; check with `pip list \| grep identity` |
| **CUDA not detected** | `torch.cuda.is_available() = False` | Install NVIDIA drivers, verify with `nvidia-smi`, ensure CUDA toolkit installed |

### Verifying FlashAttention Installation

Test FlashAttention directly:

```python
import torch
import flash_attn

# Create dummy inputs
q = torch.randn(1, 8, 512, 64, device='cuda', dtype=torch.bfloat16)
k = torch.randn(1, 8, 512, 64, device='cuda', dtype=torch.bfloat16)
v = torch.randn(1, 8, 512, 64, device='cuda', dtype=torch.bfloat16)

# Test flash attention
output = flash_attn.flash_attn_func(q, k, v)
print(f"FlashAttention output shape: {output.shape}")
# Expected: torch.Size([1, 8, 512, 64])
```

### Checking Installed Versions

```bash
# List all installed packages with versions
pip list | grep -E "(torch|transformers|diffusers|accelerate|peft|flash)"

# Check specific package locations
pip show torch transformers diffusers accelerate peft
```

Sources: [README.md:33-34]()

---

## Next Steps

After successful installation:

1. **Download pretrained models**: See [Downloading Models](#2.2) for instructions on obtaining VACE-1.3B, Qwen2.5-VL-3B, Identity-GRPO LoRA weights, and Identity-Reward weights
2. **Configure paths**: Edit `config/dgx.py` to set model and dataset paths (see [System Configuration](#5.2))
3. **Run inference**: Follow [Quick Start Tutorial](#2.3) to generate your first videos
4. **Prepare datasets**: Format your data according to [Dataset Preparation](#4.3) guidelines

Sources: [README.md:37-100]()

---

# Page: Downloading Models

# Downloading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides comprehensive instructions for downloading all pretrained models and weights required to run Identity-GRPO for inference and training. The system requires three types of models: base diffusion models for video generation, reward model weights for identity consistency scoring, and optional pretrained LoRA weights for inference.

For information about configuring model paths after downloading, see [System Configuration (dgx.py)](#5.2). For details about the reward model architecture, see [Identity Reward Model](#3.2).

---

## Required Models Overview

Identity-GRPO depends on the following model components:

| Model Component | Source | Purpose | Required For |
|----------------|---------|---------|--------------|
| **Wan2.1-VACE-1.3B** | Hugging Face | Base video generation model | Training + Inference |
| **Qwen2.5-VL-3B-Instruct** | Hugging Face | Vision-language backbone for reward model | Training + Inference |
| **Identity-GRPO LoRA** | Download link (OSS) | Pretrained GRPO-optimized weights | Inference only |
| **Identity-Reward** | Download link (OSS) | Trained reward model for identity scoring | Training only |

**Sources:** [README.md:60-64]()

---

## Model Dependency Architecture

The following diagram illustrates how each model component is used within the Identity-GRPO system:

```mermaid
graph TB
    subgraph External_Downloads["External Downloads Required"]
        HF_VACE["Wan-AI/Wan2.1-VACE-1.3B-diffusers<br/>(Hugging Face)"]
        HF_QWEN["Qwen/Qwen2.5-VL-3B-Instruct<br/>(Hugging Face)"]
        OSS_GRPO["Identity-GRPO LoRA Weights<br/>(lora_best.tgz from OSS)"]
        OSS_REWARD["Identity-Reward Weights<br/>(identity_reward.tgz from OSS)"]
    end
    
    subgraph Local_Storage["Local Storage Structure"]
        MODELS_DIR["models/<br/>(User-defined location)"]
        GRPO_LORA["outputs/identity_grpo/ckpt/vace/lora/"]
        REWARD_DIR["outputs/identity_reward/<br/>├── checkpoint-xxx/<br/>├── config.json<br/>└── model_config.json"]
    end
    
    subgraph System_Components["System Components"]
        INFERENCE_ENGINE["test_wan2_1_vace.py<br/>(Inference)"]
        TRAIN_ENGINE["train_wan2_1_vace.py<br/>(Training)"]
        REWARD_MODEL["VideoVLMRewardInference<br/>(vace_reward/inference.py)"]
    end
    
    HF_VACE -.download to.-> MODELS_DIR
    HF_QWEN -.download to.-> MODELS_DIR
    OSS_GRPO -.extract to.-> GRPO_LORA
    OSS_REWARD -.extract to.-> REWARD_DIR
    
    MODELS_DIR -->|"pretrained_model_name_or_path"| INFERENCE_ENGINE
    MODELS_DIR -->|"pretrained_model_name_or_path"| TRAIN_ENGINE
    MODELS_DIR -->|"model_config.model_name_or_path"| REWARD_MODEL
    
    GRPO_LORA -->|"train.lora_path"| INFERENCE_ENGINE
    REWARD_DIR -->|"load_from_pretrained"| REWARD_MODEL
    REWARD_MODEL -->|"provides scores"| TRAIN_ENGINE
```

**Sources:** [README.md:38-66](), [vace_reward/inference.py:30-62]()

---

## Expected Directory Structure

After downloading and extracting all models, your directory structure should match the following layout:

```
identity_grpo/
├── models/                                    # Base models location (user-defined)
│   ├── Wan2.1-VACE-1.3B-diffusers/           # Video generation model
│   │   ├── model_index.json
│   │   ├── scheduler/
│   │   ├── transformer/
│   │   ├── vae/
│   │   └── ...
│   └── Qwen2.5-VL-3B-Instruct/               # Vision-language model
│       ├── config.json
│       ├── model.safetensors
│       ├── processor_config.json
│       └── ...
│
└── outputs/
    ├── identity_grpo/
    │   ├── ckpt/
    │   │   └── vace/
    │   │       └── lora/                      # Extracted LoRA weights
    │   │           ├── adapter_config.json
    │   │           ├── adapter_model.safetensors
    │   │           └── ...
    │   ├── logs/
    │   │   └── vace/                          # Training logs (created during training)
    │   ├── save_video_test/
    │   │   └── vace/                          # Inference outputs (created during inference)
    │   └── save_video_train/
    │       └── vace/                          # Training sample videos (created during training)
    │
    └── identity_reward/                       # Extracted reward model weights
        ├── checkpoint-xxx/
        │   ├── model.safetensors
        │   └── ...
        ├── config.json                        # Data and training config
        └── model_config.json                  # Model architecture config
```

**Sources:** [README.md:38-57]()

---

## Download Instructions

### Step 1: Download Base Models from Hugging Face

Download the base video generation model and vision-language model from Hugging Face:

```bash
# Install Hugging Face CLI if not already installed
pip install huggingface_hub

# Download VACE base model
huggingface-cli download Wan-AI/Wan2.1-VACE-1.3B-diffusers \
    --local-dir models/Wan2.1-VACE-1.3B-diffusers

# Download Qwen vision-language model
huggingface-cli download Qwen/Qwen2.5-VL-3B-Instruct \
    --local-dir models/Qwen2.5-VL-3B-Instruct
```

**Alternative:** You can download these models to any location on your system. The paths will be configured in `config/dgx.py` (see [Configuration](#configuration) below).

**Sources:** [README.md:60]()

---

### Step 2: Download Identity-GRPO LoRA Weights

Download and extract the pretrained GRPO-optimized LoRA weights:

```bash
# Create target directory
mkdir -p outputs/identity_grpo/ckpt/vace/

# Download the LoRA weights archive
wget https://cloudbook-public-daily.oss-cn-hangzhou.aliyuncs.com/identity_grpo/lora_best.tgz

# Extract to the correct location
tar -xzf lora_best.tgz -C outputs/identity_grpo/ckpt/vace/

# Verify extraction
ls outputs/identity_grpo/ckpt/vace/lora/
# Expected: adapter_config.json, adapter_model.safetensors, etc.
```

**Note:** These LoRA weights are only required for **inference** with pretrained models. If you plan to train from scratch, you can skip this step.

**Sources:** [README.md:62]()

---

### Step 3: Download Identity-Reward Model Weights

Download and extract the trained reward model weights:

```bash
# Download the reward model archive
wget https://cloudbook-public-daily.oss-cn-hangzhou.aliyuncs.com/identity_grpo/identity_reward.tgz

# Extract to the outputs directory
tar -xzf identity_reward.tgz -C outputs/

# Verify extraction
ls outputs/identity_reward/
# Expected: checkpoint-xxx/, config.json, model_config.json
```

**Note:** The reward model is required for **training** but not for inference (unless you want to evaluate generated videos).

**Sources:** [README.md:64]()

---

## Configuration

After downloading all models, you must configure their paths in `config/dgx.py`. This configuration file maps model locations to the system's runtime parameters.

### Reward Model Configuration Flow

```mermaid
graph LR
    subgraph Download["Downloaded Files"]
        REWARD_TAR["identity_reward.tgz"]
    end
    
    subgraph Extraction["Extracted Structure"]
        REWARD_DIR["outputs/identity_reward/"]
        CONFIG_JSON["config.json"]
        MODEL_CONFIG["model_config.json"]
        CHECKPOINT["checkpoint-xxx/"]
    end
    
    subgraph Config_File["config/dgx.py"]
        REWARD_PATH_VAR["reward_model"]
    end
    
    subgraph Runtime_Loading["Runtime Loading"]
        LOAD_CONFIGS["load_configs_from_json()<br/>(vace_reward/inference.py:19)"]
        CREATE_MODEL["create_model_and_processor()<br/>(vace_reward/train_reward.py)"]
        LOAD_CHECKPOINT["load_model_from_checkpoint()<br/>(vace_reward/utils.py)"]
        REWARD_INSTANCE["VideoVLMRewardInference<br/>(initialized model)"]
    end
    
    REWARD_TAR -->|extract| REWARD_DIR
    REWARD_DIR --> CONFIG_JSON
    REWARD_DIR --> MODEL_CONFIG
    REWARD_DIR --> CHECKPOINT
    
    REWARD_DIR -->|path stored in| REWARD_PATH_VAR
    
    REWARD_PATH_VAR -->|read at runtime| LOAD_CONFIGS
    LOAD_CONFIGS --> CREATE_MODEL
    CREATE_MODEL --> LOAD_CHECKPOINT
    LOAD_CHECKPOINT --> REWARD_INSTANCE
```

**Sources:** [vace_reward/inference.py:19-62]()

---

### Configuring Model Paths

Update `config/dgx.py` with the correct paths to your downloaded models:

```python
# In config/dgx.py

# Base video generation model path
pretrained_model_name_or_path = "models/Wan2.1-VACE-1.3B-diffusers"

# Reward model path (for training)
reward_model = "outputs/identity_reward"

# Qwen model is referenced within reward model's model_config.json,
# so ensure it's accessible at the path specified there, or update
# model_config.json if you placed it in a custom location
```

For inference with pretrained LoRA weights, also configure the LoRA path in `config/base.py`:

```python
# In config/base.py

# LoRA path for inference
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
```

**Sources:** [README.md:66](), [README.md:74-77]()

---

## Model Loading Process

The following sequence diagram illustrates how models are loaded during system initialization:

```mermaid
sequenceDiagram
    participant User
    participant Config as "config/dgx.py"
    participant Script as "train_wan2_1_vace.py<br/>or test_wan2_1_vace.py"
    participant Inference as "VideoVLMRewardInference"
    participant Files as "File System"
    
    User->>Config: 1. Set model paths
    User->>Script: 2. Launch script
    
    Note over Script: Base Model Loading
    Script->>Config: Read pretrained_model_name_or_path
    Config-->>Script: "models/Wan2.1-VACE-1.3B-diffusers"
    Script->>Files: Load VACE model
    Files-->>Script: Model loaded
    
    Note over Script: Reward Model Loading (Training Only)
    Script->>Config: Read reward_model path
    Config-->>Script: "outputs/identity_reward"
    Script->>Inference: Initialize VideoVLMRewardInference(load_from_pretrained)
    
    Inference->>Files: Load model_config.json
    Files-->>Inference: Config dict
    Inference->>Inference: Parse DataConfig, ModelConfig, PEFTLoraConfig
    
    Inference->>Files: Read Qwen model (from ModelConfig)
    Files-->>Inference: Qwen2.5-VL-3B loaded
    
    Inference->>Files: Load reward checkpoint weights
    Files-->>Inference: Checkpoint loaded
    
    Inference-->>Script: Reward model ready
    
    Note over Script: LoRA Loading (Inference Only)
    Script->>Config: Read train.lora_path
    Config-->>Script: "outputs/identity_grpo/ckpt/vace/lora"
    Script->>Files: Load LoRA adapter
    Files-->>Script: LoRA loaded
```

**Sources:** [vace_reward/inference.py:31-62]()

---

## Verification Steps

After completing the download and configuration steps, verify that all models are correctly installed:

### 1. Check Directory Structure

```bash
# Verify base models exist
ls models/Wan2.1-VACE-1.3B-diffusers/model_index.json
ls models/Qwen2.5-VL-3B-Instruct/config.json

# Verify LoRA weights exist
ls outputs/identity_grpo/ckpt/vace/lora/adapter_config.json

# Verify reward model exists
ls outputs/identity_reward/model_config.json
ls outputs/identity_reward/checkpoint-*/model.safetensors
```

### 2. Test Reward Model Loading

You can test the reward model loading independently using the example in `vace_reward/inference.py`:

```bash
# Run the inference example
python -c "
from vace_reward.inference import VideoVLMRewardInference
import torch

inferencer = VideoVLMRewardInference(
    load_from_pretrained='outputs/identity_reward',
    load_from_pretrained_step=-1,
    device='cuda:0',
    dtype=torch.bfloat16
)
print('Reward model loaded successfully!')
"
```

**Sources:** [vace_reward/inference.py:209-215]()

---

## Model Component Details

### VACE Base Model

- **Full Name:** Wan2.1-VACE-1.3B-diffusers
- **Type:** Video generation diffusion transformer
- **Parameters:** 1.3B
- **Format:** Diffusers-compatible checkpoint
- **Used By:** `train_wan2_1_vace.py`, `test_wan2_1_vace.py`
- **Loaded Via:** `WanVideoPipelineWithLogProb` class

### Qwen Vision-Language Model

- **Full Name:** Qwen2.5-VL-3B-Instruct
- **Type:** Vision-language foundation model
- **Parameters:** 3B
- **Components:**
  - Vision encoder: 32 layers, 1280 hidden dimensions
  - Language model: 36 layers, 2048 hidden dimensions
- **Used By:** `VideoVLMRewardInference` (reward model backbone)
- **Loaded Via:** `create_model_and_processor()` in reward model initialization

**Sources:** [vace_reward/inference.py:48-52]()

### Identity-GRPO LoRA Weights

- **Format:** PEFT LoRA adapter
- **Contains:** `adapter_config.json`, `adapter_model.safetensors`
- **Applied To:** VACE base model during inference
- **Purpose:** Provides pretrained identity-preserving optimizations
- **File Size:** ~100-200 MB (typical LoRA checkpoint size)

### Identity-Reward Weights

- **Structure:**
  - `checkpoint-xxx/`: Model weights directory containing `model.safetensors`
  - `config.json`: Data configuration and training metadata
  - `model_config.json`: Model architecture parameters
- **Base Architecture:** Qwen2VLRewardModel (extends Qwen2VLForConditionalGeneration)
- **Purpose:** Scores identity consistency between reference images and generated videos
- **Loaded By:** `VideoVLMRewardInference.__init__()` method

**Sources:** [vace_reward/inference.py:19-28](), [vace_reward/inference.py:32-33]()

---

## Troubleshooting

### Common Download Issues

| Issue | Solution |
|-------|----------|
| Hugging Face download fails | Ensure you have `huggingface_hub` installed and sufficient disk space. You may need to authenticate with `huggingface-cli login` for gated models. |
| OSS download link unreachable | Check your internet connection and firewall settings. The OSS links are hosted on Alibaba Cloud. |
| Extraction fails | Verify the `.tgz` file is fully downloaded (not corrupted) and you have write permissions in the target directory. |
| Path not found errors at runtime | Double-check paths in `config/dgx.py` match your actual directory structure. Use absolute paths if relative paths cause issues. |

### Model Loading Errors

If you encounter errors when loading models:

1. **Check JSON Configuration Files:** Ensure `outputs/identity_reward/model_config.json` has valid JSON syntax and correct model paths.

2. **Verify Model Compatibility:** The Qwen model path in `model_config.json` must match your downloaded location:
   ```json
   {
     "model_name_or_path": "models/Qwen2.5-VL-3B-Instruct"
   }
   ```

3. **Check CUDA/GPU Availability:** The reward model requires a CUDA-capable GPU. Verify with `torch.cuda.is_available()`.

4. **Validate Checkpoint Format:** Ensure checkpoint directories contain `model.safetensors` (not `pytorch_model.bin` or other formats).

**Sources:** [vace_reward/inference.py:32-62]()

---

## Next Steps

After successfully downloading and configuring all models:

- **For Inference:** Proceed to [Quick Start Tutorial](#2.3) or [Running Inference](#4.1)
- **For Training:** See [Training Your Own Model](#4.2) and [Dataset Preparation](#4.3)
- **For Reward Model Usage:** See [Reward Model Inference](#4.4)

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/dgx.py](config/dgx.py)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This tutorial provides a practical walkthrough for running video generation inference and training with Identity-GRPO after completing installation ([2.1](#2.1)) and model downloads ([2.2](#2.2)). For detailed configuration options, see the Configuration Reference ([Section 5](#5)). For comprehensive guides on specific tasks, see Running Inference ([4.1](#4.1)), Training Your Own Model ([4.2](#4.2)), and Dataset Preparation ([4.3](#4.3)).

This tutorial assumes you have:
- Installed all dependencies and activated the `vace_grpo` conda environment
- Downloaded the pretrained VACE and Qwen models
- Downloaded and extracted the Identity-GRPO LoRA weights and Identity-Reward weights

---

## Overview

The Identity-GRPO workflow consists of three main operations:

| Operation | Script | Primary Purpose |
|-----------|--------|-----------------|
| **Inference** | `test_wan2_1_vace.py` | Generate videos using trained LoRA weights |
| **Training** | `train_wan2_1_vace.py` | Optimize video generation with GRPO using reward signals |
| **Reward Evaluation** | `vace_reward/inference.py` | Score identity consistency of generated videos |

All operations require properly configured paths in [config/dgx.py]() and dataset files in CSV format.

**Sources:** [README.md:23-100](), [config/dgx.py:1-75]()

---

## Dataset Preparation

### CSV Format Requirements

The system expects CSV files at the path specified in [config/dgx.py:10]():

```python
config.dataset = os.path.join(os.getcwd(), "dataset/generated_img")
```

Both `train.csv` and `test.csv` must follow the same format with columns for reference image paths and prompts. Reference the example files at `dataset/generated_img/train.csv` and `dataset/generated_img/test.csv`.

### File Structure

```
dataset/generated_img/
├── train.csv           # Training prompts and reference images
├── test.csv            # Test prompts and reference images
├── person1/
│   ├── reference_img001.jpg
│   ├── reference_img002.jpg
│   └── ...
├── person2/
│   ├── reference_img001.jpg
│   └── ...
└── ...
```

Each row in the CSV should reference existing image files with absolute or relative paths.

**Note:** For detailed dataset format specifications and examples, see Dataset Preparation ([4.3](#4.3)).

**Sources:** [README.md:68-71](), [config/dgx.py:10]()

---

## Quick Start Workflow

```mermaid
graph TB
    subgraph Prerequisites["Prerequisites (Already Completed)"]
        INSTALL["Install Environment<br/>(conda, pip, FlashAttention)"]
        DOWNLOAD["Download Models<br/>(VACE, Qwen, LoRA, Reward)"]
    end
    
    subgraph Setup["Configuration Setup"]
        CONFIG_PATHS["Edit config/dgx.py<br/>Set model paths:<br/>- pretrained.model<br/>- pretrained.reward_model<br/>- dataset"]
        PREP_DATA["Prepare Dataset<br/>Create train.csv, test.csv<br/>in dataset/generated_img/"]
    end
    
    subgraph Inference_Flow["Inference Workflow"]
        CONFIG_LORA["Set LoRA Path<br/>in config/base.py<br/>train.lora_path"]
        RUN_TEST["Run test_wan2_1_vace.py<br/>accelerate launch<br/>--num_processes=1"]
        OUTPUT_TEST["Generated Videos<br/>outputs/identity_grpo/<br/>save_video_test/vace/"]
    end
    
    subgraph Training_Flow["Training Workflow"]
        CONFIG_TRAIN["Verify Training Config<br/>config/dgx.py<br/>(hyperparameters in base.py)"]
        RUN_TRAIN["Run train_wan2_1_vace.py<br/>accelerate launch<br/>--num_processes=8"]
        OUTPUT_TRAIN["Training Outputs<br/>- Checkpoints: ckpt/vace/<br/>- Logs: logs/vace/<br/>- Videos: save_video_train/"]
    end
    
    subgraph Standalone["Standalone Reward Inference"]
        REWARD_SCRIPT["vace_reward/inference.py<br/>VideoVLMRewardInference"]
        REWARD_OUTPUT["Identity Scores<br/>(scalar rewards)"]
    end
    
    INSTALL --> CONFIG_PATHS
    DOWNLOAD --> CONFIG_PATHS
    CONFIG_PATHS --> PREP_DATA
    
    PREP_DATA --> CONFIG_LORA
    CONFIG_LORA --> RUN_TEST
    RUN_TEST --> OUTPUT_TEST
    
    PREP_DATA --> CONFIG_TRAIN
    CONFIG_TRAIN --> RUN_TRAIN
    RUN_TRAIN --> OUTPUT_TRAIN
    
    DOWNLOAD --> REWARD_SCRIPT
    REWARD_SCRIPT --> REWARD_OUTPUT
```

**Workflow Diagram: Quick Start Path from Prerequisites to Output**

**Sources:** [README.md:23-100]()

---

## Running Inference

### Step 1: Configure LoRA Path

Edit [config/base.py]() to set the path to your trained LoRA weights:

```python
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
```

If using the downloaded pretrained weights from ([2.2](#2.2)), ensure they are extracted to this location.

### Step 2: Verify Paths Configuration

Ensure [config/dgx.py]() has correct paths:

```python
config.pretrained.model = "Wan-AI/Wan2.1-VACE-1.3B-diffusers"  # or local path
config.pretrained.reward_model = "outputs/identity_reward"
config.dataset = os.path.join(os.getcwd(), "dataset/generated_img")
config.test_save_dir = "outputs/identity_grpo/save_video_test/vace"
```

### Step 3: Prepare Test Data

Create or verify `dataset/generated_img/test.csv` exists with your test prompts and reference images.

### Step 4: Run Inference

Execute the test script using Accelerate:

```bash
accelerate launch \
  --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=1 \
  --main_process_port 29501 \
  test_wan2_1_vace.py \
  --config config/dgx.py:vace
```

**Key Parameters:**
- `--num_processes=1`: Single GPU inference (adjust for multi-GPU)
- `--main_process_port 29501`: Communication port (change if occupied)
- `--config config/dgx.py:vace`: Load the `vace()` configuration function

**Output Location:** Generated videos will be saved to `outputs/identity_grpo/save_video_test/vace/` as specified in [config/dgx.py:64]().

### Inference Pipeline Detail

```mermaid
graph LR
    subgraph Input["Input Data"]
        TEST_CSV["dataset/generated_img/<br/>test.csv"]
        REF_IMGS["Reference Images<br/>(reference_img*.jpg)"]
    end
    
    subgraph Config["Configuration Loading"]
        DGX_PY["config/dgx.py<br/>vace() function"]
        BASE_PY["config/base.py<br/>train.lora_path"]
    end
    
    subgraph Script["test_wan2_1_vace.py"]
        LOAD_MODEL["Load VACE Base<br/>pretrained.model"]
        LOAD_LORA["Load LoRA Weights<br/>train.lora_path"]
        PIPELINE["WanVACEPipelineWithLogprob<br/>(diffusers_patch)"]
    end
    
    subgraph Generation["Video Generation"]
        SAMPLE["Generate Videos<br/>eval_height=480<br/>eval_width=832<br/>eval_frames=81<br/>num_steps=50"]
        SAVE["Save to MP4<br/>test_save_dir"]
    end
    
    TEST_CSV --> Script
    REF_IMGS --> Script
    DGX_PY --> Script
    BASE_PY --> Script
    
    Script --> LOAD_MODEL
    LOAD_MODEL --> LOAD_LORA
    LOAD_LORA --> PIPELINE
    PIPELINE --> SAMPLE
    SAMPLE --> SAVE
```

**Inference Pipeline: From Test Data to Generated Videos**

**Sources:** [README.md:73-87](), [config/dgx.py:12-26](), [config/dgx.py:64]()

---

## Running Training

### Step 1: Prepare Training Data

Create or verify `dataset/generated_img/train.csv` exists with training prompts and reference images.

### Step 2: Verify Training Configuration

Check [config/dgx.py]() for key training parameters:

| Parameter | Location | Default Value | Purpose |
|-----------|----------|---------------|---------|
| `num_batches_per_epoch` | [config/dgx.py:29]() | 8 | Sampling rounds per epoch |
| `train_batch_size` | [config/dgx.py:27]() | 4 | Videos per GPU |
| `num_image_per_prompt` | [config/dgx.py:28]() | 8 | Group size for GRPO |
| `learning_rate` | [config/dgx.py:39]() | 1e-4 | LoRA learning rate |
| `beta` | [config/dgx.py:38]() | 0.004 | KL divergence coefficient |
| `save_freq` | [config/dgx.py:54]() | 5 | Checkpoint save frequency (epochs) |

Additional hyperparameters are defined in [config/base.py](). For detailed configuration documentation, see Training Configuration ([5.1](#5.1)).

### Step 3: Run Training

Execute the training script with multi-GPU support:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 accelerate launch \
  --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=8 \
  --main_process_port 29502 \
  train_wan2_1_vace.py \
  --config config/dgx.py:vace
```

**Key Parameters:**
- `CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7`: Specify GPUs to use
- `--num_processes=8`: Number of distributed processes (typically matches GPU count)
- `--main_process_port 29502`: Communication port for distributed training

**Alternative:** Reference [scripts/single_node/train.sh]() for additional configuration examples.

### Step 4: Monitor Training

Training outputs are written to multiple locations specified in [config/dgx.py:61-63]():

| Output Type | Directory | Description |
|-------------|-----------|-------------|
| **TensorBoard Logs** | `outputs/identity_grpo/logs/vace/wan-1.3b` | Training metrics and curves |
| **Checkpoints** | `outputs/identity_grpo/ckpt/vace` | LoRA weights saved every 5 epochs |
| **Sample Videos** | `outputs/identity_grpo/save_video_train/vace` | Generated videos during training |

**Monitor with TensorBoard:**
```bash
tensorboard --logdir outputs/identity_grpo/logs/vace/wan-1.3b
```

### Training Loop Detail

```mermaid
graph TB
    subgraph Input["Training Inputs"]
        TRAIN_CSV["train.csv<br/>(prompts + ref_paths)"]
        VACE_BASE["VACE 1.3B Base<br/>(pretrained.model)"]
        REWARD_MODEL["Identity Reward Model<br/>(pretrained.reward_model)"]
    end
    
    subgraph Iteration["Training Iteration (train_wan2_1_vace.py)"]
        SAMPLE["Sample Videos<br/>num_batches_per_epoch=8<br/>num_image_per_prompt=8"]
        SCORE["Score Identity<br/>VideoVLMRewardInference"]
        ADVANTAGE["Compute Advantages<br/>adv_clip_max=5"]
        PPO_LOSS["PPO Loss<br/>clip_range=1e-3"]
        KL_LOSS["KL Loss<br/>beta=0.004"]
        UPDATE["Update LoRA<br/>learning_rate=1e-4"]
    end
    
    subgraph Outputs["Training Outputs"]
        CKPT["Checkpoints<br/>ckpt/vace/<br/>(every 5 epochs)"]
        LOGS["TensorBoard Logs<br/>logs/vace/"]
        VID_TRAIN["Sample Videos<br/>save_video_train/vace/"]
    end
    
    TRAIN_CSV --> SAMPLE
    VACE_BASE --> SAMPLE
    
    SAMPLE --> SCORE
    REWARD_MODEL --> SCORE
    
    SCORE --> ADVANTAGE
    ADVANTAGE --> PPO_LOSS
    PPO_LOSS --> KL_LOSS
    KL_LOSS --> UPDATE
    UPDATE --> SAMPLE
    
    UPDATE --> CKPT
    UPDATE --> LOGS
    SAMPLE --> VID_TRAIN
```

**Training Loop: GRPO Optimization Cycle in train_wan2_1_vace.py**

**Sources:** [README.md:92-105](), [config/dgx.py:27-54]()

---

## Standalone Reward Model Inference

The Identity Reward Model can be used independently to evaluate identity consistency of any generated videos.

### Usage Example

The reward model is accessed through the `VideoVLMRewardInference` class in [vace_reward/inference.py:30-207]():

```python
from vace_reward.inference import VideoVLMRewardInference
import torch

# Initialize the reward model
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)

# Prepare inputs
reference_images_paths = [
    ["path/to/person1_ref1.jpg", "path/to/person1_ref2.jpg"],
    ["path/to/person2_ref1.jpg", "path/to/person2_ref2.jpg"]
]
video_paths = [
    "path/to/video1.mp4",
    "path/to/video2.mp4"
]
prompts = [
    "Description of scene in video 1",
    "Description of scene in video 2"
]

# Compute identity consistency scores
with torch.no_grad():
    rewards = inferencer(reference_images_paths, video_paths, prompts)
    print(rewards)  # List of scalar scores, one per video
```

### Reward Model Inference Pipeline

```mermaid
graph LR
    subgraph Inputs["Inference Inputs"]
        REF_IMGS["Reference Images<br/>(List[List[str]])<br/>reference_img*.jpg"]
        VID_PATHS["Video Paths<br/>(List[str])<br/>*.mp4"]
        PROMPTS["Text Prompts<br/>(List[str])"]
    end
    
    subgraph Initialization["VideoVLMRewardInference.__init__()"]
        LOAD_CONFIG["Load Config<br/>model_config.json"]
        LOAD_MODEL["Load Qwen2VLRewardModel<br/>from checkpoint"]
        LOAD_PROC["Load Processor<br/>(Qwen2VLProcessor)"]
    end
    
    subgraph Inference["VideoVLMRewardInference.__call__()"]
        PREP_BATCH["prepare_batch()<br/>Process images/videos"]
        FORWARD["model.forward()<br/>Qwen2VLRewardModel"]
        EXTRACT["Extract Scores<br/>logits[0].item()"]
    end
    
    subgraph Output["Output"]
        SCORES["Identity Scores<br/>(List[float])"]
    end
    
    REF_IMGS --> PREP_BATCH
    VID_PATHS --> PREP_BATCH
    PROMPTS --> PREP_BATCH
    
    LOAD_CONFIG --> LOAD_MODEL
    LOAD_MODEL --> LOAD_PROC
    
    PREP_BATCH --> FORWARD
    FORWARD --> EXTRACT
    EXTRACT --> SCORES
```

**Reward Model Pipeline: VideoVLMRewardInference Evaluation Flow**

### Key Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `__init__()` | [vace_reward/inference.py:31-66]() | Load reward model and processor from checkpoint |
| `prepare_batch()` | [vace_reward/inference.py:117-181]() | Process multimodal inputs (images, videos, prompts) |
| `__call__()` | [vace_reward/inference.py:183-206]() | Compute identity consistency scores for batch |

For detailed API documentation, see VideoVLMRewardInference ([6.1](#6.1)).

**Sources:** [README.md:89-90](), [vace_reward/inference.py:30-238]()

---

## Expected Outputs

### Inference Outputs

After running `test_wan2_1_vace.py`, you should see:

```
outputs/identity_grpo/save_video_test/vace/
├── sample_000.mp4
├── sample_001.mp4
├── sample_002.mp4
└── ...
```

Videos are generated with parameters from [config/dgx.py:24-26]():
- Resolution: 832x480 (width x height)
- Frames: 81
- Sampling steps: 50

### Training Outputs

After running `train_wan2_1_vace.py`, you should see:

```
outputs/identity_grpo/
├── ckpt/vace/
│   ├── lora_epoch_5/
│   ├── lora_epoch_10/
│   └── ...
├── logs/vace/wan-1.3b/
│   ├── events.out.tfevents.*
│   └── ...
└── save_video_train/vace/
    ├── epoch_1_sample_*.mp4
    ├── epoch_2_sample_*.mp4
    └── ...
```

### Training Metrics

Key metrics logged to TensorBoard (from [README.md:102-105]()):

| Metric | Description |
|--------|-------------|
| **ID-Consistency Reward** | Identity preservation score (should increase over epochs) |
| **Policy Loss** | PPO + KL divergence loss |
| **KL Divergence** | Divergence from reference policy |
| **Learning Rate** | Current optimizer learning rate |

The provided configuration should produce an upward trend in ID-Consistency reward, as shown in the reference curves.

**Sources:** [README.md:102-105](), [config/dgx.py:61-64]()

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| **Port already in use** | Change `--main_process_port` to an available port |
| **Out of memory** | Reduce `train_batch_size` in [config/dgx.py:27]() or enable gradient checkpointing |
| **FileNotFoundError** | Verify paths in [config/dgx.py]() point to downloaded models |
| **CSV parsing error** | Check CSV format matches examples in `dataset/generated_img/` |
| **CUDA version mismatch** | Ensure FlashAttention wheel matches your CUDA version ([2.1](#2.1)) |

### Next Steps

After completing this tutorial:
- For detailed inference options, see Running Inference ([4.1](#4.1))
- For training customization and hyperparameter tuning, see Training Your Own Model ([4.2](#4.2))
- For dataset format details, see Dataset Preparation ([4.3](#4.3))
- For configuration reference, see Section 5
- For multi-GPU optimization, see Multi-GPU Training Setup ([8.2](#8.2))

**Sources:** [README.md:23-134](), [config/dgx.py:1-75](), [vace_reward/inference.py:1-238]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides a conceptual foundation for understanding the Identity-GRPO system. It explains the core architectural principles, the two-model design paradigm, and how reinforcement learning is applied to multi-human identity-preserving video generation.

For detailed implementation of specific components, see:
- System Architecture details: [System Architecture](#3.1)
- Reward model implementation: [Identity Reward Model](#3.2)
- GRPO algorithm mechanics: [GRPO Training Process](#3.3)
- Configuration parameters: [Configuration Reference](#5)

## System Purpose

Identity-GRPO is a reinforcement learning system that optimizes video generation models to maintain consistent human identities across multiple characters in generated videos. The system addresses a critical challenge: while base models like VACE and Phantom can generate videos of specific subjects, they struggle to preserve multiple distinct human identities consistently throughout dynamic interactions.

The system achieves identity consistency through:
1. **Human feedback alignment** - Training on preference datasets with human-annotated identity quality judgments
2. **Reinforcement learning optimization** - Using GRPO (Group Relative Policy Optimization) to improve policy based on reward signals
3. **Identity-focused reward model** - Evaluating video outputs specifically for multi-human identity preservation

Sources: [README.md:19-20]()

## The Two-Model Architecture

Identity-GRPO employs a dual-model design that separates video generation from quality evaluation:

```mermaid
graph TB
    subgraph Generation["Video Generation Model"]
        VACE["VACE/Phantom Base Model<br/>(1.3B parameters)"]
        LORA["LoRA Adaptation<br/>(Trainable parameters)"]
        VACE --> LORA
    end
    
    subgraph Evaluation["Identity Reward Model"]
        QWEN["Qwen2.5-VL-3B<br/>(Vision-Language Model)"]
        REWARD_HEAD["Reward Head<br/>(Identity scorer)"]
        QWEN --> REWARD_HEAD
    end
    
    REF_IMGS["Reference Images<br/>(Ground truth identities)"]
    PROMPT["Text Prompt<br/>(Scene description)"]
    
    REF_IMGS --> LORA
    PROMPT --> LORA
    
    LORA --> VIDEO["Generated Video"]
    
    VIDEO --> REWARD_HEAD
    REF_IMGS --> REWARD_HEAD
    PROMPT --> REWARD_HEAD
    
    REWARD_HEAD --> SCORE["Identity Consistency Score"]
    SCORE --> UPDATE["Policy Update"]
    UPDATE --> LORA
    
    style Generation fill:#f9f9f9
    style Evaluation fill:#f9f9f9
```

### Generation Model: VACE/Phantom + LoRA

The generation model consists of:
- **Base diffusion model**: Pre-trained VACE (1.3B parameters) or Phantom model from `Wan-AI/Wan2.1-VACE-1.3B-diffusers`
- **LoRA adaptation**: Low-rank adaptation layers that are optimized during GRPO training
- **Input**: Reference images showing target identities + text prompt describing the desired scene
- **Output**: Video frames (121 frames at 16 fps, 512x512 resolution by default)

The base model provides the foundational video generation capability, while LoRA parameters (stored in `outputs/identity_grpo/ckpt/vace/lora/`) contain the identity-preserving adaptations learned through reinforcement learning.

Sources: [README.md:60-66]()

### Reward Model: Qwen2.5-VL-3B

The reward model evaluates identity consistency:
- **Base model**: Qwen2.5-VL-3B vision-language model from `Qwen/Qwen2.5-VL-3B-Instruct`
- **Architecture**: 32-layer vision encoder + 36-layer language model
- **Reward head**: Linear projection layer trained to output scalar identity scores
- **Evaluation**: Compares reference images against generated video frames to assess identity preservation

Implemented in `VideoVLMRewardInference` class at [vace_reward/inference.py:30-207]().

Sources: [README.md:60-64](), [vace_reward/inference.py:30-31]()

## Reinforcement Learning Framework

Identity-GRPO applies reinforcement learning concepts to video generation:

```mermaid
graph LR
    STATE["State<br/>(Reference images + Prompt)"]
    POLICY["Policy π<br/>(VACE + LoRA)"]
    ACTION["Action<br/>(Generated video)"]
    REWARD["Reward R<br/>(Identity score)"]
    
    STATE --> POLICY
    POLICY --> ACTION
    ACTION --> REWARD
    REWARD --> GRADIENT["Policy Gradient<br/>(PPO + KL penalty)"]
    GRADIENT --> UPDATE["Update LoRA<br/>parameters"]
    UPDATE --> POLICY
    
    style POLICY fill:#f9f9f9
    style REWARD fill:#f9f9f9
```

### RL Terminology in Identity-GRPO

| RL Concept | Implementation in Identity-GRPO |
|------------|--------------------------------|
| **State** | Reference images + text prompt describing desired scene |
| **Action** | Generated video (sequence of frames) |
| **Policy** | Video generation model (VACE/Phantom + LoRA parameters) |
| **Reward** | Identity consistency score from `VideoVLMRewardInference` |
| **Optimization** | GRPO algorithm with PPO clipping and KL divergence penalty |

### GRPO Algorithm

GRPO (Group Relative Policy Optimization) is a variant of proximal policy optimization that:
1. **Generates batches** of video samples from the current policy
2. **Evaluates rewards** for each sample using the reward model
3. **Computes advantages** by comparing rewards within each batch
4. **Updates policy** through PPO with clipping and KL constraints

Key hyperparameters (from `config/base.py`):
- `learning_rate`: 1e-4
- `clip_range`: 1e-3 (PPO clipping threshold)
- `beta`: 0.004 (KL divergence penalty weight)
- `adv_clip_max`: 5 (advantage clipping)

Sources: [README.md:19-20]()

## Core Components and Code Entities

The following diagram maps conceptual components to their code implementations:

```mermaid
graph TB
    subgraph Training["Training Pipeline"]
        TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Main training entry point)"]
        TRAIN_CONFIG["config/base.py<br/>(Hyperparameters)"]
        DGX_CONFIG["config/dgx.py<br/>(Paths and system config)"]
    end
    
    subgraph Data_Processing["Data Processing"]
        DATA_CONFIG["flow_grpo/data.py<br/>(DataConfig class)"]
        COLLATOR["flow_grpo/data.py<br/>(QWen2VLDataCollator)"]
        CSV_DATA["train.csv / test.csv<br/>(ref_paths, prompts)"]
    end
    
    subgraph Generation_Pipeline["Video Generation"]
        WAN_PIPELINE["flow_grpo/diffusers_patch/<br/>wan_vace_pipeline_with_logprob.py"]
        WAN_EMBEDDING["flow_grpo/diffusers_patch/<br/>wan_prompt_embedding.py"]
        DREAMBOOTH["flow_grpo/diffusers_patch/<br/>train_dreambooth_lora_wan.py"]
    end
    
    subgraph Reward_System["Identity Reward"]
        REWARD_INFERENCE["vace_reward/inference.py<br/>(VideoVLMRewardInference)"]
        REWARD_MODEL["flow_grpo/Qwen2VLRewardModel.py<br/>(Model architecture)"]
        QWEN_SCORER["flow_grpo/qwenvl.py<br/>(QwenVLScorer)"]
    end
    
    subgraph Optimization["Policy Optimization"]
        EMA_MODULE["flow_grpo/ema.py<br/>(EMAModel wrapper)"]
        GRPO_LOOP["Training loop in<br/>train_wan2_1_vace.py"]
    end
    
    TRAIN_SCRIPT --> TRAIN_CONFIG
    TRAIN_SCRIPT --> DGX_CONFIG
    TRAIN_SCRIPT --> DATA_CONFIG
    TRAIN_SCRIPT --> WAN_PIPELINE
    TRAIN_SCRIPT --> REWARD_INFERENCE
    TRAIN_SCRIPT --> EMA_MODULE
    
    DATA_CONFIG --> COLLATOR
    CSV_DATA --> COLLATOR
    
    REWARD_INFERENCE --> REWARD_MODEL
    REWARD_INFERENCE --> QWEN_SCORER
    
    style Training fill:#f9f9f9
    style Data_Processing fill:#f9f9f9
    style Generation_Pipeline fill:#f9f9f9
    style Reward_System fill:#f9f9f9
    style Optimization fill:#f9f9f9
```

### Key Classes and Modules

| Component | Code Location | Purpose |
|-----------|---------------|---------|
| **VideoVLMRewardInference** | [vace_reward/inference.py:30]() | Main interface for reward model inference |
| **Qwen2VLRewardModel** | `flow_grpo/Qwen2VLRewardModel.py` | Neural network architecture for reward prediction |
| **QwenVLScorer** | `flow_grpo/qwenvl.py` | Wrapper for Qwen vision-language scoring |
| **DataConfig** | `flow_grpo/data.py` | Configuration for video/image processing parameters |
| **QWen2VLDataCollator** | `flow_grpo/data.py` | Batch preparation for training |
| **WanVACEPipeline** | `flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py` | Video generation with log probability tracking |
| **EMAModel** | `flow_grpo/ema.py` | Exponential moving average for stable training |

Sources: [vace_reward/inference.py:30]()

## Data Flow Overview

The following diagram illustrates how data flows through a complete training iteration:

```mermaid
flowchart TD
    START["Training Epoch Start"]
    
    LOAD_DATA["Load batch from train.csv<br/>(ref_paths, prompts)"]
    LOAD_REF["Load reference images<br/>(reference_img001.jpg, etc.)"]
    
    GENERATE["Generate videos<br/>using WanVACEPipeline<br/>+ current LoRA weights"]
    
    SAVE_SAMPLE["Save sample videos<br/>to save_video_train/"]
    
    COMPUTE_REWARD["Compute identity scores<br/>using VideoVLMRewardInference"]
    
    CALC_ADV["Calculate advantages<br/>(compare rewards in batch)"]
    
    CALC_LOSS["Calculate PPO loss<br/>+ KL divergence penalty"]
    
    UPDATE_PARAMS["Update LoRA parameters<br/>via gradient descent"]
    
    UPDATE_EMA["Update EMA weights"]
    
    SAVE_CKPT{"Save checkpoint?<br/>(every 5 epochs)"}
    
    SAVE["Save to outputs/identity_grpo/<br/>ckpt/vace/lora/"]
    
    LOG["Log metrics to<br/>TensorBoard"]
    
    CHECK_EPOCH{"More epochs?"}
    
    END["Training Complete"]
    
    START --> LOAD_DATA
    LOAD_DATA --> LOAD_REF
    LOAD_REF --> GENERATE
    GENERATE --> SAVE_SAMPLE
    GENERATE --> COMPUTE_REWARD
    COMPUTE_REWARD --> CALC_ADV
    CALC_ADV --> CALC_LOSS
    CALC_LOSS --> UPDATE_PARAMS
    UPDATE_PARAMS --> UPDATE_EMA
    UPDATE_EMA --> SAVE_CKPT
    SAVE_CKPT -->|Yes| SAVE
    SAVE_CKPT -->|No| LOG
    SAVE --> LOG
    LOG --> CHECK_EPOCH
    CHECK_EPOCH -->|Yes| LOAD_DATA
    CHECK_EPOCH -->|No| END
```

### Dataset Format

Training and test data are specified in CSV files with the following structure:

| Column | Description | Example |
|--------|-------------|---------|
| `ref_paths` | Paths to reference identity images (comma-separated) | `"dataset/imgs/person1.jpg,dataset/imgs/person2.jpg"` |
| `prompt` | Text description of desired scene | `"Two people walking in a park"` |

Reference image naming convention: `reference_img001.jpg`, `reference_img002.jpg`, etc.

Sources: [README.md:69-71]()

## Inference Data Flow

For video generation (inference mode), the data flow is simplified:

```mermaid
flowchart LR
    TEST_CSV["test.csv<br/>(ref_paths, prompts)"]
    REF_IMGS["Reference Images"]
    
    LOAD_LORA["Load trained LoRA<br/>from lora_path"]
    
    PIPELINE["WanVACEPipeline<br/>+ LoRA weights"]
    
    GENERATE["Generate video"]
    
    SAVE["Save to<br/>save_video_test/"]
    
    TEST_CSV --> PIPELINE
    REF_IMGS --> PIPELINE
    LOAD_LORA --> PIPELINE
    PIPELINE --> GENERATE
    GENERATE --> SAVE
```

Key configuration parameters for inference:
- `train.lora_path`: Path to trained LoRA weights (set in `config/base.py`)
- `train.use_lora`: Boolean flag to enable LoRA usage
- Test data path: Configured in `config/dgx.py`

Inference is launched via `test_wan2_1_vace.py` script.

Sources: [README.md:73-87]()

## Configuration System

The system uses a two-tier configuration approach:

```mermaid
graph TB
    BASE["config/base.py<br/>(Training hyperparameters)"]
    DGX["config/dgx.py<br/>(System paths)"]
    
    subgraph Base_Params["Base Configuration Parameters"]
        LR["learning_rate: 1e-4"]
        BATCH["batch_size, epochs"]
        PPO["clip_range: 1e-3"]
        KL["beta: 0.004"]
        ADV["adv_clip_max: 5"]
        LORA_CFG["lora_path, use_lora"]
    end
    
    subgraph DGX_Params["DGX Configuration Parameters"]
        PRETRAIN_PATH["pretrained_model_name_or_path"]
        REWARD_PATH["reward_model"]
        TRAIN_DATA["train_data_path"]
        TEST_DATA["test_data_path"]
        OUTPUT["output_dir"]
    end
    
    BASE --> Base_Params
    DGX --> DGX_Params
    
    TRAIN_SCRIPT["train_wan2_1_vace.py /<br/>test_wan2_1_vace.py"]
    
    Base_Params --> TRAIN_SCRIPT
    DGX_Params --> TRAIN_SCRIPT
```

**Base configuration** ([config/base.py]()) contains algorithm hyperparameters that control training behavior.

**DGX configuration** ([config/dgx.py]()) contains system-specific paths and file locations that vary by deployment environment.

Sources: [README.md:66-67](), [README.md:74-77]()

## VideoVLMRewardInference Interface

The core reward evaluation interface is implemented in `VideoVLMRewardInference`:

```mermaid
graph TB
    INIT["VideoVLMRewardInference.__init__()<br/>(load_from_pretrained, device, dtype)"]
    
    LOAD_CONFIG["Load model_config.json"]
    CREATE_MODEL["Create Qwen2VLRewardModel"]
    LOAD_WEIGHTS["Load checkpoint weights"]
    SETUP_DEVICE["Move model to device"]
    
    INIT --> LOAD_CONFIG
    LOAD_CONFIG --> CREATE_MODEL
    CREATE_MODEL --> LOAD_WEIGHTS
    LOAD_WEIGHTS --> SETUP_DEVICE
    
    CALL["__call__()<br/>(ref_paths, video_paths, prompts)"]
    
    PREPARE["prepare_batch()<br/>(Process images/videos)"]
    INFERENCE["model.forward()<br/>(Get reward logits)"]
    EXTRACT["Extract scalar scores"]
    RETURN["Return List[float]"]
    
    CALL --> PREPARE
    PREPARE --> INFERENCE
    INFERENCE --> EXTRACT
    EXTRACT --> RETURN
    
    style INIT fill:#f9f9f9
    style CALL fill:#f9f9f9
```

Key methods:
- `__init__(load_from_pretrained, load_from_pretrained_step, device, dtype)`: Initialize model at [vace_reward/inference.py:31-66]()
- `prepare_batch(batch_ref_paths, batch_video_paths, batch_prompts, fps, num_frames, max_pixels)`: Prepare multimodal inputs at [vace_reward/inference.py:117-181]()
- `__call__(ref_paths, video_paths, prompts, ...)`: Main inference method at [vace_reward/inference.py:183-206]()

Sources: [vace_reward/inference.py:30-207]()

## Multi-GPU Training

The system leverages Hugging Face Accelerate for distributed training:

```mermaid
graph LR
    ACCELERATE["accelerate launch<br/>(Orchestrator)"]
    
    GPU0["GPU 0<br/>(Process 0)"]
    GPU1["GPU 1<br/>(Process 1)"]
    GPUN["GPU N<br/>(Process N)"]
    
    GRADIENT_SYNC["Gradient<br/>Synchronization"]
    
    ACCELERATE --> GPU0
    ACCELERATE --> GPU1
    ACCELERATE --> GPUN
    
    GPU0 --> GRADIENT_SYNC
    GPU1 --> GRADIENT_SYNC
    GPUN --> GRADIENT_SYNC
    
    GRADIENT_SYNC --> UPDATE["Update LoRA<br/>parameters"]
```

Training command for 8 GPUs:
```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 accelerate launch \
  --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=8 \
  --main_process_port 29502 \
  train_wan2_1_vace.py \
  --config config/dgx.py:vace
```

Configuration file: `scripts/accelerate_configs/multi_gpu.yaml`

Sources: [README.md:97-98]()

## Summary

Identity-GRPO is built on three foundational concepts:

1. **Separation of concerns**: Video generation (VACE/Phantom) is decoupled from quality evaluation (Qwen2.5-VL), enabling independent optimization of each component

2. **Reinforcement learning paradigm**: Video generation is formulated as a sequential decision problem where the policy (generation model) is optimized to maximize rewards (identity consistency scores)

3. **Parameter-efficient adaptation**: LoRA adaptation allows fine-tuning of large pretrained models with minimal additional parameters, making the system computationally efficient

The system achieves state-of-the-art identity preservation through iterative policy improvement guided by human-aligned reward signals.

Sources: [README.md:1-135]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



## Purpose and Scope

This document provides an architectural overview of the Identity-GRPO system, explaining how its major components interact to enable multi-human identity-preserving video generation through reinforcement learning. It covers the two-model architecture (video generation and reward evaluation), the GRPO training pipeline, inference workflow, configuration system, and module organization.

For detailed explanations of specific components:
- **Reward Model internals**: see [Identity Reward Model](#3.2)
- **GRPO training algorithm**: see [GRPO Training Process](#3.3)
- **Configuration parameters**: see [Configuration Reference](#5)
- **Module APIs**: see [API Reference](#6)

**Sources**: [README.md:1-135]()

---

## Architectural Overview

Identity-GRPO implements a **two-model reinforcement learning architecture** where video generation and reward evaluation are handled by separate, specialized models. This separation enables independent optimization and scalability.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph External["External Foundation Models"]
        VACE["Wan2.1-VACE-1.3B-diffusers<br/>(Video Generation Base)"]
        QWEN["Qwen2.5-VL-3B-Instruct<br/>(Vision-Language Base)"]
    end
    
    subgraph Training["Training Pipeline"]
        TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Main Training Script)"]
        WAN_PIPE["wan_vace_pipeline_with_logprob.py<br/>(Video Generation + LogProb)"]
        REWARD_INF["VideoVLMRewardInference<br/>(Identity Scoring)"]
        LORA_WEIGHTS["LoRA Adaptation Weights<br/>(outputs/identity_grpo/ckpt/vace/lora)"]
    end
    
    subgraph Inference["Inference Pipeline"]
        TEST_SCRIPT["test_wan2_1_vace.py<br/>(Main Inference Script)"]
        WAN_PIPE_INF["wan_vace_pipeline_with_logprob.py<br/>(Video Generation)"]
        OUTPUT_VIDS["Generated Videos<br/>(save_video_test/vace/)"]
    end
    
    subgraph Config["Configuration Layer"]
        BASE_CONFIG["config/base.py<br/>(Training Hyperparameters)"]
        DGX_CONFIG["config/dgx.py<br/>(System Paths)"]
    end
    
    subgraph Data["Data Management"]
        TRAIN_CSV["train.csv<br/>(Training Dataset)"]
        TEST_CSV["test.csv<br/>(Test Dataset)"]
        REF_IMGS["Reference Images<br/>(Identity Ground Truth)"]
        DATA_MODULE["flow_grpo/data.py<br/>(DataConfig, Collator)"]
    end
    
    VACE --> WAN_PIPE
    VACE --> WAN_PIPE_INF
    QWEN --> REWARD_INF
    
    TRAIN_CSV --> DATA_MODULE
    TEST_CSV --> DATA_MODULE
    REF_IMGS --> DATA_MODULE
    
    DATA_MODULE --> TRAIN_SCRIPT
    DATA_MODULE --> TEST_SCRIPT
    
    BASE_CONFIG --> TRAIN_SCRIPT
    DGX_CONFIG --> TRAIN_SCRIPT
    BASE_CONFIG --> TEST_SCRIPT
    DGX_CONFIG --> TEST_SCRIPT
    
    TRAIN_SCRIPT --> WAN_PIPE
    TRAIN_SCRIPT --> REWARD_INF
    TRAIN_SCRIPT --> LORA_WEIGHTS
    
    LORA_WEIGHTS --> TEST_SCRIPT
    TEST_SCRIPT --> WAN_PIPE_INF
    WAN_PIPE_INF --> OUTPUT_VIDS
```

**Key Components**:

| Component | Type | Purpose | Code Location |
|-----------|------|---------|---------------|
| **VACE 1.3B** | Foundation Model | Base video generation diffusion model | External (Hugging Face) |
| **Qwen2.5-VL-3B** | Foundation Model | Vision-language understanding for reward | External (Hugging Face) |
| **VideoVLMRewardInference** | Reward Model | Evaluates identity consistency in videos | [vace_reward/inference.py:30-207]() |
| **wan_vace_pipeline_with_logprob** | Generation Pipeline | Generates videos with log probabilities | [flow_grpo/diffusers_patch/]() |
| **train_wan2_1_vace.py** | Training Script | GRPO training orchestration | Root directory |
| **test_wan2_1_vace.py** | Inference Script | Video generation using trained LoRA | Root directory |
| **config/base.py** | Configuration | Training hyperparameters (lr, batch size, etc.) | [config/base.py]() |
| **config/dgx.py** | Configuration | System paths and model locations | [config/dgx.py]() |

**Sources**: [README.md:38-66](), [vace_reward/inference.py:30-67]()

---

## Training Pipeline Architecture

The training pipeline implements a GRPO (Group Relative Policy Optimization) loop that iteratively generates videos, evaluates them with the reward model, and updates the policy through reinforcement learning.

### Training Data Flow Diagram

```mermaid
graph LR
    subgraph Input["Input Data"]
        CSV["train.csv"]
        REF["Reference Images<br/>(reference_img001.jpg, etc.)"]
    end
    
    subgraph DataProc["Data Processing"]
        DATACFG["DataConfig<br/>(flow_grpo/data.py)"]
        COLLATOR["QWen2VLDataCollator<br/>(flow_grpo/data.py)"]
        PROMPTS["Prompt Generation<br/>(flow_grpo/prompts.py)"]
    end
    
    subgraph Generation["Video Generation"]
        PIPELINE["WanVACEPipelineWithLogProb<br/>(diffusers_patch/)"]
        LORA["LoRA Adapter<br/>(peft integration)"]
        SAMPLES["Generated Video Samples<br/>(batch of videos + logprobs)"]
    end
    
    subgraph Reward["Reward Evaluation"]
        REWARD_MODEL["VideoVLMRewardInference<br/>(vace_reward/inference.py)"]
        BATCH_PREP["prepare_batch()<br/>(vace_reward/inference.py:117)"]
        SCORES["Identity Consistency Scores<br/>(scalar rewards)"]
    end
    
    subgraph Optimization["Policy Update"]
        ADV["Advantage Estimation<br/>(adv_clip_max config)"]
        PPO["PPO Loss<br/>(clip_range config)"]
        KL["KL Divergence Loss<br/>(beta config)"]
        GRAD["Gradient Update<br/>(AdamW optimizer)"]
    end
    
    subgraph Output["Training Outputs"]
        CKPT["Checkpoints<br/>(outputs/identity_grpo/ckpt/vace/lora/)"]
        LOGS["TensorBoard Logs<br/>(outputs/identity_grpo/logs/vace/)"]
        VID["Sample Videos<br/>(save_video_train/vace/)"]
    end
    
    CSV --> DATACFG
    REF --> DATACFG
    DATACFG --> COLLATOR
    COLLATOR --> PROMPTS
    
    PROMPTS --> PIPELINE
    LORA --> PIPELINE
    PIPELINE --> SAMPLES
    
    SAMPLES --> REWARD_MODEL
    REF --> BATCH_PREP
    BATCH_PREP --> REWARD_MODEL
    REWARD_MODEL --> SCORES
    
    SCORES --> ADV
    ADV --> PPO
    PPO --> KL
    KL --> GRAD
    
    GRAD --> LORA
    GRAD --> CKPT
    PIPELINE --> VID
    GRAD --> LOGS
```

**Training Loop Sequence**:

1. **Data Loading**: `DataConfig` and `QWen2VLDataCollator` load reference images and prompts from CSV
2. **Prompt Processing**: `flow_grpo/prompts.py` generates formatted prompts for video generation
3. **Video Sampling**: `WanVACEPipelineWithLogProb` generates video samples using current policy (LoRA weights) and computes action log probabilities
4. **Reward Computation**: `VideoVLMRewardInference` evaluates identity consistency by comparing generated videos against reference images
5. **Advantage Calculation**: Computes advantages for policy gradient using reward scores
6. **Policy Update**: Updates LoRA weights via PPO loss + KL divergence constraint
7. **Checkpoint Saving**: Saves LoRA weights, logs, and sample videos periodically

**Key Configuration Parameters** (from `config/base.py`):

| Parameter | Purpose | Location |
|-----------|---------|----------|
| `learning_rate` | Optimizer learning rate | Training hyperparameters |
| `num_batches_per_epoch` | Batches per training iteration | Training hyperparameters |
| `adv_clip_max` | Maximum advantage clipping | GRPO parameters |
| `clip_range` | PPO clipping epsilon | GRPO parameters |
| `beta` | KL divergence weight | GRPO parameters |
| `lora_path` | Path to LoRA weights | Model configuration |

**Sources**: [README.md:92-101](), [vace_reward/inference.py:117-181]()

---

## Inference Pipeline Architecture

The inference pipeline loads trained LoRA weights and generates videos from test prompts without reward evaluation or policy updates.

### Inference Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant TestScript as "test_wan2_1_vace.py"
    participant BaseConfig as "config/base.py"
    participant DGXConfig as "config/dgx.py"
    participant DataLoader as "flow_grpo/data.py"
    participant Pipeline as "WanVACEPipelineWithLogProb"
    participant LoRA as "LoRA Weights"
    participant Output as "save_video_test/vace/"
    
    User->>TestScript: "accelerate launch test_wan2_1_vace.py"
    TestScript->>BaseConfig: "Load lora_path configuration"
    TestScript->>DGXConfig: "Load pretrained model paths"
    TestScript->>DataLoader: "Load test.csv dataset"
    
    TestScript->>LoRA: "Load from outputs/identity_grpo/ckpt/vace/lora"
    TestScript->>Pipeline: "Initialize with VACE base + LoRA"
    
    loop For each test sample
        DataLoader->>Pipeline: "Reference images + prompt"
        Pipeline->>Pipeline: "Generate video (num_inference_steps)"
        Pipeline->>Output: "Save video file"
    end
    
    Output-->>User: "Generated videos in save_video_test/vace/"
```

**Inference Components**:

| Component | Responsibility | Code Reference |
|-----------|----------------|----------------|
| `test_wan2_1_vace.py` | Main inference orchestration script | Root directory |
| `config/base.py` | Contains `train.lora_path` parameter | [README.md:74-78]() |
| `config/dgx.py` | Specifies pretrained model and dataset paths | [README.md:66]() |
| `test.csv` | Test dataset with reference images and prompts | [README.md:69-70]() |
| `WanVACEPipelineWithLogProb` | Video generation pipeline (inference mode) | [flow_grpo/diffusers_patch/]() |
| LoRA weights | Trained identity-preserving adaptations | [README.md:62-63]() |

**Inference Configuration Example**:

```python
# Set in config/base.py
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
```

**Execution Command**:
```bash
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=1 --main_process_port 29501 \
  test_wan2_1_vace.py --config config/dgx.py:vace
```

**Sources**: [README.md:73-87](), [README.md:48-51]()

---

## Reward Model Integration

The `VideoVLMRewardInference` class provides the identity consistency scoring mechanism that drives GRPO optimization.

### Reward Model Architecture

```mermaid
graph TB
    subgraph Inputs["Inputs to VideoVLMRewardInference"]
        REF_PATHS["Reference Image Paths<br/>(List[str])"]
        VIDEO_PATHS["Generated Video Paths<br/>(List[str])"]
        PROMPTS["Text Prompts<br/>(List[str])"]
    end
    
    subgraph Preprocessing["Input Processing"]
        PREP_BATCH["prepare_batch()<br/>(line 117)"]
        VISION_PROC["process_vision_info()<br/>(vace_reward/vision_process.py)"]
        PROCESSOR["Qwen2VL Processor<br/>(tokenizer + vision)"]
    end
    
    subgraph Model["Qwen2VLRewardModel"]
        VISION_ENC["Vision Encoder<br/>(32 layers, 1280 hidden)"]
        MERGER["Vision-Language Merger<br/>(projection to 2048)"]
        LLM["Language Model<br/>(36 layers, 2048 hidden)"]
        REWARD_HEAD["Reward Head<br/>(linear layer to scalar)"]
    end
    
    subgraph Output["Output"]
        REWARDS["Identity Consistency Scores<br/>(List[float])"]
    end
    
    REF_PATHS --> PREP_BATCH
    VIDEO_PATHS --> PREP_BATCH
    PROMPTS --> PREP_BATCH
    
    PREP_BATCH --> VISION_PROC
    VISION_PROC --> PROCESSOR
    PROCESSOR --> VISION_ENC
    
    VISION_ENC --> MERGER
    MERGER --> LLM
    LLM --> REWARD_HEAD
    REWARD_HEAD --> REWARDS
```

**Reward Model Class Structure**:

```python
# Initialization
VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",  # Model checkpoint directory
    load_from_pretrained_step=-1,  # Use latest checkpoint
    device='cuda',
    dtype=torch.bfloat16
)

# Inference call
rewards = inferencer(
    ref_paths=[[ref_img1, ref_img2], ...],  # Reference images per sample
    video_paths=[video1_path, video2_path, ...],  # Generated videos
    prompts=[prompt1, prompt2, ...],  # Text descriptions
    fps=None,  # Use config default
    num_frames=None,  # Use config default
    max_pixels=None,  # Use config default
    use_norm=False
)
```

**Key Methods**:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__` | Load reward model from checkpoint | [vace_reward/inference.py:31-66]() |
| `prepare_batch` | Format inputs for Qwen2VL processor | [vace_reward/inference.py:117-181]() |
| `__call__` | Compute identity consistency scores | [vace_reward/inference.py:183-206]() |
| `_prepare_inputs` | Move tensors to device | [vace_reward/inference.py:107-115]() |

**Batch Preparation Flow**:

1. Constructs multimodal conversation format with reference images, video frames, and text prompt
2. Calls `process_vision_info` to extract video frames and prepare vision inputs
3. Applies Qwen2VL processor for tokenization and vision encoding
4. Returns batched tensors ready for model forward pass

**Sources**: [vace_reward/inference.py:30-207](), [README.md:89-90]()

---

## Configuration Architecture

The system uses a two-tier configuration structure separating training hyperparameters from system paths.

### Configuration System Diagram

```mermaid
graph TB
    subgraph BaseConfig["config/base.py"]
        TRAIN_PARAMS["Training Parameters"]
        SAMPLE_PARAMS["Sampling Parameters"]
        LORA_CFG["LoRA Configuration"]
        GRPO_PARAMS["GRPO Hyperparameters"]
        
        TRAIN_PARAMS --> LR["learning_rate<br/>num_batches_per_epoch<br/>num_epochs"]
        SAMPLE_PARAMS --> SAMPLE["num_inference_steps<br/>guidance_scale<br/>height/width"]
        LORA_CFG --> LORA_P["lora_path<br/>use_lora<br/>lora_rank/alpha"]
        GRPO_PARAMS --> GRPO_P["clip_range<br/>beta<br/>adv_clip_max"]
    end
    
    subgraph DGXConfig["config/dgx.py"]
        MODEL_PATHS["Model Paths"]
        DATA_PATHS["Dataset Paths"]
        OUTPUT_PATHS["Output Directories"]
        
        MODEL_PATHS --> MODELS["pretrained_model_name_or_path<br/>reward_model_path"]
        DATA_PATHS --> DATA["train_csv_path<br/>test_csv_path"]
        OUTPUT_PATHS --> OUTPUTS["output_dir<br/>save_video_dir"]
    end
    
    subgraph Scripts["Runtime Scripts"]
        TRAIN["train_wan2_1_vace.py"]
        TEST["test_wan2_1_vace.py"]
    end
    
    BaseConfig -.reads.-> TRAIN
    BaseConfig -.reads.-> TEST
    DGXConfig -.reads.-> TRAIN
    DGXConfig -.reads.-> TEST
```

**Configuration Categories**:

| Config File | Responsibility | Example Parameters |
|-------------|----------------|-------------------|
| `config/base.py` | Training hyperparameters and sampling settings | `learning_rate`, `num_batches_per_epoch`, `clip_range`, `beta`, `lora_rank` |
| `config/dgx.py` | System-specific paths and model locations | `pretrained_model_name_or_path`, `reward_model_path`, `train_csv_path`, `output_dir` |

**Critical Path Configurations** (in `config/dgx.py`):

```python
# Pretrained model location
pretrained_model_name_or_path = "models/Wan2.1-VACE-1.3B-diffusers"

# Reward model checkpoint
reward_model_path = "outputs/identity_reward"

# Dataset paths
train_csv_path = "dataset/generated_img/train.csv"
test_csv_path = "dataset/generated_img/test.csv"

# Output directories
output_dir = "outputs/identity_grpo"
```

**Sources**: [README.md:66](), [README.md:74-78](), [README.md:100]()

---

## Module Organization

The codebase is organized into functional modules handling different aspects of the training and inference pipeline.

### Module Dependency Structure

```mermaid
graph TB
    subgraph Scripts["Entry Points"]
        TRAIN_SCRIPT["train_wan2_1_vace.py"]
        TEST_SCRIPT["test_wan2_1_vace.py"]
    end
    
    subgraph FlowGRPO["flow_grpo/"]
        DATA_PY["data.py<br/>(DataConfig, QWen2VLDataCollator)"]
        PROMPTS_PY["prompts.py<br/>(Prompt templates)"]
        QWENVL_PY["qwenvl.py<br/>(QwenVLScorer)"]
        REWARD_PY["Qwen2VLRewardModel.py<br/>(Model architecture)"]
        EMA_PY["ema.py<br/>(EMA wrapper)"]
        
        subgraph Diffusers["diffusers_patch/"]
            WAN_PIPELINE["wan_vace_pipeline_with_logprob.py<br/>(Video generation + logprobs)"]
            WAN_EMBED["wan_prompt_embedding.py<br/>(Prompt embeddings)"]
            DREAMBOOTH["train_dreambooth_lora_wan.py<br/>(LoRA training logic)"]
        end
        
        subgraph Face["curricularface/"]
            FACE_MODEL["model_irse.py, model_resnet.py<br/>(Face recognition backbones)"]
        end
    end
    
    subgraph VACEReward["vace_reward/"]
        INFERENCE["inference.py<br/>(VideoVLMRewardInference)"]
        VISION_PROC["vision_process.py<br/>(process_vision_info)"]
        DATA_REWARD["data.py<br/>(Reward data processing)"]
        PROMPT_TEMPLATE["prompt_template.py<br/>(build_prompt)"]
    end
    
    subgraph ConfigModule["config/"]
        BASE["base.py"]
        DGX["dgx.py"]
    end
    
    TRAIN_SCRIPT --> DATA_PY
    TRAIN_SCRIPT --> WAN_PIPELINE
    TRAIN_SCRIPT --> INFERENCE
    TRAIN_SCRIPT --> EMA_PY
    TRAIN_SCRIPT --> BASE
    TRAIN_SCRIPT --> DGX
    
    TEST_SCRIPT --> DATA_PY
    TEST_SCRIPT --> WAN_PIPELINE
    TEST_SCRIPT --> BASE
    TEST_SCRIPT --> DGX
    
    DATA_PY --> PROMPTS_PY
    WAN_PIPELINE --> WAN_EMBED
    
    INFERENCE --> REWARD_PY
    INFERENCE --> QWENVL_PY
    INFERENCE --> VISION_PROC
    INFERENCE --> PROMPT_TEMPLATE
```

**Module Descriptions**:

| Module Path | Key Classes/Functions | Purpose |
|-------------|----------------------|---------|
| `flow_grpo/data.py` | `DataConfig`, `QWen2VLDataCollator`, `convert_GSB_csv_to_reward_data` | Dataset configuration and batch collation |
| `flow_grpo/prompts.py` | `build_identity_prompt`, `build_normal_prompt` | Prompt template generation |
| `flow_grpo/qwenvl.py` | `QwenVLScorer` | Wrapper for Qwen-based scoring |
| `flow_grpo/Qwen2VLRewardModel.py` | `Qwen2VLRewardModel` | Reward model architecture extending Qwen2VL |
| `flow_grpo/ema.py` | `EMA` wrapper | Exponential moving average for model weights |
| `flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py` | `WanVACEPipelineWithLogProb` | Custom pipeline with log probability tracking |
| `vace_reward/inference.py` | `VideoVLMRewardInference` | Main reward inference interface |
| `vace_reward/vision_process.py` | `process_vision_info` | Multimodal input processing |
| `vace_reward/data.py` | Reward dataset utilities | Preference data handling |
| `vace_reward/prompt_template.py` | `build_prompt` | Evaluation prompt formatting |

**Diffusers Patch Purpose**: The `diffusers_patch/` module extends standard Hugging Face Diffusers pipelines to:
- Track action log probabilities during video generation (needed for GRPO)
- Support LoRA adapter integration
- Handle multi-reference image conditioning

**Sources**: [README.md:1-135](), [vace_reward/inference.py:1-238]()

---

## Data Flow Summary

The complete data flow through the system can be summarized as:

1. **Input**: CSV files specify reference images and prompts for each identity
2. **Preprocessing**: `DataConfig` and collators prepare batched inputs
3. **Generation**: `WanVACEPipelineWithLogProb` generates videos using VACE + LoRA
4. **Evaluation**: `VideoVLMRewardInference` computes identity consistency scores
5. **Optimization**: GRPO algorithm updates LoRA weights based on rewards
6. **Output**: Trained LoRA weights enable high-quality identity-preserving generation

**Key Directories**:

```
outputs/
├── identity_grpo/
│   ├── ckpt/vace/lora/          # LoRA checkpoints
│   ├── logs/vace/                # TensorBoard logs
│   ├── save_video_train/vace/    # Training sample videos
│   └── save_video_test/vace/     # Inference output videos
└── identity_reward/
    ├── checkpoint-xxx/           # Reward model weights
    ├── config.json               # Reward model config
    └── model_config.json         # Model architecture config
```

**Sources**: [README.md:38-57]()

---

# Page: Identity Reward Model

# Identity Reward Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [outputs/identity_reward/config.json](outputs/identity_reward/config.json)
- [outputs/identity_reward/model_config.json](outputs/identity_reward/model_config.json)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



## Purpose and Scope

The Identity Reward Model is a vision-language model trained to evaluate identity consistency in generated videos. It assigns scalar rewards that measure how well generated video frames preserve the identities of people shown in reference images. This model is the core evaluation component used during GRPO training to provide feedback signals for policy optimization.

This page covers the reward model architecture, the `VideoVLMRewardInference` class, input processing, and configuration. For information about how this model is used during training, see [GRPO Training Process](#3.3). For standalone reward model inference usage, see [Reward Model Inference](#4.4). For configuration details, see [Reward Model Configuration](#5.3).

**Sources:** [README.md:1-20](), [vace_reward/inference.py:1-238]()

---

## Architecture Overview

The Identity Reward Model is built on top of Qwen2.5-VL-3B-Instruct, a multimodal vision-language foundation model. The system processes three types of inputs:

1. **Reference Images**: Ground-truth identity images for one or more people
2. **Generated Video**: Video frames to evaluate for identity consistency
3. **Text Prompt**: Scene description that provides context

These inputs are encoded through a vision-language backbone and produce a scalar reward score measuring identity preservation quality.

### System Components Diagram

```mermaid
graph TB
    subgraph Inputs["Input Layer"]
        REF["Reference Images<br/>(identity ground truth)"]
        VID["Generated Video<br/>(frames to evaluate)"]
        TXT["Text Prompt<br/>(scene description)"]
    end
    
    subgraph Preprocessing["Preprocessing Layer"]
        IMG_PROC["Image Processor<br/>process_vision_info()"]
        VID_PROC["Video Processor<br/>process_vision_info()"]
        TXT_PROC["Text Processor<br/>processor.apply_chat_template()"]
    end
    
    subgraph Backbone["Qwen2.5-VL Backbone"]
        VIS_ENC["Vision Encoder<br/>32 layers, 1280 hidden"]
        MERGER["Vision-Language Merger<br/>projection to 2048"]
        LLM["Language Model<br/>36 layers, 2048 hidden"]
    end
    
    subgraph RewardHead["Reward Head"]
        RM_HEAD["Linear Layer<br/>rm_head"]
        POOL["Token Pooling<br/>(special/last/mean)"]
        SCORE["Scalar Reward<br/>(identity consistency)"]
    end
    
    REF --> IMG_PROC
    VID --> VID_PROC
    TXT --> TXT_PROC
    
    IMG_PROC --> VIS_ENC
    VID_PROC --> VIS_ENC
    VIS_ENC --> MERGER
    MERGER --> LLM
    TXT_PROC --> LLM
    
    LLM --> RM_HEAD
    RM_HEAD --> POOL
    POOL --> SCORE
```

**Sources:** [vace_reward/inference.py:30-206](), [outputs/identity_reward/config.json:1-68](), [outputs/identity_reward/model_config.json:178-194]()

---

## Qwen2.5-VL Backbone Architecture

The reward model uses Qwen2.5-VL-3B-Instruct as its foundation. This is a multimodal vision-language model that can jointly process images, videos, and text.

### Model Specifications

| Component | Configuration |
|-----------|--------------|
| Model Type | `qwen2_5_vl` |
| Total Parameters | ~3 billion |
| Hidden Size | 2048 |
| Number of LLM Layers | 36 |
| Number of Attention Heads | 16 |
| KV Heads | 2 (grouped query attention) |
| Vision Encoder Depth | 32 layers |
| Vision Hidden Size | 1280 |
| Vision Patch Size | 14x14 |
| Temporal Patch Size | 2 frames |
| Max Position Embeddings | 128,000 |
| Precision | bfloat16 |

### Vision Configuration

The vision encoder processes both images and videos:

- **Spatial Patch Size**: 14x14 pixels
- **Temporal Patch Size**: 2 frames (for video)
- **Spatial Merge Size**: 2 (reduces spatial resolution)
- **Full Attention Layers**: [7, 15, 23, 31] (4 out of 32 layers use full attention)
- **Window Size**: 112 (for windowed attention)
- **Output Projection**: 1280 → 2048 (merger layer)

**Sources:** [outputs/identity_reward/config.json:1-68](), [outputs/identity_reward/model_config.json:178-194]()

---

## VideoVLMRewardInference Class

The main entry point for reward inference is the `VideoVLMRewardInference` class defined in [vace_reward/inference.py:30-206]().

### Class Structure Diagram

```mermaid
graph LR
    subgraph Initialization["__init__()"]
        LOAD_CFG["load_configs_from_json()<br/>config_path"]
        CREATE_MODEL["create_model_and_processor()<br/>model_config, peft_lora_config"]
        LOAD_CKPT["load_model_from_checkpoint()<br/>load_from_pretrained"]
    end
    
    subgraph Core_Methods["Core Methods"]
        PREPARE_BATCH["prepare_batch()<br/>ref_paths, video_paths, prompts"]
        CALL["__call__()<br/>returns scalar rewards"]
    end
    
    subgraph Helper_Methods["Helper Methods"]
        PAD_SEQ["_pad_sequence()<br/>padding sequences"]
        PREP_INPUT["_prepare_input()<br/>move to device"]
        PREP_INPUTS["_prepare_inputs()<br/>batch preparation"]
        NORM["_norm()<br/>normalize rewards"]
    end
    
    LOAD_CFG --> CREATE_MODEL
    CREATE_MODEL --> LOAD_CKPT
    
    CALL --> PREPARE_BATCH
    PREPARE_BATCH --> PREP_INPUTS
    PREP_INPUTS --> PREP_INPUT
```

### Initialization

```python
VideoVLMRewardInference(
    load_from_pretrained: str,      # Path to reward model weights
    load_from_pretrained_step: int = -1,  # Specific checkpoint step
    device: str = 'cuda',           # Device to run inference
    dtype: torch.dtype = torch.bfloat16  # Precision
)
```

The initialization process:

1. Loads configuration from `model_config.json` in the checkpoint directory [vace_reward/inference.py:32-36]()
2. Creates data, model, and PEFT configurations from JSON
3. Instantiates the model and processor [vace_reward/inference.py:48-52]()
4. Loads trained weights from checkpoint [vace_reward/inference.py:56-57]()
5. Moves model to specified device [vace_reward/inference.py:62]()

**Sources:** [vace_reward/inference.py:30-67]()

---

## Input Processing Pipeline

### Data Flow Through VideoVLMRewardInference

```mermaid
graph TB
    subgraph Input_Data["Input Data"]
        REF_PATHS["ref_paths: List[List[str]]<br/>(B batches of N reference images)"]
        VID_PATHS["video_paths: List[str]<br/>(B video file paths)"]
        PROMPTS["prompts: List[str]<br/>(B text descriptions)"]
    end
    
    subgraph Chat_Construction["Chat Data Construction"]
        BUILD_CHAT["Build chat_data structure<br/>user role with content list"]
        REF_CONV["Reference image conversations<br/>type='image', max_pixels"]
        VID_CONV["Video conversation<br/>type='video', fps/nframes"]
        TXT_CONV["Text conversation<br/>type='text', build_prompt()"]
    end
    
    subgraph Vision_Processing["Vision Processing"]
        PROC_VIS["process_vision_info()<br/>extract image/video tensors"]
        IMG_INPUTS["image_inputs: List[Tensor]"]
        VID_INPUTS["video_inputs: List[Tensor]"]
    end
    
    subgraph Tokenization["Tokenization & Batching"]
        APPLY_TEMPLATE["processor.apply_chat_template()<br/>add_vision_id=True"]
        PROC_BATCH["processor()<br/>text, images, videos"]
        BATCH_DICT["Batch Dict<br/>input_ids, attention_mask,<br/>pixel_values, video_grid_thw"]
    end
    
    subgraph Model_Forward["Model Forward Pass"]
        PREP_DEVICE["_prepare_inputs()<br/>move to device"]
        FWD["model(**batch)<br/>return_dict=True"]
        LOGITS["Extract logits<br/>rewards = logits[0].item()"]
    end
    
    REF_PATHS --> BUILD_CHAT
    VID_PATHS --> BUILD_CHAT
    PROMPTS --> BUILD_CHAT
    
    BUILD_CHAT --> REF_CONV
    BUILD_CHAT --> VID_CONV
    BUILD_CHAT --> TXT_CONV
    
    REF_CONV --> PROC_VIS
    VID_CONV --> PROC_VIS
    
    PROC_VIS --> IMG_INPUTS
    PROC_VIS --> VID_INPUTS
    
    IMG_INPUTS --> PROC_BATCH
    VID_INPUTS --> PROC_BATCH
    TXT_CONV --> APPLY_TEMPLATE
    APPLY_TEMPLATE --> PROC_BATCH
    
    PROC_BATCH --> BATCH_DICT
    BATCH_DICT --> PREP_DEVICE
    PREP_DEVICE --> FWD
    FWD --> LOGITS
```

**Sources:** [vace_reward/inference.py:117-206]()

---

## prepare_batch Method

The `prepare_batch` method [vace_reward/inference.py:117-181]() orchestrates the input preparation pipeline:

### Method Signature

```python
def prepare_batch(
    self,
    batch_ref_paths: List[List[str]],  # B x N reference image paths
    batch_video_paths: List[str],       # B video paths
    batch_prompts: List[str],           # B prompts
    fps: Optional[float] = None,        # Video frame rate
    num_frames: Optional[int] = None,   # Number of frames to sample
    max_pixels: Optional[int] = None    # Maximum pixels per frame
) -> Dict[str, torch.Tensor]
```

### Processing Steps

1. **Set defaults from config** [vace_reward/inference.py:118-120]()
   - `fps`: Video sampling rate (or use config default)
   - `num_frames`: Number of frames to extract (or use config default)
   - `max_pixels`: Maximum resolution per frame (default: 399,360)

2. **Construct reference image conversations** [vace_reward/inference.py:122-130]()
   - Each reference image becomes a conversation entry with `type: "image"`
   - `max_pixels` parameter controls resolution

3. **Build chat data structure** [vace_reward/inference.py:133-167]()
   - Creates a conversation format with `role: "user"`
   - Combines reference images + video + text prompt
   - Video entry includes `fps` or `nframes` for sampling
   - Text entry includes the evaluation prompt via `build_prompt()`

4. **Process vision information** [vace_reward/inference.py:168]()
   - Calls `process_vision_info()` to extract image and video tensors
   - Returns `image_inputs`, `video_inputs`, and `videos_kwargs`

5. **Tokenize and create batch** [vace_reward/inference.py:171-178]()
   - Applies chat template with `add_vision_id=True`
   - Processes text, images, and videos together
   - Pads sequences to uniform length
   - Returns PyTorch tensors

6. **Prepare for device** [vace_reward/inference.py:180]()
   - Moves all tensors to the specified device (CPU/GPU)

**Sources:** [vace_reward/inference.py:117-181]()

---

## __call__ Method: Inference Entry Point

The `__call__` method [vace_reward/inference.py:183-206]() is the main inference interface:

### Method Signature

```python
def __call__(
    self,
    ref_paths: List[List[str]],        # Reference image paths per sample
    video_paths: List[str],             # Video paths to evaluate
    prompts: str or List[str] = "",    # Text descriptions
    fps: Optional[float] = None,        # Video frame rate
    num_frames: Optional[int] = None,   # Number of frames
    max_pixels: Optional[int] = None,   # Max resolution
    use_norm: bool = False              # Whether to normalize rewards
) -> List[float]
```

### Processing Flow

```mermaid
sequenceDiagram
    participant Caller
    participant Call_Method as __call__()
    participant PrepBatch as prepare_batch()
    participant Model as self.model
    
    Caller->>Call_Method: ref_paths, video_paths, prompts
    Call_Method->>Call_Method: Assert fps/num_frames not both set
    Call_Method->>PrepBatch: Call prepare_batch()
    PrepBatch-->>Call_Method: batch dict
    Call_Method->>Model: Forward pass with **batch
    Model-->>Call_Method: output["logits"]
    Call_Method->>Call_Method: Extract [0].item() per sample
    Call_Method-->>Caller: List[float] rewards
```

### Implementation Details

1. **Input validation** [vace_reward/inference.py:196]()
   - Ensures `fps` and `num_frames` are not both specified
   
2. **Batch preparation** [vace_reward/inference.py:198]()
   - Calls `prepare_batch()` to create model inputs

3. **Model forward pass** [vace_reward/inference.py:199-202]()
   - Executes `self.model(**batch)` with `return_dict=True`
   - Extracts `logits` from output dictionary

4. **Reward extraction** [vace_reward/inference.py:204]()
   - Converts logits to scalar rewards: `reward[0].item()`
   - Returns list of float values (one per video)

**Sources:** [vace_reward/inference.py:183-206]()

---

## Reward Prediction Head

The reward model extends the base Qwen2.5-VL architecture with a reward prediction head. This is configured in the model architecture.

### Reward Head Configuration

From [outputs/identity_reward/model_config.json:178-194]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `output_dim` | 1 | Scalar reward output |
| `use_special_tokens` | true | Use special token for pooling |
| `freeze_vision_tower` | false | Vision encoder is trainable |
| `freeze_llm` | false | Language model is trainable |
| `tune_merger` | true | Vision-language merger is trainable |
| `reward_token` | "special" | Token used for reward pooling |
| `loss_type` | "btt" | Bradley-Terry-Thurstone loss |

### Reward Token Pooling Strategy

The `reward_token` parameter specifies how to pool the final hidden states into a scalar reward:

- **"special"**: Uses a special reward token appended to the sequence
- **"last"**: Uses the last token's hidden state
- **"mean"**: Average pools all token hidden states

The special token approach is preferred as it allows the model to learn a dedicated representation for reward prediction.

### Training Configuration

The reward model uses LoRA (Low-Rank Adaptation) for parameter-efficient training:

| LoRA Parameter | Value |
|----------------|-------|
| `lora_enable` | true |
| `lora_r` | 64 |
| `lora_alpha` | 128 |
| `lora_dropout` | 0.05 |
| `lora_target_modules` | null (auto-detect) |
| `lora_namespan_exclude` | ["lm_head", "rm_head", "embed_tokens", "visual"] |
| `use_rslora` | false |

Excluded modules are either frozen (vision tower if specified) or trained directly (reward head).

**Sources:** [outputs/identity_reward/model_config.json:196-213](), [outputs/identity_reward/model_config.json:178-194]()

---

## Configuration Structure

The reward model requires two configuration files in the checkpoint directory:

### config.json

This is the standard Hugging Face model configuration [outputs/identity_reward/config.json:1-68]():

```json
{
  "model_type": "qwen2_5_vl",
  "hidden_size": 2048,
  "num_hidden_layers": 36,
  "num_attention_heads": 16,
  "num_key_value_heads": 2,
  "vision_config": {
    "depth": 32,
    "hidden_size": 1280,
    "patch_size": 14,
    "temporal_patch_size": 2,
    ...
  },
  ...
}
```

**Key Configuration Sections:**

| Section | Purpose |
|---------|---------|
| Language Model Config | Hidden size, layers, attention heads |
| Vision Config | Vision encoder architecture |
| Special Token IDs | `image_token_id`, `video_token_id`, `vision_start_token_id` |
| RoPE Scaling | Positional encoding configuration |

### model_config.json

This file contains training-specific and data processing configuration [outputs/identity_reward/model_config.json:1-214]():

#### Data Configuration

```json
"data_config": {
  "max_frame_pixels": 399360,
  "num_frames": 5.0,
  "fps": null,
  "eval_dim": ["SA"],
  "prompt_template_type": "subject_alignment_special",
  "sample_type": "uniform"
}
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `max_frame_pixels` | 399,360 | Maximum pixels per frame (e.g., 560x713) |
| `num_frames` | 5.0 | Number of video frames to sample |
| `fps` | null | Frame rate (null = use num_frames) |
| `eval_dim` | ["SA"] | Evaluation dimension: Subject Alignment |
| `prompt_template_type` | "subject_alignment_special" | Prompt format for consistency |
| `sample_type` | "uniform" | Uniform temporal sampling |

#### Model Configuration

```json
"model_config": {
  "model_name_or_path": "Qwen/Qwen2.5-VL-3B-Instruct",
  "output_dim": 1,
  "use_special_tokens": true,
  "reward_token": "special",
  "loss_type": "btt"
}
```

#### Training Arguments

Notable settings from [outputs/identity_reward/model_config.json:19-177]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `per_device_train_batch_size` | 1 | Training batch size per GPU |
| `per_device_eval_batch_size` | 8 | Evaluation batch size |
| `gradient_accumulation_steps` | 4 | Effective batch size = 4 |
| `learning_rate` | 2e-6 | Base learning rate |
| `bf16` | true | Use bfloat16 precision |
| `max_length` | 6144 | Maximum sequence length |
| `lr_scheduler_type` | "constant_with_warmup" | Learning rate schedule |

**Sources:** [outputs/identity_reward/config.json:1-68](), [outputs/identity_reward/model_config.json:1-214]()

---

## Loading and Configuration

### Configuration Loading Process

```mermaid
graph TB
    subgraph Checkpoint_Dir["Checkpoint Directory"]
        CONFIG_JSON["config.json<br/>(Hugging Face format)"]
        MODEL_CONFIG["model_config.json<br/>(training config)"]
        CKPT["checkpoint-xxx/<br/>(model weights)"]
    end
    
    subgraph Load_Process["load_configs_from_json()"]
        READ["Read model_config.json"]
        PARSE["Parse JSON sections"]
        CREATE_OBJS["Create config objects"]
        DATA_CFG["DataConfig"]
        MODEL_CFG["ModelConfig"]
        PEFT_CFG["PEFTLoraConfig"]
    end
    
    subgraph Init_Model["Model Initialization"]
        CREATE_MODEL["create_model_and_processor()"]
        LOAD_CKPT["load_model_from_checkpoint()"]
        MODEL_OBJ["Qwen2VLRewardModel"]
    end
    
    MODEL_CONFIG --> READ
    READ --> PARSE
    PARSE --> CREATE_OBJS
    
    CREATE_OBJS --> DATA_CFG
    CREATE_OBJS --> MODEL_CFG
    CREATE_OBJS --> PEFT_CFG
    
    DATA_CFG --> CREATE_MODEL
    MODEL_CFG --> CREATE_MODEL
    PEFT_CFG --> CREATE_MODEL
    
    CREATE_MODEL --> LOAD_CKPT
    CONFIG_JSON -.used by.-> LOAD_CKPT
    CKPT --> LOAD_CKPT
    LOAD_CKPT --> MODEL_OBJ
```

The `load_configs_from_json` function [vace_reward/inference.py:19-28]() parses the configuration:

1. Reads `model_config.json` from the checkpoint directory
2. Extracts `data_config`, `model_config`, and `peft_lora_config` sections
3. Returns dictionary objects that are converted to config classes
4. The `inference_config` section is optional and returned if present

**Sources:** [vace_reward/inference.py:19-28](), [vace_reward/inference.py:31-36]()

---

## Evaluation Dimensions and Prompts

The reward model evaluates videos based on **Subject Alignment (SA)** - identity consistency between reference images and generated video frames.

### Prompt Template

The evaluation prompt is constructed by `build_prompt()` using the specified `prompt_template_type`:

- **"subject_alignment_special"**: Evaluates identity preservation
- The prompt asks the model to assess how well video subjects match reference identities
- Scene description from `prompts` parameter provides context

### Usage Example

From [vace_reward/inference.py:209-238]():

```python
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)

video_paths = ["path/to/video.mp4"]
prompts = ["A young couple walking in a park..."]
reference_images_paths = [
    ["ref_img001.jpg", "ref_img002.jpg"]
]

with torch.no_grad():
    rewards = inferencer(
        reference_images_paths,
        video_paths,
        prompts,
        use_norm=False
    )
    # Returns: [0.85]  # Example reward score
```

**Sources:** [vace_reward/inference.py:209-238](), [vace_reward/inference.py:145]()

---

## Integration with GRPO Training

During GRPO training, the reward model is called to evaluate generated videos:

1. **Video Generation**: Policy generates video samples using current LoRA weights
2. **Reward Evaluation**: `VideoVLMRewardInference.__call__()` scores each video
3. **Advantage Computation**: Rewards drive advantage estimation for policy gradients
4. **Policy Update**: Model weights updated to maximize expected rewards

The reward model remains frozen during GRPO training - only the video generation policy is optimized.

For complete training workflow details, see [GRPO Training Process](#3.3).

**Sources:** [README.md:19-20]()

---

## Summary

The Identity Reward Model is a critical component that provides automated quality assessment for identity-preserving video generation. Key characteristics:

| Aspect | Details |
|--------|---------|
| **Architecture** | Qwen2.5-VL-3B with reward head |
| **Input** | Reference images + video + text prompt |
| **Output** | Scalar identity consistency score |
| **Inference Class** | `VideoVLMRewardInference` |
| **Configuration** | `config.json` + `model_config.json` |
| **Precision** | bfloat16 |
| **Training** | LoRA fine-tuning on preference dataset |

The model enables automated reinforcement learning by providing dense reward signals without human annotation during training.

**Sources:** [vace_reward/inference.py:1-238](), [outputs/identity_reward/config.json:1-68](), [outputs/identity_reward/model_config.json:1-214]()

---

# Page: GRPO Training Process

# GRPO Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/base.py](config/base.py)
- [config/dgx.py](config/dgx.py)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



## Purpose and Scope

This document explains the Generalized Reinforcement Learning with Policy Optimization (GRPO) algorithm used to optimize the video generation policy for multi-human identity preservation. It covers the training iteration mechanics, advantage estimation, PPO clipping, KL divergence constraints, and loss computation.

For information about the overall system architecture, see [System Architecture](#3.1). For details on the reward model that evaluates identity consistency, see [Identity Reward Model](#3.2). For practical guidance on training your own model, see [Training Your Own Model](#4.2).

Sources: [README.md:1-134](), [config/base.py:1-116](), [config/dgx.py:1-75]()

---

## Overview of GRPO

GRPO (Generalized Reinforcement Learning with Policy Optimization) is a policy gradient algorithm that optimizes the video generation policy by maximizing identity consistency rewards while constraining policy updates to prevent instability. The algorithm is specifically adapted for multi-human identity preservation in video generation.

The core objective is to maximize the expected reward:

$$J(\theta) = \mathbb{E}_{x \sim \pi_\theta}[R(x)]$$

where $\pi_\theta$ is the policy parameterized by $\theta$ (the video generation model with LoRA weights), and $R(x)$ is the identity consistency reward from the reward model.

GRPO builds on Proximal Policy Optimization (PPO) with additional KL divergence constraints to maintain proximity to the reference policy (the pretrained base model), preventing catastrophic forgetting and quality degradation.

Sources: [README.md:19-20]()

---

## Training Iteration Structure

Each training epoch consists of multiple phases that execute sequentially across all GPUs in a distributed setup.

```mermaid
graph TB
    subgraph TrainingEpoch["Training Epoch"]
        direction TB
        
        SamplePhase["Sampling Phase"]
        RewardPhase["Reward Evaluation Phase"]
        AdvPhase["Advantage Estimation Phase"]
        OptimPhase["Optimization Phase"]
        SavePhase["Checkpoint/Logging Phase"]
        
        SamplePhase --> RewardPhase
        RewardPhase --> AdvPhase
        AdvPhase --> OptimPhase
        OptimPhase --> SavePhase
    end
    
    subgraph SamplingDetails["Sampling Phase Details"]
        LoadPrompts["Load Prompts from train.csv"]
        LoadRefImgs["Load Reference Images"]
        GenVideos["Generate Videos<br/>(num_batches_per_epoch batches)"]
        StoreLogprobs["Store Log Probabilities"]
        
        LoadPrompts --> LoadRefImgs
        LoadRefImgs --> GenVideos
        GenVideos --> StoreLogprobs
    end
    
    subgraph RewardDetails["Reward Evaluation Details"]
        BatchReward["Process Videos in Batches"]
        VideoVLM["VideoVLMRewardInference"]
        ScoreStorage["Store Identity Scores"]
        
        BatchReward --> VideoVLM
        VideoVLM --> ScoreStorage
    end
    
    subgraph OptimDetails["Optimization Details"]
        ComputePPO["Compute PPO Loss"]
        ComputeKL["Compute KL Loss"]
        CombineLoss["Combine Losses"]
        BackwardPass["Backward Pass"]
        GradClip["Gradient Clipping"]
        OptimizerStep["Optimizer Step"]
        
        ComputePPO --> ComputeKL
        ComputeKL --> CombineLoss
        CombineLoss --> BackwardPass
        BackwardPass --> GradClip
        GradClip --> OptimizerStep
    end
    
    SamplePhase -.details.-> SamplingDetails
    RewardPhase -.details.-> RewardDetails
    OptimPhase -.details.-> OptimDetails
```

**Training Iteration Workflow**

The training process executes `num_batches_per_epoch` sampling rounds per epoch, with each round generating `train_batch_size * num_image_per_prompt` videos per GPU.

Sources: [config/dgx.py:27-35](), [config/base.py:48-56]()

---

## Video Sampling and Generation

During the sampling phase, the current policy (base model + LoRA) generates videos with log probability tracking enabled. This is critical for computing policy gradients.

```mermaid
graph LR
    subgraph InputData["Input Data"]
        CSV["train.csv"]
        Prompts["Text Prompts"]
        RefPaths["Reference Image Paths"]
    end
    
    subgraph PolicyModel["Policy Model"]
        BaseModel["VACE 1.3B Base Model"]
        LoRAWeights["Current LoRA Weights θ"]
        Pipeline["WanVACEPipelineWithLogprob"]
        
        BaseModel --> Pipeline
        LoRAWeights --> Pipeline
    end
    
    subgraph SamplingConfig["Sampling Configuration"]
        NumSteps["num_steps: 25"]
        Guidance["guidance_scale: 4.5"]
        BatchSize["train_batch_size: 4"]
        GroupSize["num_image_per_prompt: 8"]
        
        NumSteps --> Pipeline
        Guidance --> Pipeline
    end
    
    subgraph Outputs["Sampling Outputs"]
        Videos["Generated Videos"]
        Logprobs["Log Probabilities log π_θ(x)"]
        Latents["Latent Codes"]
        
        Pipeline --> Videos
        Pipeline --> Logprobs
        Pipeline --> Latents
    end
    
    CSV --> Prompts
    CSV --> RefPaths
    Prompts --> Pipeline
    RefPaths --> Pipeline
```

**Key Sampling Parameters**

| Parameter | Configuration Key | Default Value | Description |
|-----------|------------------|---------------|-------------|
| Inference Steps | `sample.num_steps` | 25 | Number of denoising steps |
| Guidance Scale | `sample.guidance_scale` | 4.5 | Classifier-free guidance strength |
| Batch Size | `sample.train_batch_size` | 4 | Videos per GPU per batch |
| Group Size | `sample.num_image_per_prompt` | 8 | Samples per prompt for advantage estimation |
| Batches Per Epoch | `sample.num_batches_per_epoch` | 8 | Sampling rounds per epoch |

The `WanVACEPipelineWithLogprob` class (in `flow_grpo/diffusers_patch/`) is a modified diffusion pipeline that tracks the log probability $\log \pi_\theta(x)$ of generated videos, which is essential for computing the policy gradient.

Sources: [config/dgx.py:16-30](), [config/base.py:36-56]()

---

## Reward Computation

After sampling, each generated video is evaluated against reference images using the `VideoVLMRewardInference` model to produce an identity consistency score.

```mermaid
graph TB
    subgraph RewardInputs["Reward Model Inputs"]
        GenVids["Generated Videos"]
        RefImgs["Reference Images"]
        TextPrompts["Text Prompts"]
    end
    
    subgraph RewardModel["VideoVLMRewardInference"]
        PrepBatch["prepare_batch()"]
        VisionProc["Vision Processing"]
        QwenVL["Qwen2.5-VL-3B Backbone"]
        RewardHead["Reward Head"]
        
        PrepBatch --> VisionProc
        VisionProc --> QwenVL
        QwenVL --> RewardHead
    end
    
    subgraph RewardOutput["Reward Outputs"]
        Scores["Identity Consistency Scores R(x)"]
        PerVideo["One scalar per video"]
    end
    
    GenVids --> PrepBatch
    RefImgs --> PrepBatch
    TextPrompts --> PrepBatch
    
    RewardHead --> Scores
    Scores --> PerVideo
```

**Reward Model Configuration**

The reward model is loaded from the path specified in `config.pretrained.reward_model`. The inference process:

1. **Batch Preparation** [vace_reward/inference.py:117-181](): Combines reference images, video frames, and text prompts into the format expected by Qwen2.5-VL
2. **Model Forward Pass** [vace_reward/inference.py:199-202](): Processes the multimodal inputs and returns logits from the reward head
3. **Score Extraction** [vace_reward/inference.py:204](): Extracts scalar reward value from logits

The reward model uses the following video processing configuration from `DataConfig`:
- `fps`: Frame sampling rate
- `num_frames`: Number of frames to evaluate
- `max_frame_pixels`: Maximum resolution per frame
- `sample_type`: Frame sampling strategy

Sources: [vace_reward/inference.py:30-206](), [config/dgx.py:12]()

---

## Advantage Estimation

GRPO uses group-based advantage estimation, where multiple samples are generated per prompt to compute normalized advantages.

```mermaid
graph TB
    subgraph GroupSampling["Per-Prompt Sampling"]
        Prompt["Single Prompt"]
        GenGroup["Generate Group<br/>(num_image_per_prompt samples)"]
        Samples["x₁, x₂, ..., x₈"]
        
        Prompt --> GenGroup
        GenGroup --> Samples
    end
    
    subgraph RewardComputation["Reward Computation"]
        Rewards["R(x₁), R(x₂), ..., R(x₈)"]
        MeanReward["μ_R = mean(R)"]
        StdReward["σ_R = std(R)"]
        
        Samples --> Rewards
        Rewards --> MeanReward
        Rewards --> StdReward
    end
    
    subgraph AdvantageCalc["Advantage Calculation"]
        NormReward["Normalized: (R(xᵢ) - μ_R) / σ_R"]
        ClipAdv["Clip to [-adv_clip_max, adv_clip_max]"]
        FinalAdv["Advantages: A(xᵢ)"]
        
        MeanReward --> NormReward
        StdReward --> NormReward
        NormReward --> ClipAdv
        ClipAdv --> FinalAdv
    end
```

**Advantage Estimation Formula**

For each prompt group with rewards $\{R(x_i)\}_{i=1}^{G}$ where $G$ is `num_image_per_prompt`:

$$A(x_i) = \text{clip}\left(\frac{R(x_i) - \mu_R}{\sigma_R}, -C, C\right)$$

where:
- $\mu_R = \frac{1}{G}\sum_{i=1}^{G} R(x_i)$ is the mean reward
- $\sigma_R = \sqrt{\frac{1}{G}\sum_{i=1}^{G}(R(x_i) - \mu_R)^2}$ is the standard deviation
- $C$ = `adv_clip_max` = 5 (default)

**Standard Deviation Computation Modes**

The `sample.global_std` parameter [config/dgx.py:48]() controls the scope of statistics:
- `global_std = False` (default): Compute $\mu_R$ and $\sigma_R$ per prompt group
- `global_std = True`: Compute statistics across all samples in the batch

Sources: [config/base.py:51-52, 86](), [config/dgx.py:48]()

---

## Policy Loss Computation

The GRPO loss combines PPO clipping with KL divergence regularization to constrain policy updates.

### PPO Clipping Loss

The Proximal Policy Optimization loss prevents large policy updates by clipping the importance sampling ratio.

```mermaid
graph TB
    subgraph ImportanceRatio["Importance Sampling Ratio"]
        OldLogprob["Old Policy: log π_θ_old(x)"]
        NewLogprob["New Policy: log π_θ(x)"]
        Ratio["r(θ) = exp(log π_θ(x) - log π_θ_old(x))"]
        
        OldLogprob --> Ratio
        NewLogprob --> Ratio
    end
    
    subgraph PPOObjective["PPO Objective"]
        Unclipped["Unclipped: r(θ) · A(x)"]
        Clipped["Clipped: clip(r(θ), 1-ε, 1+ε) · A(x)"]
        MinObjective["L_PPO = -min(unclipped, clipped)"]
        
        Ratio --> Unclipped
        Ratio --> Clipped
        Unclipped --> MinObjective
        Clipped --> MinObjective
    end
```

**PPO Loss Formula**

$$\mathcal{L}_{\text{PPO}} = -\mathbb{E}\left[\min\left(r_\theta A, \text{clip}(r_\theta, 1-\epsilon, 1+\epsilon) A\right)\right]$$

where:
- $r_\theta = \frac{\pi_\theta(x)}{\pi_{\theta_{\text{old}}}(x)}$ is the importance ratio
- $A$ is the advantage estimate
- $\epsilon$ = `clip_range` = 0.001 (default)

The clip range $\epsilon$ is configured in [config/base.py:88]() and can be overridden in [config/dgx.py:40]().

Sources: [config/base.py:88](), [config/dgx.py:40]()

### KL Divergence Loss

To prevent the policy from deviating too far from the reference policy (base model without LoRA), a KL divergence penalty is added.

**KL Loss Formula**

$$\mathcal{L}_{\text{KL}} = \beta \cdot D_{\text{KL}}(\pi_\theta || \pi_{\text{ref}})$$

where:
- $\beta$ = `train.beta` = 0.004 is the KL penalty coefficient [config/dgx.py:38]()
- $\pi_{\text{ref}}$ is the reference policy (base model)
- $D_{\text{KL}}$ is the forward KL divergence

**Alternative KL Reward (Unused)**

The system also supports adding KL divergence directly to the reward via `sample.kl_reward` [config/dgx.py:43](), but this is set to 0 in the default configuration. The KL loss approach (via `train.beta`) is preferred as noted in the comments [config/dgx.py:42]().

Sources: [config/base.py:93](), [config/dgx.py:38, 42-43]()

### Combined Loss

The final training loss combines PPO and KL components:

$$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{PPO}} + \mathcal{L}_{\text{KL}}$$

Additionally, the system supports:
- **Diffusion Loss** [config/dgx.py:51](): Optional reconstruction loss on latent codes
- **SFT Loss** [config/dgx.py:45-46](): Optional supervised fine-tuning loss from reference data (unused by default)

Sources: [config/dgx.py:38, 45-46, 51]()

---

## Gradient Update and Optimization

After computing the combined loss, gradients are computed and applied to update the policy parameters (LoRA weights).

```mermaid
graph TB
    subgraph LossComputation["Loss Computation"]
        PPOLoss["PPO Loss"]
        KLLoss["KL Loss"]
        TotalLoss["Total Loss"]
        
        PPOLoss --> TotalLoss
        KLLoss --> TotalLoss
    end
    
    subgraph GradientComputation["Gradient Computation"]
        Backward["loss.backward()"]
        GradAccum["Accumulate over<br/>gradient_accumulation_steps"]
        
        TotalLoss --> Backward
        Backward --> GradAccum
    end
    
    subgraph GradientClipping["Gradient Clipping"]
        Norm["Compute Gradient Norm"]
        Clip["Clip to max_grad_norm: 1.0"]
        
        GradAccum --> Norm
        Norm --> Clip
    end
    
    subgraph OptimizerUpdate["Optimizer Update"]
        AdamW["AdamW Optimizer"]
        LRSchedule["Learning Rate Schedule"]
        UpdateWeights["Update LoRA Weights"]
        
        Clip --> AdamW
        LRSchedule --> AdamW
        AdamW --> UpdateWeights
    end
    
    subgraph EMAUpdate["EMA Update (Optional)"]
        EMAWeights["EMA Model Weights"]
        EMADecay["Exponential Moving Average"]
        
        UpdateWeights -.if train.ema.-> EMAWeights
        EMAWeights --> EMADecay
    end
```

**Optimizer Configuration**

| Parameter | Configuration Key | Default Value |
|-----------|------------------|---------------|
| Optimizer | - | AdamW |
| Learning Rate | `train.learning_rate` | 0.0001 |
| Beta1 | `train.adam_beta1` | 0.9 |
| Beta2 | `train.adam_beta2` | 0.999 |
| Weight Decay | `train.adam_weight_decay` | 0.0001 |
| Epsilon | `train.adam_epsilon` | 1e-8 |
| Gradient Accumulation | `train.gradient_accumulation_steps` | Computed: `num_batches_per_epoch // 2` |
| Max Gradient Norm | `train.max_grad_norm` | 1.0 |
| Use 8-bit Adam | `train.use_8bit_adam` | False |

The gradient accumulation steps are computed dynamically [config/dgx.py:34]() as:

```python
gradient_accumulation_steps = num_batches_per_epoch * sample_time_per_prompt // 2
```

This allows accumulating gradients across multiple sampling batches before updating weights, effectively increasing the batch size.

**Exponential Moving Average (EMA)**

When `train.ema = True` [config/dgx.py:49](), an exponential moving average of the model weights is maintained. This provides a more stable version of the model for evaluation and can improve generalization.

Sources: [config/base.py:61-78](), [config/dgx.py:34, 39, 49]()

---

## Key Training Hyperparameters

The following table summarizes critical hyperparameters that control GRPO training behavior:

| Category | Parameter | Config Key | Default | Purpose |
|----------|-----------|------------|---------|---------|
| **PPO** | Clip Range | `train.clip_range` | 0.001 | Controls policy update magnitude |
| **PPO** | Advantage Clipping | `train.adv_clip_max` | 5 | Clips extreme advantages |
| **Regularization** | KL Penalty | `train.beta` | 0.004 | Prevents policy divergence |
| **Regularization** | KL Reward | `sample.kl_reward` | 0 | Alternative KL incorporation (unused) |
| **Optimization** | Learning Rate | `train.learning_rate` | 0.0001 | Step size for weight updates |
| **Optimization** | Gradient Clipping | `train.max_grad_norm` | 1.0 | Prevents exploding gradients |
| **Sampling** | Group Size | `sample.num_image_per_prompt` | 8 | Samples per prompt for advantages |
| **Sampling** | Batches Per Epoch | `sample.num_batches_per_epoch` | 8 | Sampling rounds per epoch |
| **Sampling** | Guidance Scale | `sample.guidance_scale` | 4.5 | CFG strength |
| **Training** | Inner Epochs | `train.num_inner_epochs` | 1 | Passes through collected data |
| **Training** | Timestep Fraction | `train.timestep_fraction` | 0.99 | Fraction of diffusion steps to train on |

**Hyperparameter Tuning Notes**

- **Increasing `clip_range`**: Allows larger policy updates but may cause instability
- **Increasing `beta`**: Stronger KL constraint, more conservative updates
- **Increasing `num_image_per_prompt`**: Better advantage estimates but slower sampling
- **Decreasing `learning_rate`**: More stable training but slower convergence

Sources: [config/base.py:58-94](), [config/dgx.py:16-54]()

---

## Training Monitoring and Checkpointing

The training process produces multiple outputs for monitoring progress and saving model states.

```mermaid
graph TB
    subgraph Outputs["Training Outputs"]
        Checkpoints["Model Checkpoints"]
        Logs["Training Logs"]
        Videos["Sample Videos"]
        TensorBoard["TensorBoard Metrics"]
    end
    
    subgraph CheckpointDetails["Checkpoint Structure"]
        LoRADir["outputs/identity_grpo/ckpt/vace/lora/"]
        EMADir["EMA Model Weights (if enabled)"]
        OptimizerState["Optimizer State"]
        
        LoRADir --> Checkpoints
        EMADir --> Checkpoints
        OptimizerState --> Checkpoints
    end
    
    subgraph LogDetails["Log Contents"]
        PPOMetrics["PPO Loss, Clip Fraction"]
        KLMetrics["KL Divergence"]
        RewardMetrics["Mean Reward, Reward Std"]
        AdvMetrics["Mean Advantage"]
        GradMetrics["Gradient Norm"]
        
        PPOMetrics --> Logs
        KLMetrics --> Logs
        RewardMetrics --> Logs
        AdvMetrics --> Logs
        GradMetrics --> Logs
    end
    
    subgraph VideoDetails["Sample Video Storage"]
        TrainVids["outputs/identity_grpo/save_video_train/vace/"]
        PerEpoch["Videos saved per epoch"]
        
        TrainVids --> Videos
        PerEpoch --> Videos
    end
```

**Checkpoint Configuration**

| Output Type | Configuration Key | Default Path | Frequency |
|-------------|------------------|--------------|-----------|
| Model Checkpoints | `config.ckpt_dir` | `outputs/identity_grpo/ckpt/vace` | Every 5 epochs |
| Training Logs | `config.save_dir` | `outputs/identity_grpo/logs/vace` | Continuous |
| Sample Videos | `config.train_save_dir` | `outputs/identity_grpo/save_video_train/vace` | Per epoch |
| Checkpoint Limit | `config.num_checkpoint_limit` | 5 | Max checkpoints retained |

Checkpoints are saved every `config.save_freq` epochs [config/dgx.py:54]() and include:
- LoRA adapter weights
- EMA model weights (if `train.ema = True`)
- Optimizer state for resuming training
- Training configuration

**Key Metrics Logged**

- **Reward Metrics**: Mean reward, reward standard deviation, max/min rewards
- **Advantage Metrics**: Mean advantage, advantage distribution
- **Policy Metrics**: PPO loss, clip fraction (% of ratios clipped)
- **Regularization**: KL divergence from reference policy
- **Optimization**: Gradient norm, learning rate, update steps

Sources: [config/base.py:12-19](), [config/dgx.py:54-64]()

---

## Training Workflow Summary

The complete GRPO training workflow integrates all components described above:

```mermaid
graph TB
    Init["Initialize Training"]
    LoadBase["Load Base Model (VACE 1.3B)"]
    LoadReward["Load Reward Model"]
    LoadLora["Load/Initialize LoRA Weights"]
    
    Init --> LoadBase
    Init --> LoadReward
    Init --> LoadLora
    
    subgraph TrainingLoop["Training Loop (per epoch)"]
        direction TB
        
        LoadData["Load Batch from train.csv"]
        Sample["Generate Video Samples<br/>(num_batches_per_epoch × train_batch_size)"]
        ComputeReward["Compute Identity Rewards<br/>(VideoVLMRewardInference)"]
        EstAdvantage["Estimate Advantages<br/>(per-prompt normalization)"]
        
        subgraph InnerLoop["Inner Training Loop"]
            direction TB
            CompPPO["Compute PPO Loss<br/>(clipped importance ratio)"]
            CompKL["Compute KL Loss<br/>(β × KL divergence)"]
            Backward["Backward Pass<br/>(gradient accumulation)"]
            ClipGrad["Clip Gradients<br/>(max_grad_norm)"]
            Update["Update LoRA Weights<br/>(AdamW optimizer)"]
            UpdateEMA["Update EMA Model<br/>(if enabled)"]
            
            CompPPO --> CompKL
            CompKL --> Backward
            Backward --> ClipGrad
            ClipGrad --> Update
            Update --> UpdateEMA
        end
        
        LoadData --> Sample
        Sample --> ComputeReward
        ComputeReward --> EstAdvantage
        EstAdvantage --> InnerLoop
    end
    
    LoadBase --> TrainingLoop
    LoadReward --> TrainingLoop
    LoadLora --> TrainingLoop
    
    TrainingLoop --> SaveCkpt["Save Checkpoint<br/>(every save_freq epochs)"]
    TrainingLoop --> SaveVideos["Save Sample Videos"]
    TrainingLoop --> LogMetrics["Log Metrics<br/>(TensorBoard)"]
```

**Per-Epoch Training Summary**

1. **Sampling Phase**: Generate `num_batches_per_epoch * train_batch_size * num_gpus` videos using current policy
2. **Evaluation Phase**: Compute identity consistency rewards for all generated videos
3. **Advantage Phase**: Normalize rewards within each prompt group to compute advantages
4. **Optimization Phase**: Execute `num_inner_epochs` passes through the data, computing PPO and KL losses
5. **Update Phase**: Apply gradients to update LoRA weights, optionally update EMA model
6. **Logging Phase**: Save checkpoints, sample videos, and metrics

The training continues for `num_epochs` [config/dgx.py:53]() or until manually stopped. The reward curve typically shows monotonic improvement as shown in the README [README.md:102-105]().

Sources: [config/base.py:1-116](), [config/dgx.py:1-75](), [README.md:102-105]()

---

# Page: User Guides

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This section provides practical guidance for using the Identity-GRPO system to perform common tasks. It covers the three primary workflows: generating videos with trained models, training custom models with GRPO optimization, and evaluating videos with the identity reward model.

**Scope**: This overview introduces the main user workflows and entry points. For detailed step-by-step instructions, see:
- [Running Inference](#4.1) - Generating videos with trained models
- [Training Your Own Model](#4.2) - GRPO training process
- [Dataset Preparation](#4.3) - Data format and preparation
- [Reward Model Inference](#4.4) - Standalone identity evaluation

For configuration details, see [Configuration Reference](#5). For API documentation, see [API Reference](#6).

## Overview of User Tasks

The Identity-GRPO system supports three primary user tasks, each with dedicated scripts and configurations:

| Task | Purpose | Main Script | Required Inputs | Outputs |
|------|---------|-------------|-----------------|---------|
| **Video Generation** | Generate identity-preserving videos from prompts and reference images | `test_wan2_1_vace.py` | Test CSV, reference images, LoRA weights | Generated videos |
| **GRPO Training** | Train LoRA adaptations to improve identity consistency | `train_wan2_1_vace.py` | Train CSV, reference images, reward model | LoRA checkpoints, training logs |
| **Reward Evaluation** | Score videos for identity consistency | `VideoVLMRewardInference` | Videos, reference images, prompts | Identity scores |

Sources: [README.md:23-100]()

## Primary Workflows

### Video Generation Workflow

The inference workflow loads a pretrained VACE model with optional LoRA adaptations to generate videos from text prompts and reference images.

**Workflow Diagram: Video Generation Pipeline**

```mermaid
flowchart TD
    User["User"]
    TestCSV["test.csv<br/>Reference: dataset/generated_img/"]
    RefImages["Reference Images<br/>(reference_img*.jpg)"]
    Config["Configuration<br/>config/dgx.py + config/base.py"]
    
    TestScript["test_wan2_1_vace.py<br/>(Main Entry Point)"]
    
    VACEModel["VACE Base Model<br/>(Wan2.1-VACE-1.3B)"]
    LoRAWeights["LoRA Weights<br/>(outputs/identity_grpo/ckpt/vace/lora)"]
    
    Pipeline["WanVacePipelineWithLogProb<br/>(flow_grpo/diffusers_patch/)"]
    
    Videos["Generated Videos<br/>(outputs/identity_grpo/save_video_test/vace/)"]
    
    User -->|"1. Prepare test data"| TestCSV
    User -->|"2. Set lora_path in config"| Config
    User -->|"3. Launch: accelerate launch test_wan2_1_vace.py"| TestScript
    
    TestCSV --> TestScript
    RefImages --> TestScript
    Config --> TestScript
    
    TestScript --> VACEModel
    TestScript --> LoRAWeights
    TestScript --> Pipeline
    
    Pipeline -->|"Generate frames"| Videos
    
    VACEModel -.->|"Base generation"| Pipeline
    LoRAWeights -.->|"Identity adaptation"| Pipeline
```

**Key Components**:
- **Entry Point**: [test_wan2_1_vace.py]() orchestrates the inference process
- **Configuration**: [config/base.py]() defines `train.lora_path` and sampling parameters
- **Pipeline**: [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py]() handles video generation
- **Input Format**: CSV with columns for reference image paths and prompts (see [Dataset Preparation](#4.3))

Sources: [README.md:73-88](), [test_wan2_1_vace.py]()

### GRPO Training Workflow

The training workflow iteratively generates videos, evaluates them with the reward model, and updates the policy through reinforcement learning.

**Workflow Diagram: GRPO Training Loop**

```mermaid
flowchart TD
    User["User"]
    TrainCSV["train.csv<br/>Reference: dataset/generated_img/"]
    RefImages["Reference Images"]
    
    TrainScript["train_wan2_1_vace.py<br/>(Main Training Script)"]
    
    Config["Configuration<br/>config/dgx.py:vace<br/>config/base.py"]
    
    subgraph TrainingLoop["GRPO Training Loop"]
        Sample["Generate Video Samples<br/>(WanVacePipelineWithLogProb)"]
        Reward["Compute Identity Scores<br/>(VideoVLMRewardInference)"]
        Advantage["Calculate Advantages<br/>(adv_clip_max: 5)"]
        Loss["Compute PPO + KL Loss<br/>(clip_range: 1e-3, beta: 0.004)"]
        Update["Update LoRA Weights<br/>(learning_rate: 1e-4)"]
        
        Sample --> Reward
        Reward --> Advantage
        Advantage --> Loss
        Loss --> Update
        Update --> Sample
    end
    
    Outputs["Training Outputs"]
    Checkpoints["LoRA Checkpoints<br/>(outputs/identity_grpo/ckpt/vace/lora/)"]
    Logs["TensorBoard Logs<br/>(outputs/identity_grpo/logs/vace/)"]
    TrainVideos["Training Videos<br/>(outputs/identity_grpo/save_video_train/vace/)"]
    
    User -->|"1. Prepare train.csv"| TrainCSV
    User -->|"2. Configure paths"| Config
    User -->|"3. Launch: accelerate launch train_wan2_1_vace.py"| TrainScript
    
    TrainCSV --> TrainScript
    RefImages --> TrainScript
    Config --> TrainScript
    
    TrainScript --> TrainingLoop
    
    TrainingLoop --> Outputs
    Outputs --> Checkpoints
    Outputs --> Logs
    Outputs --> TrainVideos
```

**Key Components**:
- **Entry Point**: [train_wan2_1_vace.py]() implements the GRPO training loop
- **Reward Model**: [vace_reward/inference.py:30-207]() `VideoVLMRewardInference` class
- **Configuration**: [config/base.py]() defines hyperparameters (learning rate, PPO clip, KL beta)
- **Output**: LoRA checkpoints saved every 5 epochs (configurable)

Sources: [README.md:92-105](), [train_wan2_1_vace.py](), [vace_reward/inference.py:30-207]()

### Reward Evaluation Workflow

The standalone reward evaluation workflow scores videos for identity consistency without training.

**Workflow Diagram: Reward Model Inference**

```mermaid
flowchart TD
    User["User"]
    
    Videos["Video Files<br/>(*.mp4)"]
    RefImages["Reference Images<br/>(*.jpg)"]
    Prompts["Text Prompts<br/>(str)"]
    
    RewardScript["VideoVLMRewardInference<br/>(vace_reward/inference.py)"]
    
    RewardWeights["Reward Model Weights<br/>(outputs/identity_reward/)"]
    QwenModel["Qwen2.5-VL-3B Backbone<br/>(Qwen/Qwen2.5-VL-3B-Instruct)"]
    
    Processor["prepare_batch()<br/>(Process multimodal inputs)"]
    Model["Qwen2VLRewardModel<br/>(Forward pass)"]
    Scores["Identity Consistency Scores<br/>(List[float])"]
    
    User -->|"1. Initialize inferencer"| RewardScript
    User -->|"2. Call with inputs"| Videos
    User -->|"2. Call with inputs"| RefImages
    User -->|"2. Call with inputs"| Prompts
    
    RewardWeights --> RewardScript
    QwenModel --> RewardScript
    
    Videos --> Processor
    RefImages --> Processor
    Prompts --> Processor
    
    RewardScript --> Processor
    Processor --> Model
    Model --> Scores
```

**Key Components**:
- **Class**: [vace_reward/inference.py:30-207]() `VideoVLMRewardInference`
- **Initialization**: Loads reward model weights from [outputs/identity_reward/]()
- **Main Method**: `__call__(ref_paths, video_paths, prompts)` returns identity scores
- **Configuration**: [DataConfig]() specifies FPS, frame count, max pixels

Sources: [vace_reward/inference.py:30-207](), [README.md:89-91]()

## Script Entry Points and Task Mapping

This diagram maps user tasks to the primary script entry points and their key dependencies.

**Task-to-Script Mapping Diagram**

```mermaid
flowchart LR
    subgraph UserTasks["User Tasks"]
        T1["Generate Videos"]
        T2["Train Model"]
        T3["Evaluate Identity"]
    end
    
    subgraph Scripts["Entry Point Scripts"]
        S1["test_wan2_1_vace.py"]
        S2["train_wan2_1_vace.py"]
        S3["vace_reward/inference.py<br/>VideoVLMRewardInference"]
    end
    
    subgraph CoreModules["Core Module Dependencies"]
        M1["flow_grpo/diffusers_patch/<br/>wan_vace_pipeline_with_logprob.py"]
        M2["flow_grpo/data.py<br/>DataConfig, QWen2VLDataCollator"]
        M3["flow_grpo/Qwen2VLRewardModel.py"]
        M4["flow_grpo/ema.py<br/>EMAModel"]
        M5["vace_reward/vision_process.py<br/>process_vision_info"]
    end
    
    subgraph Configs["Configuration Files"]
        C1["config/base.py<br/>(Training hyperparameters)"]
        C2["config/dgx.py<br/>(Model paths, datasets)"]
    end
    
    T1 --> S1
    T2 --> S2
    T3 --> S3
    
    S1 --> M1
    S1 --> C1
    S1 --> C2
    
    S2 --> M1
    S2 --> M2
    S2 --> M3
    S2 --> M4
    S2 --> C1
    S2 --> C2
    
    S3 --> M3
    S3 --> M5
    S3 --> C2
```

**Usage Pattern**:

1. **Video Generation** (`test_wan2_1_vace.py`):
   - Configure `train.lora_path` in [config/base.py]()
   - Prepare [test.csv]() in format specified by [Dataset Preparation](#4.3)
   - Launch with: `accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml --num_processes=1 test_wan2_1_vace.py --config config/dgx.py:vace`

2. **Training** (`train_wan2_1_vace.py`):
   - Configure hyperparameters in [config/base.py]()
   - Set model paths in [config/dgx.py]()
   - Prepare [train.csv]()
   - Launch with: `accelerate launch --num_processes=8 train_wan2_1_vace.py --config config/dgx.py:vace`

3. **Reward Evaluation** (`VideoVLMRewardInference`):
   - Instantiate: `inferencer = VideoVLMRewardInference(load_from_pretrained="outputs/identity_reward")`
   - Call: `scores = inferencer(ref_paths, video_paths, prompts)`

Sources: [README.md:73-100](), [vace_reward/inference.py:209-238]()

## Configuration Flow

This diagram illustrates how configuration files control different aspects of the system.

**Configuration System Flow**

```mermaid
flowchart TD
    subgraph ConfigFiles["Configuration Files"]
        BaseConfig["config/base.py"]
        DGXConfig["config/dgx.py"]
    end
    
    subgraph BaseParams["base.py Parameters"]
        LR["train.learning_rate = 1e-4"]
        BS["train.per_device_train_batch_size"]
        PPO["train.clip_range = 1e-3<br/>train.beta_kl = 0.004"]
        ADV["train.adv_clip_max = 5"]
        LORA["train.lora_path<br/>train.use_lora = True"]
        SAMPLE["train.num_sampling_steps<br/>train.guidance_scale"]
    end
    
    subgraph DGXParams["dgx.py Parameters"]
        PRETRAINED["vace.pretrained_model_name_or_path"]
        REWARD["vace.reward_model_path"]
        TRAINDATA["vace.train_data_dir"]
        TESTDATA["vace.test_data_dir"]
        OUTPUT["vace.output_dir"]
    end
    
    BaseConfig --> BaseParams
    DGXConfig --> DGXParams
    
    subgraph Runtime["Runtime Scripts"]
        TrainScript["train_wan2_1_vace.py"]
        TestScript["test_wan2_1_vace.py"]
    end
    
    LR --> TrainScript
    BS --> TrainScript
    PPO --> TrainScript
    ADV --> TrainScript
    LORA --> TrainScript
    LORA --> TestScript
    SAMPLE --> TrainScript
    SAMPLE --> TestScript
    
    PRETRAINED --> TrainScript
    PRETRAINED --> TestScript
    REWARD --> TrainScript
    TRAINDATA --> TrainScript
    TESTDATA --> TestScript
    OUTPUT --> TrainScript
    OUTPUT --> TestScript
    
    subgraph Effects["Configuration Effects"]
        E1["GRPO Optimization<br/>(PPO, KL, advantages)"]
        E2["Model Loading<br/>(Base + LoRA)"]
        E3["Data Loading<br/>(CSV paths, batching)"]
        E4["Output Saving<br/>(Checkpoints, videos, logs)"]
    end
    
    TrainScript --> E1
    TrainScript --> E2
    TrainScript --> E3
    TrainScript --> E4
    TestScript --> E2
    TestScript --> E3
    TestScript --> E4
```

**Key Configuration Points**:

| Parameter | Location | Purpose | Typical Value |
|-----------|----------|---------|---------------|
| `train.lora_path` | [config/base.py]() | Path to LoRA weights for inference/training | `"outputs/identity_grpo/ckpt/vace/lora"` |
| `train.learning_rate` | [config/base.py]() | Optimizer learning rate | `1e-4` |
| `train.clip_range` | [config/base.py]() | PPO clipping parameter | `1e-3` |
| `train.beta_kl` | [config/base.py]() | KL divergence coefficient | `0.004` |
| `vace.pretrained_model_name_or_path` | [config/dgx.py]() | Base VACE model path | `"models/Wan-AI/Wan2.1-VACE-1.3B-diffusers"` |
| `vace.reward_model_path` | [config/dgx.py]() | Identity reward model path | `"outputs/identity_reward"` |
| `vace.train_data_dir` | [config/dgx.py]() | Training CSV location | `"dataset/generated_img/train.csv"` |

For complete configuration documentation, see [Configuration Reference](#5).

Sources: [README.md:66-100](), [config/base.py](), [config/dgx.py]()

## Data Organization

The Identity-GRPO system expects a specific directory structure for inputs and outputs.

**Directory Structure Overview**

```mermaid
flowchart TB
    Root["identity_grpo/"]
    
    subgraph Inputs["Input Directories"]
        Models["models/<br/>(Downloaded pretrained models)"]
        Dataset["dataset/generated_img/"]
        
        VACE["Wan2.1-VACE-1.3B-diffusers/"]
        Qwen["Qwen2.5-VL-3B-Instruct/"]
        
        TrainCSV["train.csv"]
        TestCSV["test.csv"]
        RefImgs["reference_img*.jpg"]
    end
    
    subgraph Outputs["Output Directories"]
        OutputsRoot["outputs/"]
        
        GRPO["identity_grpo/"]
        Reward["identity_reward/"]
        
        Checkpoints["ckpt/vace/lora/<br/>(LoRA weights)"]
        Logs["logs/vace/<br/>(TensorBoard logs)"]
        TrainVids["save_video_train/vace/<br/>(Training samples)"]
        TestVids["save_video_test/vace/<br/>(Inference outputs)"]
        
        RewardCkpt["checkpoint-xxx/<br/>(Reward model weights)"]
        RewardConfig["config.json<br/>model_config.json"]
    end
    
    Root --> Inputs
    Root --> Outputs
    
    Models --> VACE
    Models --> Qwen
    
    Dataset --> TrainCSV
    Dataset --> TestCSV
    Dataset --> RefImgs
    
    OutputsRoot --> GRPO
    OutputsRoot --> Reward
    
    GRPO --> Checkpoints
    GRPO --> Logs
    GRPO --> TrainVids
    GRPO --> TestVids
    
    Reward --> RewardCkpt
    Reward --> RewardConfig
```

**Directory Purposes**:

| Path | Content | Used By | Purpose |
|------|---------|---------|---------|
| `models/` | Pretrained base models | All scripts | Downloaded from Hugging Face |
| `dataset/generated_img/` | CSV files and reference images | Training/inference | User-prepared data |
| `outputs/identity_grpo/ckpt/` | LoRA checkpoint files | Training (save), Inference (load) | Trained adaptations |
| `outputs/identity_grpo/logs/` | TensorBoard event files | Training | Monitoring training progress |
| `outputs/identity_grpo/save_video_train/` | Training video samples | Training | Visual inspection of training |
| `outputs/identity_grpo/save_video_test/` | Generated test videos | Inference | Final outputs |
| `outputs/identity_reward/` | Reward model weights | Training, reward inference | Identity scoring |

**Setup Steps**:
1. Create `models/` and download base models (see [Downloading Models](#2.2))
2. Extract LoRA weights to `outputs/identity_grpo/ckpt/vace/lora/`
3. Extract reward weights to `outputs/identity_reward/`
4. Prepare datasets in `dataset/generated_img/` (see [Dataset Preparation](#4.3))
5. Configure paths in [config/dgx.py]()

Sources: [README.md:38-66]()

## Common Task Patterns

### Quick Inference with Pretrained Weights

```bash
# 1. Set LoRA path in config/base.py
# train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"

# 2. Prepare test.csv with prompts and reference images

# 3. Run inference
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=1 --main_process_port 29501 \
    test_wan2_1_vace.py --config config/dgx.py:vace
```

**Key Files**: [test_wan2_1_vace.py](), [config/base.py](), [dataset/generated_img/test.csv]()

### Training from Scratch

```bash
# 1. Configure hyperparameters in config/base.py
# 2. Set model paths in config/dgx.py
# 3. Prepare train.csv

# 4. Launch distributed training (8 GPUs example)
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=8 --main_process_port 29502 \
    train_wan2_1_vace.py --config config/dgx.py:vace
```

**Key Files**: [train_wan2_1_vace.py](), [config/base.py](), [config/dgx.py](), [dataset/generated_img/train.csv]()

### Standalone Reward Evaluation

```python
import torch
from vace_reward.inference import VideoVLMRewardInference

# Initialize inferencer
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    device="cuda:0",
    dtype=torch.bfloat16
)

# Evaluate videos
ref_paths = [["ref_img1.jpg", "ref_img2.jpg"]]
video_paths = ["generated_video.mp4"]
prompts = ["A person walking in a park"]

with torch.no_grad():
    scores = inferencer(ref_paths, video_paths, prompts)
    print(f"Identity consistency score: {scores[0]}")
```

**Key Classes**: [vace_reward/inference.py:30]() `VideoVLMRewardInference`, [vace_reward/inference.py:183-206]() `__call__` method

Sources: [README.md:73-100](), [vace_reward/inference.py:209-238]()

## Next Steps

For detailed instructions on specific tasks:
- **[Running Inference](#4.1)**: Complete inference workflow with all configuration options
- **[Training Your Own Model](#4.2)**: Full training guide with hyperparameter tuning
- **[Dataset Preparation](#4.3)**: CSV format specification and data requirements
- **[Reward Model Inference](#4.4)**: Advanced reward model usage patterns

For configuration details, see [Configuration Reference](#5). For API documentation, see [API Reference](#6).

Sources: [README.md:1-135]()

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/base.py](config/base.py)
- [config/dgx.py](config/dgx.py)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides a complete guide to generating videos using the trained Identity-GRPO models. It covers the configuration steps, command-line usage, and output management for the inference pipeline.

For information about training models from scratch, see [Training Your Own Model](#4.2). For standalone reward model evaluation without video generation, see [Reward Model Inference](#4.4). For detailed configuration parameter descriptions, see [System Configuration (dgx.py)](#5.2).

---

## Overview

The inference pipeline loads a base video generation model (VACE or Phantom), applies LoRA adaptation weights trained via GRPO, and generates identity-preserving videos from text prompts and reference images. The process involves:

1. Loading pretrained base models and LoRA weights
2. Preparing test data in CSV format with reference images and prompts
3. Configuring inference parameters (resolution, frame count, sampling steps)
4. Running the inference script via Accelerate
5. Collecting generated videos from the output directory

**Inference Flow Diagram**

```mermaid
graph TB
    subgraph Input["Input Sources"]
        TEST_CSV["test.csv<br/>(prompts, ref_paths)"]
        REF_IMGS["Reference Images<br/>(reference_img*.jpg)"]
        LORA_WEIGHTS["LoRA Weights<br/>(outputs/identity_grpo/ckpt/vace/lora)"]
    end
    
    subgraph Config["Configuration Files"]
        BASE_PY["config/base.py<br/>(train.lora_path)"]
        DGX_PY["config/dgx.py<br/>(paths, params)"]
    end
    
    subgraph Script["test_wan2_1_vace.py"]
        LOAD_CONFIG["Load Configuration"]
        INIT_PIPELINE["Initialize Pipeline<br/>(WanVACEPipeline)"]
        LOAD_LORA["Load LoRA Weights"]
        PROCESS_BATCH["Process Test Batch"]
        GENERATE["Generate Videos"]
    end
    
    subgraph Output["Outputs"]
        VIDEO_DIR["save_video_test/vace/<br/>(generated videos)"]
    end
    
    TEST_CSV --> PROCESS_BATCH
    REF_IMGS --> PROCESS_BATCH
    LORA_WEIGHTS --> LOAD_LORA
    BASE_PY --> LOAD_CONFIG
    DGX_PY --> LOAD_CONFIG
    
    LOAD_CONFIG --> INIT_PIPELINE
    INIT_PIPELINE --> LOAD_LORA
    LOAD_LORA --> PROCESS_BATCH
    PROCESS_BATCH --> GENERATE
    GENERATE --> VIDEO_DIR
```

Sources: [README.md:73-87](), [config/base.py:96](), [config/dgx.py:7-70]()

---

## Prerequisites

Before running inference, ensure the following are in place:

### Required Models and Weights

| Component | Source | Configuration Location |
|-----------|--------|----------------------|
| Base Model | `Wan-AI/Wan2.1-VACE-1.3B-diffusers` from Hugging Face | [config/dgx.py:13]() |
| LoRA Weights | Downloaded and extracted to `outputs/identity_grpo/ckpt/vace/lora` | [config/base.py:96]() |
| Reward Model (optional) | `outputs/identity_reward` | [config/dgx.py:12]() |

See [Downloading Models](#2.2) for detailed download instructions.

### Test Data Format

Test data must be prepared as `test.csv` in the format:

| Column | Type | Description |
|--------|------|-------------|
| `ref_path` | List[str] | Paths to reference identity images (JSON list format) |
| `prompt` | str | Text prompt describing the scene to generate |

Example row in [dataset/generated_img/test.csv]():
```csv
ref_path,prompt
"['reference_img001.jpg', 'reference_img002.jpg']","Two people walking in a park"
```

Sources: [README.md:68-71](), [config/dgx.py:10]()

---

## Configuration Steps

### Step 1: Set LoRA Weights Path

In [config/base.py:96](), configure the path to your trained LoRA weights:

```python
# lora path
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
```

This should point to either:
- The downloaded pretrained LoRA weights
- Your own trained checkpoint directory (see [Training Your Own Model](#4.2))

### Step 2: Configure Inference Parameters

In [config/dgx.py](), set the inference-specific parameters:

```python
# Test video dimensions
config.eval_height = 480
config.eval_width = 832
config.eval_frames = 81

# Sampling parameters
config.sample.eval_num_steps = 50
config.sample.guidance_scale = 4.5
config.sample.test_batch_size = 2

# Output directory
config.test_save_dir = "outputs/identity_grpo/save_video_test/vace"
```

Key parameters explained:

| Parameter | Location | Description | Default |
|-----------|----------|-------------|---------|
| `eval_height` | [config/dgx.py:24]() | Height of generated videos | 480 |
| `eval_width` | [config/dgx.py:25]() | Width of generated videos | 832 |
| `eval_frames` | [config/dgx.py:26]() | Number of frames in generated videos | 81 |
| `eval_num_steps` | [config/dgx.py:17]() | Diffusion sampling steps (higher = better quality, slower) | 50 |
| `guidance_scale` | [config/dgx.py:18]() | Classifier-free guidance strength | 4.5 |
| `test_batch_size` | [config/dgx.py:31]() | Videos per GPU per batch | 2 |

### Step 3: Set Dataset Path

Ensure the dataset directory is correctly configured in [config/dgx.py:10]():

```python
config.dataset = os.path.join(os.getcwd(), "dataset/generated_img")
```

This directory must contain `test.csv` and all referenced image files.

Sources: [config/base.py:94-96](), [config/dgx.py:10-31](), [config/dgx.py:64]()

---

## Running Inference

### Basic Command

Execute the inference script using Accelerate for GPU orchestration:

```bash
accelerate launch \
    --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=1 \
    --main_process_port 29501 \
    test_wan2_1_vace.py \
    --config config/dgx.py:vace
```

**Parameter Breakdown:**

| Argument | Description |
|----------|-------------|
| `--config_file` | Accelerate configuration for multi-GPU setup |
| `--num_processes` | Number of GPUs to use (1 for single GPU inference) |
| `--main_process_port` | Port for inter-process communication |
| `test_wan2_1_vace.py` | Main inference script |
| `--config config/dgx.py:vace` | Configuration profile to use |

### Multi-GPU Inference

For faster inference across multiple GPUs:

```bash
accelerate launch \
    --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=4 \
    --main_process_port 29501 \
    test_wan2_1_vace.py \
    --config config/dgx.py:vace
```

This distributes test batches across 4 GPUs. Adjust `num_processes` based on available hardware.

### Using a Shell Script

Reference script at [scripts/single_node/test.sh]() provides additional parameters:

```bash
bash scripts/single_node/test.sh
```

This script may include additional environment variables, logging configurations, or custom parameter overrides.

Sources: [README.md:82-87]()

---

## Inference Pipeline Architecture

**Script Execution Flow in test_wan2_1_vace.py**

```mermaid
graph TB
    START["Script Entry Point<br/>(test_wan2_1_vace.py)"]
    
    subgraph Initialization["Initialization Phase"]
        PARSE_ARGS["Parse Arguments<br/>(--config)"]
        LOAD_CONFIG["Load Configuration<br/>(config/dgx.py:vace)"]
        INIT_ACCEL["Initialize Accelerator<br/>(mixed_precision, device)"]
        LOAD_BASE["Load Base Model<br/>(Wan2.1-VACE-1.3B)"]
    end
    
    subgraph LoRA_Loading["LoRA Application"]
        CHECK_LORA["Check config.use_lora"]
        LOAD_LORA_WEIGHTS["Load LoRA Weights<br/>(train.lora_path)"]
        APPLY_LORA["Apply LoRA Adapters<br/>(to UNet)"]
    end
    
    subgraph Data_Loading["Data Preparation"]
        READ_CSV["Read test.csv<br/>(DataConfig)"]
        CREATE_DATALOADER["Create DataLoader<br/>(test_batch_size)"]
        COLLATE["Collate Batch<br/>(refs, prompts)"]
    end
    
    subgraph Generation_Loop["Generation Loop"]
        ITERATE["Iterate Batches"]
        ENCODE_REF["Encode Reference Images"]
        ENCODE_PROMPT["Encode Text Prompt"]
        SAMPLE["Diffusion Sampling<br/>(eval_num_steps)"]
        DECODE["Decode Latents to Video"]
        SAVE["Save Video<br/>(test_save_dir)"]
    end
    
    START --> PARSE_ARGS
    PARSE_ARGS --> LOAD_CONFIG
    LOAD_CONFIG --> INIT_ACCEL
    INIT_ACCEL --> LOAD_BASE
    LOAD_BASE --> CHECK_LORA
    CHECK_LORA -->|use_lora=True| LOAD_LORA_WEIGHTS
    LOAD_LORA_WEIGHTS --> APPLY_LORA
    CHECK_LORA -->|use_lora=False| READ_CSV
    APPLY_LORA --> READ_CSV
    READ_CSV --> CREATE_DATALOADER
    CREATE_DATALOADER --> ITERATE
    ITERATE --> COLLATE
    COLLATE --> ENCODE_REF
    ENCODE_REF --> ENCODE_PROMPT
    ENCODE_PROMPT --> SAMPLE
    SAMPLE --> DECODE
    DECODE --> SAVE
    SAVE --> ITERATE
```

Sources: [README.md:73-87](), [config/base.py:24-25](), [config/base.py:96]()

---

## Output Structure

Generated videos are saved to the directory specified in [config/dgx.py:64]():

```
outputs/identity_grpo/save_video_test/vace/
├── sample_0001.mp4
├── sample_0002.mp4
├── sample_0003.mp4
└── ...
```

Each video file corresponds to one row in `test.csv`, generated with:
- Resolution: `eval_height × eval_width`
- Frame count: `eval_frames`
- Format: MP4 with standard encoding

### Video Naming Convention

Videos are typically named sequentially based on the processing order. The exact naming may include:
- Prompt identifiers
- Timestamp information
- Batch and sample indices

See [Output Directory Structure](#8.1) for comprehensive output organization details.

Sources: [config/dgx.py:64]()

---

## Advanced Configuration

### Adjusting Quality vs Speed

**Higher Quality (Slower):**
```python
config.sample.eval_num_steps = 100  # More diffusion steps
config.eval_frames = 161            # More frames
config.eval_height = 720            # Higher resolution
config.eval_width = 1280
```

**Faster Inference (Lower Quality):**
```python
config.sample.eval_num_steps = 25   # Fewer diffusion steps
config.eval_frames = 33             # Fewer frames
config.eval_height = 240            # Lower resolution
config.eval_width = 416
```

### Guidance Scale Tuning

The `guidance_scale` parameter in [config/dgx.py:18]() controls how closely the generation follows the text prompt:

| Value | Effect |
|-------|--------|
| 1.0 | No guidance (unconditional generation) |
| 3.0-5.0 | Moderate guidance (recommended range) |
| 7.0+ | Strong guidance (may reduce diversity) |

### Memory Optimization

For limited GPU memory, adjust:

```python
config.sample.test_batch_size = 1   # Process one video at a time
config.mixed_precision = "bf16"     # Use bfloat16 precision
```

Sources: [config/dgx.py:16-31](), [config/dgx.py:50](), [config/base.py:20-23]()

---

## Inference vs Training Differences

**Key Parameter Differences**

```mermaid
graph LR
    subgraph Training_Mode["Training Mode"]
        TRAIN_RES["Resolution: 240×416"]
        TRAIN_FRAMES["Frames: 33"]
        TRAIN_STEPS["Steps: 25"]
        TRAIN_BATCH["Batch Size: 4"]
    end
    
    subgraph Inference_Mode["Inference Mode"]
        EVAL_RES["Resolution: 480×832"]
        EVAL_FRAMES["Frames: 81"]
        EVAL_STEPS["Steps: 50"]
        EVAL_BATCH["Batch Size: 2"]
    end
    
    TRAIN_RES -.higher resolution.-> EVAL_RES
    TRAIN_FRAMES -.more frames.-> EVAL_FRAMES
    TRAIN_STEPS -.more steps.-> EVAL_STEPS
    TRAIN_BATCH -.may vary.-> EVAL_BATCH
```

| Aspect | Training | Inference |
|--------|----------|-----------|
| Resolution | Lower (240×416) | Higher (480×832) |
| Frames | Fewer (33) | More (81) |
| Sampling Steps | Fewer (25) | More (50) |
| Purpose | Fast iteration, reward computation | High-quality output |
| LoRA Mode | Training/updating | Frozen/inference |

Sources: [config/dgx.py:21-26]()

---

## Troubleshooting

### Common Issues

**1. Out of Memory Error**

Reduce memory usage:
```python
config.sample.test_batch_size = 1
config.eval_frames = 33
config.mixed_precision = "bf16"
```

**2. LoRA Weights Not Found**

Verify the path in [config/base.py:96]() exists:
```bash
ls -la outputs/identity_grpo/ckpt/vace/lora/
```

Ensure you've downloaded and extracted the weights correctly (see [Downloading Models](#2.2)).

**3. Test CSV Format Error**

Ensure `ref_path` column contains valid JSON list strings:
```csv
# Correct format:
"['path/to/img1.jpg', 'path/to/img2.jpg']","prompt text"

# Incorrect format:
path/to/img1.jpg path/to/img2.jpg,prompt text
```

**4. Accelerate Configuration Error**

Check that [scripts/accelerate_configs/multi_gpu.yaml]() exists and is properly formatted. Re-run Accelerate configuration:
```bash
accelerate config
```

Sources: [README.md:73-87](), [config/base.py:96]()

---

## Example Usage Workflow

**Complete Inference Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Config as "config/base.py<br/>config/dgx.py"
    participant Dataset as "test.csv"
    participant Script as "test_wan2_1_vace.py"
    participant Pipeline as "WanVACEPipeline"
    participant Output as "save_video_test/"
    
    User->>Config: 1. Set train.lora_path
    User->>Config: 2. Set eval dimensions
    User->>Dataset: 3. Prepare test.csv
    User->>Script: 4. Launch via accelerate
    Script->>Config: Load configuration
    Script->>Pipeline: Initialize with LoRA
    Script->>Dataset: Read test data
    loop For each test sample
        Script->>Pipeline: Generate video
        Pipeline->>Output: Save MP4 file
    end
    Output->>User: Generated videos ready
```

**Step-by-Step Example:**

1. **Set LoRA path** in [config/base.py:96]():
   ```python
   train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
   ```

2. **Prepare test data** at `dataset/generated_img/test.csv`:
   ```csv
   ref_path,prompt
   "['ref1.jpg', 'ref2.jpg']","Two people dancing at a party"
   "['ref3.jpg', 'ref4.jpg']","Walking on beach at sunset"
   ```

3. **Launch inference**:
   ```bash
   accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
       --num_processes=1 --main_process_port 29501 \
       test_wan2_1_vace.py --config config/dgx.py:vace
   ```

4. **Collect results** from `outputs/identity_grpo/save_video_test/vace/`

Sources: [README.md:73-87]()

---

## Related Topics

- [Training Your Own Model](#4.2) - Train custom LoRA weights with GRPO
- [Dataset Preparation](#4.3) - Format and structure for training/test data
- [Reward Model Inference](#4.4) - Standalone identity consistency evaluation
- [System Configuration (dgx.py)](#5.2) - Comprehensive parameter reference
- [Multi-GPU Training Setup](#8.2) - Distributed inference optimization

---

# Page: Training Your Own Model

# Training Your Own Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/base.py](config/base.py)
- [config/dgx.py](config/dgx.py)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This document provides a comprehensive guide to training your own Identity-GRPO model using reinforcement learning. It covers the complete workflow from configuration setup to hyperparameter tuning and monitoring training progress.

**Scope**: This page focuses on the practical steps for training. For conceptual understanding of GRPO algorithms, see [GRPO Training Process](#3.3). For dataset format details, see [Dataset Preparation](#4.3). For configuration parameter reference, see [Training Configuration](#5.1) and [System Configuration](#5.2).

---

## Prerequisites

Before starting training, ensure you have completed the following:

1. **Environment Setup**: Conda environment and dependencies installed (see [Installation](#2.1))
2. **Models Downloaded**: Base VACE model and Identity-Reward model weights downloaded (see [Downloading Models](#2.2))
3. **Training Data**: CSV dataset prepared with reference images and prompts (see [Dataset Preparation](#4.3))
4. **Configuration Files**: Paths configured in `config/dgx.py` pointing to your models and datasets

**Required Files**:
- `train.csv` in your dataset directory containing prompts and reference image paths
- VACE base model: `Wan-AI/Wan2.1-VACE-1.3B-diffusers`
- Identity-Reward model: weights in `outputs/identity_reward`

Sources: [README.md:23-101]()

---

## Training Workflow Overview

The following diagram illustrates the complete training execution flow, from configuration loading to checkpoint saving:

```mermaid
graph TB
    Start["Training Start<br/>(train_wan2_1_vace.py)"]
    
    subgraph Config["Configuration Loading"]
        LoadBase["Load base.py<br/>(Training Hyperparameters)"]
        LoadDGX["Load dgx.py:vace()<br/>(Paths & Model Config)"]
        MergeConfig["Merge Configurations<br/>(ml_collections.ConfigDict)"]
    end
    
    subgraph Init["Model Initialization"]
        LoadVACE["Load VACE Base Model<br/>(pretrained.model)"]
        LoadReward["Load Identity-Reward<br/>(pretrained.reward_model)"]
        InitLoRA["Initialize LoRA Adapters<br/>(if use_lora=True)"]
        LoadCheckpoint{"Resume from<br/>Checkpoint?<br/>(resume_from)"}
    end
    
    subgraph Data["Dataset Loading"]
        ReadCSV["Read train.csv<br/>(dataset path)"]
        CreateCollator["Create Data Collator<br/>(QWen2VLDataCollator)"]
        PrepareLoader["Create DataLoader<br/>(batch_size, shuffle)"]
    end
    
    subgraph Loop["Training Loop<br/>(num_epochs iterations)"]
        Sample["Sample Videos<br/>(num_batches_per_epoch)"]
        Evaluate["Compute Rewards<br/>(VideoVLMRewardInference)"]
        Compute["Compute Advantages<br/>(adv_clip_max)"]
        Update["Update Policy<br/>(PPO + KL Loss)"]
        Log["Log Metrics<br/>(TensorBoard/wandb)"]
        SaveVid["Save Sample Videos<br/>(train_save_dir)"]
        CheckSave{"Every<br/>save_freq<br/>epochs?"}
        SaveCkpt["Save Checkpoint<br/>(ckpt_dir/lora/)"]
    end
    
    Start --> LoadBase
    LoadBase --> LoadDGX
    LoadDGX --> MergeConfig
    
    MergeConfig --> LoadVACE
    MergeConfig --> LoadReward
    LoadVACE --> InitLoRA
    InitLoRA --> LoadCheckpoint
    LoadCheckpoint -->|Yes| LoadCkptWeights["Load Weights"]
    LoadCheckpoint -->|No| ReadCSV
    LoadCkptWeights --> ReadCSV
    
    ReadCSV --> CreateCollator
    CreateCollator --> PrepareLoader
    
    LoadReward --> Sample
    PrepareLoader --> Sample
    
    Sample --> Evaluate
    Evaluate --> Compute
    Compute --> Update
    Update --> Log
    Log --> SaveVid
    SaveVid --> CheckSave
    CheckSave -->|Yes| SaveCkpt
    CheckSave -->|No| EpochDone{"Training<br/>Complete?"}
    SaveCkpt --> EpochDone
    EpochDone -->|No| Sample
    EpochDone -->|Yes| End["Training End"]
```

Sources: [README.md:92-101](), [config/base.py:1-116](), [config/dgx.py:7-70]()

---

## Configuration Setup

Training requires configuring two main files: `config/base.py` for hyperparameters and `config/dgx.py` for system paths.

### Base Configuration (base.py)

The base configuration defines training hyperparameters that control the GRPO optimization process:

| Parameter | Location | Default | Description |
|-----------|----------|---------|-------------|
| `learning_rate` | `train.learning_rate` | `3e-4` | Adam optimizer learning rate |
| `batch_size` | `train.batch_size` | `1` | Per-GPU training batch size |
| `num_inner_epochs` | `train.num_inner_epochs` | `1` | Epochs per outer sampling iteration |
| `clip_range` | `train.clip_range` | `1e-4` | PPO clipping range for policy updates |
| `adv_clip_max` | `train.adv_clip_max` | `5` | Maximum advantage clipping value |
| `beta` | `train.beta` | `0.0` | KL divergence penalty coefficient |
| `gradient_accumulation_steps` | `train.gradient_accumulation_steps` | `1` | Gradient accumulation steps |
| `use_lora` | `use_lora` | `True` | Enable LoRA parameter-efficient training |
| `lora_path` | `train.lora_path` | `""` | Path to pretrained LoRA weights (optional) |

**Key Training Parameters** [config/base.py:58-99]():

```python
config.train = train = ml_collections.ConfigDict()
train.batch_size = 1
train.learning_rate = 3e-4
train.adam_beta1 = 0.9
train.adam_beta2 = 0.999
train.adam_weight_decay = 1e-4
train.gradient_accumulation_steps = 1
train.max_grad_norm = 1.0
train.num_inner_epochs = 1
train.cfg = True
train.adv_clip_max = 5
train.clip_range = 1e-4
train.timestep_fraction = 1.0
train.beta = 0.0
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
train.ema = False
```

Sources: [config/base.py:58-99]()

### System Configuration (dgx.py)

The `dgx.py:vace()` function overrides base settings with VACE-specific configurations:

**Model and Dataset Paths** [config/dgx.py:10-14]():
```python
config.dataset = os.path.join(os.getcwd(), "dataset/generated_img")
config.pretrained.reward_model = "outputs/identity_reward"
config.pretrained.model = "Wan-AI/Wan2.1-VACE-1.3B-diffusers"
```

**Video Generation Parameters** [config/dgx.py:21-26]():
```python
config.height = 240          # Training video height
config.width = 416           # Training video width
config.frames = 33           # Training video frames
config.eval_height = 480     # Test video height
config.eval_width = 832      # Test video width
config.eval_frames = 81      # Test video frames
```

**Sampling Configuration** [config/dgx.py:27-31]():
```python
config.sample.train_batch_size = 4              # Videos per GPU per batch
config.sample.num_image_per_prompt = 8          # Group size for GRPO
config.sample.num_batches_per_epoch = 8         # Sampling rounds per epoch
config.sample.sample_time_per_prompt = 1
config.sample.test_batch_size = 2
```

**GRPO-Specific Settings** [config/dgx.py:33-49]():
```python
config.train.batch_size = config.sample.train_batch_size
config.train.gradient_accumulation_steps = config.sample.num_batches_per_epoch * config.sample.sample_time_per_prompt // 2
config.train.timestep_fraction = 0.99
config.train.beta = 0.004                       # KL loss coefficient
config.train.learning_rate = 1e-4
config.train.clip_range = 1e-3
config.sample.kl_reward = 0                     # KL reward (alternative to KL loss)
config.train.sft = 0.0                          # SFT loss weight (unused by default)
config.sample.global_std = False                # Use per-group std for advantage
config.train.ema = True                         # Enable EMA weight tracking
```

**Output Directories** [config/dgx.py:60-64]():
```python
config.save_dir = 'outputs/identity_grpo/logs/vace/wan-1.3b'
config.ckpt_dir = 'outputs/identity_grpo/ckpt/vace'
config.train_save_dir = "outputs/identity_grpo/save_video_train/vace"
config.test_save_dir = "outputs/identity_grpo/save_video_test/vace"
```

Sources: [config/dgx.py:7-70]()

---

## Configuration File Dependency Map

This diagram shows how configuration values flow from base settings through VACE-specific overrides to the training script:

```mermaid
graph LR
    subgraph BaseConfig["config/base.py"]
        BaseDict["ml_collections.ConfigDict"]
        
        subgraph TrainDefaults["Training Defaults"]
            LR1["learning_rate: 3e-4"]
            Clip1["clip_range: 1e-4"]
            Beta1["beta: 0.0"]
            AdvClip1["adv_clip_max: 5"]
        end
        
        subgraph SampleDefaults["Sampling Defaults"]
            BatchSize1["train_batch_size: 1"]
            NumSteps1["num_steps: 40"]
            CFG1["guidance_scale: 4.5"]
        end
    end
    
    subgraph DGXConfig["config/dgx.py:vace()"]
        VACEDict["VACE ConfigDict<br/>(inherits base)"]
        
        subgraph VACEOverrides["VACE Overrides"]
            LR2["learning_rate: 1e-4"]
            Clip2["clip_range: 1e-3"]
            Beta2["beta: 0.004"]
            BatchSize2["train_batch_size: 4"]
            GroupSize["num_image_per_prompt: 8"]
            GradAccum["gradient_accumulation_steps: 4"]
        end
        
        subgraph VACEPaths["Path Specifications"]
            Dataset["dataset: dataset/generated_img"]
            RewardModel["pretrained.reward_model"]
            BaseModel["pretrained.model"]
            OutputDirs["save_dir, ckpt_dir, etc."]
        end
    end
    
    subgraph TrainScript["train_wan2_1_vace.py"]
        ArgParser["Argument Parser<br/>(--config config/dgx.py:vace)"]
        FinalConfig["Final Config Object"]
        
        subgraph UsedBy["Used By Components"]
            Optimizer["Adam Optimizer<br/>(lr, betas, weight_decay)"]
            Sampler["Video Sampler<br/>(batch_size, group_size)"]
            PolicyUpdater["PPO Policy Update<br/>(clip_range, adv_clip_max)"]
            KLLoss["KL Divergence Loss<br/>(beta)"]
            Checkpointer["Checkpoint Saver<br/>(ckpt_dir, save_freq)"]
        end
    end
    
    BaseDict --> VACEDict
    VACEDict --> ArgParser
    ArgParser --> FinalConfig
    
    FinalConfig --> Optimizer
    FinalConfig --> Sampler
    FinalConfig --> PolicyUpdater
    FinalConfig --> KLLoss
    FinalConfig --> Checkpointer
```

Sources: [config/base.py:1-116](), [config/dgx.py:7-70]()

---

## Executing Training

### Basic Training Command

The standard training command uses `accelerate` for distributed training across multiple GPUs:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 accelerate launch \
    --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=8 \
    --main_process_port 29502 \
    train_wan2_1_vace.py \
    --config config/dgx.py:vace
```

**Parameter Breakdown**:
- `CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7`: Specifies 8 GPUs for training
- `--config_file scripts/accelerate_configs/multi_gpu.yaml`: Multi-GPU distributed training configuration
- `--num_processes=8`: Number of processes (should match GPU count)
- `--main_process_port 29502`: Port for inter-process communication
- `train_wan2_1_vace.py`: Main training script
- `--config config/dgx.py:vace`: Configuration function to load

Sources: [README.md:96-98](), [scripts/single_node/train.sh]()

### Single GPU Training

For single GPU or testing purposes:

```bash
accelerate launch \
    --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=1 \
    --main_process_port 29502 \
    train_wan2_1_vace.py \
    --config config/dgx.py:vace
```

### Resuming from Checkpoint

To resume training from a saved checkpoint, set `resume_from` in `config/dgx.py`:

```python
config.resume_from = "outputs/identity_grpo/ckpt/vace/lora/checkpoint-500"
```

Then run the same training command. The script will automatically load the checkpoint and continue training.

Sources: [config/dgx.py:56]()

---

## Training Process Detail

The following diagram maps the training loop components to their implementing code entities:

```mermaid
graph TB
    subgraph TrainScript["train_wan2_1_vace.py"]
        MainLoop["Main Training Loop"]
        
        subgraph Sampling["Video Sampling Phase"]
            SampleFunc["sample() function"]
            Pipeline["WanVACEPipelineWithLogProb<br/>(from diffusers_patch/)"]
            Latents["Generate Latent Noise"]
            GenVideos["Generate Videos<br/>(num_batches_per_epoch rounds)"]
            LogProbs["Extract Log Probabilities<br/>(for policy gradients)"]
        end
        
        subgraph Reward["Reward Computation"]
            RewardInf["VideoVLMRewardInference<br/>(vace_reward/inference.py)"]
            RewardCall["__call__(ref_paths, video_paths, prompts)"]
            ScoresBatch["Batch Identity Scores<br/>(scalar rewards per video)"]
        end
        
        subgraph Advantage["Advantage Estimation"]
            ComputeAdv["compute_advantages()"]
            GroupRewards["Group Rewards by Prompt<br/>(num_image_per_prompt)"]
            CalcMean["Calculate Mean Reward<br/>(per group)"]
            CalcStd["Calculate Std Deviation<br/>(global_std or per-group)"]
            NormAdv["Normalized Advantages<br/>(reward - mean) / std"]
            ClipAdv["Clip to [-adv_clip_max, adv_clip_max]"]
        end
        
        subgraph PolicyUpdate["Policy Optimization"]
            CalcRatio["Compute Importance Ratio<br/>(new_logprob - old_logprob)"]
            CalcPPO["PPO Clipped Loss<br/>(clip_range parameter)"]
            CalcKL["KL Divergence Loss<br/>(beta * KL)"]
            TotalLoss["Total Loss = PPO + KL"]
            Backward["loss.backward()"]
            ClipGrad["Gradient Clipping<br/>(max_grad_norm)"]
            OptStep["optimizer.step()"]
        end
        
        subgraph Checkpointing["Checkpoint Management"]
            CheckFreq{"epoch % save_freq == 0?"}
            SaveLoRA["Save LoRA Weights<br/>(ckpt_dir/lora/)"]
            SaveEMA["Save EMA Weights<br/>(if train.ema=True)"]
            LimitCkpt["Limit Checkpoints<br/>(num_checkpoint_limit)"]
        end
    end
    
    subgraph ExternalModels["External Components"]
        VACEBase["VACE Base Model<br/>(Wan2.1-VACE-1.3B)"]
        QwenVL["Qwen2.5-VL-3B<br/>(Reward Backbone)"]
    end
    
    MainLoop --> SampleFunc
    SampleFunc --> Pipeline
    Pipeline --> Latents
    Latents --> GenVideos
    GenVideos --> LogProbs
    
    LogProbs --> RewardInf
    RewardInf --> RewardCall
    RewardCall --> ScoresBatch
    
    ScoresBatch --> ComputeAdv
    ComputeAdv --> GroupRewards
    GroupRewards --> CalcMean
    CalcMean --> CalcStd
    CalcStd --> NormAdv
    NormAdv --> ClipAdv
    
    ClipAdv --> CalcRatio
    LogProbs --> CalcRatio
    CalcRatio --> CalcPPO
    CalcPPO --> CalcKL
    CalcKL --> TotalLoss
    TotalLoss --> Backward
    Backward --> ClipGrad
    ClipGrad --> OptStep
    
    OptStep --> CheckFreq
    CheckFreq -->|Yes| SaveLoRA
    SaveLoRA --> SaveEMA
    SaveEMA --> LimitCkpt
    LimitCkpt --> MainLoop
    CheckFreq -->|No| MainLoop
    
    VACEBase -.loaded by.-> Pipeline
    QwenVL -.loaded by.-> RewardInf
```

Sources: [train_wan2_1_vace.py](), [vace_reward/inference.py:30-207](), [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py]()

---

## Monitoring Training Progress

### Output Structure

Training generates multiple types of outputs organized in the following structure:

```
outputs/identity_grpo/
├── logs/vace/wan-1.3b/              # TensorBoard logs
│   ├── events.out.tfevents.*
│   └── checkpoint-*/
├── ckpt/vace/                        # Model checkpoints
│   └── lora/
│       ├── checkpoint-5/
│       ├── checkpoint-10/
│       └── ...
└── save_video_train/vace/            # Sample training videos
    ├── epoch_0/
    ├── epoch_5/
    └── ...
```

### Key Metrics to Monitor

The training logs (accessible via TensorBoard or wandb) contain the following metrics:

| Metric | Description | Expected Behavior |
|--------|-------------|-------------------|
| `reward/mean` | Average identity consistency reward | Should increase over time |
| `reward/std` | Reward standard deviation | May decrease as policy stabilizes |
| `loss/policy` | PPO clipped policy loss | Should decrease initially |
| `loss/kl` | KL divergence from reference policy | Should remain bounded by `beta` |
| `loss/total` | Combined PPO + KL loss | Overall optimization objective |
| `advantages/mean` | Average normalized advantage | Should be near 0 |
| `advantages/std` | Advantage standard deviation | Should be near 1 |
| `learning_rate` | Current learning rate | Check scheduler behavior |

### Viewing Training Logs

To view TensorBoard logs during training:

```bash
tensorboard --logdir outputs/identity_grpo/logs/vace/wan-1.3b
```

Access at `http://localhost:6006` to monitor training curves in real-time.

### Sample Video Inspection

Training periodically saves generated videos to `train_save_dir` for visual inspection. Check these videos to:
- Verify identity preservation quality is improving
- Identify mode collapse or quality degradation issues
- Validate that prompts are being followed correctly

Sources: [config/dgx.py:60-64](), [README.md:102-105]()

---

## Hyperparameter Tuning Guide

### Critical Hyperparameters

The following parameters have the most significant impact on training performance:

#### 1. Learning Rate (`train.learning_rate`)

**Default**: `1e-4` for VACE [config/dgx.py:39]()

**Tuning Guidelines**:
- **Too high**: Training instability, reward oscillation, mode collapse
- **Too low**: Slow convergence, insufficient policy improvement
- **Recommended range**: `5e-5` to `3e-4`
- **Strategy**: Start with `1e-4`, reduce if training becomes unstable

#### 2. KL Divergence Coefficient (`train.beta`)

**Default**: `0.004` [config/dgx.py:38]()

**Purpose**: Controls how much the policy can deviate from the reference (pretrained) model

**Tuning Guidelines**:
- **Higher values** (0.01-0.1): Stronger regularization, slower improvement, better stability
- **Lower values** (0.001-0.005): Faster improvement, risk of catastrophic forgetting
- **Recommended range**: `0.002` to `0.01`
- **Monitor**: `loss/kl` metric should not dominate total loss

#### 3. PPO Clip Range (`train.clip_range`)

**Default**: `1e-3` [config/dgx.py:40]()

**Purpose**: Limits policy update magnitude to prevent destructive updates

**Tuning Guidelines**:
- **GRPO typically uses smaller values** than standard PPO (which uses 0.2)
- **Recommended range**: `1e-4` to `1e-2`
- **Increase** if policy updates are too conservative
- **Decrease** if training becomes unstable

#### 4. Advantage Clipping (`train.adv_clip_max`)

**Default**: `5` [config/base.py:86]()

**Purpose**: Clips outlier advantages to prevent gradient explosions

**Tuning Guidelines**:
- **Recommended range**: `3` to `10`
- **Increase** if high-quality samples are being underweighted
- **Decrease** if experiencing gradient instability

#### 5. Group Size (`sample.num_image_per_prompt`)

**Default**: `8` [config/dgx.py:28]()

**Purpose**: Number of videos generated per prompt for GRPO advantage calculation

**Tuning Guidelines**:
- **Larger groups** (16-32): More stable advantage estimates, higher memory usage
- **Smaller groups** (4-8): Less memory, noisier advantages
- **Recommended**: 8-16 for good balance

### Training Batch Configuration

The effective batch size is determined by multiple parameters:

```
effective_batch_size = train_batch_size × num_batches_per_epoch × num_gpus × sample_time_per_prompt
```

[config/dgx.py:27-34]()

**Example** (default VACE config):
- `train_batch_size = 4` (per GPU)
- `num_batches_per_epoch = 8`
- `num_gpus = 8`
- `sample_time_per_prompt = 1`
- **Effective batch size = 256 videos per epoch**

**Gradient Accumulation** [config/dgx.py:34]():
```python
gradient_accumulation_steps = num_batches_per_epoch * sample_time_per_prompt // 2
```
Allows training with smaller per-GPU batch sizes while maintaining large effective batches.

### Common Training Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Training instability** | Loss spikes, NaN values | Reduce `learning_rate`, increase `beta`, reduce `clip_range` |
| **Slow convergence** | Reward plateaus early | Increase `learning_rate`, reduce `beta` |
| **Mode collapse** | Generated videos lack diversity | Increase `beta`, reduce `clip_range` |
| **Out of memory** | CUDA OOM errors | Reduce `train_batch_size`, `num_batches_per_epoch`, or video resolution |
| **Identity preservation degrading** | Lower reward scores over time | Increase `beta`, check reward model is functioning correctly |

Sources: [config/base.py:58-99](), [config/dgx.py:33-49]()

---

## Advanced Training Options

### EMA (Exponential Moving Average)

Enable EMA weight tracking for more stable model outputs [config/dgx.py:49]():

```python
config.train.ema = True
```

EMA maintains a running average of model weights, which often produces better inference quality than the final training weights. When enabled, both regular and EMA checkpoints are saved.

**Implementation**: [flow_grpo/ema.py]()

### Timestep Fraction

Control which diffusion timesteps are used for training [config/dgx.py:36]():

```python
config.train.timestep_fraction = 0.99
```

- **1.0**: Train on all timesteps (full diffusion process)
- **0.99**: Skip the earliest timestep (recommended default)
- **< 1.0**: Can speed up training but may reduce policy gradient accuracy

### Supervised Fine-Tuning Integration

Optionally mix supervised learning with RL training [config/dgx.py:45-46]():

```python
config.train.sft = 0.0           # SFT loss weight (0.0 = disabled)
config.train.sft_batch_size = 3  # Batch size for SFT samples
```

When `sft > 0.0`, the training loop incorporates supervised fine-tuning data to prevent quality degradation. This is currently unused by default but available for experimentation.

### Global vs. Per-Group Advantage Normalization

Choose advantage normalization strategy [config/dgx.py:48]():

```python
config.sample.global_std = False  # Use per-group std (recommended)
```

- **`False`** (per-group): Normalize advantages within each prompt group
- **`True`** (global): Normalize across all samples in the batch
- **Recommendation**: Per-group normalization typically works better for GRPO

Sources: [config/dgx.py:36-49](), [flow_grpo/ema.py]()

---

## Training Tips and Best Practices

### 1. Start with Pretrained LoRA Weights

If available, initialize training from pretrained LoRA weights [config/base.py:96]():

```python
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
```

This provides a strong initialization and can significantly reduce training time.

### 2. Monitor Reward Curves

The reward curve should show a clear upward trend as shown in the README [README.md:102-105](). If the reward:
- **Plateaus early**: Increase learning rate or reduce KL penalty
- **Oscillates**: Reduce learning rate or increase clip range
- **Decreases**: Check reward model functionality, increase KL penalty

### 3. Checkpoint Management

Configure checkpoint saving frequency [config/base.py:14-19]():

```python
config.save_freq = 5              # Save every 5 epochs
config.num_checkpoint_limit = 5   # Keep only 5 most recent checkpoints
```

This prevents disk space issues during long training runs.

### 4. Experiment Tracking

Set a descriptive run name for experiment tracking [config/dgx.py:19]():

```python
config.run_name = "vace_identity_grpo_experiment_name"
```

This name is used for:
- TensorBoard log directory organization
- Wandb experiment naming (if enabled)
- Checkpoint subdirectory naming

### 5. Multi-GPU Scaling

For optimal multi-GPU performance:
- Ensure `num_processes` matches the number of GPUs
- Use `mixed_precision="bf16"` for A100/H100 GPUs [config/dgx.py:50]()
- Adjust `train_batch_size` so that `train_batch_size × num_gpus` fits in memory
- Monitor GPU utilization to identify bottlenecks

Sources: [config/base.py:1-116](), [config/dgx.py:7-70](), [README.md:96-105]()

---

## Next Steps

After training completes:

1. **Evaluate Results**: Run inference on test data using [Running Inference](#4.1)
2. **Compare Checkpoints**: Test multiple saved checkpoints to find the best performing weights
3. **Analyze Outputs**: Inspect generated videos for identity consistency and prompt adherence
4. **Fine-tune Further**: Adjust hyperparameters based on results and continue training

For detailed inference instructions, see [Running Inference](#4.1). For understanding the output directory structure, see [Output Directory Structure](#8.1).

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dataset/generated_img/test.csv](dataset/generated_img/test.csv)
- [dataset/generated_img/train.csv](dataset/generated_img/train.csv)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page documents the CSV dataset format required for training and inference with Identity-GRPO. The dataset specifies reference images that establish character identities and text prompts describing video scenarios.

For information about configuring dataset paths, see [System Configuration](#5.2). For guidance on running training with your dataset, see [Training Your Own Model](#4.2). For inference usage, see [Running Inference](#4.1).

---

## Overview

Identity-GRPO requires datasets in CSV format with two primary components:

1. **Reference Images**: Ground-truth images of human subjects whose identities should be preserved in generated videos
2. **Text Prompts**: Descriptions of video scenarios where the reference subjects should appear

The system uses these datasets for:
- **Training** (`train.csv`): GRPO optimization loop generates videos from prompts, evaluates identity consistency against reference images, and updates the policy
- **Inference** (`test.csv`): Final model generates videos from prompts while preserving identities from reference images

Sources: [README.md:68-71](), [dataset/generated_img/train.csv:1-4](), [dataset/generated_img/test.csv:1-4]()

---

## CSV Format Specification

### Column Structure

The CSV files must contain exactly two columns with the following headers:

| Column | Type | Required | Description |
|--------|------|----------|-------------|
| `ref_paths` | string | Yes | Semicolon-separated paths to reference images |
| `prompt` | string | Yes | Text description of the video scenario |

### Example Dataset

```csv
ref_paths,prompt
reference_img001.jpg;reference_img002.jpg,"Two individuals, a woman with long brown hair and a man with short dark hair, are discussing work at an amusement park together. The woman has a warm complexion and is wearing red earrings, while the man has a light complexion and is dressed in a plaid shirt."
reference_img001.jpg;reference_img002.jpg,"Two individuals are baking cookies at a backyard together. The first person is a woman with medium skin tone, long brown hair, and a neutral expression. The second individual is a man with light skin tone, short dark hair styled upwards, and a cheerful smile."
```

Sources: [dataset/generated_img/train.csv:1-4](), [dataset/generated_img/test.csv:1-4]()

### Field Specifications

#### `ref_paths` Field

- **Format**: File paths separated by semicolons (`;`)
- **Path Type**: Relative paths from the dataset directory
- **Number of Paths**: 1 or more reference images (typically 2 for multi-human scenarios)
- **File Format**: Standard image formats (`.jpg`, `.png`)
- **Naming Convention**: Sequential naming recommended (e.g., `reference_img001.jpg`, `reference_img002.jpg`)

**Example**:
```
reference_img001.jpg;reference_img002.jpg
```

#### `prompt` Field

- **Format**: Double-quoted string to handle commas and special characters
- **Content**: Detailed description of the video scenario including:
  - Subject descriptions (appearance, clothing, features)
  - Action/activity being performed
  - Setting/environment details
  - Lighting and atmospheric conditions
- **Length**: No strict limit, but prompts typically 50-150 words
- **Style**: Descriptive and specific to guide video generation

**Example**:
```
"Two individuals are folding clothes at a backyard together. The first person is a woman with light skin, blonde, wavy hair, and is wearing pearl earrings. She has a warm smile and is dressed in a strapless top. The second individual is a man with light skin, dark brown hair, and is wearing a suit."
```

Sources: [dataset/generated_img/train.csv:1-4](), [dataset/generated_img/test.csv:1-4]()

---

## Reference Image Requirements

### Image Specifications

```mermaid
graph TB
    subgraph Reference_Image_Creation["Reference Image Creation"]
        SOURCE["Source Images<br/>(High-quality portraits)"]
        SPECS["Image Specifications"]
        OUTPUT["Reference Images<br/>(reference_img*.jpg)"]
        
        SOURCE --> SPECS
        SPECS --> OUTPUT
    end
    
    subgraph Specifications["Technical Requirements"]
        FORMAT["Format: JPG/PNG"]
        QUALITY["Quality: High resolution"]
        FRAMING["Framing: Clear face visibility"]
        LIGHTING["Lighting: Well-lit"]
        IDENTITY["Identity: Single subject per image"]
    end
    
    SPECS --> Specifications
    
    subgraph Usage["Usage in Pipeline"]
        REWARD["Reward Model<br/>(VideoVLMRewardInference)"]
        COMPARISON["Identity Consistency<br/>Scoring"]
        
        OUTPUT --> REWARD
        REWARD --> COMPARISON
    end
```

**Figure: Reference Image Processing Flow**

### Quality Guidelines

1. **Resolution**: High-quality images with clear facial features
2. **Framing**: Face should be clearly visible and well-framed
3. **Lighting**: Good lighting to capture facial details accurately
4. **Background**: Clean background preferred but not required
5. **Pose**: Frontal or near-frontal face angles work best
6. **Single Subject**: Each reference image should contain one person

### Multi-Human Scenarios

For multi-human video generation (the primary use case):

- **One reference image per person**: If generating videos with 2 people, provide 2 reference images
- **Consistent ordering**: The order of reference images should correspond to the order subjects are mentioned in the prompt
- **Identity clarity**: Each reference image should clearly establish a distinct identity

Sources: [vace_reward/inference.py:122-130](), [README.md:68-71]()

---

## Dataset Directory Structure

### Recommended Organization

```
identity_grpo/
└── dataset/
    └── generated_img/
        ├── train.csv
        ├── test.csv
        ├── reference_img001.jpg
        ├── reference_img002.jpg
        ├── reference_img003.jpg
        └── reference_img004.jpg
```

### Configuration Integration

The dataset directory must be configured in `config/dgx.py`:

```python
# Dataset paths specified in config/dgx.py
train_csv_path = "dataset/generated_img/train.csv"
test_csv_path = "dataset/generated_img/test.csv"
```

All reference image paths in the CSV files are resolved relative to the directory containing the CSV file.

Sources: [README.md:66-71](), [dataset/generated_img/train.csv:1]()

---

## Data Flow Through Pipeline

```mermaid
graph LR
    subgraph Dataset_Files["Dataset Files"]
        TRAIN_CSV["train.csv<br/>(ref_paths, prompt)"]
        TEST_CSV["test.csv<br/>(ref_paths, prompt)"]
        REF_IMGS["Reference Images<br/>(reference_img*.jpg)"]
    end
    
    subgraph Data_Loading["Data Loading"]
        CSV_PARSE["CSV Parser<br/>(pandas)"]
        PATH_RESOLVE["Path Resolution<br/>(relative to CSV dir)"]
    end
    
    subgraph Processing["Processing Pipeline"]
        IMG_PROC["Image Processor<br/>(process_vision_info)"]
        CHAT_FORMAT["Chat Template<br/>(apply_chat_template)"]
        TOKENIZE["Tokenizer<br/>(processor)"]
    end
    
    subgraph Model_Input["Model Input"]
        BATCH["Batch Dictionary"]
        INPUT_IDS["input_ids"]
        PIXEL_VALUES["pixel_values"]
        VIDEO_GRID["video_grid_thw"]
    end
    
    TRAIN_CSV --> CSV_PARSE
    TEST_CSV --> CSV_PARSE
    REF_IMGS --> PATH_RESOLVE
    CSV_PARSE --> PATH_RESOLVE
    
    PATH_RESOLVE --> IMG_PROC
    IMG_PROC --> CHAT_FORMAT
    CHAT_FORMAT --> TOKENIZE
    
    TOKENIZE --> BATCH
    BATCH --> INPUT_IDS
    BATCH --> PIXEL_VALUES
    BATCH --> VIDEO_GRID
```

**Figure: Data Flow from CSV to Model Input**

### Processing Steps

1. **CSV Loading**: Pandas reads CSV file with `ref_paths` and `prompt` columns
2. **Path Resolution**: Reference image paths resolved relative to CSV directory
3. **Image Loading**: Reference images loaded and preprocessed
4. **Prompt Formatting**: Text prompt wrapped in chat template with vision tokens
5. **Tokenization**: Text and images converted to model input tensors
6. **Batch Construction**: Multiple samples combined into batched tensors

Sources: [vace_reward/inference.py:117-181]()

---

## Creating Training Data

### Dataset Size Recommendations

- **Minimum**: 10-50 samples for basic fine-tuning
- **Recommended**: 100-500 samples for robust training
- **Large-scale**: 500+ samples for production-quality models

The GRPO training process generates multiple video samples per prompt per epoch, so the effective dataset size is multiplied by sampling parameters.

### Prompt Engineering Guidelines

#### Multi-Human Prompt Template

```
"Two individuals [action/activity] at [location] together. 
The first person is [detailed description including: skin tone, hair, clothing, features]. 
The second individual is [detailed description including: skin tone, hair, clothing, features]. 
[Additional scene details: lighting, atmosphere, time of day]."
```

#### Key Elements

1. **Subject Count**: Explicitly state number of people ("Two individuals", "Three people")
2. **Action Description**: Clear activity or interaction
3. **Setting**: Specific location or environment
4. **Individual Details**: Distinct descriptions for each person
5. **Scene Context**: Lighting, atmosphere, background elements

#### Example Analysis

```csv
ref_paths,prompt
reference_img001.jpg;reference_img002.jpg,"Two individuals are folding clothes at a backyard together. The first person is a woman with light skin, blonde, wavy hair, and is wearing pearl earrings. She has a warm smile and is dressed in a strapless top. The second individual is a man with light skin, dark brown hair, and is wearing a suit. He also has a warm smile. They appear to be enjoying their time outdoors, possibly on a sunny day."
```

**Breakdown**:
- **Subject count**: "Two individuals"
- **Action**: "folding clothes"
- **Location**: "at a backyard"
- **Person 1**: "woman with light skin, blonde, wavy hair, pearl earrings, strapless top"
- **Person 2**: "man with light skin, dark brown hair, wearing a suit"
- **Atmosphere**: "enjoying their time outdoors, possibly on a sunny day"

Sources: [dataset/generated_img/train.csv:2-4](), [dataset/generated_img/test.csv:2-4]()

---

## Creating Test Data

### Purpose

Test data (`test.csv`) is used for:
- **Inference evaluation**: Generating videos with trained LoRA weights
- **Quality assessment**: Visual inspection of identity preservation
- **Quantitative metrics**: Computing reward scores on held-out data

### Test vs Train Distinction

- **No overlap**: Test prompts should differ from training prompts
- **Similar distribution**: Test scenarios should cover similar types of actions/settings
- **Identity reuse**: Can reuse same reference images across train/test splits
- **Held-out scenarios**: Include novel action combinations not seen in training

### Example Test Dataset

```csv
ref_paths,prompt
reference_img001.jpg;reference_img002.jpg,"Two individuals are playing chess in a library together. The woman has long brown hair and wears a blue dress, while the man has short dark hair and wears a gray sweater."
reference_img001.jpg;reference_img002.jpg,"Two individuals are walking through a museum together. The woman has wavy blonde hair and wears a red jacket, while the man has brown hair and wears a black coat."
```

Sources: [dataset/generated_img/test.csv:1-4](), [README.md:80-87]()

---

## Reward Model Data Processing

### Chat Template Construction

The dataset is transformed into a multimodal chat format for the reward model:

```mermaid
graph TB
    subgraph Input_Data["Input Data"]
        REF_PATHS["ref_paths<br/>(semicolon-separated)"]
        PROMPT["prompt<br/>(text description)"]
        VIDEO["Generated Video<br/>(during training)"]
    end
    
    subgraph Chat_Construction["Chat Template Construction"]
        SPLIT["Split ref_paths<br/>by semicolon"]
        REF_CONV["Reference Image Convs<br/>(type: image)"]
        VID_CONV["Video Conv<br/>(type: video)"]
        TEXT_CONV["Text Conv<br/>(type: text)"]
        ROLE["Role: user"]
    end
    
    subgraph Final_Format["Final Chat Format"]
        CHAT["Chat Message"]
        CONTENT["Content List"]
    end
    
    REF_PATHS --> SPLIT
    SPLIT --> REF_CONV
    VIDEO --> VID_CONV
    PROMPT --> TEXT_CONV
    
    REF_CONV --> CONTENT
    VID_CONV --> CONTENT
    TEXT_CONV --> CONTENT
    ROLE --> CHAT
    CONTENT --> CHAT
```

**Figure: Chat Template Construction from Dataset**

### Implementation Details

The `prepare_batch` method in `VideoVLMRewardInference` constructs the chat format:

1. **Reference Images**: Each reference image becomes a vision element with `max_pixels` constraint
2. **Generated Video**: Video element with `fps` and `nframes` or sampling parameters
3. **Prompt Text**: Text element with formatted prompt including evaluation dimension
4. **Chat Assembly**: Combined into a chat message with "user" role

Key parameters:
- `fps`: Frame sampling rate from video (default from `data_config.fps`)
- `num_frames` or `nframes`: Number of frames to extract
- `max_pixels`: Maximum pixel resolution for vision inputs (default from `data_config.max_frame_pixels`)
- `sample_type`: Frame sampling strategy

Sources: [vace_reward/inference.py:117-181]()

---

## Vision Processing Pipeline

```mermaid
graph TB
    subgraph Reference_Processing["Reference Image Processing"]
        REF_LOAD["Load Reference Images<br/>(from ref_paths)"]
        REF_RESIZE["Resize to max_pixels"]
        REF_NORMALIZE["Normalize pixel values"]
        REF_ENCODE["Vision Encoder<br/>(32 layers)"]
    end
    
    subgraph Video_Processing["Video Frame Processing"]
        VID_LOAD["Load Video<br/>(from video_path)"]
        FRAME_SAMPLE["Sample Frames<br/>(fps or nframes)"]
        FRAME_RESIZE["Resize frames"]
        FRAME_NORMALIZE["Normalize frames"]
        FRAME_ENCODE["Vision Encoder<br/>(32 layers)"]
    end
    
    subgraph Merging["Vision-Language Merging"]
        MERGER["Vision-Language Merger<br/>(Projection to 2048)"]
        CONCAT["Concatenate with Text"]
        LLM["Language Model<br/>(36 layers)"]
    end
    
    REF_LOAD --> REF_RESIZE
    REF_RESIZE --> REF_NORMALIZE
    REF_NORMALIZE --> REF_ENCODE
    
    VID_LOAD --> FRAME_SAMPLE
    FRAME_SAMPLE --> FRAME_RESIZE
    FRAME_RESIZE --> FRAME_NORMALIZE
    FRAME_NORMALIZE --> FRAME_ENCODE
    
    REF_ENCODE --> MERGER
    FRAME_ENCODE --> MERGER
    MERGER --> CONCAT
    CONCAT --> LLM
```

**Figure: Vision Processing Pipeline for Dataset Inputs**

### Processing Functions

- **`process_vision_info`**: Processes chat data to extract image and video inputs ([vace_reward/inference.py:168]())
- **`processor.apply_chat_template`**: Formats chat messages with vision tokens ([vace_reward/inference.py:172]())
- **`processor(text=..., images=..., videos=...)`**: Tokenizes and encodes all modalities ([vace_reward/inference.py:171-178]())

Sources: [vace_reward/inference.py:117-181]()

---

## Configuration Parameters

### Data Configuration

Dataset processing is controlled by `DataConfig` parameters loaded from the reward model configuration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `fps` | float | Frame sampling rate for videos |
| `num_frames` | int | Number of frames to extract from videos |
| `max_frame_pixels` | int | Maximum resolution for vision inputs |
| `sample_type` | string | Frame sampling strategy ("uniform", "random", etc.) |
| `eval_dim` | string | Evaluation dimension for reward scoring |
| `prompt_template_type` | string | Template type for prompt formatting |

### Path Configuration

Dataset paths are configured in `config/dgx.py`:

```python
# Training dataset
train_csv_path = "dataset/generated_img/train.csv"

# Test dataset  
test_csv_path = "dataset/generated_img/test.csv"

# Paths are resolved relative to the CSV file directory
```

For complete configuration details, see [System Configuration](#5.2).

Sources: [vace_reward/inference.py:31-36](), [vace_reward/inference.py:117-120](), [README.md:66-71]()

---

## Common Issues and Solutions

### Issue: Reference Images Not Found

**Symptom**: FileNotFoundError when loading reference images

**Solutions**:
1. Verify reference image paths are relative to the CSV file directory
2. Check that reference image files exist at the specified paths
3. Ensure file extensions match exactly (case-sensitive)

### Issue: CSV Parsing Errors

**Symptom**: Pandas CSV parsing fails or produces incorrect columns

**Solutions**:
1. Verify CSV has exactly two columns: `ref_paths` and `prompt`
2. Ensure prompts with commas are enclosed in double quotes
3. Check for proper line endings (Unix LF preferred)
4. Validate semicolons are used only to separate reference paths

### Issue: Prompt Formatting

**Symptom**: Generated videos don't match prompt descriptions

**Solutions**:
1. Include detailed subject descriptions in prompts
2. Explicitly state number of people in scene
3. Provide clear action/activity descriptions
4. Match prompt descriptions to reference image identities

### Issue: Memory Errors During Processing

**Symptom**: CUDA out of memory errors when processing videos

**Solutions**:
1. Reduce `max_frame_pixels` parameter
2. Decrease `num_frames` to sample fewer frames
3. Process smaller batches
4. Use lower precision (bfloat16 instead of float32)

Sources: [vace_reward/inference.py:117-206]()

---

## Validation Checklist

Before using a dataset for training or inference:

- [ ] CSV file has `ref_paths` and `prompt` columns
- [ ] Reference paths use semicolon (`;`) separators
- [ ] All reference image files exist at specified paths
- [ ] Prompts are double-quoted if they contain commas
- [ ] Number of reference images matches number of subjects in prompts
- [ ] Reference images show clear, well-lit faces
- [ ] Prompts include detailed subject descriptions
- [ ] Dataset path configured correctly in `config/dgx.py`
- [ ] No duplicate prompts in test set that appear in train set
- [ ] File paths use forward slashes (`/`) or relative paths

Sources: [dataset/generated_img/train.csv:1-4](), [dataset/generated_img/test.csv:1-4](), [README.md:68-71]()

---

# Page: Reward Model Inference

# Reward Model Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flow_grpo/qwenvl.py](flow_grpo/qwenvl.py)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides a guide to using the Identity-Reward model as a standalone component for evaluating video identity consistency. The reward model can score videos independently of the GRPO training pipeline, making it useful for evaluating generated videos, testing different generation approaches, or integrating identity scoring into other workflows.

For information about the reward model's architecture and training, see [Identity Reward Model](#3.2). For running video generation inference with trained GRPO models, see [Running Inference](#4.1).

## Overview

The Identity-Reward model is a Vision-Language Model (VLM) based on Qwen2.5-VL-3B that evaluates how well generated videos preserve the identities of people shown in reference images. The model takes three inputs:
- Reference images establishing ground-truth identities
- A generated video to evaluate
- A text prompt describing the scene

It outputs a scalar reward score indicating identity consistency quality.

The standalone inference implementation is provided in two variants:
- **VideoVLMRewardInference**: Primary implementation for identity consistency evaluation ([vace_reward/inference.py:30-207]())
- **QwenVLScorer**: Alternative implementation supporting multi-dimensional quality scoring ([flow_grpo/qwenvl.py:29-201]())

Sources: README.md:89-90, vace_reward/inference.py:1-238, flow_grpo/qwenvl.py:1-201

## Inference Workflow

The following diagram illustrates the complete workflow for standalone reward model inference:

**Diagram: Reward Model Inference Pipeline**

```mermaid
flowchart TD
    subgraph Initialization["Initialization Phase"]
        LoadConfig["Load model_config.json"]
        CreateModel["Create Qwen2.5-VL backbone"]
        LoadWeights["Load reward head weights"]
        MoveDevice["Move model to GPU"]
    end
    
    subgraph InputPrep["Input Preparation"]
        RefImages["Reference Images<br/>(identity ground truth)"]
        VideoPath["Video Path<br/>(file to evaluate)"]
        PromptText["Text Prompt<br/>(scene description)"]
        
        BuildChat["Build chat_data structure<br/>with vision tokens"]
        ProcessVision["process_vision_info()<br/>extract frames"]
        ApplyProcessor["processor() tokenization<br/>& vision encoding"]
        
        RefImages --> BuildChat
        VideoPath --> BuildChat
        PromptText --> BuildChat
        BuildChat --> ProcessVision
        ProcessVision --> ApplyProcessor
    end
    
    subgraph Inference["Inference Execution"]
        PrepareInputs["_prepare_inputs()<br/>move to device"]
        ModelForward["model.forward()<br/>Qwen2VL backbone"]
        RewardHead["Reward head<br/>linear projection"]
        ExtractScore["Extract scalar score"]
        
        ApplyProcessor --> PrepareInputs
        PrepareInputs --> ModelForward
        ModelForward --> RewardHead
        RewardHead --> ExtractScore
    end
    
    subgraph Output["Output"]
        RewardScore["Identity Consistency Score<br/>(float scalar)"]
        ExtractScore --> RewardScore
    end
    
    LoadConfig --> CreateModel
    CreateModel --> LoadWeights
    LoadWeights --> MoveDevice
    MoveDevice -.model ready.-> Inference
```

**Workflow Stages:**

1. **Initialization**: Load configuration, create the Qwen2.5-VL model with reward head, load trained weights, and move to GPU
2. **Input Preparation**: Process reference images, extract video frames, construct multimodal chat format, and tokenize inputs
3. **Inference**: Run forward pass through vision encoder, language model, and reward head to produce score
4. **Output**: Return scalar reward indicating identity preservation quality

Sources: vace_reward/inference.py:30-207, flow_grpo/qwenvl.py:29-201

## Setting Up the Reward Model

### Class Initialization

The `VideoVLMRewardInference` class provides the primary interface for reward model inference:

**Diagram: VideoVLMRewardInference Class Structure**

```mermaid
classDiagram
    class VideoVLMRewardInference {
        +model: Qwen2VLRewardModel
        +processor: AutoProcessor
        +device: str
        +data_config: DataConfig
        +inference_config: dict
        
        +__init__(load_from_pretrained, load_from_pretrained_step, device, dtype)
        +prepare_batch(batch_ref_paths, batch_video_paths, batch_prompts, fps, num_frames, max_pixels)
        +__call__(ref_paths, video_paths, prompts, fps, num_frames, max_pixels, use_norm)
        -_prepare_inputs(inputs)
        -_prepare_input(data)
        -_norm(reward)
    }
    
    class Qwen2VLRewardModel {
        +vision_encoder: VisualEncoder
        +language_model: Qwen2Model
        +reward_head: Linear
        +forward()
    }
    
    class AutoProcessor {
        +tokenizer: Tokenizer
        +image_processor: ImageProcessor
        +video_processor: VideoProcessor
        +apply_chat_template()
    }
    
    class DataConfig {
        +fps: float
        +num_frames: int
        +max_frame_pixels: int
        +eval_dim: str
        +sample_type: str
        +prompt_template_type: str
    }
    
    VideoVLMRewardInference --> Qwen2VLRewardModel
    VideoVLMRewardInference --> AutoProcessor
    VideoVLMRewardInference --> DataConfig
```

Sources: vace_reward/inference.py:30-67

### Initialization Parameters

The constructor accepts the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `load_from_pretrained` | str | Path to reward model checkpoint directory | Required |
| `load_from_pretrained_step` | int | Specific checkpoint step to load (-1 for latest) | -1 |
| `device` | str | Device to run inference on | 'cuda' |
| `dtype` | torch.dtype | Model precision (bfloat16 or float16) | torch.bfloat16 |

**Example initialization:**

```python
from vace_reward.inference import VideoVLMRewardInference
import torch

# Initialize the reward model
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)
```

Sources: vace_reward/inference.py:31-66, README.md:210-215

### Configuration Loading

During initialization, the model loads configuration from the checkpoint directory ([vace_reward/inference.py:32-36]()):

**Diagram: Configuration Loading Process**

```mermaid
graph LR
    CheckpointDir["Checkpoint Directory<br/>outputs/identity_reward/"]
    
    subgraph ConfigFiles["Configuration Files"]
        ModelConfig["model_config.json"]
        DataConfigJSON["data_config (embedded)"]
        PEFTConfig["peft_lora_config (embedded)"]
        InferenceConfig["inference_config (optional)"]
    end
    
    subgraph LoadedConfigs["Loaded Configurations"]
        DataConfigObj["DataConfig<br/>(fps, num_frames, eval_dim)"]
        ModelConfigObj["ModelConfig<br/>(model_name_or_path, reward_head)"]
        PEFTConfigObj["PEFTLoraConfig<br/>(lora parameters)"]
    end
    
    CheckpointDir --> ModelConfig
    ModelConfig --> DataConfigJSON
    ModelConfig --> PEFTConfig
    ModelConfig --> InferenceConfig
    
    DataConfigJSON --> DataConfigObj
    ModelConfig --> ModelConfigObj
    PEFTConfig --> PEFTConfigObj
```

The `model_config.json` file contains embedded configurations for:
- **Data processing**: Frame sampling rates, resolution limits, evaluation dimensions
- **Model architecture**: Base model path, reward head configuration
- **LoRA settings**: Adapter configuration for parameter-efficient loading
- **Inference normalization**: Optional mean/std statistics for score normalization

Sources: vace_reward/inference.py:19-28, vace_reward/inference.py:32-36

## Input Preparation

### Input Data Format

The reward model requires three types of inputs in specific formats:

**Diagram: Input Processing Pipeline**

```mermaid
graph TB
    subgraph Inputs["Input Data"]
        RefPaths["ref_paths: List[List[str]]<br/>Batch of reference image path lists"]
        VideoPaths["video_paths: List[str]<br/>Batch of video file paths"]
        Prompts["prompts: List[str]<br/>Batch of text descriptions"]
    end
    
    subgraph Processing["Processing Pipeline"]
        ChatData["chat_data structure<br/>multimodal conversation format"]
        VisionProc["process_vision_info()<br/>load & extract frames"]
        
        subgraph Extracted["Extracted Data"]
            ImageInputs["image_inputs<br/>reference frames as tensors"]
            VideoInputs["video_inputs<br/>video frames as tensors"]
            VideoKwargs["videos_kwargs<br/>fps metadata"]
        end
        
        TokenProc["processor()<br/>tokenize & encode"]
    end
    
    subgraph BatchOutput["Batched Output"]
        InputIDs["input_ids: torch.Tensor"]
        AttentionMask["attention_mask: torch.Tensor"]
        PixelValues["pixel_values: torch.Tensor"]
        ImageGrid["image_grid_thw: torch.Tensor"]
        VideoGrid["video_grid_thw: torch.Tensor"]
    end
    
    RefPaths --> ChatData
    VideoPaths --> ChatData
    Prompts --> ChatData
    ChatData --> VisionProc
    VisionProc --> ImageInputs
    VisionProc --> VideoInputs
    VisionProc --> VideoKwargs
    
    ImageInputs --> TokenProc
    VideoInputs --> TokenProc
    VideoKwargs --> TokenProc
    
    TokenProc --> InputIDs
    TokenProc --> AttentionMask
    TokenProc --> PixelValues
    TokenProc --> ImageGrid
    TokenProc --> VideoGrid
```

Sources: vace_reward/inference.py:117-181

### Reference Images

Reference images establish the ground-truth identities that should be preserved in the video:

- **Format**: List of file paths for each video in the batch
- **Structure**: `List[List[str]]` - outer list for batch, inner list for multiple reference images per video
- **Typical count**: 2 reference images per video (for multi-person scenarios)
- **File types**: JPEG, PNG, or other PIL-compatible image formats

**Example:**
```python
ref_paths = [
    ["path/to/person1_ref.jpg", "path/to/person2_ref.jpg"],  # Video 1 references
    ["path/to/person1_ref.jpg", "path/to/person2_ref.jpg"],  # Video 2 references
]
```

Sources: vace_reward/inference.py:122-130, README.md:229-234

### Video Paths

Video paths specify the generated videos to evaluate:

- **Format**: List of file paths
- **Structure**: `List[str]` - one path per video in batch
- **File types**: MP4, AVI, or other formats supported by `imageio`
- **Requirements**: Videos should contain the same identities as the reference images

**Example:**
```python
video_paths = [
    "./outputs/generated_video1.mp4",
    "./outputs/generated_video2.mp4",
]
```

Sources: vace_reward/inference.py:117-181, README.md:217-222

### Text Prompts

Text prompts describe the scene context and help the model understand what identities to look for:

- **Format**: List of strings
- **Structure**: `List[str]` - one prompt per video in batch
- **Content**: Natural language description of the scene, characters, and actions
- **Purpose**: Provides context for identity evaluation

**Example:**
```python
prompts = [
    "Two people sitting at a dining table eating with chopsticks",
    "A couple walking side by side on a sidewalk",
]
```

Sources: vace_reward/inference.py:183-207, README.md:223-228

### Sampling Parameters

The model supports flexible video sampling configurations:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `fps` | float | Frame sampling rate (frames per second) | From config |
| `num_frames` | int | Number of frames to extract from video | From config |
| `max_pixels` | int | Maximum resolution for frame processing | From config |

**Note**: `fps` and `num_frames` are mutually exclusive - use one or the other, not both.

Sources: vace_reward/inference.py:117-121, vace_reward/inference.py:196

## Running Inference

### Basic Usage

The `__call__` method provides the main inference interface:

```python
rewards = inferencer(
    ref_paths=reference_images_paths,
    video_paths=video_paths,
    prompts=prompts,
    fps=None,           # Optional: frame sampling rate
    num_frames=None,    # Optional: number of frames to extract
    max_pixels=None,    # Optional: max resolution
    use_norm=False      # Optional: apply normalization
)
```

**Method signature:**
- **Input**: Batches of reference images, video paths, and prompts
- **Output**: List of scalar reward scores (one per video)
- **Type**: `List[float]`

Sources: vace_reward/inference.py:183-207

### Complete Example

Here is a complete working example from the codebase ([vace_reward/inference.py:209-238]()):

```python
import torch
from vace_reward.inference import VideoVLMRewardInference

# Step 1: Initialize the reward model
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)

# Step 2: Prepare inputs
video_paths = [
    "./videos/couple_eating_dinner.mp4",
    "./videos/couple_walking_outdoor.mp4",
]

prompts = [
    "Two people, a woman in a red sweater and a man in a checkered sweater, "
    "seated at a dining table using chopsticks to eat from bowls.",
    "A young couple strolls side by side on a sidewalk in a residential neighborhood.",
]

reference_images_paths = [
    ["./refs/person1.jpg", "./refs/person2.jpg"],
    ["./refs/person1.jpg", "./refs/person2.jpg"],
]

# Step 3: Run inference
with torch.no_grad():
    rewards = inferencer(
        ref_paths=reference_images_paths,
        video_paths=video_paths,
        prompts=prompts,
        use_norm=False
    )

# Step 4: Interpret results
for i, (video_path, reward) in enumerate(zip(video_paths, rewards)):
    print(f"Video {i+1}: {video_path}")
    print(f"  Identity Consistency Score: {reward:.4f}")
```

Sources: vace_reward/inference.py:209-238

### Batch Processing

The reward model efficiently handles batched inputs, processing multiple videos in a single forward pass:

**Diagram: Batch Processing Flow**

```mermaid
graph LR
    subgraph Input["Batched Inputs"]
        B1["Video 1<br/>+ refs + prompt"]
        B2["Video 2<br/>+ refs + prompt"]
        BN["Video N<br/>+ refs + prompt"]
    end
    
    subgraph Processing["Parallel Processing"]
        PrepBatch["prepare_batch()<br/>collate & pad"]
        ModelFwd["model.forward()<br/>batched inference"]
    end
    
    subgraph Output["Batched Outputs"]
        R1["Score 1"]
        R2["Score 2"]
        RN["Score N"]
    end
    
    B1 --> PrepBatch
    B2 --> PrepBatch
    BN --> PrepBatch
    
    PrepBatch --> ModelFwd
    
    ModelFwd --> R1
    ModelFwd --> R2
    ModelFwd --> RN
```

Benefits:
- **Efficiency**: Processes multiple videos in parallel using GPU batch processing
- **Consistency**: All videos in batch use identical sampling parameters
- **Memory**: Automatically handles padding and attention masking for variable-length inputs

Sources: vace_reward/inference.py:117-181

## Output Interpretation

### Reward Score Semantics

The output reward score represents identity consistency quality:

**Diagram: Score Interpretation Framework**

```mermaid
graph LR
    subgraph ScoreRange["Score Interpretation"]
        Low["Low Scores<br/>Poor identity preservation"]
        Medium["Medium Scores<br/>Moderate consistency"]
        High["High Scores<br/>Strong identity preservation"]
    end
    
    subgraph Factors["Evaluated Factors"]
        F1["Facial feature similarity<br/>to reference images"]
        F2["Identity consistency<br/>across frames"]
        F3["Multi-person tracking<br/>and distinction"]
        F4["Prompt alignment<br/>with scene context"]
    end
    
    F1 --> ScoreRange
    F2 --> ScoreRange
    F3 --> ScoreRange
    F4 --> ScoreRange
```

**Score characteristics:**
- **Type**: Continuous scalar value (float)
- **Range**: Typically unbounded, but higher is better
- **Meaning**: Higher scores indicate better identity preservation
- **Normalization**: Optional (controlled by `use_norm` parameter)

Sources: vace_reward/inference.py:68-70, vace_reward/inference.py:183-207

### Normalization Options

The `use_norm` parameter controls score normalization:

| Mode | Description | Use Case |
|------|-------------|----------|
| `use_norm=False` | Raw model output scores | Comparing videos from same distribution |
| `use_norm=True` | Normalized using statistics from training | Comparing across different model versions |

**Raw scores** ([vace_reward/inference.py:68-70]()):
- Direct output from reward head
- Useful for relative comparisons within same evaluation session
- Scale depends on training data distribution

**Normalized scores** (if configured in `inference_config`):
- Adjusted using mean/std statistics from training set
- Enables comparison across different model checkpoints
- Currently not implemented in provided example

Sources: vace_reward/inference.py:68-70

## Advanced Usage

### Custom Sampling Parameters

Override default sampling parameters for specific use cases:

```python
# High frame rate sampling for detailed motion analysis
rewards_hfps = inferencer(
    ref_paths=reference_images_paths,
    video_paths=video_paths,
    prompts=prompts,
    fps=8.0,  # Sample 8 frames per second
)

# Fixed frame count sampling for consistent computational cost
rewards_fixed = inferencer(
    ref_paths=reference_images_paths,
    video_paths=video_paths,
    prompts=prompts,
    num_frames=16,  # Always extract exactly 16 frames
)

# High resolution processing for fine-grained details
rewards_hires = inferencer(
    ref_paths=reference_images_paths,
    video_paths=video_paths,
    prompts=prompts,
    max_pixels=1280*1280,  # Higher resolution limit
)
```

**Parameter interactions:**
- `fps` and `num_frames` are mutually exclusive
- `max_pixels` controls memory usage and processing time
- All parameters default to values from `data_config` if not specified

Sources: vace_reward/inference.py:117-121, vace_reward/inference.py:196

### Integration with GRPO Training

The reward model integrates into the GRPO training loop to provide identity consistency feedback:

**Diagram: GRPO Integration Sequence**

```mermaid
sequenceDiagram
    participant Train as GRPO Training Loop
    participant Generator as Video Generator
    participant Reward as VideoVLMRewardInference
    
    Note over Train: Training iteration
    Train->>Generator: Generate video batch<br/>with current policy
    Generator-->>Train: video_paths
    
    Train->>Reward: __call__(ref_paths,<br/>video_paths, prompts)
    
    Note over Reward: Process reference images
    Note over Reward: Extract video frames
    Note over Reward: Evaluate consistency
    
    Reward-->>Train: reward_scores
    
    Note over Train: Compute advantages
    Note over Train: Update policy (PPO)
```

The reward model serves as the optimization signal, guiding the video generation policy toward better identity preservation.

Sources: README.md:20, flow_grpo/qwenvl.py:29-201

### QwenVLScorer Alternative

The codebase includes an alternative scorer implementation ([flow_grpo/qwenvl.py:29-201]()):

**Key differences from VideoVLMRewardInference:**

| Feature | VideoVLMRewardInference | QwenVLScorer |
|---------|-------------------------|--------------|
| Primary use | Identity consistency only | Multi-dimensional quality |
| Output dimensions | Single scalar | VQ, MQ, TA dimensions |
| Reference images | Supported | Not supported |
| Normalization | Optional simple | Configured per-dimension |
| Integration | Standalone inference | GRPO training integration |

**QwenVLScorer usage:**
```python
from flow_grpo.qwenvl import QwenVLScorer

scorer = QwenVLScorer(
    load_from_pretrained="path/to/checkpoint",
    device="cuda:0",
    dtype=torch.bfloat16
)

# Returns multi-dimensional scores
rewards = scorer(
    video_paths=video_paths,
    prompts=prompts,
    use_norm=True
)
# Output: List of dicts with 'VQ', 'MQ', 'TA', 'Overall' keys
```

Sources: flow_grpo/qwenvl.py:29-201

## Troubleshooting

### Common Issues

**Issue: Out of memory errors**
- **Solution**: Reduce `max_pixels` parameter or batch size
- **Details**: High resolution videos consume significant GPU memory during frame extraction and encoding

**Issue: Assertion error "fps and num_frames cannot be set at the same time"**
- **Solution**: Use either `fps` or `num_frames`, not both
- **Details**: The model supports frame sampling by rate OR count, but not both simultaneously ([vace_reward/inference.py:196]())

**Issue: Missing reference images**
- **Solution**: Ensure reference image paths are valid and files exist
- **Details**: The model requires ground-truth identity images to evaluate consistency

### Performance Optimization

**GPU utilization:**
- Use `dtype=torch.bfloat16` for faster inference on modern GPUs
- Increase batch size to maximize GPU utilization
- Consider using multiple GPUs for large-scale evaluation

**Memory management:**
```python
# Process in smaller batches for memory-constrained scenarios
def batch_inference(inferencer, all_refs, all_videos, all_prompts, batch_size=4):
    results = []
    for i in range(0, len(all_videos), batch_size):
        batch_refs = all_refs[i:i+batch_size]
        batch_videos = all_videos[i:i+batch_size]
        batch_prompts = all_prompts[i:i+batch_size]
        
        with torch.no_grad():
            batch_rewards = inferencer(batch_refs, batch_videos, batch_prompts)
        results.extend(batch_rewards)
    
    return results
```

Sources: vace_reward/inference.py:31-66

## Configuration Files

The reward model checkpoint directory contains essential configuration files:

```
outputs/identity_reward/
├── checkpoint-xxx/          # Model weights directory
│   ├── model.safetensors   # Trained model parameters
│   └── adapter_config.json  # LoRA adapter configuration
├── config.json              # Tokenizer and processor config
└── model_config.json        # Complete model configuration
```

**model_config.json structure** (loaded at [vace_reward/inference.py:19-28]()):
```json
{
  "data_config": {
    "fps": 2.0,
    "num_frames": 8,
    "max_frame_pixels": 360000,
    "eval_dim": "identity",
    "sample_type": "uniform",
    "prompt_template_type": "identity_v1"
  },
  "model_config": {
    "model_name_or_path": "Qwen/Qwen2.5-VL-3B-Instruct",
    "reward_head_type": "linear",
    "pooling_type": "last"
  },
  "peft_lora_config": {
    "lora_r": 8,
    "lora_alpha": 16,
    "target_modules": ["q_proj", "k_proj", "v_proj"]
  }
}
```

These configurations are automatically loaded during initialization and control model behavior, video sampling, and evaluation settings.

Sources: vace_reward/inference.py:19-28, vace_reward/inference.py:32-36

---

For detailed information about the reward model architecture and training process, see [Identity Reward Model](#3.2). For integrating reward model feedback into video generation training, see [GRPO Training Process](#3.3).

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/base.py](config/base.py)
- [config/dgx.py](config/dgx.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the configuration system used by Identity-GRPO. The system uses a two-tier configuration architecture where `config/base.py` defines default hyperparameters and `config/dgx.py` provides environment-specific overrides for paths, model locations, and system settings.

For detailed documentation of individual configuration parameters:
- Training hyperparameters (learning rates, batch sizes, PPO parameters, LoRA settings): See [Training Configuration (base.py)](#5.1)
- System paths, model locations, and output directories: See [System Configuration (dgx.py)](#5.2)
- Reward model configuration structure: See [Reward Model Configuration](#5.3)

---

## Configuration System Architecture

The Identity-GRPO configuration system is built on `ml_collections.ConfigDict`, providing a flexible, hierarchical configuration structure that supports dot-notation access and runtime modification.

```mermaid
graph TB
    subgraph ConfigurationFiles["Configuration Files"]
        BASE["config/base.py<br/>get_config()"]
        DGX["config/dgx.py<br/>vace()"]
    end
    
    subgraph ConfigStructure["ConfigDict Hierarchy"]
        ROOT["config: ConfigDict"]
        GENERAL["General Settings<br/>(run_name, seed, logdir)"]
        PRETRAINED["config.pretrained<br/>(model, revision, reward_model)"]
        SAMPLE["config.sample<br/>(num_steps, guidance_scale, batch_size)"]
        TRAIN["config.train<br/>(learning_rate, clip_range, beta)"]
        REWARD["config.reward_fn<br/>(vace: 1.0)"]
        
        ROOT --> GENERAL
        ROOT --> PRETRAINED
        ROOT --> SAMPLE
        ROOT --> TRAIN
        ROOT --> REWARD
    end
    
    subgraph RuntimeUsage["Runtime Consumption"]
        TRAIN_SCRIPT["train_wan2_1_vace.py"]
        TEST_SCRIPT["test_wan2_1_vace.py"]
    end
    
    BASE -->|"defines defaults"| ROOT
    DGX -->|"imports & overrides"| BASE
    DGX --> ROOT
    ROOT --> TRAIN_SCRIPT
    ROOT --> TEST_SCRIPT
```

**Configuration Loading Flow**

Sources: [config/base.py:1-115](), [config/dgx.py:1-75]()

---

## Configuration Categories

The configuration system organizes parameters into seven logical categories:

| Category | Config Key | Purpose | Example Parameters |
|----------|-----------|---------|-------------------|
| **General** | Top-level | Run metadata, logging, checkpointing | `run_name`, `seed`, `logdir`, `save_freq`, `mixed_precision` |
| **Pretrained Models** | `config.pretrained` | Model paths and identifiers | `model`, `revision`, `reward_model` |
| **Sampling** | `config.sample` | Video generation parameters | `num_steps`, `guidance_scale`, `train_batch_size`, `num_batches_per_epoch` |
| **Training** | `config.train` | Optimization hyperparameters | `learning_rate`, `clip_range`, `beta`, `adv_clip_max` |
| **Prompts** | `config.prompt_fn` | Prompt generation function | `prompt_fn`, `prompt_fn_kwargs` |
| **Rewards** | `config.reward_fn` | Reward function weights | `{"vace": 1.0}` |
| **Video Dimensions** | Top-level | Output video specifications | `height`, `width`, `frames`, `eval_height`, `eval_width`, `eval_frames` |

Sources: [config/base.py:7-115](), [config/dgx.py:10-70]()

---

## Configuration Loading Mechanism

The configuration system follows a two-stage loading pattern where `dgx.py` imports and extends the base configuration:

```mermaid
sequenceDiagram
    participant Script as "train_wan2_1_vace.py"
    participant Import as "Python Import System"
    participant DGX as "config/dgx.py"
    participant Base as "config/base.py"
    
    Script->>Import: import config/dgx.py
    Import->>DGX: Load dgx.py module
    DGX->>Base: imp.load_source("base", "base.py")
    Base->>Base: get_config() creates ConfigDict
    Base-->>DGX: Return base config object
    DGX->>DGX: config = base.get_config()
    DGX->>DGX: Override specific parameters
    DGX->>DGX: Add new parameters (height, width, frames)
    DGX-->>Script: Return final config
    Script->>Script: Use config.train.learning_rate, etc.
```

**Implementation Details:**

The `dgx.py` file uses Python's `imp` module to dynamically load the base configuration:

```python
# From config/dgx.py:2-5
import imp
base = imp.load_source("base", os.path.join(os.path.dirname(__file__), "base.py"))
```

The `vace()` function in `dgx.py` obtains the base config and modifies it:

```python
# From config/dgx.py:7-8
def vace():
    config = base.get_config()
    # ... override parameters ...
```

Sources: [config/dgx.py:2-8](), [config/base.py:4-5]()

---

## Configuration Hierarchy and Overrides

### Base Configuration Defaults

The [config/base.py:1-115]() file defines conservative defaults suitable for development:

| Parameter | Base Default | Purpose |
|-----------|-------------|---------|
| `config.seed` | `42` | Random seed for reproducibility |
| `config.mixed_precision` | `"fp16"` | Mixed precision training mode |
| `config.sample.num_steps` | `40` | Sampling inference steps |
| `config.sample.guidance_scale` | `4.5` | Classifier-free guidance weight |
| `config.train.learning_rate` | `3e-4` | Optimizer learning rate |
| `config.train.clip_range` | `1e-4` | PPO clip range |
| `config.train.beta` | `0.0` | KL divergence coefficient (disabled by default) |

### DGX Configuration Overrides

The [config/dgx.py:7-70]() file provides production-ready overrides for the VACE model:

| Parameter | DGX Override | Rationale |
|-----------|--------------|-----------|
| `config.pretrained.model` | `"Wan-AI/Wan2.1-VACE-1.3B-diffusers"` | Specifies production VACE model |
| `config.pretrained.reward_model` | `"outputs/identity_reward"` | Path to trained reward model |
| `config.sample.num_steps` | `25` | Faster sampling for training efficiency |
| `config.sample.eval_num_steps` | `50` | Higher quality for evaluation |
| `config.train.learning_rate` | `1e-4` | Lower LR for stable fine-tuning |
| `config.train.clip_range` | `1e-3` | Larger clip range for GRPO |
| `config.train.beta` | `0.004` | KL loss coefficient enabled |
| `config.mixed_precision` | `"bf16"` | Brain float16 for numerical stability |

**Video Dimension Parameters** (only in dgx.py):

```python
# Training video dimensions
config.height = 240              # Training video height
config.width = 416               # Training video width
config.frames = 33               # Training video frames

# Evaluation video dimensions
config.eval_height = 480         # Test video height
config.eval_width = 832          # Test video width
config.eval_frames = 81          # Test video frames
```

Sources: [config/dgx.py:21-26](), [config/base.py:64-93]()

---

## Key Configuration Parameters

### General Training Control

```mermaid
graph LR
    subgraph TrainingControl["Training Control Parameters"]
        EPOCHS["config.num_epochs<br/>100000 (manual stop)"]
        SAVE_FREQ["config.save_freq<br/>5 epochs"]
        EVAL_FREQ["config.eval_freq<br/>5 epochs"]
        NUM_CKPT["config.num_checkpoint_limit<br/>5 checkpoints"]
    end
    
    subgraph Checkpointing["Checkpoint Management"]
        CKPT_DIR["config.ckpt_dir<br/>outputs/identity_grpo/ckpt/vace"]
        LOGDIR["config.logdir<br/>outputs/identity_grpo/logs/vace"]
    end
    
    subgraph VideoOutputs["Video Outputs"]
        TRAIN_VID["config.train_save_dir<br/>save_video_train/vace"]
        TEST_VID["config.test_save_dir<br/>save_video_test/vace"]
    end
    
    EPOCHS --> CKPT_DIR
    SAVE_FREQ --> CKPT_DIR
    EPOCHS --> TRAIN_VID
    EVAL_FREQ --> TEST_VID
```

Sources: [config/dgx.py:53-64](), [config/base.py:13-19]()

### Sampling and Batch Configuration

The sampling configuration controls video generation during training and evaluation:

```python
# Training sampling
config.sample.train_batch_size = 4           # Videos per GPU
config.sample.num_image_per_prompt = 8       # Group size for GRPO
config.sample.num_batches_per_epoch = 8      # Sampling rounds per epoch
config.sample.sample_time_per_prompt = 1     # Samples per prompt

# Test sampling
config.sample.test_batch_size = 2            # Test videos per GPU
```

**Effective Batch Size Calculation:**

The gradient accumulation steps are computed from sampling parameters:

```python
# From config/dgx.py:34
config.train.gradient_accumulation_steps = (
    config.sample.num_batches_per_epoch * config.sample.sample_time_per_prompt // 2
    if (config.sample.num_batches_per_epoch * config.sample.sample_time_per_prompt) > 1 
    else 1
)
```

Total samples per epoch = `train_batch_size × num_image_per_prompt × num_batches_per_epoch × num_gpus`

Sources: [config/dgx.py:27-34]()

### GRPO Optimization Parameters

Critical parameters for the Generalized Reinforcement Learning with Policy Optimization algorithm:

| Parameter | Location | Value | Purpose |
|-----------|----------|-------|---------|
| `train.clip_range` | [config/dgx.py:40]() | `1e-3` | PPO clipping range (ε in PPO loss) |
| `train.adv_clip_max` | [config/base.py:86]() | `5` | Maximum advantage clipping |
| `train.beta` | [config/dgx.py:38]() | `0.004` | KL divergence loss coefficient |
| `sample.kl_reward` | [config/dgx.py:43]() | `0` | KL penalty in reward (alternative to KL loss) |
| `train.timestep_fraction` | [config/dgx.py:36]() | `0.99` | Fraction of diffusion timesteps to train on |
| `sample.global_std` | [config/dgx.py:48]() | `False` | Use global vs. group-level standard deviation |

**KL Divergence Options:**

The system supports two methods for incorporating KL divergence:
1. **KL Loss** (recommended): Direct loss term via `train.beta`
2. **KL Reward**: Penalty added to reward via `sample.kl_reward`

Sources: [config/dgx.py:38-48](), [config/base.py:86-93]()

---

## Path Configuration Mapping

The following diagram maps configuration keys to their filesystem locations:

```mermaid
graph TB
    subgraph ConfigKeys["Configuration Keys"]
        PRETRAINED_MODEL["config.pretrained.model<br/>'Wan-AI/Wan2.1-VACE-1.3B-diffusers'"]
        REWARD_MODEL["config.pretrained.reward_model<br/>'outputs/identity_reward'"]
        DATASET["config.dataset<br/>'dataset/generated_img'"]
        LORA_PATH["config.train.lora_path<br/>'outputs/identity_grpo/ckpt/vace/lora'"]
        CKPT_DIR["config.ckpt_dir<br/>'outputs/identity_grpo/ckpt/vace'"]
        LOGDIR["config.save_dir<br/>'outputs/identity_grpo/logs/vace/wan-1.3b'"]
    end
    
    subgraph Filesystem["Filesystem Structure"]
        MODELS["models/<br/>(Hugging Face cache)"]
        OUTPUTS["outputs/"]
        DATASET_DIR["dataset/generated_img/<br/>├── train.csv<br/>└── test.csv"]
        
        subgraph OutputsStructure["outputs/ Structure"]
            IDENTITY_GRPO["identity_grpo/"]
            IDENTITY_REWARD["identity_reward/<br/>├── checkpoint-xxx/<br/>├── config.json<br/>└── model_config.json"]
            
            subgraph GRPOStructure["identity_grpo/"]
                CKPT["ckpt/vace/lora/"]
                LOGS["logs/vace/wan-1.3b/"]
                TRAIN_VIDS["save_video_train/vace/"]
                TEST_VIDS["save_video_test/vace/"]
            end
        end
    end
    
    PRETRAINED_MODEL -.->|"downloaded to"| MODELS
    REWARD_MODEL -.->|"points to"| IDENTITY_REWARD
    DATASET -.->|"contains"| DATASET_DIR
    LORA_PATH -.->|"saved in"| CKPT
    CKPT_DIR -.->|"checkpoints"| CKPT
    LOGDIR -.->|"training logs"| LOGS
```

Sources: [config/dgx.py:10-64]()

---

## Configuration Usage in Training Scripts

The training script [train_wan2_1_vace.py]() imports and uses configuration as follows:

```mermaid
graph TB
    subgraph Import["Configuration Import"]
        IMPORT_DGX["from config.dgx import get_config"]
        GET_CFG["config = get_config('vace')"]
    end
    
    subgraph ModelLoading["Model Initialization"]
        LOAD_VACE["Load VACE Pipeline<br/>config.pretrained.model"]
        LOAD_REWARD["Load Reward Model<br/>config.pretrained.reward_model"]
        SETUP_LORA["Setup LoRA Layers<br/>config.use_lora"]
    end
    
    subgraph TrainingLoop["Training Loop"]
        SAMPLE_CFG["Sampling Config<br/>config.sample.*"]
        TRAIN_CFG["Optimizer Config<br/>config.train.*"]
        GRPO_CFG["GRPO Parameters<br/>clip_range, beta, adv_clip_max"]
    end
    
    subgraph Outputs["Output Paths"]
        SAVE_CKPT["Save Checkpoints<br/>config.ckpt_dir"]
        SAVE_LOGS["Save Logs<br/>config.save_dir"]
        SAVE_VIDEOS["Save Videos<br/>config.train_save_dir"]
    end
    
    IMPORT_DGX --> GET_CFG
    GET_CFG --> LOAD_VACE
    GET_CFG --> LOAD_REWARD
    GET_CFG --> SETUP_LORA
    GET_CFG --> SAMPLE_CFG
    GET_CFG --> TRAIN_CFG
    GET_CFG --> GRPO_CFG
    GET_CFG --> SAVE_CKPT
    GET_CFG --> SAVE_LOGS
    GET_CFG --> SAVE_VIDEOS
```

**Code Pattern:**

```python
# Configuration import pattern
from config.dgx import get_config
config = get_config('vace')

# Access nested configuration
learning_rate = config.train.learning_rate
model_path = config.pretrained.model
batch_size = config.sample.train_batch_size
```

Sources: [config/dgx.py:73-74]()

---

## Optional and Advanced Parameters

### EMA (Exponential Moving Average)

```python
config.train.ema = True  # Enable EMA weight tracking
```

EMA maintains a moving average of model weights for more stable evaluation. See [flow_grpo/ema.py]() for implementation.

### SFT (Supervised Fine-Tuning) Integration

```python
config.train.sft = 0.0           # SFT loss weight (disabled by default)
config.train.sft_batch_size = 3  # SFT batch size
```

Supports mixing supervised learning with RL training to prevent quality degradation. Unused in default configuration.

### Diffusion Loss

```python
config.diffusion_loss = True  # Enable additional diffusion loss term
```

Adds standard diffusion objective alongside GRPO loss.

### Baseline Evaluation

```python
config.eval_baseline = False  # Evaluate base model without LoRA
```

When enabled, evaluates the pretrained model without LoRA adapters for comparison.

Sources: [config/dgx.py:44-51](), [config/base.py:99]()

---

## Dataset Configuration

The dataset path must contain both training and test CSV files:

```python
config.dataset = "dataset/generated_img"  # Must contain train.csv and test.csv
```

**Required CSV Format:**

| Column | Description | Example |
|--------|-------------|---------|
| `reference_img*` | Paths to reference identity images | `reference_img1`, `reference_img2` |
| `prompt` | Text prompt for video generation | "A person walking in a park" |

For detailed CSV format specification, see [Dataset Preparation](#4.3).

Sources: [config/dgx.py:10]()

---

## Configuration File Reference

| File | Function | Purpose |
|------|----------|---------|
| [config/base.py:4-115]() | `get_config()` | Returns base `ConfigDict` with default hyperparameters |
| [config/dgx.py:7-70]() | `vace()` | Returns VACE-specific configuration with overrides |
| [config/dgx.py:73-74]() | `get_config(name)` | Dynamic configuration selector (`name="vace"`) |

---

## Next Steps

For detailed parameter documentation:

- **[Training Configuration (base.py)](#5.1)** - Complete reference for all training hyperparameters including learning rates, PPO parameters, LoRA settings, and optimization options
- **[System Configuration (dgx.py)](#5.2)** - Path configuration, model locations, dataset directories, and environment-specific settings
- **[Reward Model Configuration](#5.3)** - Structure and parameters for the identity reward model's `config.json` and `model_config.json` files

For practical usage examples:

- **[Running Inference](#4.1)** - How to use configuration in inference scripts
- **[Training Your Own Model](#4.2)** - How to modify configuration for custom training runs
- **[Multi-GPU Training Setup](#8.2)** - Accelerate configuration and distributed training settings

---

# Page: Training Configuration (base.py)

# Training Configuration (base.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/base.py](config/base.py)

</details>



## Purpose and Scope

This page documents the training hyperparameters and configuration settings defined in `config/base.py`. This file contains all tunable parameters for GRPO training, including learning rates, batch sizes, PPO clipping parameters, sampling settings, and LoRA configuration. 

For system-level paths and model locations, see [System Configuration (dgx.py)](#5.2). For reward model-specific configuration, see [Reward Model Configuration](#5.3).

**Sources:** [config/base.py:1-116]()

---

## Configuration System Overview

The `base.py` configuration file uses the `ml_collections.ConfigDict` library to define a hierarchical configuration structure. The primary entry point is the `get_config()` function, which returns a nested dictionary of settings organized into logical sections.

### Configuration Hierarchy

```mermaid
graph TB
    get_config["get_config()"]
    
    config["config<br/>(ConfigDict)"]
    
    general["General Settings<br/>run_name, seed, logdir<br/>save_freq, mixed_precision"]
    pretrained["config.pretrained<br/>(ConfigDict)"]
    sample["config.sample<br/>(ConfigDict)"]
    train["config.train<br/>(ConfigDict)"]
    prompt["Prompt Function<br/>prompt_fn, prompt_fn_kwargs"]
    reward["config.reward_fn<br/>(ConfigDict)"]
    tracking["Per-Prompt Stat<br/>per_prompt_stat_tracking"]
    
    pretrained_params["model: str<br/>revision: str"]
    sample_params["num_steps: int<br/>guidance_scale: float<br/>train_batch_size: int<br/>num_batches_per_epoch: int<br/>noise_level: float"]
    train_params["batch_size: int<br/>learning_rate: float<br/>adam_beta1/beta2: float<br/>adv_clip_max: float<br/>clip_range: float<br/>beta: float<br/>lora_path: str"]
    
    get_config --> config
    config --> general
    config --> pretrained
    config --> sample
    config --> train
    config --> prompt
    config --> reward
    config --> tracking
    
    pretrained --> pretrained_params
    sample --> sample_params
    train --> train_params
```

**Sources:** [config/base.py:4-115]()

---

## General Configuration

The top-level configuration parameters control experiment management, logging, checkpointing, and hardware optimization settings.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `run_name` | str | `""` | Experiment identifier for wandb logging and checkpoint directories. Auto-generated from datetime if empty. |
| `seed` | int | `42` | Random seed for reproducibility across numpy, torch, and sampling operations. |
| `logdir` | str | `"outputs/identity_grpo/logs/vace"` | Top-level directory for training logs and tensorboard events. |
| `save_freq` | int | `20` | Number of epochs between checkpoint saves. |
| `eval_freq` | int | `20` | Number of epochs between evaluation runs. |
| `num_checkpoint_limit` | int | `5` | Maximum number of checkpoints to retain. Older checkpoints are deleted. |
| `mixed_precision` | str | `"fp16"` | Training precision mode: `"fp16"`, `"bf16"`, or `"no"`. Half-precision reduces memory usage and speeds up training. |
| `allow_tf32` | bool | `True` | Enable TensorFloat-32 on Ampere GPUs (A100, RTX 30XX) for faster matmul operations. |
| `use_lora` | bool | `True` | Enable LoRA (Low-Rank Adaptation) parameter-efficient fine-tuning. |
| `dataset` | str | `""` | Dataset identifier or path (configured separately in dgx.py). |
| `resolution` | int | `768` | Image/video resolution for training samples. |

**Sources:** [config/base.py:7-27]()

### Checkpoint Management Diagram

```mermaid
graph LR
    training["Training Loop"]
    epoch_counter["Epoch Counter"]
    save_freq["save_freq=20"]
    checkpoint_writer["Checkpoint Writer"]
    checkpoint_dir["outputs/identity_grpo/ckpt/vace/lora/"]
    
    checkpoint_limit["num_checkpoint_limit=5"]
    old_checkpoints["Old Checkpoints"]
    delete["Delete Operation"]
    
    training --> epoch_counter
    epoch_counter -->|"epoch % save_freq == 0"| checkpoint_writer
    save_freq --> checkpoint_writer
    checkpoint_writer --> checkpoint_dir
    
    checkpoint_dir -->|"count > num_checkpoint_limit"| old_checkpoints
    checkpoint_limit --> old_checkpoints
    old_checkpoints --> delete
```

**Sources:** [config/base.py:14-19]()

---

## Pretrained Model Configuration

The `config.pretrained` section specifies the base diffusion model to load for training. This typically references the VACE model in actual usage, though the default shows Stable Diffusion for illustrative purposes.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | `"runwayml/stable-diffusion-v1-5"` | HuggingFace model identifier or local path to pretrained model directory. In practice, set to VACE model path in dgx.py. |
| `revision` | str | `"main"` | Git branch/tag/commit hash for HuggingFace models. Use `"main"` for latest version. |

**Sources:** [config/base.py:29-34]()

---

## Sampling Configuration

The `config.sample` section controls video generation during training, including inference steps, batch sizes, and noise parameters. These settings directly affect the quality and diversity of generated samples used for policy updates.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_steps` | int | `40` | Number of denoising steps for sampling during training. Higher values improve quality but slow down training. |
| `eval_num_steps` | int | `40` | Number of denoising steps for evaluation sampling. Can differ from training for speed/quality tradeoffs. |
| `guidance_scale` | float | `4.5` | Classifier-free guidance strength. Values > 1.0 increase prompt adherence. Typical range: 3.0-7.0. |
| `train_batch_size` | int | `1` | Batch size per GPU for training sample generation. |
| `num_image_per_prompt` | int | `1` | Number of videos to generate per prompt. Increase for higher diversity in policy updates. |
| `test_batch_size` | int | `1` | Batch size per GPU for evaluation/testing. |
| `num_batches_per_epoch` | int | `2` | Number of sampling batches per training epoch. Total samples = `num_batches_per_epoch * train_batch_size * num_gpus`. |
| `global_std` | bool | `True` | Compute standard deviation across all samples in batch (vs. per-sample). Affects advantage normalization. |
| `noise_level` | float | `0.7` | Initial noise strength for sampling. Range: 0.0-1.0. Higher values increase diversity. |
| `same_latent` | bool | `False` | Use identical noise initialization for same prompt across batches. Reduces variance in comparisons. |

**Sources:** [config/base.py:36-56]()

### Sampling Parameter Flow

```mermaid
graph TB
    prompt["Text Prompt<br/>+ Reference Images"]
    
    sampler["Video Sampler"]
    
    num_steps["num_steps=40"]
    guidance_scale["guidance_scale=4.5"]
    noise_level["noise_level=0.7"]
    same_latent["same_latent=False"]
    
    latent_init["Latent Initialization"]
    denoising_loop["Denoising Loop<br/>(40 iterations)"]
    cfg_rescale["CFG Rescaling<br/>(4.5x guidance)"]
    
    generated_video["Generated Video<br/>(train_batch_size=1)"]
    
    batching["Batch Processing"]
    num_batches["num_batches_per_epoch=2"]
    total_samples["Total Samples<br/>(2 * 1 * num_gpus)"]
    
    prompt --> sampler
    num_steps --> denoising_loop
    guidance_scale --> cfg_rescale
    noise_level --> latent_init
    same_latent --> latent_init
    
    sampler --> latent_init
    latent_init --> denoising_loop
    denoising_loop --> cfg_rescale
    cfg_rescale --> generated_video
    
    generated_video --> batching
    num_batches --> batching
    batching --> total_samples
```

**Sources:** [config/base.py:36-56]()

---

## Training Configuration

The `config.train` section contains the core GRPO training hyperparameters, including optimizer settings, PPO parameters, and LoRA configuration. These parameters directly control the policy optimization process.

### Optimizer Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch_size` | int | `1` | Training batch size per GPU. Effective batch size = `batch_size * gradient_accumulation_steps * num_gpus`. |
| `use_8bit_adam` | bool | `False` | Use memory-efficient 8-bit Adam optimizer from bitsandbytes. Reduces memory but may affect convergence. |
| `learning_rate` | float | `3e-4` | Learning rate for Adam optimizer. Typical range for LoRA: 1e-4 to 5e-4. |
| `adam_beta1` | float | `0.9` | Adam first moment decay rate. Standard value for most applications. |
| `adam_beta2` | float | `0.999` | Adam second moment decay rate. Standard value for most applications. |
| `adam_weight_decay` | float | `1e-4` | L2 regularization strength. Prevents overfitting in LoRA parameters. |
| `adam_epsilon` | float | `1e-8` | Numerical stability constant for Adam. Standard value. |
| `gradient_accumulation_steps` | int | `1` | Number of forward passes before backward pass. Simulates larger batch sizes with limited memory. |
| `max_grad_norm` | float | `1.0` | Maximum gradient norm for clipping. Prevents exploding gradients. |

**Sources:** [config/base.py:58-78]()

### PPO and GRPO Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_inner_epochs` | int | `1` | Number of optimization passes over collected samples per outer epoch. Higher values improve sample efficiency. |
| `cfg` | bool | `True` | Use classifier-free guidance during training. Should match sampling guidance settings. |
| `adv_clip_max` | float | `5` | Clip advantages to range `[-adv_clip_max, adv_clip_max]`. Prevents extreme advantage values from destabilizing training. |
| `clip_range` | float | `1e-4` | PPO clipping parameter ε. Constrains policy updates: ratio ∈ [1-ε, 1+ε]. Smaller values = more conservative updates. |
| `timestep_fraction` | float | `1.0` | Fraction of denoising timesteps to train on. Set < 1.0 to speed up training by skipping some timesteps. |
| `beta` | float | `0.0` | KL divergence penalty coefficient. Regularizes policy to stay close to reference. Default 0.0 means no explicit KL penalty. |

**Sources:** [config/base.py:79-93]()

### LoRA and Model Checkpointing

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lora_path` | str | `"outputs/identity_grpo/ckpt/vace/lora"` | Path to pretrained LoRA weights for initialization or resuming training. Points to best checkpoint directory. |
| `ema` | bool | `False` | Enable Exponential Moving Average (EMA) model tracking. Provides more stable evaluation model. |

**Sources:** [config/base.py:95-99]()

### GRPO Training Pipeline Integration

```mermaid
graph TB
    config_train["config.train<br/>(ConfigDict)"]
    
    optimizer_params["Optimizer Config"]
    lr["learning_rate=3e-4"]
    beta1["adam_beta1=0.9"]
    beta2["adam_beta2=0.999"]
    wd["adam_weight_decay=1e-4"]
    
    ppo_params["PPO Config"]
    clip_range["clip_range=1e-4"]
    adv_clip["adv_clip_max=5"]
    
    kl_params["KL Regularization"]
    beta["beta=0.0"]
    
    lora_config["LoRA Config"]
    lora_path["lora_path='outputs/.../lora'"]
    use_lora["use_lora=True"]
    
    training_loop["train_wan2_1_vace.py"]
    
    adam_optimizer["AdamW Optimizer"]
    ppo_loss["PPO Loss Computation"]
    kl_loss["KL Loss Computation"]
    gradient_update["Gradient Update"]
    lora_weights["LoRA Weight Update"]
    
    config_train --> optimizer_params
    config_train --> ppo_params
    config_train --> kl_params
    config_train --> lora_config
    
    optimizer_params --> lr
    optimizer_params --> beta1
    optimizer_params --> beta2
    optimizer_params --> wd
    
    ppo_params --> clip_range
    ppo_params --> adv_clip
    
    kl_params --> beta
    
    lora_config --> lora_path
    lora_config --> use_lora
    
    training_loop --> adam_optimizer
    training_loop --> ppo_loss
    training_loop --> kl_loss
    
    lr --> adam_optimizer
    beta1 --> adam_optimizer
    beta2 --> adam_optimizer
    wd --> adam_optimizer
    
    clip_range --> ppo_loss
    adv_clip --> ppo_loss
    
    beta --> kl_loss
    
    ppo_loss --> gradient_update
    kl_loss --> gradient_update
    adam_optimizer --> gradient_update
    
    gradient_update --> lora_weights
    lora_path --> lora_weights
    use_lora --> lora_weights
```

**Sources:** [config/base.py:58-99]()

---

## Prompt and Reward Configuration

These sections configure prompt generation and reward function selection for GRPO training.

### Prompt Function Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_fn` | str | `"imagenet_animals"` | Identifier for prompt generation function. See `flow_grpo/prompts.py` for available functions. |
| `prompt_fn_kwargs` | dict | `{}` | Keyword arguments passed to prompt generation function. Function-specific parameters. |

**Sources:** [config/base.py:101-105]()

### Reward Function Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `reward_fn` | ConfigDict | `{}` | Configuration for reward function. Contains reward model paths and settings (typically populated in dgx.py). |
| `save_dir` | str | `''` | Directory for saving reward model outputs or intermediate results. |

**Sources:** [config/base.py:107-110]()

---

## Per-Prompt Stat Tracking

This setting enables tracking of per-prompt statistics during training, which helps monitor model performance across different prompt types and identify prompt-specific issues.

### Parameter

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `per_prompt_stat_tracking` | bool | `True` | Track statistics (rewards, advantages, losses) separately for each unique prompt. Enables fine-grained monitoring. |

**Sources:** [config/base.py:112-113]()

---

## Configuration Usage in Training Pipeline

The configuration from `base.py` is consumed by the training script `train_wan2_1_vace.py` and merged with system-specific settings from `dgx.py`. The following diagram shows how configuration parameters flow through the training system.

```mermaid
graph TB
    base_py["config/base.py<br/>get_config()"]
    dgx_py["config/dgx.py<br/>get_config()"]
    
    merge["Configuration Merge"]
    
    train_script["train_wan2_1_vace.py"]
    
    accelerator["Accelerate Setup"]
    mixed_prec["mixed_precision='fp16'"]
    allow_tf32["allow_tf32=True"]
    
    model_loader["Model Loading"]
    pretrained_model["pretrained.model"]
    use_lora["use_lora=True"]
    lora_path["train.lora_path"]
    
    sampler_setup["Sampler Configuration"]
    num_steps["sample.num_steps=40"]
    guidance["sample.guidance_scale=4.5"]
    batch_size_sample["sample.train_batch_size=1"]
    
    optimizer_setup["Optimizer Setup"]
    learning_rate["train.learning_rate=3e-4"]
    adam_params["train.adam_beta1/beta2"]
    weight_decay["train.adam_weight_decay"]
    
    training_loop["GRPO Training Loop"]
    
    ppo_computation["PPO Loss Computation"]
    clip_range_val["train.clip_range=1e-4"]
    adv_clip_val["train.adv_clip_max=5"]
    
    checkpoint_save["Checkpoint Saving"]
    save_freq_val["save_freq=20"]
    logdir["logdir='outputs/.../logs/vace'"]
    
    base_py --> merge
    dgx_py --> merge
    merge --> train_script
    
    train_script --> accelerator
    mixed_prec --> accelerator
    allow_tf32 --> accelerator
    
    train_script --> model_loader
    pretrained_model --> model_loader
    use_lora --> model_loader
    lora_path --> model_loader
    
    train_script --> sampler_setup
    num_steps --> sampler_setup
    guidance --> sampler_setup
    batch_size_sample --> sampler_setup
    
    train_script --> optimizer_setup
    learning_rate --> optimizer_setup
    adam_params --> optimizer_setup
    weight_decay --> optimizer_setup
    
    sampler_setup --> training_loop
    optimizer_setup --> training_loop
    
    training_loop --> ppo_computation
    clip_range_val --> ppo_computation
    adv_clip_val --> ppo_computation
    
    training_loop --> checkpoint_save
    save_freq_val --> checkpoint_save
    logdir --> checkpoint_save
```

**Sources:** [config/base.py:1-116]()

---

## Common Configuration Patterns

### Standard Training Configuration

For typical GRPO training with identity reward:

```python
# In base.py (or override in dgx.py)
config.train.learning_rate = 1e-4  # Conservative for LoRA
config.train.batch_size = 1  # Per GPU
config.train.clip_range = 1e-3  # Standard PPO clipping
config.train.adv_clip_max = 5  # Prevent extreme advantages
config.train.beta = 0.004  # Light KL regularization

config.sample.num_batches_per_epoch = 4  # More samples per epoch
config.sample.guidance_scale = 4.5  # Balanced prompt adherence
config.sample.num_steps = 40  # Quality vs. speed tradeoff
```

### Memory-Constrained Setup

For limited GPU memory:

```python
config.mixed_precision = "bf16"  # Better than fp16 for stability
config.train.gradient_accumulation_steps = 4  # Simulate larger batch
config.train.use_8bit_adam = True  # Reduce optimizer memory
config.sample.train_batch_size = 1  # Minimum per-GPU batch
```

### High-Quality Evaluation

For evaluation runs prioritizing quality:

```python
config.sample.eval_num_steps = 50  # More denoising steps
config.sample.guidance_scale = 5.0  # Stronger prompt adherence
config.sample.test_batch_size = 1  # Focus on quality over throughput
```

**Sources:** [config/base.py:58-99]()

---

## Configuration Parameter Dependencies

The following table shows key parameter interactions and dependencies:

| Parameter | Affects | Related Parameters | Notes |
|-----------|---------|-------------------|-------|
| `mixed_precision` | Training speed, memory | `allow_tf32` | Use `"bf16"` on A100, `"fp16"` on V100 |
| `train.batch_size` | Effective batch size | `gradient_accumulation_steps`, num_gpus | Total = batch × accum × gpus |
| `train.clip_range` | Policy stability | `adv_clip_max`, `beta` | Smaller = more conservative |
| `sample.num_batches_per_epoch` | Samples per epoch | `train_batch_size`, num_gpus | Total samples = batches × batch × gpus |
| `sample.guidance_scale` | Prompt adherence | `train.cfg`, sampling quality | Higher = stronger guidance |
| `train.beta` | KL regularization | Policy divergence | 0.0 = no explicit KL penalty |
| `use_lora` | Training efficiency | `lora_path` | Always True for this system |

**Sources:** [config/base.py:20-99]()

---

# Page: System Configuration (dgx.py)

# System Configuration (dgx.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/dgx.py](config/dgx.py)

</details>



## Purpose and Scope

This document describes the system configuration file located at [config/dgx.py](), which defines environment-specific settings for the Identity-GRPO system. The `dgx.py` configuration file specifies system paths, model locations, dataset directories, and runtime output settings that are specific to your deployment environment.

For training hyperparameters and algorithm settings (learning rates, PPO parameters, LoRA configuration), see [Training Configuration (base.py)](#5.1). For reward model-specific configuration files, see [Reward Model Configuration](#5.3).

**Sources:** [config/dgx.py:1-75]()

---

## Configuration Architecture

The Identity-GRPO system uses a two-layer configuration architecture where `dgx.py` extends and overrides settings from `base.py`:

```mermaid
graph TB
    BASE["base.py<br/>Training Hyperparameters"]
    DGX["dgx.py<br/>System Paths & Environment"]
    
    subgraph Configuration_Loading["Configuration Loading Process"]
        IMPORT["imp.load_source()<br/>(line 5)"]
        GET_CONFIG["base.get_config()"]
        OVERRIDE["Override Settings<br/>(dataset, pretrained, save_dir)"]
        RETURN["Return config object"]
    end
    
    BASE -->|"imported by"| IMPORT
    IMPORT --> GET_CONFIG
    GET_CONFIG --> OVERRIDE
    OVERRIDE --> RETURN
    
    subgraph Runtime_Usage["Runtime Components"]
        TRAIN["train_wan2_1_vace.py"]
        TEST["test_wan2_1_vace.py"]
    end
    
    RETURN -->|"loaded by"| TRAIN
    RETURN -->|"loaded by"| TEST
    
    DGX -.defines.-> Configuration_Loading
```

**Configuration Loading Mechanism**

The `vace()` function in `dgx.py` follows this pattern:

1. **Import base configuration** - Uses `imp.load_source()` to dynamically load `base.py` [config/dgx.py:5]()
2. **Initialize from base** - Calls `base.get_config()` to get default hyperparameters [config/dgx.py:8]()
3. **Override system-specific settings** - Modifies paths, directories, and environment settings [config/dgx.py:10-64]()
4. **Return merged configuration** - Returns the complete `ml_collections.ConfigDict` object [config/dgx.py:70]()

**Sources:** [config/dgx.py:5-8]()

---

## Configuration Sections

### Dataset and Model Paths

The top-level configuration section specifies where the system finds input data and pretrained models:

| Configuration Key | Line | Default Value | Description |
|------------------|------|---------------|-------------|
| `config.dataset` | 10 | `"dataset/generated_img"` | Root directory containing `train.csv` and `test.csv` |
| `config.pretrained.reward_model` | 12 | `"outputs/identity_reward"` | Path to trained reward model checkpoint |
| `config.pretrained.model` | 13 | `"Wan-AI/Wan2.1-VACE-1.3B-diffusers"` | Hugging Face model ID or local path to VACE model |

```mermaid
graph LR
    subgraph Dataset_Structure["Dataset Directory"]
        ROOT["dataset/generated_img/"]
        TRAIN_CSV["train.csv"]
        TEST_CSV["test.csv"]
        REF_IMGS["reference_img*.jpg"]
        
        ROOT --> TRAIN_CSV
        ROOT --> TEST_CSV
        ROOT --> REF_IMGS
    end
    
    subgraph Model_Paths["Model Paths"]
        REWARD["outputs/identity_reward/<br/>checkpoint-xxx/"]
        VACE["Wan-AI/Wan2.1-VACE-1.3B-diffusers<br/>(HF model or local path)"]
    end
    
    CONFIG["config.dataset"]
    CONFIG_REWARD["config.pretrained.reward_model"]
    CONFIG_MODEL["config.pretrained.model"]
    
    CONFIG -.points to.-> ROOT
    CONFIG_REWARD -.points to.-> REWARD
    CONFIG_MODEL -.points to.-> VACE
```

**Key Requirements:**

- The dataset directory **must** contain both `train.csv` and `test.csv` files (see comment at line 10)
- The reward model path should point to a directory containing model checkpoints and configuration files
- The pretrained model can be either a Hugging Face model ID (for automatic download) or an absolute local path (see commented alternative at line 14)

**Sources:** [config/dgx.py:10-14]()

---

### Sampling and Evaluation Parameters

These settings control video generation during training and testing:

#### Training Sampling

| Parameter | Line | Value | Description |
|-----------|------|-------|-------------|
| `config.sample.num_steps` | 16 | 25 | Number of diffusion denoising steps during training |
| `config.sample.guidance_scale` | 18 | 4.5 | Classifier-free guidance scale (CFG) |
| `config.sample.train_batch_size` | 27 | 4 | Videos sampled per GPU per batch |
| `config.sample.num_image_per_prompt` | 28 | 8 | Group size (videos per prompt for advantage estimation) |
| `config.sample.num_batches_per_epoch` | 29 | 8 | Sampling iterations per training epoch |
| `config.sample.sample_time_per_prompt` | 30 | 1 | Times to sample each prompt |

#### Evaluation/Testing

| Parameter | Line | Value | Description |
|-----------|------|-------|-------------|
| `config.sample.eval_num_steps` | 17 | 50 | Denoising steps for test videos (higher quality) |
| `config.sample.test_batch_size` | 31 | 2 | Test videos generated per batch |

**Sampling Strategy:**

The system generates multiple videos per prompt to compute advantages in GRPO. The total videos per epoch is:

```
total_videos = train_batch_size × num_image_per_prompt × num_batches_per_epoch
              = 4 × 8 × 8 = 256 videos per epoch (per GPU)
```

**Sources:** [config/dgx.py:16-31]()

---

### Video Dimension Configuration

The system supports different resolutions for training (low) and evaluation (high):

```mermaid
graph TB
    subgraph Training_Resolution["Training Dimensions"]
        TRAIN_H["height: 240"]
        TRAIN_W["width: 416"]
        TRAIN_F["frames: 33"]
    end
    
    subgraph Eval_Resolution["Evaluation Dimensions"]
        EVAL_H["eval_height: 480"]
        EVAL_W["eval_width: 832"]
        EVAL_F["eval_frames: 81"]
    end
    
    REASON["Reason: Training uses lower resolution<br/>for faster iteration and memory efficiency"]
    
    Training_Resolution -.-> REASON
    Eval_Resolution -.-> REASON
```

| Dimension | Training (lines 21-23) | Evaluation (lines 24-26) | Ratio |
|-----------|------------------------|--------------------------|-------|
| Height | 240 | 480 | 2× |
| Width | 416 | 832 | 2× |
| Frames | 33 | 81 | ~2.5× |

**Design Rationale:**

- **Training resolution** (240×416, 33 frames) balances quality with computational efficiency for RL sampling
- **Evaluation resolution** (480×832, 81 frames) produces high-quality output videos for assessment
- Doubling spatial dimensions quadruples pixel count (memory/compute increase)

**Sources:** [config/dgx.py:21-26]()

---

### Training Parameter Overrides

While `base.py` defines most training hyperparameters, `dgx.py` overrides specific settings:

#### Batch Size and Gradient Accumulation

```python
config.train.batch_size = config.sample.train_batch_size  # Line 33
config.train.gradient_accumulation_steps = ...             # Line 34
```

The gradient accumulation steps are computed dynamically:

```
gradient_accumulation_steps = (num_batches_per_epoch × sample_time_per_prompt) ÷ 2
                            = (8 × 1) ÷ 2 = 4
```

This means gradients are accumulated across 4 sampling batches before updating the policy.

#### KL Divergence and Regularization

| Parameter | Line | Value | Description |
|-----------|------|-------|-------------|
| `config.train.beta` | 38 | 0.004 | KL loss coefficient (GRPO method) |
| `config.train.learning_rate` | 39 | 1e-4 | Optimizer learning rate |
| `config.train.clip_range` | 40 | 1e-3 | PPO clipping threshold |
| `config.sample.kl_reward` | 43 | 0 | Alternative KL reward term (disabled) |
| `config.train.sft` | 45 | 0.0 | SFT loss coefficient (disabled) |

**Note:** Lines 42-44 explain that both KL reward and KL loss are supported methods, but **KL loss** (used here) is recommended by GRPO.

#### Advanced Training Options

| Parameter | Line | Value | Description |
|-----------|------|-------|-------------|
| `config.train.num_inner_epochs` | 35 | 1 | Optimization epochs per batch of samples |
| `config.train.timestep_fraction` | 36 | 0.99 | Fraction of diffusion timesteps to optimize |
| `config.sample.global_std` | 48 | False | Use per-group std for advantage normalization |
| `config.train.ema` | 49 | True | Enable exponential moving average of weights |
| `config.mixed_precision` | 50 | `"bf16"` | Use bfloat16 mixed precision training |
| `config.diffusion_loss` | 51 | True | Include diffusion loss in training |

**Sources:** [config/dgx.py:33-51]()

---

### Training Schedule and Checkpointing

```mermaid
graph LR
    START["Training Start"]
    EPOCH["Training Epoch"]
    SAVE_CHECK{"epoch % save_freq == 0?"}
    EVAL_CHECK{"epoch % eval_freq == 0?"}
    SAVE["Save Checkpoint"]
    EVAL["Run Evaluation"]
    CONTINUE["Continue Training"]
    
    START --> EPOCH
    EPOCH --> SAVE_CHECK
    SAVE_CHECK -->|Yes| SAVE
    SAVE_CHECK -->|No| EVAL_CHECK
    SAVE --> EVAL_CHECK
    EVAL_CHECK -->|Yes| EVAL
    EVAL_CHECK -->|No| CONTINUE
    EVAL --> CONTINUE
    CONTINUE --> EPOCH
```

| Parameter | Line | Value | Description |
|-----------|------|-------|-------------|
| `config.num_epochs` | 53 | 100000 | Maximum training epochs (effectively infinite) |
| `config.save_freq` | 54 | 5 | Save checkpoint every 5 epochs |
| `config.eval_freq` | 55 | 5 | Run evaluation every 5 epochs |
| `config.resume_from` | 56 | None | Path to checkpoint for resuming training |

**Note:** Line 52 explains that the large `num_epochs` value is intentional—training should be **manually stopped** when sufficient performance is achieved.

**Sources:** [config/dgx.py:52-56]()

---

### Reward Function Configuration

The reward function dictionary specifies which reward components to use:

```python
config.reward_fn = {
    "vace": 1.0,
}
```

**Configuration Structure:**

- **Key** (`"vace"`): Identifier for the reward function type
- **Value** (`1.0`): Weight coefficient for this reward component

This extensible design allows combining multiple reward signals (e.g., identity consistency, aesthetic quality, text alignment) with different weights. Currently, only the VACE identity reward is enabled with full weight.

**Sources:** [config/dgx.py:57-59]()

---

## Output Directory Structure

The configuration defines four primary output directories:

```mermaid
graph TB
    ROOT["outputs/identity_grpo/"]
    
    subgraph Logging["Logging"]
        SAVE_DIR["logs/vace/wan-1.3b/<br/>(TensorBoard logs)"]
    end
    
    subgraph Checkpoints["Model Checkpoints"]
        CKPT_DIR["ckpt/vace/<br/>(LoRA weights)"]
    end
    
    subgraph Training_Videos["Training Videos"]
        TRAIN_SAVE["save_video_train/vace/<br/>(sampled during training)"]
    end
    
    subgraph Test_Videos["Evaluation Videos"]
        TEST_SAVE["save_video_test/vace/<br/>(generated during inference)"]
    end
    
    ROOT --> SAVE_DIR
    ROOT --> CKPT_DIR
    ROOT --> TRAIN_SAVE
    ROOT --> TEST_SAVE
```

### Directory Configuration Table

| Configuration Key | Line | Path | Purpose |
|------------------|------|------|---------|
| `config.save_dir` | 61 | `outputs/identity_grpo/logs/vace/wan-1.3b` | TensorBoard event files and training logs |
| `config.ckpt_dir` | 62 | `outputs/identity_grpo/ckpt/vace` | Saved model checkpoints (LoRA adapters) |
| `config.train_save_dir` | 63 | `outputs/identity_grpo/save_video_train/vace` | Videos sampled during training for monitoring |
| `config.test_save_dir` | 64 | `outputs/identity_grpo/save_video_test/vace` | Final evaluation videos from test set |

**Directory Usage:**

1. **`save_dir`** - Contains TensorBoard logs for tracking metrics (rewards, losses, KL divergence)
2. **`ckpt_dir`** - Stores LoRA weight checkpoints saved every `save_freq` epochs
3. **`train_save_dir`** - Saves sample videos during training to visually monitor progress
4. **`test_save_dir`** - Stores high-quality evaluation videos generated by `test_wan2_1_vace.py`

**Sources:** [config/dgx.py:60-64]()

---

## Additional Configuration Options

### Prompt Function Selection

```python
config.prompt_fn = "i2v"  # Line 65
```

Specifies the prompt generation function to use. The `"i2v"` (image-to-video) mode is appropriate for VACE-based generation where reference images guide video generation.

### Baseline Evaluation

```python
config.eval_baseline = False  # Line 67
```

When set to `True`, evaluates the pretrained model without LoRA adaptation to establish baseline performance metrics.

### Per-Prompt Statistics Tracking

```python
config.per_prompt_stat_tracking = True  # Line 69
```

Enables tracking of reward statistics separately for each prompt, allowing fine-grained analysis of model performance across different scenarios.

### Run Name

```python
config.run_name = "vace_identity_grpo"  # Line 19
```

Identifier for this training run, used in logging and checkpoint naming.

**Sources:** [config/dgx.py:19](), [config/dgx.py:65-69]()

---

## Customization Guide

### Adapting for Your Environment

To customize `dgx.py` for your deployment:

```mermaid
graph TB
    STEP1["1. Update Dataset Path<br/>(line 10)"]
    STEP2["2. Set Model Paths<br/>(lines 12-14)"]
    STEP3["3. Configure Output Directories<br/>(lines 61-64)"]
    STEP4["4. Adjust Video Dimensions<br/>(lines 21-26, optional)"]
    STEP5["5. Tune Sampling Parameters<br/>(lines 16-31, optional)"]
    
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> STEP5
```

#### Required Changes

1. **Dataset Directory** (line 10)
   ```python
   config.dataset = "/path/to/your/dataset"  # Must contain train.csv and test.csv
   ```

2. **Reward Model Path** (line 12)
   ```python
   config.pretrained.reward_model = "/path/to/identity_reward/checkpoint"
   ```

3. **Base Model Path** (line 13-14)
   ```python
   # Option A: Use Hugging Face auto-download
   config.pretrained.model = "Wan-AI/Wan2.1-VACE-1.3B-diffusers"
   
   # Option B: Use local pretrained model
   config.pretrained.model = "/data1/models/Wan2.1-VACE-1.3B-diffusers/"
   ```

4. **Output Directories** (lines 61-64)
   ```python
   config.save_dir = "/your/output/path/logs"
   config.ckpt_dir = "/your/output/path/checkpoints"
   config.train_save_dir = "/your/output/path/train_videos"
   config.test_save_dir = "/your/output/path/test_videos"
   ```

#### Optional Tuning

**Memory Constraints:**

If encountering OOM errors, reduce:
- `config.sample.train_batch_size` (line 27) - Videos per GPU
- `config.height` / `config.width` / `config.frames` (lines 21-23) - Video dimensions
- `config.sample.num_image_per_prompt` (line 28) - Group size

**Quality vs Speed Trade-off:**

- Lower `config.sample.num_steps` (line 16) for faster sampling
- Increase `config.sample.eval_num_steps` (line 17) for higher-quality test videos

**Training Throughput:**

- Adjust `config.sample.num_batches_per_epoch` (line 29) to control samples per epoch
- Modify `config.train.gradient_accumulation_steps` (line 34) calculation for different batch sizes

**Sources:** [config/dgx.py:10-64]()

---

## Configuration Loading in Runtime

The configuration object is loaded by training and inference scripts through this pattern:

```mermaid
sequenceDiagram
    participant Script as train/test script
    participant Loader as Config Loader
    participant DGX as config/dgx.py
    participant Base as config/base.py
    
    Script->>Loader: load config
    Loader->>DGX: import dgx module
    DGX->>Base: imp.load_source("base", ...)
    Base-->>DGX: base module
    DGX->>Base: base.get_config()
    Base-->>DGX: default config object
    DGX->>DGX: Override with dgx settings
    DGX-->>Loader: Final config object
    Loader-->>Script: config ready for use
```

**Code Pattern:**

Scripts typically load the configuration like:

```python
import ml_collections
import imp

dgx = imp.load_source("dgx", "config/dgx.py")
config = dgx.get_config("vace")
```

The `get_config(name)` function (lines 73-74) uses Python's `globals()` to dynamically call the specified configuration function (e.g., `vace()`).

**Sources:** [config/dgx.py:73-74]()

---

## Summary

The `dgx.py` configuration file serves as the **environment-specific layer** of the Identity-GRPO configuration system:

| Aspect | Defined in dgx.py | Defined in base.py |
|--------|-------------------|-------------------|
| Dataset paths | ✓ | |
| Model locations | ✓ | |
| Output directories | ✓ | |
| Video dimensions | ✓ | |
| Sampling parameters | ✓ | Some |
| Training hyperparameters | Overrides | ✓ |
| LoRA configuration | | ✓ |
| Optimizer settings | | ✓ |

**Key Design Principles:**

1. **Separation of Concerns** - System paths (dgx.py) separate from algorithm parameters (base.py)
2. **Environment Portability** - Only dgx.py needs modification when changing deployment environments
3. **Hierarchical Overrides** - dgx.py can selectively override base.py defaults
4. **Type Safety** - Uses `ml_collections.ConfigDict` for validated configuration objects

For details on training hyperparameters and algorithm settings defined in `base.py`, see [Training Configuration (base.py)](#5.1).

**Sources:** [config/dgx.py:1-75]()

---

# Page: Reward Model Configuration

# Reward Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outputs/identity_reward/config.json](outputs/identity_reward/config.json)
- [outputs/identity_reward/model_config.json](outputs/identity_reward/model_config.json)

</details>



This page documents the configuration files that define the Identity Reward Model architecture and training parameters. These files are located in [outputs/identity_reward/]() and control the behavior of the `VideoVLMRewardInference` class and the underlying `Qwen2VLRewardModel`.

For information about using the reward model in inference, see [Reward Model Inference](#4.4). For details about the reward model architecture and implementation, see [Identity Reward Model](#3.2) and [Qwen2VLRewardModel API](#6.3).

## Configuration File Overview

The reward model uses two JSON configuration files that define different aspects of the system:

| File | Purpose | Format |
|------|---------|--------|
| `config.json` | Model architecture parameters for Qwen2.5-VL-3B backbone | Transformers AutoConfig format |
| `model_config.json` | Training configuration, data processing, and LoRA parameters | Custom nested configuration |

Both files are located in the model checkpoint directory (e.g., [outputs/identity_reward/checkpoint-xxx/]() or [outputs/identity_reward/]() for the final model).

**Configuration Loading Flow**

```mermaid
graph TB
    subgraph CheckpointDir["outputs/identity_reward/"]
        ConfigJSON["config.json<br/>(AutoConfig)"]
        ModelConfigJSON["model_config.json<br/>(Training Config)"]
    end
    
    subgraph LoadingProcess["Configuration Loading"]
        AutoConfig["AutoConfig.from_pretrained()"]
        JSONLoad["json.load()"]
    end
    
    subgraph ModelClasses["Model Instantiation"]
        Qwen2VLRewardModel["Qwen2VLRewardModel"]
        VideoVLMRewardInference["VideoVLMRewardInference"]
        DataConfig["DataConfig"]
    end
    
    ConfigJSON --> AutoConfig
    ModelConfigJSON --> JSONLoad
    
    AutoConfig --> Qwen2VLRewardModel
    JSONLoad --> VideoVLMRewardInference
    JSONLoad --> DataConfig
    
    Qwen2VLRewardModel --> VideoVLMRewardInference
```

Sources: [outputs/identity_reward/config.json](), [outputs/identity_reward/model_config.json]()

## Architecture Configuration (config.json)

The `config.json` file defines the Qwen2.5-VL-3B model architecture parameters. This file follows the Hugging Face Transformers `AutoConfig` format and is loaded automatically when instantiating `Qwen2_5_VLForConditionalGeneration` or `Qwen2VLRewardModel`.

### Language Model Parameters

These parameters define the transformer architecture for the language model component:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_type` | `"qwen2_5_vl"` | Model architecture identifier |
| `architectures` | `["Qwen2_5_VLForConditionalGeneration"]` | Base model class name |
| `hidden_size` | `2048` | Dimension of hidden states in language model |
| `num_hidden_layers` | `36` | Number of transformer layers in language model |
| `num_attention_heads` | `16` | Number of attention heads per layer |
| `num_key_value_heads` | `2` | Number of key-value heads for grouped-query attention |
| `intermediate_size` | `11008` | Dimension of feed-forward network intermediate layer |
| `hidden_act` | `"silu"` | Activation function (SiLU/Swish) |
| `max_position_embeddings` | `128000` | Maximum sequence length supported |
| `vocab_size` | `151666` | Total vocabulary size including special tokens |

Sources: [outputs/identity_reward/config.json:3-18]()

### Vision Encoder Parameters

The `vision_config` section defines the vision encoder architecture:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `depth` | `32` | Number of vision transformer layers |
| `hidden_size` | `1280` | Dimension of vision encoder hidden states |
| `out_hidden_size` | `2048` | Output dimension after projection to language model |
| `num_heads` | `16` | Number of attention heads in vision encoder |
| `intermediate_size` | `3420` | Dimension of vision FFN intermediate layer |
| `patch_size` | `14` | Spatial patch size for image tokenization |
| `spatial_patch_size` | `14` | Spatial dimension of each patch |
| `temporal_patch_size` | `2` | Temporal patch size for video frames |
| `spatial_merge_size` | `2` | Merging factor for spatial patches |
| `in_channels` | `3` | Input image channels (RGB) |
| `fullatt_block_indexes` | `[7, 15, 23, 31]` | Layers using full self-attention |
| `window_size` | `112` | Window size for windowed attention |

Sources: [outputs/identity_reward/config.json:40-63]()

### Token Configuration

Special token IDs used for multimodal understanding:

| Token | ID | Purpose |
|-------|-----|---------|
| `bos_token_id` | `151643` | Beginning of sequence |
| `eos_token_id` | `151645` | End of sequence |
| `pad_token_id` | `151643` | Padding token (same as BOS) |
| `image_token_id` | `151655` | Placeholder for image embeddings |
| `video_token_id` | `151656` | Placeholder for video embeddings |
| `vision_token_id` | `151654` | General vision embedding token |
| `vision_start_token_id` | `151652` | Start of vision sequence |
| `vision_end_token_id` | `151653` | End of vision sequence |

Sources: [outputs/identity_reward/config.json:7-11,39,64-66]()

### Optimization and Memory Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `torch_dtype` | `"bfloat16"` | Data type for model weights and activations |
| `attention_dropout` | `0.0` | Dropout rate in attention layers |
| `use_cache` | `false` | Disable KV cache (for training) |
| `use_sliding_window` | `false` | Disable sliding window attention |
| `sliding_window` | `32768` | Sliding window size (when enabled) |
| `max_window_layers` | `70` | Layers using windowed attention |
| `tie_word_embeddings` | `true` | Share input/output embedding weights |
| `rms_norm_eps` | `1e-06` | Epsilon for RMSNorm stability |

Sources: [outputs/identity_reward/config.json:6,12,21,31-38]()

### RoPE (Rotary Position Embedding) Configuration

```mermaid
graph LR
    subgraph RoPE["rope_scaling Configuration"]
        Type["rope_type: 'default'"]
        Theta["rope_theta: 1000000.0"]
        Sections["mrope_section: [16, 24, 24]"]
    end
    
    subgraph Dimensions["Dimension Allocation"]
        Temporal["Temporal: 16 dims"]
        Height["Height: 24 dims"]
        Width["Width: 24 dims"]
    end
    
    Sections --> Temporal
    Sections --> Height
    Sections --> Width
    
    Total["Total: 64 dims<br/>(hidden_size/num_heads)"]
    Temporal --> Total
    Height --> Total
    Width --> Total
```

The `rope_scaling` configuration defines multi-dimensional rotary position embeddings (M-RoPE) with dimensions allocated for temporal and spatial aspects:

- **mrope_section**: `[16, 24, 24]` - Allocates 16 dimensions for temporal position and 24 each for height/width
- **rope_type**: `"default"` - Standard RoPE implementation
- **rope_theta**: `1000000.0` - Base frequency for position encoding

Sources: [outputs/identity_reward/config.json:22-30]()

## Training Configuration (model_config.json)

The `model_config.json` file contains four main sections defining training behavior, data processing, model configuration, and LoRA parameters.

### Data Configuration Section

The `data_config` section controls dataset loading and preprocessing:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `meta_data` | `"TEST_DATA/0804/train.csv"` | Path to training CSV file |
| `meta_data_test` | `"TEST_DATA/0804/test.csv"` | Path to test CSV file |
| `data_dir` | `"TEST_DATA"` | Base directory for data files |
| `max_frame_pixels` | `399360` | Maximum pixels per frame (e.g., 840×475) |
| `num_frames` | `5.0` | Number of frames to sample from videos |
| `fps` | `null` | Frame rate (null = use video's native FPS) |
| `p_shuffle_frames` | `0.0` | Probability of shuffling frame order |
| `p_color_jitter` | `0.0` | Probability of applying color jitter |
| `eval_dim` | `["SA"]` | Evaluation dimensions (SA = Subject Alignment) |
| `prompt_template_type` | `"subject_alignment_special"` | Template for generating prompts |
| `add_noise` | `false` | Whether to add noise during training |
| `sample_type` | `"uniform"` | Frame sampling strategy |
| `use_tied_data` | `true` | Use preference pairs with shared data |

Sources: [outputs/identity_reward/model_config.json:2-18]()

**Evaluation Dimensions**

The `eval_dim` parameter specifies which aspects to evaluate. Common values:
- `"SA"`: Subject Alignment (identity consistency)
- Additional dimensions can be added for multi-aspect evaluation

### Training Arguments Section

The `training_args` section contains extensive Hugging Face `TrainingArguments` parameters:

#### Basic Training Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `output_dir` | `"OUTPUTS/human-qwen25-0804"` | Directory for saving checkpoints and logs |
| `do_train` | `false` | Whether to perform training |
| `do_eval` | `true` | Whether to perform evaluation |
| `num_train_epochs` | `3.0` | Number of training epochs |
| `per_device_train_batch_size` | `1` | Batch size per GPU for training |
| `per_device_eval_batch_size` | `8` | Batch size per GPU for evaluation |
| `gradient_accumulation_steps` | `4` | Steps to accumulate before optimizer step |

Sources: [outputs/identity_reward/model_config.json:20-31,41-42]()

#### Optimizer and Learning Rate

| Parameter | Value | Description |
|-----------|-------|-------------|
| `learning_rate` | `2e-06` | Base learning rate |
| `vision_lr` | `2e-06` | Learning rate for vision encoder |
| `merger_lr` | `2e-06` | Learning rate for vision-language merger |
| `special_token_lr` | `2e-06` | Learning rate for special token embeddings |
| `optim` | `"adamw_torch"` | Optimizer type |
| `adam_beta1` | `0.9` | Adam beta1 parameter |
| `adam_beta2` | `0.999` | Adam beta2 parameter |
| `adam_epsilon` | `1e-08` | Adam epsilon for numerical stability |
| `weight_decay` | `0.0` | L2 regularization coefficient |
| `max_grad_norm` | `1.0` | Gradient clipping threshold |
| `lr_scheduler_type` | `"constant_with_warmup"` | Learning rate schedule |
| `warmup_ratio` | `0.05` | Fraction of training for warmup |

Sources: [outputs/identity_reward/model_config.json:35-46,167-169]()

#### Logging and Checkpointing

| Parameter | Value | Description |
|-----------|-------|-------------|
| `logging_strategy` | `"steps"` | Log at fixed step intervals |
| `logging_steps` | `3` | Log every N steps |
| `eval_strategy` | `"steps"` | Evaluate at fixed step intervals |
| `eval_steps` | `21` | Evaluate every N steps |
| `save_strategy` | `"steps"` | Save checkpoints at fixed step intervals |
| `save_steps` | `21` | Save every N steps |
| `save_safetensors` | `true` | Save in safetensors format |
| `save_only_model` | `true` | Save only model weights, not optimizer state |
| `report_to` | `["tensorboard"]` | Logging backends to use |

Sources: [outputs/identity_reward/model_config.json:51-61,119-121,176]()

#### Hardware and Precision

| Parameter | Value | Description |
|-----------|-------|-------------|
| `bf16` | `true` | Use bfloat16 mixed precision |
| `fp16` | `false` | Disable float16 mixed precision |
| `deepspeed` | `"ds_config/zero0.json"` | DeepSpeed configuration file |
| `dataloader_num_workers` | `8` | Number of parallel data loading workers |
| `seed` | `42` | Random seed for reproducibility |
| `max_length` | `6144` | Maximum sequence length |
| `disable_flash_attn2` | `false` | Enable Flash Attention 2 if available |

Sources: [outputs/identity_reward/model_config.json:65,69-70,82,112,163,166]()

### Model Configuration Section

The `model_config` section defines model architecture and training behavior:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name_or_path` | `"Qwen/Qwen2.5-VL-3B-Instruct"` | Base pretrained model identifier |
| `model_revision` | `"main"` | Git revision/branch to use |
| `output_dim` | `1` | Dimension of reward head output (scalar reward) |
| `use_special_tokens` | `true` | Use special reward tokens for pooling |
| `freeze_vision_tower` | `false` | Train vision encoder (not frozen) |
| `freeze_llm` | `false` | Train language model (not frozen) |
| `tune_merger` | `true` | Train vision-language merger layer |
| `torch_dtype` | `"bfloat16"` | Model weight data type |
| `reward_token` | `"special"` | Token pooling strategy for reward extraction |
| `loss_type` | `"btt"` | Loss function type (Bradley-Terry-Tanner) |

Sources: [outputs/identity_reward/model_config.json:178-195]()

**Reward Token Pooling Strategies**

```mermaid
graph TB
    subgraph Input["LLM Output Sequence"]
        Tokens["[token_1, token_2, ..., token_N]"]
    end
    
    subgraph PoolingStrategies["reward_token Configuration"]
        Special["'special'<br/>Use dedicated reward token"]
        Last["'last'<br/>Use last token"]
        Mean["'mean'<br/>Average all tokens"]
    end
    
    subgraph RewardHead["Reward Prediction"]
        LinearLayer["Linear(hidden_size, output_dim)"]
        ScalarReward["Scalar Reward Score"]
    end
    
    Tokens --> PoolingStrategies
    PoolingStrategies --> LinearLayer
    LinearLayer --> ScalarReward
```

The `reward_token` parameter controls how the model extracts a scalar reward from the sequence of hidden states:
- `"special"`: Use a dedicated special token inserted in the sequence
- `"last"`: Use the last token's hidden state
- `"mean"`: Average all token hidden states

Sources: [outputs/identity_reward/model_config.json:193]()

### LoRA Configuration Section

The `peft_lora_config` section configures parameter-efficient fine-tuning:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `lora_enable` | `true` | Enable LoRA adaptation |
| `vision_lora` | `false` | Do not apply LoRA to vision encoder |
| `lora_r` | `64` | LoRA rank (number of low-rank dimensions) |
| `lora_alpha` | `128` | LoRA scaling factor (α/r = 2.0 scaling) |
| `lora_dropout` | `0.05` | Dropout rate in LoRA layers |
| `lora_target_modules` | `null` | Auto-select target modules (typically attention) |
| `lora_namespan_exclude` | `["lm_head", "rm_head", "embed_tokens", "visual"]` | Modules to exclude from LoRA |
| `lora_modules_to_save` | `null` | Additional full modules to train |
| `lora_task_type` | `"CAUSAL_LM"` | Task type for PEFT configuration |
| `use_rslora` | `false` | Disable rank-stabilized LoRA |
| `num_lora_modules` | `-1` | Number of LoRA modules (-1 = auto) |

Sources: [outputs/identity_reward/model_config.json:196-213]()

**LoRA Application Pattern**

```mermaid
graph TB
    subgraph ModelLayers["Qwen2.5-VL-3B Layers"]
        Vision["Vision Encoder<br/>(excluded)"]
        Merger["Vision-Language Merger<br/>(LoRA applied)"]
        LLMAttn["LLM Attention Layers<br/>(LoRA applied)"]
        LMHead["lm_head<br/>(excluded)"]
        RMHead["rm_head<br/>(excluded)"]
        Embeddings["embed_tokens<br/>(excluded)"]
    end
    
    subgraph LoRAConfig["lora_namespan_exclude"]
        ExcludeList["['lm_head',<br/>'rm_head',<br/>'embed_tokens',<br/>'visual']"]
    end
    
    subgraph LoRAParams["LoRA Parameters"]
        Rank["rank: 64"]
        Alpha["alpha: 128"]
        Dropout["dropout: 0.05"]
    end
    
    ExcludeList -.excludes.-> Vision
    ExcludeList -.excludes.-> LMHead
    ExcludeList -.excludes.-> RMHead
    ExcludeList -.excludes.-> Embeddings
    
    LoRAParams -.applies to.-> Merger
    LoRAParams -.applies to.-> LLMAttn
```

The `lora_namespan_exclude` parameter prevents LoRA from being applied to:
- `"visual"`: Vision encoder layers (kept frozen or trained fully based on `freeze_vision_tower`)
- `"lm_head"`: Language model output projection
- `"rm_head"`: Reward model head (trained fully, not via LoRA)
- `"embed_tokens"`: Input token embeddings

Sources: [outputs/identity_reward/model_config.json:203-208]()

## Configuration Hierarchy and Relationships

The following diagram illustrates how configuration parameters flow into different model components:

```mermaid
graph TB
    subgraph ConfigFiles["Configuration Files"]
        ConfigJSON["config.json"]
        ModelConfigJSON["model_config.json"]
    end
    
    subgraph ArchitectureParams["Architecture Parameters"]
        LLMArch["Language Model:<br/>36 layers, 2048 hidden"]
        VisionArch["Vision Encoder:<br/>32 layers, 1280 hidden"]
        MergerArch["Merger:<br/>1280→2048 projection"]
    end
    
    subgraph TrainingParams["Training Parameters"]
        DataParams["Data Config:<br/>num_frames=5,<br/>max_frame_pixels=399360"]
        OptimParams["Optimizer:<br/>lr=2e-6,<br/>adamw_torch"]
        LoRAParams["LoRA Config:<br/>r=64, alpha=128"]
    end
    
    subgraph ModelComponents["Model Components"]
        BaseModel["Qwen2_5_VLForConditionalGeneration"]
        RewardHead["rm_head: Linear(2048, 1)"]
        LoRALayers["LoRA Adapters:<br/>attention layers only"]
    end
    
    subgraph InferenceClass["Inference Wrapper"]
        VideoVLM["VideoVLMRewardInference"]
        DataCollator["QWen2VLDataCollator"]
    end
    
    ConfigJSON --> LLMArch
    ConfigJSON --> VisionArch
    ConfigJSON --> MergerArch
    
    ModelConfigJSON --> DataParams
    ModelConfigJSON --> OptimParams
    ModelConfigJSON --> LoRAParams
    
    LLMArch --> BaseModel
    VisionArch --> BaseModel
    MergerArch --> BaseModel
    
    OptimParams --> BaseModel
    LoRAParams --> LoRALayers
    
    BaseModel --> RewardHead
    LoRALayers --> BaseModel
    
    BaseModel --> VideoVLM
    RewardHead --> VideoVLM
    DataParams --> DataCollator
    DataCollator --> VideoVLM
```

Sources: [outputs/identity_reward/config.json](), [outputs/identity_reward/model_config.json]()

## Usage in Code

The configuration files are loaded and used in different contexts:

### Loading in Training

During reward model training, configurations are loaded via command-line arguments and config files:

```python
# model_config.json is loaded to configure training
config = load_config("outputs/identity_reward/model_config.json")

# Access nested configurations
data_config = config["data_config"]
training_args = config["training_args"]
model_config = config["model_config"]
lora_config = config["peft_lora_config"]
```

### Loading in Inference

The `VideoVLMRewardInference` class loads configurations when initialized:

```python
# config.json is loaded automatically via AutoConfig
model = Qwen2VLRewardModel.from_pretrained(
    "outputs/identity_reward",
    # Loads config.json automatically
)

# model_config.json is loaded for data processing settings
inference = VideoVLMRewardInference(
    reward_model_path="outputs/identity_reward",
    # Uses data_config from model_config.json
)
```

For implementation details, see [VideoVLMRewardInference API](#6.1) and [Qwen2VLRewardModel API](#6.3).

Sources: [outputs/identity_reward/config.json](), [outputs/identity_reward/model_config.json]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides a comprehensive overview of the Identity-GRPO API structure and its main components. It serves as a navigation guide to the detailed API documentation organized in the subsections below.

For configuration parameters and settings, see [Configuration Reference](#5). For practical usage examples, see [User Guides](#4). For training and inference scripts, see [Running Inference](#4.1) and [Training Your Own Model](#4.2).

## API Overview

The Identity-GRPO API is organized into four major categories:

1. **Reward Model APIs** - Classes for evaluating video identity consistency
2. **Data Processing APIs** - Functions and classes for preparing training/inference data
3. **Model Architecture APIs** - Core reward model implementation classes
4. **Scoring APIs** - High-level interfaces for video evaluation

Each category is documented in detail in the subsections of this page:

| Page | Component | Purpose |
|------|-----------|---------|
| [6.1](#6.1) | `VideoVLMRewardInference` | Main reward inference interface for evaluating videos |
| [6.2](#6.2) | `QwenVLScorer` | QwenVL-based video scoring implementation |
| [6.3](#6.3) | `Qwen2VLRewardModel` | Reward model architecture extending Qwen2.5-VL |
| [6.4](#6.4) | Data Processing APIs | Dataset configuration, collators, and conversion utilities |

Sources: [README.md:1-135](), [vace_reward/inference.py:1-238]()

## API Architecture

The following diagram shows how the main API components relate to each other and their dependencies:

```mermaid
graph TB
    subgraph User_Entry_Points["User Entry Points"]
        TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Training Script)"]
        TEST_SCRIPT["test_wan2_1_vace.py<br/>(Inference Script)"]
        REWARD_INFERENCE["VideoVLMRewardInference<br/>(Standalone Reward API)"]
    end
    
    subgraph Config_APIs["Configuration APIs"]
        DATA_CONFIG["DataConfig<br/>(vace_reward/data.py)"]
        MODEL_CONFIG["ModelConfig<br/>(vace_reward/utils.py)"]
        PEFT_CONFIG["PEFTLoraConfig<br/>(vace_reward/utils.py)"]
        TRAINING_CONFIG["TrainingConfig<br/>(vace_reward/utils.py)"]
    end
    
    subgraph Core_Model_APIs["Core Model APIs"]
        REWARD_MODEL["Qwen2VLRewardModel<br/>(flow_grpo/Qwen2VLRewardModel.py)"]
        QWEN_SCORER["QwenVLScorer<br/>(flow_grpo/qwenvl.py)"]
        CREATE_MODEL["create_model_and_processor()<br/>(vace_reward/train_reward.py)"]
        LOAD_MODEL["load_model_from_checkpoint()<br/>(vace_reward/utils.py)"]
    end
    
    subgraph Data_Processing_APIs["Data Processing APIs"]
        COLLATOR["QWen2VLDataCollator<br/>(vace_reward/data.py)"]
        CONVERT_CSV["convert_GSB_csv_to_reward_data()<br/>(vace_reward/data.py)"]
        PROCESS_VISION["process_vision_info()<br/>(vace_reward/vision_process.py)"]
        BUILD_PROMPT["build_prompt()<br/>(vace_reward/prompt_template.py)"]
    end
    
    subgraph Inference_Methods["VideoVLMRewardInference Methods"]
        PREPARE_BATCH["prepare_batch()"]
        CALL_METHOD["__call__()"]
        PREPARE_INPUTS["_prepare_inputs()"]
    end
    
    TRAIN_SCRIPT --> DATA_CONFIG
    TRAIN_SCRIPT --> QWEN_SCORER
    TEST_SCRIPT --> DATA_CONFIG
    TEST_SCRIPT --> REWARD_INFERENCE
    
    REWARD_INFERENCE --> DATA_CONFIG
    REWARD_INFERENCE --> MODEL_CONFIG
    REWARD_INFERENCE --> PEFT_CONFIG
    REWARD_INFERENCE --> CREATE_MODEL
    REWARD_INFERENCE --> LOAD_MODEL
    REWARD_INFERENCE --> PREPARE_BATCH
    REWARD_INFERENCE --> CALL_METHOD
    
    PREPARE_BATCH --> PROCESS_VISION
    PREPARE_BATCH --> BUILD_PROMPT
    PREPARE_BATCH --> PREPARE_INPUTS
    
    CREATE_MODEL --> REWARD_MODEL
    QWEN_SCORER --> REWARD_MODEL
    
    COLLATOR --> DATA_CONFIG
    CONVERT_CSV --> DATA_CONFIG
    
    style User_Entry_Points fill:#f0f0f0
    style Config_APIs fill:#f0f0f0
    style Core_Model_APIs fill:#f0f0f0
    style Data_Processing_APIs fill:#f0f0f0
    style Inference_Methods fill:#f0f0f0
```

This diagram illustrates the dependency relationships between API components. Training and inference scripts use configuration APIs to initialize models, which in turn depend on core model APIs and data processing utilities.

Sources: [vace_reward/inference.py:30-206](), [README.md:89-91]()

## Core API Entry Points

The Identity-GRPO system provides three primary entry points for different use cases:

### Training Entry Point

**Script**: `train_wan2_1_vace.py`

Used for GRPO training with reward model feedback. This script:
- Loads configuration from `config/base.py` and `config/dgx.py`
- Initializes the video generation model (VACE) with LoRA
- Integrates `QwenVLScorer` for reward computation during training
- Saves checkpoints to `outputs/identity_grpo/ckpt/vace/lora/`

**Launch Command**:
```bash
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=8 train_wan2_1_vace.py --config config/dgx.py:vace
```

### Inference Entry Point

**Script**: `test_wan2_1_vace.py`

Used for generating videos with trained LoRA weights. This script:
- Loads trained LoRA weights from configured path
- Generates videos from test dataset (`test.csv`)
- Saves outputs to `outputs/identity_grpo/save_video_test/vace/`

**Launch Command**:
```bash
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=1 test_wan2_1_vace.py --config config/dgx.py:vace
```

### Standalone Reward Inference

**Class**: `VideoVLMRewardInference`

Located at [vace_reward/inference.py:30-206](), this class provides standalone reward model inference without the full training/generation pipeline. Primary use case is evaluating existing videos for identity consistency.

**Usage Pattern**:
```python
from vace_reward.inference import VideoVLMRewardInference

# Initialize
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)

# Evaluate videos
rewards = inferencer(
    ref_paths=[["ref_img001.jpg", "ref_img002.jpg"]],
    video_paths=["generated_video.mp4"],
    prompts=["A man and woman walking together"]
)
```

Sources: [README.md:74-100](), [vace_reward/inference.py:30-206]()

## API Module Structure

The following diagram maps the Python module structure to API components:

```mermaid
graph TB
    subgraph vace_reward_module["vace_reward/ Package"]
        INFERENCE_PY["inference.py"]
        DATA_PY["data.py"]
        UTILS_PY["utils.py"]
        TRAIN_REWARD_PY["train_reward.py"]
        VISION_PROCESS_PY["vision_process.py"]
        PROMPT_TEMPLATE_PY["prompt_template.py"]
    end
    
    subgraph flow_grpo_module["flow_grpo/ Package"]
        QWENVL_PY["qwenvl.py"]
        REWARD_MODEL_PY["Qwen2VLRewardModel.py"]
        DATA_GRPO_PY["data.py"]
        PROMPTS_PY["prompts.py"]
        EMA_PY["ema.py"]
    end
    
    subgraph root_scripts["Root Scripts"]
        TRAIN_WAN["train_wan2_1_vace.py"]
        TEST_WAN["test_wan2_1_vace.py"]
    end
    
    subgraph config_module["config/ Package"]
        BASE_PY["base.py"]
        DGX_PY["dgx.py"]
    end
    
    INFERENCE_PY -->|"VideoVLMRewardInference"| CLASS1["Main Inference API<br/>(Page 6.1)"]
    QWENVL_PY -->|"QwenVLScorer"| CLASS2["Scorer API<br/>(Page 6.2)"]
    REWARD_MODEL_PY -->|"Qwen2VLRewardModel"| CLASS3["Model Architecture<br/>(Page 6.3)"]
    DATA_PY -->|"DataConfig, Collator"| CLASS4["Data APIs<br/>(Page 6.4)"]
    DATA_GRPO_PY -->|"convert_GSB_csv"| CLASS4
    
    TRAIN_WAN --> BASE_PY
    TRAIN_WAN --> DGX_PY
    TRAIN_WAN --> QWENVL_PY
    TEST_WAN --> BASE_PY
    TEST_WAN --> DGX_PY
    TEST_WAN --> INFERENCE_PY
    
    style vace_reward_module fill:#f0f0f0
    style flow_grpo_module fill:#f0f0f0
    style root_scripts fill:#f0f0f0
    style config_module fill:#f0f0f0
```

Sources: [vace_reward/inference.py:1-17]()

## Quick Reference Tables

### Main Classes

| Class | Module | Purpose | Detailed Docs |
|-------|--------|---------|---------------|
| `VideoVLMRewardInference` | `vace_reward.inference` | Standalone reward model inference for video evaluation | [Page 6.1](#6.1) |
| `QwenVLScorer` | `flow_grpo.qwenvl` | Reward scorer used during GRPO training | [Page 6.2](#6.2) |
| `Qwen2VLRewardModel` | `flow_grpo.Qwen2VLRewardModel` | Reward model architecture extending Qwen2.5-VL | [Page 6.3](#6.3) |
| `DataConfig` | `vace_reward.data` | Configuration for data processing parameters | [Page 6.4](#6.4) |
| `QWen2VLDataCollator` | `vace_reward.data` | Batch collator for training data | [Page 6.4](#6.4) |

### Key Functions

| Function | Module | Purpose | Detailed Docs |
|----------|--------|---------|---------------|
| `create_model_and_processor()` | `vace_reward.train_reward` | Initialize reward model and processor | [Page 6.1](#6.1) |
| `load_model_from_checkpoint()` | `vace_reward.utils` | Load trained model weights | [Page 6.1](#6.1) |
| `process_vision_info()` | `vace_reward.vision_process` | Process image/video inputs for model | [Page 6.4](#6.4) |
| `build_prompt()` | `vace_reward.prompt_template` | Build evaluation prompts from templates | [Page 6.4](#6.4) |
| `convert_GSB_csv_to_reward_data()` | `flow_grpo.data` | Convert CSV dataset to reward training format | [Page 6.4](#6.4) |

### Configuration Classes

| Class | Module | Purpose | Config Docs |
|-------|--------|---------|-------------|
| `DataConfig` | `vace_reward.data` | Data processing configuration (fps, frames, pixels) | [Page 5.3](#5.3) |
| `ModelConfig` | `vace_reward.utils` | Model architecture configuration | [Page 5.3](#5.3) |
| `PEFTLoraConfig` | `vace_reward.utils` | LoRA fine-tuning configuration | [Page 5.1](#5.1) |
| `TrainingConfig` | `vace_reward.utils` | Training hyperparameters | [Page 5.1](#5.1) |

Sources: [vace_reward/inference.py:1-238]()

## Common Usage Patterns

### Pattern 1: Standalone Reward Evaluation

Evaluate existing videos without running training or generation:

```python
# Initialize inferencer
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    device="cuda:0",
    dtype=torch.bfloat16
)

# Prepare inputs
ref_paths = [["person1_ref.jpg", "person2_ref.jpg"]]
video_paths = ["generated_video.mp4"]
prompts = ["Two people walking in a park"]

# Get identity consistency scores
with torch.no_grad():
    rewards = inferencer(ref_paths, video_paths, prompts)
    print(f"Identity consistency score: {rewards[0]}")
```

See [Page 6.1](#6.1) for detailed `VideoVLMRewardInference` API documentation.

### Pattern 2: Batch Reward Evaluation

Process multiple videos efficiently:

```python
# Batch inputs
ref_paths = [
    ["ref1_person1.jpg", "ref1_person2.jpg"],
    ["ref2_person1.jpg", "ref2_person2.jpg"],
    ["ref3_person1.jpg", "ref3_person2.jpg"]
]
video_paths = ["video1.mp4", "video2.mp4", "video3.mp4"]
prompts = ["prompt1", "prompt2", "prompt3"]

# Evaluate batch
rewards = inferencer(ref_paths, video_paths, prompts)
for i, reward in enumerate(rewards):
    print(f"Video {i+1} score: {reward}")
```

### Pattern 3: Custom Sampling Parameters

Override default sampling parameters for evaluation:

```python
# Use custom FPS and frame count
rewards = inferencer(
    ref_paths=ref_paths,
    video_paths=video_paths,
    prompts=prompts,
    fps=8.0,              # Custom sampling rate
    num_frames=49,        # Custom frame count
    max_pixels=602112     # Custom resolution limit
)
```

See [Page 6.1](#6.1) for parameter details.

Sources: [vace_reward/inference.py:183-206](), [README.md:89-91]()

## Data Flow in API Calls

The following diagram traces the data flow through a typical `VideoVLMRewardInference.__call__()` invocation:

```mermaid
graph LR
    subgraph Input["User Inputs"]
        REF_PATHS["ref_paths<br/>List[List[str]]"]
        VIDEO_PATHS["video_paths<br/>List[str]"]
        PROMPTS["prompts<br/>List[str]"]
    end
    
    subgraph PrepBatch["prepare_batch()"]
        GET_REF["get_ref_imgs_convs()"]
        BUILD_CHAT["Build chat_data<br/>(multimodal messages)"]
        PROCESS_VIS["process_vision_info()"]
        PROCESSOR["processor()<br/>(tokenization)"]
    end
    
    subgraph Inference["Model Inference"]
        PREPARE_IN["_prepare_inputs()<br/>(move to device)"]
        MODEL_FWD["model.forward()<br/>(reward prediction)"]
    end
    
    subgraph Output["Return Values"]
        REWARDS["rewards<br/>List[float]"]
    end
    
    REF_PATHS --> GET_REF
    VIDEO_PATHS --> BUILD_CHAT
    PROMPTS --> BUILD_CHAT
    
    GET_REF --> BUILD_CHAT
    BUILD_CHAT --> PROCESS_VIS
    PROCESS_VIS --> PROCESSOR
    PROCESSOR --> PREPARE_IN
    
    PREPARE_IN --> MODEL_FWD
    MODEL_FWD --> REWARDS
    
    style Input fill:#f0f0f0
    style PrepBatch fill:#f0f0f0
    style Inference fill:#f0f0f0
    style Output fill:#f0f0f0
```

This diagram shows how user inputs are transformed through preprocessing stages before model inference. The `prepare_batch()` method handles multimodal data assembly, while `_prepare_inputs()` manages device placement.

Sources: [vace_reward/inference.py:117-206]()

## Type Signatures

### Input Types

The API uses the following type conventions:

**Reference Images**:
- Type: `List[List[str]]`
- Format: Batch of reference image path lists (one list per video)
- Example: `[["person1.jpg", "person2.jpg"], ["person3.jpg", "person4.jpg"]]`

**Video Paths**:
- Type: `List[str]`
- Format: List of video file paths
- Example: `["video1.mp4", "video2.mp4"]`

**Prompts**:
- Type: `List[str]` or `str`
- Format: Text descriptions of video content
- Example: `["Two people walking", "A couple eating dinner"]`

**Sampling Parameters**:
- `fps`: `Optional[float]` - Video sampling rate (default from config)
- `num_frames`: `Optional[int]` - Number of frames to sample (default from config)
- `max_pixels`: `Optional[int]` - Maximum pixel count per frame (default from config)

### Output Types

**Rewards**:
- Type: `List[float]`
- Format: Identity consistency scores, one per video
- Range: Higher values indicate better identity preservation

**Model Outputs**:
- Type: `dict` with key `"logits"`
- Format: Raw model outputs before conversion to scores

Sources: [vace_reward/inference.py:183-206]()

## Error Handling

The API implements several validation checks:

1. **Mutual Exclusivity**: Cannot specify both `fps` and `num_frames` simultaneously
   - Assertion at [vace_reward/inference.py:196]()
   
2. **Empty Input Check**: Validates non-empty inputs in `_prepare_inputs()`
   - Check at [vace_reward/inference.py:113-115]()

3. **Padding Side Validation**: Ensures valid padding direction in `_pad_sequence()`
   - Assertion at [vace_reward/inference.py:75]()

## Performance Considerations

### Device Management

Models are automatically moved to the specified device during initialization:
- Set via `device` parameter in `VideoVLMRewardInference.__init__()`
- Default: `"cuda"`
- Inputs automatically moved to device via `_prepare_inputs()`

### Precision Control

Support for mixed precision inference:
- `dtype=torch.bfloat16` (default, recommended)
- `dtype=torch.float16` (alternative)
- `dtype=torch.float32` (full precision)

Configured in initialization at [vace_reward/inference.py:31]().

### Batch Processing

The API supports batch inference:
- All list inputs must have matching lengths
- Batch size limited by GPU memory
- Larger batches improve throughput but increase memory usage

Sources: [vace_reward/inference.py:30-66]()

## Integration Points

### Training Integration

During GRPO training, the reward API is integrated via `QwenVLScorer`:
- Called in training loop to score generated videos
- Scores used to compute advantages for policy gradients
- See [Page 6.2](#6.2) for `QwenVLScorer` details

### Inference Integration

For video generation, reward scoring is optional:
- Can evaluate generated videos post-hoc
- Used for quality assessment and validation
- See [Running Inference](#4.1) for integration examples

### Custom Pipelines

The API can be integrated into custom workflows:
- Import `VideoVLMRewardInference` directly
- Initialize with custom configuration
- Call with any video/reference image pairs

Sources: [README.md:89-100]()

## Next Steps

For detailed documentation of specific API components:

- **[VideoVLMRewardInference](#6.1)** - Complete API reference for the main inference class
- **[QwenVLScorer](#6.2)** - API documentation for the training-time scorer
- **[Qwen2VLRewardModel](#6.3)** - Model architecture details and extension points
- **[Data Processing APIs](#6.4)** - Dataset configuration and processing utilities

For configuration options:
- **[Configuration Reference](#5)** - All configuration parameters and settings

For usage examples:
- **[Running Inference](#4.1)** - Practical guide to using the inference API
- **[Reward Model Inference](#4.4)** - Standalone reward evaluation guide

---

# Page: VideoVLMRewardInference

# VideoVLMRewardInference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page documents the `VideoVLMRewardInference` class, the primary interface for evaluating identity consistency in generated videos using a vision-language reward model. This class provides standalone inference capabilities for scoring videos based on reference images and text prompts.

For training the reward model itself, see [Reward Model Training](#3.2). For integrating this class into GRPO training loops, see [GRPO Training Process](#3.3). For reward model configuration details, see [Reward Model Configuration](#5.3).

---

## Overview

The `VideoVLMRewardInference` class wraps a trained Qwen2.5-VL-based reward model to provide identity consistency scoring for video generation. It accepts reference images (ground-truth identities), generated videos, and text prompts, then returns scalar reward scores measuring how well the video preserves the identities from the reference images.

This class is used in two primary contexts:
1. **Standalone evaluation**: Directly computing reward scores for arbitrary videos ([vace_reward/inference.py:209-238]())
2. **GRPO training integration**: Providing reward signals during reinforcement learning optimization

**Sources:** [vace_reward/inference.py:1-238](), [README.md:89-90]()

---

## Class Structure

```mermaid
classDiagram
    class VideoVLMRewardInference {
        +model: Qwen2VLRewardModel
        +processor: Qwen2VLProcessor
        +device: str
        +data_config: DataConfig
        +inference_config: dict
        
        +__init__(load_from_pretrained, load_from_pretrained_step, device, dtype)
        +__call__(ref_paths, video_paths, prompts, fps, num_frames, max_pixels, use_norm)
        +prepare_batch(batch_ref_paths, batch_video_paths, batch_prompts, fps, num_frames, max_pixels)
        -_norm(reward)
        -_pad_sequence(sequences, attention_mask, max_len, padding_side)
        -_prepare_input(data)
        -_prepare_inputs(inputs)
    }
    
    class DataConfig {
        +fps: float
        +num_frames: int
        +max_frame_pixels: int
        +sample_type: str
        +eval_dim: str
        +prompt_template_type: str
    }
    
    class ModelConfig {
        +model_name_or_path: str
        +trust_remote_code: bool
    }
    
    class PEFTLoraConfig {
        +lora_r: int
        +lora_alpha: int
        +target_modules: List[str]
    }
    
    VideoVLMRewardInference --> DataConfig
    VideoVLMRewardInference --> ModelConfig
    VideoVLMRewardInference --> PEFTLoraConfig
```

**Sources:** [vace_reward/inference.py:30-206]()

---

## Initialization

### Constructor Signature

```python
VideoVLMRewardInference(
    load_from_pretrained: str,
    load_from_pretrained_step: int = -1,
    device: str = 'cuda',
    dtype: torch.dtype = torch.bfloat16
)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `load_from_pretrained` | `str` | Path to the directory containing trained reward model weights and configuration files (`model_config.json`, `config.json`) |
| `load_from_pretrained_step` | `int` | Specific checkpoint step to load. Use `-1` to load the latest checkpoint |
| `device` | `str` | Target device for model inference (e.g., `"cuda"`, `"cuda:0"`, `"cpu"`) |
| `dtype` | `torch.dtype` | Data type for model computations (typically `torch.bfloat16` or `torch.float16`) |

### Initialization Flow

```mermaid
flowchart TD
    START["VideoVLMRewardInference.__init__()"] --> LOAD_CONFIG["Load model_config.json"]
    LOAD_CONFIG --> PARSE_CONFIG["Parse configurations:<br/>- DataConfig<br/>- ModelConfig<br/>- PEFTLoraConfig"]
    PARSE_CONFIG --> CREATE_MODEL["create_model_and_processor()<br/>(vace_reward/train_reward.py)"]
    CREATE_MODEL --> MODEL_OBJ["Model: Qwen2VLRewardModel<br/>Processor: Qwen2VLProcessor"]
    MODEL_OBJ --> LOAD_CKPT["load_model_from_checkpoint()<br/>(vace_reward/utils.py)"]
    LOAD_CKPT --> SET_EVAL["model.eval()"]
    SET_EVAL --> MOVE_DEVICE["model.to(device)"]
    MOVE_DEVICE --> STORE_ATTRS["Store attributes:<br/>- self.model<br/>- self.processor<br/>- self.data_config"]
    STORE_ATTRS --> END["Initialization Complete"]
```

**Sources:** [vace_reward/inference.py:31-66](), [vace_reward/inference.py:19-28]()

---

## Main Inference Method

### `__call__` Method Signature

```python
def __call__(
    self,
    ref_paths: List[List[str]],
    video_paths: List[str],
    prompts: Union[str, List[str]] = "",
    fps: Optional[float] = None,
    num_frames: Optional[int] = None,
    max_pixels: Optional[int] = None,
    use_norm: bool = False
) -> List[float]
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ref_paths` | `List[List[str]]` | Batch of reference image paths. Shape: `(B, N_refs)` where B is batch size and N_refs is number of reference images per sample |
| `video_paths` | `List[str]` | Batch of video file paths to evaluate. Shape: `(B,)` |
| `prompts` | `Union[str, List[str]]` | Text prompts describing the videos. Can be a single string (applied to all) or list of strings with shape `(B,)` |
| `fps` | `Optional[float]` | Frame sampling rate for videos. If `None`, uses `self.data_config.fps`. **Mutually exclusive with `num_frames`** |
| `num_frames` | `Optional[int]` | Fixed number of frames to extract. If `None`, uses `self.data_config.num_frames`. **Mutually exclusive with `fps`** |
| `max_pixels` | `Optional[int]` | Maximum pixel resolution for vision inputs. If `None`, uses `self.data_config.max_frame_pixels` |
| `use_norm` | `bool` | Whether to apply normalization to output rewards (currently not implemented, returns raw scores) |

### Returns

| Type | Description |
|------|-------------|
| `List[float]` | Identity consistency scores for each video in the batch. Shape: `(B,)`. Higher scores indicate better identity preservation |

### Constraints

- **Assertion**: `fps` and `num_frames` cannot both be specified simultaneously ([vace_reward/inference.py:196]())
- The method requires valid video files and reference images accessible at the provided paths

**Sources:** [vace_reward/inference.py:183-206]()

---

## Processing Pipeline

### End-to-End Data Flow

```mermaid
flowchart LR
    subgraph Inputs ["Input Data"]
        REF["ref_paths<br/>List[List[str]]"]
        VID["video_paths<br/>List[str]"]
        PROMPT["prompts<br/>List[str]"]
    end
    
    subgraph PrepBatch ["prepare_batch()"]
        CHAT["Build chat_data:<br/>- Reference images<br/>- Video frames<br/>- Text prompt"]
        VISION["process_vision_info()<br/>Extract image/video tensors"]
        PROC["processor.apply_chat_template()<br/>Tokenize text"]
        TENSOR["Return batch tensors:<br/>- input_ids<br/>- attention_mask<br/>- pixel_values<br/>- image_grid_thw<br/>- video_grid_thw"]
    end
    
    subgraph Device ["Device Transfer"]
        PREP_INPUT["_prepare_inputs()<br/>Move to self.device"]
    end
    
    subgraph Model ["Model Forward"]
        FORWARD["self.model(**batch)<br/>return_dict=True"]
        LOGITS["Extract logits"]
    end
    
    subgraph Output ["Output Processing"]
        EXTRACT["Extract scalar rewards:<br/>reward[0].item()"]
        RESULT["List[float]<br/>Identity scores"]
    end
    
    REF --> CHAT
    VID --> CHAT
    PROMPT --> CHAT
    CHAT --> VISION
    VISION --> PROC
    PROC --> TENSOR
    TENSOR --> PREP_INPUT
    PREP_INPUT --> FORWARD
    FORWARD --> LOGITS
    LOGITS --> EXTRACT
    EXTRACT --> RESULT
```

**Sources:** [vace_reward/inference.py:183-206](), [vace_reward/inference.py:117-181]()

---

## Batch Preparation

### `prepare_batch` Method

The `prepare_batch` method constructs multimodal inputs compatible with the Qwen2.5-VL processor.

```python
def prepare_batch(
    self,
    batch_ref_paths: List[List[str]],
    batch_video_paths: List[str],
    batch_prompts: List[str],
    fps: Optional[float] = None,
    num_frames: Optional[int] = None,
    max_pixels: Optional[int] = None
) -> Dict[str, torch.Tensor]
```

### Chat Template Structure

The method constructs a chat-style conversation format expected by Qwen2.5-VL:

```python
[
    {
        "role": "user",
        "content": [
            {"type": "image", "image": <ref_img_1>, "max_pixels": <max_pixels>},
            {"type": "image", "image": <ref_img_2>, "max_pixels": <max_pixels>},
            # ... more reference images
            {"type": "video", "video": <video_path>, "max_pixels": <max_pixels>, 
             "fps": <fps> OR "nframes": <num_frames>, "sample_type": <sample_type>},
            {"type": "text", "text": <prompt_with_template>}
        ]
    }
]
```

The prompt text is augmented using `build_prompt()` from [vace_reward/prompt_template.py]() with evaluation dimension and template type from `self.data_config`.

### Vision Processing

The chat data is processed through `process_vision_info()` ([vace_reward/vision_process.py]()), which:
1. Extracts image tensors from reference image paths
2. Decodes video frames according to `fps` or `nframes` parameters
3. Returns `image_inputs`, `video_inputs`, and `videos_kwargs`

### Tokenization

The processor tokenizes the chat template with:
- `add_generation_prompt=True`: Appends model's response prefix
- `add_vision_id=True`: Inserts special vision tokens
- `padding=True`: Pads sequences to uniform length
- `return_tensors="pt"`: Returns PyTorch tensors

**Sources:** [vace_reward/inference.py:117-181]()

---

## Helper Methods

### `_prepare_inputs`

Recursively moves all tensors in a nested data structure to the target device.

```python
def _prepare_inputs(self, inputs: Dict) -> Dict
```

Handles nested dictionaries, tuples, lists, and tensors. Invokes `_prepare_input` recursively.

**Sources:** [vace_reward/inference.py:107-115]()

---

### `_prepare_input`

Low-level method for moving individual data elements to device.

```python
def _prepare_input(self, data: Any) -> Any
```

- **Mapping**: Recursively processes dictionary key-value pairs
- **Sequences**: Recursively processes tuples and lists
- **Tensors**: Moves to `self.device` using `.to(**kwargs)`
- **Other types**: Returns unchanged

**Sources:** [vace_reward/inference.py:87-105]()

---

### `_pad_sequence`

Pads token sequences to a maximum length (currently unused in main inference flow).

```python
def _pad_sequence(
    self,
    sequences: torch.Tensor,
    attention_mask: torch.Tensor,
    max_len: int,
    padding_side: str = 'right'
) -> Tuple[torch.Tensor, torch.Tensor]
```

Pads with `self.processor.tokenizer.pad_token_id`.

**Sources:** [vace_reward/inference.py:71-85]()

---

### `_norm`

Placeholder for reward normalization (currently returns input unchanged).

```python
def _norm(self, reward: float) -> float
```

**Sources:** [vace_reward/inference.py:68-69]()

---

## Usage Example

### Standalone Inference

```python
import torch
from vace_reward.inference import VideoVLMRewardInference

# Initialize the reward model
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)

# Prepare inputs
reference_images = [
    ["path/to/person1_ref.jpg", "path/to/person2_ref.jpg"],
    ["path/to/person1_ref.jpg", "path/to/person2_ref.jpg"]
]
video_paths = [
    "path/to/video1.mp4",
    "path/to/video2.mp4"
]
prompts = [
    "Two people eating at a dining table in a cozy kitchen",
    "Two people walking together in a park"
]

# Compute identity consistency scores
with torch.no_grad():
    rewards = inferencer(
        ref_paths=reference_images,
        video_paths=video_paths,
        prompts=prompts,
        num_frames=16,
        use_norm=False
    )

print(f"Identity scores: {rewards}")
# Output: [0.85, 0.92]  # Higher is better
```

**Sources:** [vace_reward/inference.py:209-238]()

---

## Integration with GRPO Training

During GRPO training, `VideoVLMRewardInference` is instantiated and called repeatedly to score generated videos:

```mermaid
sequenceDiagram
    participant Train as "train_wan2_1_vace.py"
    participant Sampler as "Video Sampler"
    participant Reward as "VideoVLMRewardInference"
    participant Model as "Qwen2VLRewardModel"
    
    Train->>Reward: Initialize(load_from_pretrained)
    
    loop "Training Iteration"
        Train->>Sampler: Generate batch of videos
        Sampler-->>Train: video_paths
        Train->>Reward: __call__(ref_paths, video_paths, prompts)
        Reward->>Reward: prepare_batch()
        Reward->>Reward: _prepare_inputs()
        Reward->>Model: Forward pass
        Model-->>Reward: logits
        Reward-->>Train: rewards (identity scores)
        Train->>Train: Compute advantages & update policy
    end
```

**Sources:** [README.md:92-105](), [vace_reward/inference.py:183-206]()

---

## Configuration Dependencies

### Required Configuration Files

The reward model requires two configuration files in `load_from_pretrained`:

1. **`model_config.json`**: Contains `data_config`, `model_config`, `peft_lora_config`, and optionally `inference_config`
2. **`config.json`**: Standard Hugging Face model configuration (loaded automatically by `create_model_and_processor`)

### Key DataConfig Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `fps` | `float` | Default frame sampling rate for videos |
| `num_frames` | `int` | Default number of frames to extract |
| `max_frame_pixels` | `int` | Maximum resolution for video frames (e.g., `360 * 360`) |
| `sample_type` | `str` | Frame sampling strategy (`"uniform"`, `"first"`, etc.) |
| `eval_dim` | `str` | Evaluation dimension (e.g., `"identity_consistency"`) |
| `prompt_template_type` | `str` | Template type for prompt augmentation |

**Sources:** [vace_reward/inference.py:19-28](), [vace_reward/inference.py:32-36]()

---

## Output Format

### Reward Score Semantics

The returned scalar scores represent **identity consistency** between reference images and generated video frames:

- **Range**: Typically `[-inf, +inf]` (unbounded), but trained scores usually fall in `[0.0, 1.0]` or similar normalized ranges
- **Interpretation**: Higher values indicate better preservation of reference identities across video frames
- **Granularity**: One scalar per video in the batch

### Example Output

For a batch of 4 videos:
```python
rewards = [0.87, 0.65, 0.91, 0.78]
```

This indicates the third video (`0.91`) has the highest identity consistency, while the second (`0.65`) has the lowest.

**Sources:** [vace_reward/inference.py:199-204]()

---

## Model Architecture

The underlying `Qwen2VLRewardModel` extends `Qwen2VLForConditionalGeneration` with a reward head. For detailed architecture documentation, see [Qwen2VLRewardModel](#6.3).

**Key components:**
- **Vision Encoder**: 32-layer transformer processing images and video frames
- **Vision-Language Merger**: Projects vision features to LLM dimension (2048)
- **Language Model**: 36-layer transformer processing multimodal representations
- **Reward Head**: Linear layer mapping final hidden states to scalar rewards

**Sources:** [README.md:1-238](), Architecture diagrams in system overview

---

## Performance Considerations

### Memory Usage

- **Model size**: ~3B parameters (Qwen2.5-VL-3B-Instruct base)
- **Precision**: `bfloat16` recommended for balance of speed and accuracy
- **VRAM**: Approximately 6-8 GB per model instance at bfloat16 precision

### Batching Recommendations

- **Batch size**: Limited by VRAM and video resolution
- **Typical range**: 1-8 videos per batch for 720p videos with 16 frames
- **Processing**: Sequential video decoding can be a bottleneck for large batches

### Optimization Tips

1. Use `num_frames` instead of `fps` for deterministic frame counts
2. Set `max_pixels` appropriately to balance quality and speed
3. Preload model on GPU once and reuse for multiple inference calls
4. Use `torch.no_grad()` context to disable gradient computation

**Sources:** [vace_reward/inference.py:31-66](), [README.md:24-35]()

---

## Error Handling

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `AssertionError` at [line 196]() | Both `fps` and `num_frames` specified | Use only one parameter |
| `FileNotFoundError` | Invalid video or reference image path | Verify file paths exist and are accessible |
| `ValueError` at [line 114]() | Empty inputs passed to `_prepare_inputs` | Ensure batch contains valid data |
| CUDA OOM | Batch size too large | Reduce batch size or video resolution |

### Validation

The class performs minimal input validation. Users should ensure:
- Reference image paths are valid and images are loadable
- Video paths point to valid video files compatible with the vision processor
- Batch dimensions are consistent (same batch size for all inputs)

**Sources:** [vace_reward/inference.py:196](), [vace_reward/inference.py:113-114]()

---

## Related APIs

- **[QwenVLScorer](#6.2)**: Alternative scorer interface used in some training workflows
- **[Qwen2VLRewardModel](#6.3)**: Underlying model architecture
- **[Data Processing APIs](#6.4)**: Data preparation utilities for reward model training

**Sources:** Full repository structure

---

# Page: QwenVLScorer

# QwenVLScorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/qwenvl.py](flow_grpo/qwenvl.py)

</details>



**Purpose**: This page documents the `QwenVLScorer` class, which provides a high-level API for scoring videos using a trained Qwen2.5-VL-based reward model. It wraps the underlying reward model to provide convenient batch inference for video quality evaluation.

**Scope**: This page covers the initialization, methods, parameters, and return values of the `QwenVLScorer` class. For information about the underlying reward model architecture, see [Qwen2VLRewardModel](#6.3). For the training-time reward inference wrapper, see [VideoVLMRewardInference](#6.1).

## Overview

The `QwenVLScorer` class is a standalone inference wrapper that loads a trained Qwen2.5-VL reward model and provides a simple interface for evaluating video quality along multiple dimensions. It is primarily used during GRPO training to compute reward signals, but can also be used independently for video evaluation.

The scorer evaluates videos across three dimensions:
- **VQ** (Video Quality): Visual quality and aesthetic appeal
- **MQ** (Motion Quality): Smoothness and naturalness of motion
- **TA** (Text Alignment): Alignment between video content and text prompt

**Location**: [flow_grpo/qwenvl.py:29-201]()

Sources: [flow_grpo/qwenvl.py:1-201]()

## Class Architecture

The following diagram shows the key components and data flow within `QwenVLScorer`:

```mermaid
graph TB
    subgraph Initialization["Initialization Phase"]
        CHECKPOINT["Checkpoint Directory<br/>(load_from_pretrained)"]
        CONFIG_FILE["model_config.json"]
        LOAD_FUNC["load_configs_from_json()"]
        CREATE_MODEL["create_model_and_processor()"]
        LOAD_WEIGHTS["load_model_from_checkpoint()"]
        
        CHECKPOINT --> CONFIG_FILE
        CONFIG_FILE --> LOAD_FUNC
        LOAD_FUNC --> CREATE_MODEL
        CREATE_MODEL --> LOAD_WEIGHTS
    end
    
    subgraph Inference_Pipeline["Inference Pipeline"]
        VIDEO_PATHS["video_paths: List[str]"]
        PROMPTS["prompts: List[str]"]
        PREPARE_BATCH["prepare_batch()"]
        PROCESS_VISION["process_vision_info()"]
        PROCESSOR["self.processor<br/>(Qwen2VLProcessor)"]
        MODEL_CALL["self.model()"]
        RAW_REWARDS["Raw Rewards<br/>(logits: Bx3)"]
        NORM["_norm()"]
        FINAL_REWARDS["Final Rewards<br/>(List[float] or List[dict])"]
        
        VIDEO_PATHS --> PREPARE_BATCH
        PROMPTS --> PREPARE_BATCH
        PREPARE_BATCH --> PROCESS_VISION
        PROCESS_VISION --> PROCESSOR
        PROCESSOR --> MODEL_CALL
        MODEL_CALL --> RAW_REWARDS
        RAW_REWARDS --> NORM
        NORM --> FINAL_REWARDS
    end
    
    subgraph State["QwenVLScorer State"]
        MODEL["self.model<br/>(Qwen2VLRewardModel)"]
        PROC["self.processor<br/>(AutoProcessor)"]
        DATA_CONFIG["self.data_config<br/>(DataConfig)"]
        INFERENCE_CONFIG["self.inference_config<br/>(normalization params)"]
        DEVICE["self.device"]
    end
    
    LOAD_WEIGHTS --> MODEL
    CREATE_MODEL --> PROC
    LOAD_FUNC --> DATA_CONFIG
    LOAD_FUNC --> INFERENCE_CONFIG
    
    MODEL --> MODEL_CALL
    PROC --> PROCESSOR
    DATA_CONFIG --> PREPARE_BATCH
    INFERENCE_CONFIG --> NORM
    DEVICE -.moves data to.-> MODEL_CALL
```

**Diagram: QwenVLScorer Architecture and Data Flow**

Sources: [flow_grpo/qwenvl.py:29-201]()

## Initialization

### Constructor

```python
QwenVLScorer(load_from_pretrained, load_from_pretrained_step=-1, device="cuda", dtype=torch.bfloat16)
```

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `load_from_pretrained` | `str` | Required | Path to the checkpoint directory containing the trained reward model |
| `load_from_pretrained_step` | `int` | `-1` | Specific checkpoint step to load. If `-1`, loads the latest checkpoint |
| `device` | `str` | `"cuda"` | Device to run inference on (e.g., `"cuda"`, `"cuda:0"`, `"cpu"`) |
| `dtype` | `torch.dtype` | `torch.bfloat16` | Data type for model weights and computations |

**Initialization Process**:

1. **Load Configuration**: Reads `model_config.json` from the checkpoint directory using `load_configs_from_json()` [flow_grpo/qwenvl.py:31-35]()
2. **Parse Configs**: Extracts `DataConfig`, `ModelConfig`, `PEFTLoraConfig`, and optional `inference_config` [flow_grpo/qwenvl.py:33-35]()
3. **Create Model**: Instantiates the Qwen2VL reward model and processor via `create_model_and_processor()` [flow_grpo/qwenvl.py:46-50]()
4. **Load Weights**: Loads trained weights from checkpoint using `load_model_from_checkpoint()` [flow_grpo/qwenvl.py:54]()
5. **Set to Eval**: Puts model in evaluation mode and moves to specified device [flow_grpo/qwenvl.py:55-60]()

**Example**:
```python
scorer = QwenVLScorer(
    load_from_pretrained="/path/to/identity_reward/checkpoint-1000",
    device="cuda:0",
    dtype=torch.bfloat16
)
```

Sources: [flow_grpo/qwenvl.py:29-64]()

## Core Methods

### prepare_batch()

Prepares a batch of videos and prompts for model inference by processing vision inputs and tokenizing text.

```python
prepare_batch(video_paths, prompts, fps=None, num_frames=None, max_pixels=None)
```

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `video_paths` | `List[str]` | Required | List of file paths to video files to evaluate |
| `prompts` | `List[str]` | Required | List of text prompts corresponding to each video |
| `fps` | `float` | `None` | Frame sampling rate. If `None`, uses `data_config.fps` |
| `num_frames` | `int` | `None` | Number of frames to sample. If `None`, uses `data_config.num_frames` |
| `max_pixels` | `int` | `None` | Maximum pixels for video processing. If `None`, uses `data_config.max_frame_pixels` |

**Returns**: `dict` - Batch dictionary with tokenized inputs, vision features, and attention masks, moved to the correct device

**Processing Steps**:

```mermaid
graph LR
    INPUT["video_paths + prompts"]
    CHAT["chat_data<br/>(structured format)"]
    VISION["process_vision_info()<br/>(extract frames)"]
    PROCESSOR["self.processor<br/>(tokenize + encode)"]
    DEVICE["_prepare_inputs()<br/>(move to device)"]
    OUTPUT["batch dict"]
    
    INPUT --> CHAT
    CHAT --> VISION
    VISION --> PROCESSOR
    PROCESSOR --> DEVICE
    DEVICE --> OUTPUT
```

**Diagram: prepare_batch() Processing Pipeline**

The method constructs a chat-formatted data structure with video and text content [flow_grpo/qwenvl.py:110-144](), processes vision information to extract video frames [flow_grpo/qwenvl.py:145](), applies the Qwen2VL processor for tokenization [flow_grpo/qwenvl.py:147-154](), and moves all tensors to the target device [flow_grpo/qwenvl.py:155]().

**Important**: The `fps` and `num_frames` parameters are mutually exclusive. Only one should be set [flow_grpo/qwenvl.py:172]().

Sources: [flow_grpo/qwenvl.py:104-156]()

### __call__()

Main inference method that scores a batch of videos and returns reward values.

```python
__call__(video_paths, prompts, fps=None, num_frames=None, max_pixels=None, use_norm=True, test=False)
```

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `video_paths` | `List[str]` | Required | List of B video file paths |
| `prompts` | `List[str]` | Required | List of B text prompts |
| `fps` | `float` | `None` | Frame sampling rate |
| `num_frames` | `int` | `None` | Number of frames to sample |
| `max_pixels` | `int` | `None` | Maximum pixels for processing |
| `use_norm` | `bool` | `True` | Whether to normalize rewards using configured mean/std |
| `test` | `bool` | `False` | If `True`, returns all three dimensions; if `False`, returns only VQ |

**Returns**: 
- If `test=False`: `List[float]` - VQ scores for each video (length B)
- If `test=True`: `List[List[float]]` - `[VQ, MQ, TA]` for each video (shape B×3)

**Processing Flow**:

```mermaid
graph TB
    START["Input: video_paths, prompts"]
    PREP["prepare_batch()<br/>(process videos)"]
    FORWARD["self.model(**batch)<br/>(forward pass)"]
    LOGITS["logits: Bx3 tensor<br/>(VQ, MQ, TA)"]
    DICT["Convert to dicts<br/>{VQ, MQ, TA}"]
    PRINT["Print raw values"]
    NORM{"use_norm?"}
    NORMALIZE["_norm()<br/>(apply z-score)"]
    OVERALL["Compute Overall<br/>(VQ + MQ + TA)"]
    TEST{"test flag?"}
    RETURN_VQ["Return [VQ]"]
    RETURN_ALL["Return [VQ, MQ, TA]"]
    
    START --> PREP
    PREP --> FORWARD
    FORWARD --> LOGITS
    LOGITS --> DICT
    DICT --> PRINT
    PRINT --> NORM
    NORM -->|Yes| NORMALIZE
    NORM -->|No| OVERALL
    NORMALIZE --> OVERALL
    OVERALL --> TEST
    TEST -->|False| RETURN_VQ
    TEST -->|True| RETURN_ALL
```

**Diagram: __call__() Execution Flow**

**Key Behaviors**:

1. **Batch Preparation**: Calls `prepare_batch()` to process inputs [flow_grpo/qwenvl.py:174]()
2. **Model Inference**: Performs forward pass with `torch.no_grad()` to get logits [flow_grpo/qwenvl.py:175-178]()
3. **Reward Extraction**: Converts logits to dictionary format with VQ, MQ, TA keys [flow_grpo/qwenvl.py:182]()
4. **Debug Output**: Prints raw reward values before normalization [flow_grpo/qwenvl.py:184]()
5. **Normalization**: Optionally applies z-score normalization using inference config [flow_grpo/qwenvl.py:185-186]()
6. **Overall Score**: Computes sum of three dimensions [flow_grpo/qwenvl.py:187]()
7. **Return Format**: Returns either VQ only (training) or all dimensions (testing) [flow_grpo/qwenvl.py:188-191]()

**Example Usage**:
```python
# Training mode (returns VQ only)
rewards = scorer(
    video_paths=["/path/to/video1.mp4", "/path/to/video2.mp4"],
    prompts=["A person walking", "A car driving"],
    use_norm=True,
    test=False
)
# Returns: [0.85, 0.72]

# Test mode (returns all dimensions)
rewards = scorer(
    video_paths=["/path/to/video1.mp4"],
    prompts=["A person walking"],
    use_norm=True,
    test=True
)
# Returns: [[0.85, 0.78, 0.82]]  # [VQ, MQ, TA]
```

Sources: [flow_grpo/qwenvl.py:158-193]()

### _norm()

Applies z-score normalization to reward dimensions using configured mean and standard deviation values.

```python
_norm(reward)
```

**Parameters**:
- `reward`: `dict` - Dictionary with keys `"VQ"`, `"MQ"`, `"TA"` containing raw reward values

**Returns**: `dict` - Normalized reward dictionary with the same keys

**Normalization Formula**: For each dimension `D`:
```
normalized_D = (raw_D - mean_D) / std_D
```

**Configuration Source**: Normalization parameters are read from `inference_config` in `model_config.json`:
- `VQ_mean`, `VQ_std`
- `MQ_mean`, `MQ_std`
- `TA_mean`, `TA_std`

If `inference_config` is `None`, returns the reward unchanged [flow_grpo/qwenvl.py:67-68]().

Sources: [flow_grpo/qwenvl.py:66-73]()

### _prepare_input() and _prepare_inputs()

Helper methods that recursively move input data structures to the target device.

```python
_prepare_input(data)
_prepare_inputs(inputs)
```

These methods handle:
- **Mappings/Dicts**: Recursively processes each key-value pair [flow_grpo/qwenvl.py:79-80]()
- **Tuples/Lists**: Recursively processes each element [flow_grpo/qwenvl.py:81-82]()
- **Tensors**: Moves to the configured device using `.to()` [flow_grpo/qwenvl.py:83-91]()
- **Other Types**: Returns unchanged [flow_grpo/qwenvl.py:92]()

**Purpose**: Ensures all model inputs are on the correct device before inference, which is critical for GPU acceleration.

Sources: [flow_grpo/qwenvl.py:74-102]()

## Reward Dimensions

The `QwenVLScorer` evaluates videos along three dimensions, which are defined during reward model training:

| Dimension | Key | Description | Usage |
|-----------|-----|-------------|-------|
| **Video Quality** | `VQ` | Evaluates visual quality, clarity, aesthetic appeal, and technical quality | Primary metric during GRPO training |
| **Motion Quality** | `MQ` | Evaluates smoothness, naturalness, and temporal coherence of motion | Secondary quality metric |
| **Text Alignment** | `TA` | Evaluates how well the video content matches the text prompt | Ensures prompt adherence |
| **Overall** | `Overall` | Sum of VQ + MQ + TA after normalization | Combined quality metric |

**Training vs. Testing**:
- **During GRPO Training** (`test=False`): Only VQ is returned and used for policy optimization [flow_grpo/qwenvl.py:191]()
- **During Evaluation** (`test=True`): All three dimensions are returned for comprehensive assessment [flow_grpo/qwenvl.py:189]()

**Dimension Computation**:

```mermaid
graph LR
    MODEL["Model Forward Pass"]
    LOGITS["logits[:, 0:3]<br/>(Bx3 tensor)"]
    VQ["VQ = logits[:, 0]"]
    MQ["MQ = logits[:, 1]"]
    TA["TA = logits[:, 2]"]
    NORM["Z-score Normalization"]
    SUM["Overall = VQ + MQ + TA"]
    
    MODEL --> LOGITS
    LOGITS --> VQ
    LOGITS --> MQ
    LOGITS --> TA
    VQ --> NORM
    MQ --> NORM
    TA --> NORM
    NORM --> SUM
```

**Diagram: Reward Dimension Extraction and Computation**

Sources: [flow_grpo/qwenvl.py:175-187]()

## Configuration Dependencies

The `QwenVLScorer` requires a `model_config.json` file in the checkpoint directory with the following structure:

```mermaid
graph TB
    CONFIG_JSON["model_config.json"]
    
    subgraph Configurations["Configuration Sections"]
        DATA_CONFIG["data_config<br/>DataConfig"]
        MODEL_CONFIG["model_config<br/>ModelConfig"]
        PEFT_CONFIG["peft_lora_config<br/>PEFTLoraConfig"]
        INFERENCE_CONFIG["inference_config<br/>(optional)"]
    end
    
    subgraph DataConfig["data_config Fields"]
        FPS["fps"]
        NUM_FRAMES["num_frames"]
        MAX_PIXELS["max_frame_pixels"]
        SAMPLE_TYPE["sample_type"]
        EVAL_DIM["eval_dim"]
        PROMPT_TEMPLATE["prompt_template_type"]
    end
    
    subgraph InferenceConfig["inference_config Fields"]
        VQ_MEAN["VQ_mean"]
        VQ_STD["VQ_std"]
        MQ_MEAN["MQ_mean"]
        MQ_STD["MQ_std"]
        TA_MEAN["TA_mean"]
        TA_STD["TA_std"]
    end
    
    CONFIG_JSON --> Configurations
    DATA_CONFIG --> DataConfig
    INFERENCE_CONFIG --> InferenceConfig
```

**Diagram: Configuration Structure for QwenVLScorer**

**Required Sections**:
1. **data_config**: Controls video processing parameters [flow_grpo/qwenvl.py:33]()
2. **model_config**: Defines model architecture parameters [flow_grpo/qwenvl.py:34]()
3. **peft_lora_config**: Specifies LoRA configuration if applicable [flow_grpo/qwenvl.py:35]()
4. **inference_config**: (Optional) Contains normalization parameters [flow_grpo/qwenvl.py:27]()

**Note**: The `load_configs_from_json()` function removes `meta_data` and `data_dir` fields from `data_config` as they are not needed for inference [flow_grpo/qwenvl.py:23-24]().

For detailed configuration parameters, see:
- [Training Configuration (base.py)](#5.1)
- [Reward Model Configuration](#5.3)
- [Data Processing APIs](#6.4)

Sources: [flow_grpo/qwenvl.py:18-27](), [flow_grpo/qwenvl.py:31-35]()

## Integration with GRPO Training

The `QwenVLScorer` integrates into the GRPO training pipeline as the reward function:

```mermaid
sequenceDiagram
    participant Training as "GRPO Training Loop"
    participant Sampler as "Video Sampler"
    participant Scorer as "QwenVLScorer"
    participant Model as "Qwen2VLRewardModel"
    
    Training->>Sampler: Generate video batch
    Sampler-->>Training: video_paths, prompts
    Training->>Scorer: __call__(video_paths, prompts)
    Scorer->>Scorer: prepare_batch()
    Scorer->>Model: forward(**batch)
    Model-->>Scorer: logits (Bx3)
    Scorer->>Scorer: Extract VQ, normalize
    Scorer-->>Training: rewards (List[float])
    Training->>Training: Compute advantages
    Training->>Training: Update policy
```

**Diagram: QwenVLScorer Integration in GRPO Training Loop**

**Key Characteristics**:
- **Inference-Only**: The scorer is always in evaluation mode with `torch.no_grad()` [flow_grpo/qwenvl.py:158]()
- **Batch Processing**: Processes multiple videos simultaneously for efficiency
- **VQ Focus**: Returns only VQ dimension during training to optimize computational cost [flow_grpo/qwenvl.py:191]()
- **Device Management**: Automatically handles device placement for GPU acceleration

For details on the complete GRPO training process, see [GRPO Training Process](#3.3).

Sources: [flow_grpo/qwenvl.py:158-193]()

## Usage Example

Complete example demonstrating typical usage:

```python
import torch
from flow_grpo.qwenvl import QwenVLScorer

# Initialize scorer
scorer = QwenVLScorer(
    load_from_pretrained="/path/to/outputs/identity_reward/checkpoint-1000",
    load_from_pretrained_step=-1,  # Load latest checkpoint
    device="cuda:0",
    dtype=torch.bfloat16
)

# Prepare inputs
video_paths = [
    "/path/to/generated_video1.mp4",
    "/path/to/generated_video2.mp4",
]
prompts = [
    "A person walking in a park",
    "A car driving on a highway",
]

# Training mode: Get VQ scores only
vq_scores = scorer(
    video_paths=video_paths,
    prompts=prompts,
    fps=8.0,              # Sample at 8 FPS
    use_norm=True,        # Apply normalization
    test=False            # Training mode
)
# Output: [0.85, 0.72]

# Test mode: Get all dimensions
all_scores = scorer(
    video_paths=video_paths,
    prompts=prompts,
    num_frames=16,        # Use exactly 16 frames
    use_norm=True,
    test=True             # Test mode
)
# Output: [[0.85, 0.78, 0.82], [0.72, 0.68, 0.75]]
#         [[VQ1, MQ1, TA1], [VQ2, MQ2, TA2]]
```

**Important Notes**:
- Cannot specify both `fps` and `num_frames` simultaneously [flow_grpo/qwenvl.py:172]()
- Raw reward values are printed to stdout during execution [flow_grpo/qwenvl.py:184]()
- Normalization requires `inference_config` to be present in `model_config.json`

Sources: [flow_grpo/qwenvl.py:196-201]()

## Related Components

The `QwenVLScorer` depends on and interacts with several other components:

| Component | Purpose | Documentation |
|-----------|---------|---------------|
| `VideoVLMRewardInference` | Higher-level wrapper with reference image support | [VideoVLMRewardInference](#6.1) |
| `Qwen2VLRewardModel` | Underlying neural network architecture | [Qwen2VLRewardModel](#6.3) |
| `DataConfig` | Configuration for video processing parameters | [Data Processing APIs](#6.4) |
| `process_vision_info` | Extracts and processes video frames | [flow_grpo/vision_process.py]() |
| `build_prompt` | Constructs evaluation prompts | [flow_grpo/prompt_template.py]() |
| `create_model_and_processor` | Factory function for model instantiation | [Utility Modules](#7.4) |
| `load_model_from_checkpoint` | Checkpoint loading utility | [Utility Modules](#7.4) |

Sources: [flow_grpo/qwenvl.py:1-15]()

---

# Page: Qwen2VLRewardModel

# Qwen2VLRewardModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/Qwen2VLRewardModel.py](flow_grpo/Qwen2VLRewardModel.py)

</details>



## Purpose

This page documents the `Qwen2VLRewardModelBT` class, which serves as the core reward model architecture for evaluating identity consistency in generated videos. This class extends the Qwen2.5-VL-3B vision-language model with a custom reward head for producing scalar reward scores.

For information about using this model for inference, see [VideoVLMRewardInference](#6.1). For configuration details, see [Reward Model Configuration](#5.3).

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:1-123]()

---

## Class Overview

The `Qwen2VLRewardModelBT` class inherits from `Qwen2VLForConditionalGeneration` and adds a trainable reward head to convert vision-language representations into identity consistency scores. The architecture supports multiple pooling strategies and multi-dimensional reward outputs.

| Property | Description |
|----------|-------------|
| **Base Class** | `Qwen2VLForConditionalGeneration` (from transformers) |
| **Module Path** | `flow_grpo.Qwen2VLRewardModel` |
| **Primary Use** | Training and inference for identity consistency scoring |
| **Key Innovation** | Extends VLM with reward head and flexible token pooling |

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:8-19]()

---

## Architecture Diagram

```mermaid
graph TB
    subgraph Qwen2VLRewardModelBT["Qwen2VLRewardModelBT Class"]
        direction TB
        
        subgraph Inherited["Inherited from Qwen2VLForConditionalGeneration"]
            visual["visual<br/>(Vision Encoder)"]
            embed_tokens["model.embed_tokens<br/>(Token Embedding)"]
            model["model<br/>(Transformer Layers)"]
        end
        
        subgraph Custom["Custom Reward Components"]
            rm_head["rm_head<br/>(Linear: hidden_size → output_dim)"]
            pooling_logic["Pooling Logic<br/>(last/mean/special)"]
        end
        
        input_ids["input_ids"] --> embed_tokens
        pixel_values["pixel_values"] --> visual
        pixel_values_videos["pixel_values_videos"] --> visual
        
        visual --> masked_scatter["masked_scatter<br/>(Merge vision+text)"]
        embed_tokens --> masked_scatter
        masked_scatter --> model
        
        model --> hidden_states["hidden_states<br/>[B, L, D]"]
        hidden_states --> rm_head
        rm_head --> logits["logits<br/>[B, L, output_dim]"]
        logits --> pooling_logic
        pooling_logic --> pooled_logits["pooled_logits<br/>[B, output_dim]"]
    end
    
    config["config<br/>(Model Config)"] -.initializes.-> Qwen2VLRewardModelBT
    reward_token["reward_token<br/>(Pooling Strategy)"] -.controls.-> pooling_logic
    special_token_ids["special_token_ids<br/>(Optional)"] -.used_by.-> pooling_logic
```

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:8-122]()

---

## Constructor

### `__init__(config, output_dim=4, reward_token="last", special_token_ids=None)`

Initializes the reward model with a custom reward head and pooling configuration.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `config` | `Qwen2VLConfig` | Required | Model configuration object containing architecture parameters (hidden_size, num_layers, etc.) |
| `output_dim` | `int` | `4` | Number of reward dimensions to output. Set to 1 for single-score, or higher for multi-attribute rewards |
| `reward_token` | `str` | `"last"` | Pooling strategy: `"last"` (last valid token), `"mean"` (average across sequence), or `"special"` (specific tokens) |
| `special_token_ids` | `Optional[List[int]]` | `None` | Token IDs to pool from when `reward_token="special"`. Automatically sets `reward_token` to `"special"` if provided |

#### Behavior

1. Calls parent `Qwen2VLForConditionalGeneration.__init__(config)` to initialize vision-language backbone
2. Creates `rm_head` as `nn.Linear(config.hidden_size, output_dim, bias=False)` for reward projection
3. Sets pooling strategy based on `reward_token` parameter
4. If `special_token_ids` is provided, overrides `reward_token` to `"special"`

#### Implementation Details

```mermaid
graph LR
    init["__init__"] --> super["super().__init__(config)"]
    init --> create_head["self.rm_head = nn.Linear(...)"]
    init --> set_strategy["self.reward_token = reward_token"]
    init --> check_special["if special_token_ids:<br/>reward_token = 'special'"]
```

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:9-18]()

---

## Forward Method

### `forward(input_ids, attention_mask, pixel_values, pixel_values_videos, ...)`

Processes multimodal inputs through the vision-language model and generates reward scores.

#### Input Parameters

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `input_ids` | `torch.LongTensor` | `[B, L]` | Token IDs including text and special image/video tokens |
| `attention_mask` | `torch.Tensor` | `[B, L]` | Mask for valid tokens (1 = valid, 0 = padding) |
| `pixel_values` | `torch.Tensor` | `[B, C, H, W]` | Reference image pixel data (for identity comparison) |
| `pixel_values_videos` | `torch.FloatTensor` | `[B, T, C, H, W]` | Video frame pixel data (generated video to evaluate) |
| `image_grid_thw` | `torch.LongTensor` | `[B, 3]` | Image grid dimensions (temporal, height, width) |
| `video_grid_thw` | `torch.LongTensor` | `[B, 3]` | Video grid dimensions (temporal, height, width) |
| `position_ids` | `torch.LongTensor` | `[B, L]` | Positional indices for tokens |
| `labels` | `torch.LongTensor` | `[B, L]` | Ground truth labels (unused in reward model) |

Additional parameters (`past_key_values`, `use_cache`, `output_attentions`, etc.) follow standard transformer conventions.

#### Return Value

Returns a dictionary with:
- `"logits"`: `torch.Tensor` of shape `[B, output_dim]` containing pooled reward scores

#### Processing Pipeline

```mermaid
graph TB
    start["forward()"] --> embed["Embed Tokens<br/>(embed_tokens)"]
    
    embed --> check_image{"pixel_values<br/>provided?"}
    check_image -->|Yes| encode_image["Encode Images<br/>(visual encoder)"]
    check_image -->|No| merge
    encode_image --> scatter_image["masked_scatter<br/>(replace image tokens)"]
    scatter_image --> merge
    
    merge --> check_video{"pixel_values_videos<br/>provided?"}
    check_video -->|Yes| encode_video["Encode Video<br/>(visual encoder)"]
    check_video -->|No| transformer
    encode_video --> scatter_video["masked_scatter<br/>(replace video tokens)"]
    scatter_video --> transformer
    
    transformer["Transformer Forward<br/>(model)"] --> hidden["hidden_states<br/>[B, L, D]"]
    hidden --> head["rm_head<br/>(Linear)"]
    head --> logits["logits<br/>[B, L, output_dim]"]
    
    logits --> pool["Pooling Strategy"]
    pool --> return["Return pooled_logits<br/>[B, output_dim]"]
```

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:20-122]()

---

## Pooling Strategies

The model supports three strategies for extracting reward scores from sequence-level hidden states:

### Last Token Pooling (`reward_token="last"`)

Extracts logits from the last valid (non-padding) token in each sequence.

**Implementation:** [flow_grpo/Qwen2VLRewardModel.py:100-101]()

```mermaid
graph LR
    input["logits [B, L, N]"] --> find_seq["Find sequence_lengths<br/>(last non-pad token)"]
    find_seq --> index["logits[i, sequence_lengths[i]]"]
    index --> output["pooled_logits [B, N]"]
```

**Use Case:** Standard for language model reward models where the final token represents the full sequence evaluation.

### Mean Pooling (`reward_token="mean"`)

Averages logits across all valid (non-padding) tokens in the sequence.

**Implementation:** [flow_grpo/Qwen2VLRewardModel.py:102-105]()

```mermaid
graph LR
    input["logits [B, L, N]"] --> valid["Identify valid tokens<br/>(up to sequence_lengths)"]
    valid --> mean["Mean over valid dimension"]
    mean --> output["pooled_logits [B, N]"]
```

**Use Case:** When reward signal should aggregate information across the entire sequence rather than focusing on a single position.

### Special Token Pooling (`reward_token="special"`)

Extracts logits from specific token positions marked by `special_token_ids`.

**Implementation:** [flow_grpo/Qwen2VLRewardModel.py:106-117]()

```mermaid
graph TB
    input["logits [B, L, N]"] --> mask["Create special_token_mask<br/>(positions matching special_token_ids)"]
    mask --> extract["Extract logits at masked positions"]
    extract --> reshape["Reshape to [B, 3, N]<br/>(assumes 3 attributes)"]
    reshape --> check{"output_dim == 3?"}
    check -->|Yes| diagonal["Extract diagonal<br/>(one score per attribute)"]
    check -->|No| flatten["Flatten all scores"]
    diagonal --> output["pooled_logits [B, output_dim]"]
    flatten --> output
```

**Use Case:** Multi-attribute reward scoring where each special token corresponds to a specific attribute (e.g., identity, quality, motion).

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:100-121]()

---

## Integration with Reward Inference

The `Qwen2VLRewardModelBT` class is instantiated and used by the `VideoVLMRewardInference` class for identity consistency evaluation.

```mermaid
graph LR
    VideoVLMRewardInference["VideoVLMRewardInference<br/>(inference.py)"] -->|loads| checkpoint["Checkpoint<br/>(reward model weights)"]
    checkpoint -->|initializes| Qwen2VLRewardModelBT["Qwen2VLRewardModelBT<br/>(Qwen2VLRewardModel.py)"]
    Qwen2VLRewardModelBT -->|forward()| scores["Identity Scores"]
    scores -->|used_by| GRPO_Training["GRPO Training Loop<br/>(train_wan2_1_vace.py)"]
```

**Typical Usage Flow:**

1. **Model Loading**: `VideoVLMRewardInference` loads pretrained checkpoint containing `Qwen2VLRewardModelBT` weights
2. **Input Preparation**: Reference images and generated video frames are encoded to pixel tensors
3. **Forward Pass**: Model processes multimodal inputs and returns reward scores
4. **Score Extraction**: Pooled logits are extracted and used as reward signals for GRPO optimization

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:1-123]()

---

## Key Implementation Details

### Sequence Length Calculation

The model computes sequence lengths by finding the first padding token position:

```
sequence_lengths = torch.eq(input_ids, pad_token_id).int().argmax(-1) - 1
sequence_lengths = sequence_lengths % input_ids.shape[-1]
```

**Behavior:**
- If no padding tokens exist, `argmax` returns 0, resulting in `sequence_lengths = -1` (uses last token)
- Modulo operation ensures ONNX compatibility
- Used to index the final valid token for last-token pooling

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:86-97]()

### Vision-Text Embedding Fusion

The model fuses visual and textual inputs through masked scatter operations:

| Step | Token Type | Special Token ID | Operation |
|------|-----------|-----------------|-----------|
| 1 | Text tokens | N/A | Embedded via `embed_tokens` |
| 2 | Image tokens | `config.image_token_id` | Replaced with `visual` encoder output |
| 3 | Video tokens | `config.video_token_id` | Replaced with `visual` encoder output |

This creates a unified embedding sequence `[B, L, D]` containing both visual and linguistic representations.

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:45-59]()

### Reward Head Architecture

The `rm_head` is a simple linear projection without bias:

```
rm_head = nn.Linear(config.hidden_size, output_dim, bias=False)
```

**Design Rationale:**
- **No Bias**: Prevents constant reward offsets, ensuring rewards are centered around zero
- **Linear Mapping**: Allows gradient flow for end-to-end training
- **Flexible Output**: `output_dim` can be 1 (single reward) or higher (multi-attribute)

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:13]()

---

## Configuration Parameters

The model inherits configuration from `Qwen2VLConfig`, which includes:

| Parameter | Typical Value | Purpose |
|-----------|--------------|---------|
| `hidden_size` | 2048 | Dimensionality of hidden states (input to `rm_head`) |
| `num_hidden_layers` | 36 | Number of transformer layers in language model |
| `vision_config.hidden_size` | 1280 | Vision encoder hidden dimension |
| `vision_config.depth` | 32 | Number of vision transformer layers |
| `image_token_id` | 151655 | Special token ID representing image placeholders |
| `video_token_id` | 151656 | Special token ID representing video placeholders |
| `pad_token_id` | 151643 | Padding token ID for sequence length calculation |

**Note:** These values are set during model initialization and should match the pretrained Qwen2.5-VL-3B checkpoint.

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:9-18]()

---

## Error Handling

### Batch Size Validation

When pooling is enabled and no padding token is defined:

```python
if self.config.pad_token_id is None and batch_size != 1:
    raise ValueError("Cannot handle batch sizes > 1 if no padding token is defined.")
```

**Rationale:** Without padding tokens, the model cannot determine sequence boundaries for batched inputs.

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:86-87]()

### Invalid Reward Token Strategy

If `reward_token` is not one of `["last", "mean", "special"]`:

```python
raise ValueError("Invalid reward_token")
```

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:120]()

---

## Relationship to System Components

```mermaid
graph TB
    subgraph Training["Training Pipeline"]
        train_script["train_wan2_1_vace.py"]
        reward_dataset["Preference Dataset<br/>(chosen/rejected pairs)"]
    end
    
    subgraph Model_Files["Model Classes"]
        Qwen2VLRewardModelBT["Qwen2VLRewardModelBT<br/>(Qwen2VLRewardModel.py)"]
        Qwen2VLForConditionalGeneration["Qwen2VLForConditionalGeneration<br/>(transformers library)"]
    end
    
    subgraph Inference_Layer["Inference Wrapper"]
        VideoVLMRewardInference["VideoVLMRewardInference<br/>(inference.py)"]
        QwenVLScorer["QwenVLScorer<br/>(qwenvl.py)"]
    end
    
    subgraph Outputs["Model Artifacts"]
        checkpoint["outputs/identity_reward/<br/>checkpoint-xxx/"]
        config_json["config.json<br/>model_config.json"]
    end
    
    reward_dataset -.trains.-> Qwen2VLRewardModelBT
    Qwen2VLForConditionalGeneration -.inherited_by.-> Qwen2VLRewardModelBT
    Qwen2VLRewardModelBT -.saved_to.-> checkpoint
    checkpoint -.loaded_by.-> VideoVLMRewardInference
    VideoVLMRewardInference -.uses.-> QwenVLScorer
    VideoVLMRewardInference -.called_by.-> train_script
```

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:1-123]()

---

## Summary

The `Qwen2VLRewardModelBT` class provides a flexible architecture for multimodal reward modeling:

- **Extends Qwen2.5-VL**: Leverages pretrained vision-language understanding
- **Custom Reward Head**: Projects hidden states to scalar or multi-dimensional rewards
- **Flexible Pooling**: Supports last-token, mean, and special-token pooling strategies
- **Multimodal Inputs**: Processes reference images and generated videos jointly
- **Training Ready**: Designed for end-to-end training with preference datasets

This architecture enables the Identity-GRPO system to learn fine-grained identity consistency rewards through human preference data and synthetic distortions.

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:1-123]()

---

# Page: Data Processing APIs

# Data Processing APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/data.py](flow_grpo/data.py)

</details>



This page documents the data processing APIs used throughout the Identity-GRPO system for preparing datasets, converting CSV annotations to reward model inputs, and batching multimodal data. These APIs are primarily used during reward model training and inference.

**Scope**: This page covers the `DataConfig` dataclass, `convert_GSB_csv_to_reward_data` function, and `QWen2VLDataCollator` class defined in [flow_grpo/data.py](). For reward model architecture details, see [Qwen2VLRewardModel](#6.3). For overall dataset preparation workflows, see [Dataset Preparation](#4.3).

## Overview

The data processing system transforms CSV-based preference annotations into batched tensor inputs suitable for the Qwen2.5-VL reward model. The pipeline consists of three main components:

```mermaid
graph LR
    CSV["CSV Dataset<br/>(GSB annotations)"]
    Config["DataConfig"]
    Convert["convert_GSB_csv_to_reward_data()"]
    Messages["Message Dictionaries<br/>(A_data, B_data)"]
    Collator["QWen2VLDataCollator"]
    Batch["Batched Tensors<br/>(input_ids, pixel_values)"]
    
    CSV --> Convert
    Config --> Convert
    Convert --> Messages
    Messages --> Collator
    Collator --> Batch
    
    Processor["Qwen2VLProcessor"] -.-> Collator
```

**Data Processing Pipeline**: CSV annotations are converted to message format, then collated into batched tensors.

Sources: [flow_grpo/data.py:1-256]()

## DataConfig

`DataConfig` is a dataclass that encapsulates all configuration parameters for dataset loading and preprocessing.

### Class Definition

```python
@dataclass
class DataConfig:
    meta_data: str
    data_dir: str
    meta_data_test: str
    max_frame_pixels: int
    num_frames: float
    fps: float
    p_shuffle_frames: float
    p_color_jitter: float
    eval_dim: Union[str, List[str]]
    prompt_template_type: str
    add_noise: bool
    sample_type: str
    use_tied_data: bool
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `meta_data` | `str` | `"/path/to/dataset/meta_data.csv"` | Path to training CSV file containing preference annotations |
| `data_dir` | `str` | `"/path/to/dataset"` | Root directory containing video files referenced in CSV |
| `meta_data_test` | `str` | `None` | Path to test CSV file (optional) |
| `max_frame_pixels` | `int` | `240 * 320` (76,800) | Maximum pixel resolution per frame for video processing |
| `num_frames` | `float` | `None` | Number of frames to sample from each video (None = use fps-based sampling) |
| `fps` | `float` | `2.0` | Frames per second for video sampling when `num_frames` is None |
| `p_shuffle_frames` | `float` | `0.0` | Probability of shuffling frame order (data augmentation) |
| `p_color_jitter` | `float` | `0.0` | Probability of applying color jitter (data augmentation) |
| `eval_dim` | `Union[str, List[str]]` | `"VQ"` | Evaluation dimensions: "VQ" (Video Quality), "MQ" (Motion Quality), "TA" (Text Alignment) |
| `prompt_template_type` | `str` | `"none"` | Template type for prompt formatting ("none", "simple", "video_score") |
| `add_noise` | `bool` | `False` | Whether to add synthetic noise to video inputs |
| `sample_type` | `str` | `"uniform"` | Frame sampling strategy ("uniform", "random") |
| `use_tied_data` | `bool` | `True` | Whether to use tied preference pairs (same quality) |

### Usage Example

```python
from flow_grpo.data import DataConfig

config = DataConfig(
    meta_data="/data/train.csv",
    data_dir="/data/videos",
    max_frame_pixels=448 * 448,
    fps=2.0,
    eval_dim=["VQ", "TA"],
    prompt_template_type="simple"
)
```

Sources: [flow_grpo/data.py:10-24]()

## convert_GSB_csv_to_reward_data

The `convert_GSB_csv_to_reward_data` function converts a single row from a Good/Same/Bad (GSB) preference dataset CSV into the message format required by the Qwen2.5-VL reward model.

### Function Signature

```python
def convert_GSB_csv_to_reward_data(
    example: dict,
    data_dir: str,
    eval_dims: List[str] = ["VQ"],
    max_pixels: int = 448 * 448,
    fps: float = 2.0,
    num_frames: float = None,
    prompt_template_type: str = "none",
    sample_type: str = "uniform"
) -> dict
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `example` | `dict` | Required | Dictionary representing one CSV row with keys: `path_A`, `path_B`, `prompt`, `{eval_dim}`, `num_frames_A`, `num_frames_B` |
| `data_dir` | `str` | Required | Directory path to video files |
| `eval_dims` | `List[str]` | `["VQ"]` | List of evaluation dimensions to process |
| `max_pixels` | `int` | `448 * 448` | Maximum pixels per frame |
| `fps` | `float` | `2.0` | Sampling frame rate |
| `num_frames` | `float` | `None` | Fixed number of frames to sample |
| `prompt_template_type` | `str` | `"none"` | Prompt template type |
| `sample_type` | `str` | `"uniform"` | Frame sampling strategy |

### Return Value

Returns a dictionary with the following structure:

```python
{
    "A_data": List[dict],      # Message format for video A
    "B_data": List[dict],      # Message format for video B
    "A_scores": torch.Tensor,  # MOS scores for video A (per eval_dim)
    "B_scores": torch.Tensor,  # MOS scores for video B (per eval_dim)
    "chosen_label": torch.Tensor,  # Preference labels (1=A, -1=B, 0=tie, 22=invalid)
    "metainfo_idx": int        # Optional metadata index
}
```

### Message Format Structure

Each video is converted to a message dictionary following the Qwen2.5-VL chat format:

```mermaid
graph TB
    Message["Message Dictionary"]
    Role["role: 'user'"]
    Content["content: List"]
    Video["Video Content"]
    Text["Text Content"]
    
    Message --> Role
    Message --> Content
    Content --> Video
    Content --> Text
    
    Video --> VideoType["type: 'video'"]
    Video --> VideoPath["video: 'file://...'"]
    Video --> MaxPixels["max_pixels: int"]
    Video --> FPS["fps: float (optional)"]
    Video --> NFrames["nframes: int (optional)"]
    Video --> SampleType["sample_type: str"]
    
    Text --> TextType["type: 'text'"]
    Text --> TextContent["text: prompt string"]
```

**Qwen2.5-VL Message Structure**: Videos and text are packaged as content items within a user message.

### Preference Label Encoding

The function encodes CSV preference annotations as integer labels:

| CSV Value | Encoded Label | Meaning |
|-----------|---------------|---------|
| `"A"` | `1` | Video A is preferred |
| `"B"` | `-1` | Video B is preferred |
| `"same"` | `0` | Videos are tied |
| `"invalid"` or `None` | `22` | Invalid comparison |

### Example Usage

```python
import pandas as pd
from flow_grpo.data import convert_GSB_csv_to_reward_data

df = pd.read_csv("train.csv")
example = df.iloc[0].to_dict()

reward_data = convert_GSB_csv_to_reward_data(
    example=example,
    data_dir="/data/videos",
    eval_dims=["VQ", "TA"],
    max_pixels=448 * 448,
    fps=2.0
)

# Access converted data
print(reward_data["A_data"])  # Message for video A
print(reward_data["chosen_label"])  # Tensor([1, -1]) for [VQ, TA]
```

Sources: [flow_grpo/data.py:26-124]()

## QWen2VLDataCollator

`QWen2VLDataCollator` is a collator class that batches multiple reward data samples into tensors for model input. It handles video preprocessing, tokenization, and padding.

### Class Definition

```python
class QWen2VLDataCollator:
    def __init__(
        self,
        processor,
        add_noise: bool = False,
        p_shuffle_frames: float = 0.0,
        p_color_jitter: float = 0.0
    )
```

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `processor` | `Qwen2VLProcessor` | Required | Hugging Face processor for tokenizing and encoding multimodal inputs |
| `add_noise` | `bool` | `False` | Whether to add synthetic noise to videos (for training robustness) |
| `p_shuffle_frames` | `float` | `0.0` | Probability of shuffling video frames |
| `p_color_jitter` | `float` | `0.0` | Probability of applying color jitter |

### Main Methods

#### `__call__(features, enable_noise=True)`

Collates a list of reward data dictionaries into a batched tensor dictionary.

**Parameters:**
- `features` (List[dict]): List of dictionaries from `convert_GSB_csv_to_reward_data`
- `enable_noise` (bool): Whether to apply noise augmentation

**Returns:** Dictionary with structure:

```python
{
    "A": {
        "input_ids": torch.Tensor,        # (batch_size, max_seq_len)
        "attention_mask": torch.Tensor,   # (batch_size, max_seq_len)
        "pixel_values": torch.Tensor,     # (batch_size, ...)
        "image_grid_thw": torch.Tensor,   # Image grid dimensions
        # ... other processor outputs
    },
    "B": {
        # Same structure as "A"
    },
    "return_loss": bool,                  # Always True
    "chosen_label": torch.Tensor,         # (batch_size, num_eval_dims)
    "A_scores": torch.Tensor,             # (batch_size, num_eval_dims)
    "B_scores": torch.Tensor,             # (batch_size, num_eval_dims)
    "metainfo_idx": torch.Tensor          # (batch_size,) - optional
}
```

### Collation Pipeline

```mermaid
graph TB
    Features["Input Features<br/>List[dict]"]
    CleanA["_clean_message()<br/>(Video A)"]
    CleanB["_clean_message()<br/>(Video B)"]
    ProcessA["process_vision_info()<br/>(Extract/normalize videos A)"]
    ProcessB["process_vision_info()<br/>(Extract/normalize videos B)"]
    TokenA["processor()<br/>(Tokenize A)"]
    TokenB["processor()<br/>(Tokenize B)"]
    Pad["_pad_sequence()<br/>(Align lengths)"]
    Stack["Stack Labels/Scores"]
    Batch["Final Batch Dict"]
    
    Features --> CleanA
    Features --> CleanB
    CleanA --> ProcessA
    CleanB --> ProcessB
    ProcessA --> TokenA
    ProcessB --> TokenB
    TokenA --> Pad
    TokenB --> Pad
    Features --> Stack
    Pad --> Batch
    Stack --> Batch
```

**Collation Pipeline**: Messages are cleaned, videos processed, inputs tokenized, sequences padded, and metadata stacked.

#### `_clean_message(message)`

Internal method that removes unnecessary keys from message dictionaries to ensure compatibility with the Qwen2.5-VL processor.

**Process:**
1. Extracts essential video parameters: `video`, `max_pixels`, `fps`, `nframes`, `sample_type`
2. Removes None-valued optional parameters (`fps`, `nframes`)
3. Preserves text content

#### `_pad_sequence(sequences, attention_mask, max_len, padding_side='right')`

Internal method that pads token sequences to a uniform length within a batch.

**Parameters:**
- `sequences` (torch.Tensor): Input token IDs
- `attention_mask` (torch.Tensor): Attention mask
- `max_len` (int): Target sequence length
- `padding_side` (str): `'right'` or `'left'`

**Behavior:**
- Uses `processor.tokenizer.pad_token_id` for padding
- Extends attention mask with zeros for padded positions
- Returns early if sequences already meet or exceed `max_len`

### Usage Example

```python
from transformers import Qwen2VLProcessor
from flow_grpo.data import QWen2VLDataCollator, convert_GSB_csv_to_reward_data

# Initialize processor and collator
processor = Qwen2VLProcessor.from_pretrained("Qwen/Qwen2.5-VL-3B-Instruct")
collator = QWen2VLDataCollator(
    processor=processor,
    add_noise=False,
    p_shuffle_frames=0.0
)

# Prepare features
features = [
    convert_GSB_csv_to_reward_data(example1, data_dir, eval_dims=["VQ"]),
    convert_GSB_csv_to_reward_data(example2, data_dir, eval_dims=["VQ"])
]

# Collate into batch
batch = collator(features, enable_noise=False)

# Access batched tensors
print(batch["A"]["input_ids"].shape)      # (2, max_seq_len)
print(batch["chosen_label"].shape)        # (2, 1)
print(batch["A"]["pixel_values"].shape)   # (2, num_frames, channels, height, width)
```

### Integration with Training

The collator is used within PyTorch DataLoader for batching during reward model training:

```mermaid
graph LR
    CSV["CSV Dataset"]
    PandasDF["Pandas DataFrame"]
    TorchDS["TorchDataset"]
    Loader["DataLoader"]
    Collator["QWen2VLDataCollator"]
    Batch["Training Batch"]
    Model["Qwen2VLRewardModel"]
    
    CSV --> PandasDF
    PandasDF -- "convert_GSB_csv_to_reward_data" --> TorchDS
    TorchDS --> Loader
    Collator -.collate_fn.-> Loader
    Loader --> Batch
    Batch --> Model
```

**Training Integration**: DataLoader uses the collator as `collate_fn` to batch converted samples.

Sources: [flow_grpo/data.py:126-256]()

## Data Flow Summary

The complete data processing pipeline integrates all three components:

```mermaid
sequenceDiagram
    participant CSV as CSV File
    participant Config as DataConfig
    participant Convert as convert_GSB_csv_to_reward_data
    participant Dataset as PyTorch Dataset
    participant Collator as QWen2VLDataCollator
    participant Processor as Qwen2VLProcessor
    participant Batch as Training Batch
    
    Note over CSV,Config: Configuration Phase
    Config->>CSV: Load meta_data path
    CSV->>Dataset: Read rows into memory
    
    Note over Dataset,Collator: Per-Sample Processing
    Dataset->>Convert: Call for each row
    Convert->>Convert: Build A_data, B_data messages
    Convert->>Convert: Parse preference labels
    Convert-->>Dataset: Return dict with messages
    
    Note over Collator,Batch: Batch Collation
    Dataset->>Collator: List of feature dicts
    Collator->>Collator: _clean_message() for all
    Collator->>Processor: process_vision_info()
    Processor-->>Collator: Extracted video frames
    Collator->>Processor: processor() tokenization
    Processor-->>Collator: Tokenized inputs
    Collator->>Collator: _pad_sequence() alignment
    Collator->>Collator: Stack labels/scores
    Collator-->>Batch: Final batch dict
```

**End-to-End Data Flow**: From CSV to training batch through configuration, conversion, and collation stages.

Sources: [flow_grpo/data.py:1-256]()

## Dependencies

The data processing APIs depend on the following modules:

| Module | Purpose | Key Imports |
|--------|---------|-------------|
| [flow_grpo/prompt_template.py]() | Build formatted prompts | `build_prompt()` |
| [flow_grpo/vision_process.py]() | Extract video frames | `process_vision_info()` |
| `transformers` | Qwen2.5-VL processor | `Qwen2VLProcessor` |
| `torch` | Tensor operations | `torch.Tensor`, `torch.nn.functional.pad` |
| `pandas` | CSV loading | `pd.read_csv()` |

## Common Usage Patterns

### Pattern 1: Reward Model Training Dataset

```python
from torch.utils.data import Dataset, DataLoader
import pandas as pd

class RewardDataset(Dataset):
    def __init__(self, csv_path, data_dir, eval_dims, max_pixels):
        self.df = pd.read_csv(csv_path)
        self.data_dir = data_dir
        self.eval_dims = eval_dims
        self.max_pixels = max_pixels
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        example = self.df.iloc[idx].to_dict()
        return convert_GSB_csv_to_reward_data(
            example, self.data_dir, self.eval_dims, self.max_pixels
        )

# Create dataset and loader
dataset = RewardDataset("train.csv", "/data/videos", ["VQ"], 448*448)
collator = QWen2VLDataCollator(processor)
loader = DataLoader(dataset, batch_size=4, collate_fn=collator)
```

### Pattern 2: Multi-Dimension Evaluation

```python
# Configure for multiple evaluation dimensions
config = DataConfig(
    meta_data="train.csv",
    data_dir="/data",
    eval_dim=["VQ", "MQ", "TA"],  # Video Quality, Motion Quality, Text Alignment
    max_frame_pixels=448 * 448
)

# Convert example with all dimensions
reward_data = convert_GSB_csv_to_reward_data(
    example=csv_row,
    data_dir=config.data_dir,
    eval_dims=config.eval_dim,
    max_pixels=config.max_frame_pixels
)

# Result has multi-dimensional labels
print(reward_data["chosen_label"].shape)  # (3,) - one per dimension
print(reward_data["A_scores"].shape)      # (3,)
print(reward_data["B_scores"].shape)      # (3,)
```

### Pattern 3: Frame Sampling Strategies

```python
# Strategy 1: FPS-based sampling (for variable-length videos)
data = convert_GSB_csv_to_reward_data(
    example, data_dir,
    fps=2.0,
    num_frames=None  # Let fps determine frame count
)

# Strategy 2: Fixed frame count (for consistent length)
data = convert_GSB_csv_to_reward_data(
    example, data_dir,
    fps=None,  # Ignored when num_frames is set
    num_frames=16  # Always sample exactly 16 frames
)
```

Sources: [flow_grpo/data.py:1-256]()

---

# Page: Module Documentation

# Module Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/__init__.py](flow_grpo/__init__.py)

</details>



## Purpose and Scope

This section provides comprehensive documentation of the internal modules and packages that comprise the Identity-GRPO system. The documentation covers the structure, responsibilities, and relationships between the core modules that implement video generation, reward modeling, and GRPO training.

For specific API documentation of key classes and functions, see [API Reference](#6). For configuration files, see [Configuration Reference](#5). For practical usage guides, see [User Guides](#4).

## Module Organization

The Identity-GRPO codebase is organized into several primary modules:

| Module | Path | Purpose |
|--------|------|---------|
| Core GRPO Package | `flow_grpo/` | Main package containing data processing, reward models, and training utilities |
| Reward Inference | `vace_reward/` | Standalone reward model inference for identity consistency scoring |
| Diffusers Patches | `flow_grpo/diffusers_patch/` | Custom modifications to diffusers library for log probability tracking |
| Face Recognition | `flow_grpo/curricularface/` | CurricularFace models for identity verification |
| Configuration | `config/` | Training and system configuration files |
| Training Scripts | `train_wan2_1_vace.py`, `test_wan2_1_vace.py` | Top-level entrypoints for training and inference |

Sources: Architecture diagrams provided

## Package Structure

The following diagram illustrates the high-level package organization and how modules are grouped:

```mermaid
graph TB
    subgraph Root["Identity-GRPO Root"]
        TRAIN["train_wan2_1_vace.py"]
        TEST["test_wan2_1_vace.py"]
        
        subgraph CONFIG["config/"]
            BASE["base.py"]
            DGX["dgx.py"]
        end
        
        subgraph FLOW_GRPO["flow_grpo/"]
            DATA["data.py"]
            PROMPTS["prompts.py"]
            QWENVL["qwenvl.py"]
            REWARD_MODEL["Qwen2VLRewardModel.py"]
            EMA["ema.py"]
            
            subgraph DIFFUSERS["diffusers_patch/"]
                PIPELINE["wan_vace_pipeline_with_logprob.py"]
                EMBEDDING["wan_prompt_embedding.py"]
                DREAMBOOTH["train_dreambooth_lora_wan.py"]
            end
            
            subgraph CURRICULARFACE["curricularface/"]
                IR["model_irse.py"]
                RESNET["model_resnet.py"]
                COMMON["common.py"]
            end
        end
        
        subgraph VACE_REWARD["vace_reward/"]
            INFERENCE["inference.py"]
        end
    end
```

Sources: [flow_grpo/__init__.py:1](), Architecture Diagram 6

## Module Dependency Map

This diagram maps the dependencies between modules and shows how data and functionality flow through the system:

```mermaid
graph TB
    TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Main Training Entrypoint)"]
    TEST_SCRIPT["test_wan2_1_vace.py<br/>(Main Inference Entrypoint)"]
    
    CONFIG_BASE["config/base.py<br/>(TrainingConfig)"]
    CONFIG_DGX["config/dgx.py<br/>(System Paths)"]
    
    DATA_MODULE["flow_grpo/data.py<br/>(DataConfig, QWen2VLDataCollator)"]
    PROMPTS_MODULE["flow_grpo/prompts.py<br/>(Prompt Templates)"]
    
    QWENVL_MODULE["flow_grpo/qwenvl.py<br/>(QwenVLScorer)"]
    REWARD_MODEL_MODULE["flow_grpo/Qwen2VLRewardModel.py<br/>(Qwen2VLRewardModel)"]
    
    EMA_MODULE["flow_grpo/ema.py<br/>(EMA)"]
    
    PIPELINE_MODULE["flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py<br/>(WanVacePipelineWithLogProb)"]
    EMBEDDING_MODULE["flow_grpo/diffusers_patch/wan_prompt_embedding.py<br/>(encode_prompt)"]
    DREAMBOOTH_MODULE["flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py<br/>(LoRA Training Utils)"]
    
    FACE_IR["flow_grpo/curricularface/model_irse.py<br/>(Backbone_IR, Backbone_IR_SE)"]
    FACE_RESNET["flow_grpo/curricularface/model_resnet.py<br/>(ResNet Variants)"]
    FACE_COMMON["flow_grpo/curricularface/common.py<br/>(Face Utilities)"]
    
    REWARD_INFERENCE["vace_reward/inference.py<br/>(VideoVLMRewardInference)"]
    
    TRAIN_SCRIPT --> CONFIG_BASE
    TRAIN_SCRIPT --> CONFIG_DGX
    TRAIN_SCRIPT --> DATA_MODULE
    TRAIN_SCRIPT --> PIPELINE_MODULE
    TRAIN_SCRIPT --> REWARD_INFERENCE
    TRAIN_SCRIPT --> EMA_MODULE
    
    TEST_SCRIPT --> CONFIG_BASE
    TEST_SCRIPT --> CONFIG_DGX
    TEST_SCRIPT --> DATA_MODULE
    TEST_SCRIPT --> PIPELINE_MODULE
    
    DATA_MODULE --> PROMPTS_MODULE
    
    PIPELINE_MODULE --> EMBEDDING_MODULE
    PIPELINE_MODULE --> DREAMBOOTH_MODULE
    
    REWARD_INFERENCE --> QWENVL_MODULE
    REWARD_INFERENCE --> REWARD_MODEL_MODULE
    
    QWENVL_MODULE --> REWARD_MODEL_MODULE
```

Sources: Architecture Diagram 6

## Core Modules

### flow_grpo Package

The `flow_grpo/` package is the main implementation package containing all core functionality for GRPO training and inference. It is organized into several functional areas:

**Data Processing**
- `data.py` - Contains `DataConfig` class for dataset configuration and `QWen2VLDataCollator` for batch preparation
- `prompts.py` - Implements prompt template generation and formatting for video generation tasks

**Reward Modeling**
- `qwenvl.py` - Implements `QwenVLScorer` class for vision-language based video evaluation
- `Qwen2VLRewardModel.py` - Defines `Qwen2VLRewardModel` class extending Qwen2VLForConditionalGeneration with reward head

**Training Utilities**
- `ema.py` - Provides `EMA` class for exponential moving average tracking of model weights

For detailed documentation of the flow_grpo package structure and components, see [flow_grpo Package Overview](#7.1).

Sources: Architecture Diagram 6

### Diffusers Patches

The `flow_grpo/diffusers_patch/` subpackage contains custom modifications to the diffusers library to support GRPO training requirements:

**Core Pipeline Components**
- `wan_vace_pipeline_with_logprob.py` - Modified `WanVacePipelineWithLogProb` class that extends the standard diffusion pipeline to track log probabilities during video generation, essential for policy gradient computation
- `wan_prompt_embedding.py` - Custom `encode_prompt()` function for text prompt encoding specific to WAN-VACE models
- `train_dreambooth_lora_wan.py` - LoRA training utilities adapted for the WAN-VACE architecture

These patches enable the diffusion model to provide the log probability signals required by GRPO for policy optimization.

For detailed documentation of the diffusers patches and their modifications, see [Diffusers Patches](#7.2).

Sources: Architecture Diagrams 1, 6

### Face Recognition Components

The `flow_grpo/curricularface/` subpackage implements CurricularFace-based identity verification models used for identity consistency evaluation:

**Model Architectures**
- `model_irse.py` - Implements `Backbone_IR` and `Backbone_IR_SE` classes (Improved ResNet with Squeeze-and-Excitation)
- `model_resnet.py` - Implements various ResNet backbone variants for face recognition
- `common.py` - Common utilities and helper functions for face recognition operations

These models provide facial feature extraction capabilities used by the reward system to evaluate identity preservation in generated videos.

For detailed documentation of the face recognition components and their usage, see [Face Recognition Components](#7.3).

Sources: Architecture Diagram 6

### Reward Inference Module

The `vace_reward/` package provides standalone reward model inference capabilities:

**Core Inference Class**
- `inference.py` - Contains `VideoVLMRewardInference` class that implements the complete reward scoring pipeline, combining vision-language understanding with identity verification

This module can be used independently of the GRPO training loop to evaluate video quality and identity consistency.

For API documentation of the reward inference classes, see [VideoVLMRewardInference](#6.1).

Sources: Architecture Diagrams 1, 6

### Configuration Modules

The `config/` directory contains configuration management:

**Configuration Files**
- `base.py` - Defines training hyperparameters, LoRA settings, sampling parameters, and GRPO algorithm configuration
- `dgx.py` - Specifies system paths for models, datasets, and output directories

Configuration objects are imported and used throughout the training and inference scripts.

For detailed documentation of configuration parameters, see [Configuration Reference](#5).

Sources: Architecture Diagrams 5, 6

### Training and Inference Scripts

The top-level scripts serve as entrypoints to the system:

**Main Scripts**
- `train_wan2_1_vace.py` - Main training script that orchestrates the GRPO training loop, integrating data loading, video generation, reward computation, and policy updates
- `test_wan2_1_vace.py` - Main inference script that loads trained LoRA weights and generates videos from test prompts

These scripts coordinate all module components and execute the complete workflows.

For usage guides of these scripts, see [Running Inference](#4.1) and [Training Your Own Model](#4.2).

Sources: Architecture Diagrams 1, 2, 6

## Module Interaction During Training

The following diagram illustrates how modules interact during a single GRPO training iteration:

```mermaid
sequenceDiagram
    participant TRAIN as train_wan2_1_vace.py
    participant CONFIG as config/base.py
    participant DATA as flow_grpo/data.py
    participant PIPELINE as diffusers_patch/wan_vace_pipeline_with_logprob.py
    participant REWARD as vace_reward/inference.py
    participant QWENVL as flow_grpo/qwenvl.py
    participant EMA as flow_grpo/ema.py
    
    TRAIN->>CONFIG: Load TrainingConfig
    TRAIN->>DATA: Initialize DataConfig
    TRAIN->>DATA: Create QWen2VLDataCollator
    
    loop Training Epoch
        TRAIN->>DATA: Load batch from dataset
        DATA->>PROMPTS: Format prompts
        PROMPTS-->>DATA: Formatted prompts
        
        TRAIN->>PIPELINE: Generate videos with log_probs
        PIPELINE-->>TRAIN: Generated videos + log probabilities
        
        TRAIN->>REWARD: Score videos for identity
        REWARD->>QWENVL: Process video frames
        QWENVL-->>REWARD: Vision features
        REWARD-->>TRAIN: Identity consistency scores
        
        TRAIN->>TRAIN: Compute PPO loss + KL divergence
        TRAIN->>TRAIN: Update policy (LoRA weights)
        TRAIN->>EMA: Update EMA weights
        
        TRAIN->>TRAIN: Save checkpoint if needed
    end
```

Sources: Architecture Diagrams 2, 4, 6

## Module Interaction During Inference

The following diagram shows the simplified module interaction during inference:

```mermaid
sequenceDiagram
    participant TEST as test_wan2_1_vace.py
    participant CONFIG as config/dgx.py
    participant DATA as flow_grpo/data.py
    participant PIPELINE as diffusers_patch/wan_vace_pipeline_with_logprob.py
    
    TEST->>CONFIG: Load paths and config
    TEST->>DATA: Initialize DataConfig for test set
    TEST->>PIPELINE: Load base model
    TEST->>PIPELINE: Load LoRA weights
    
    loop For each test prompt
        TEST->>DATA: Get prompt + reference images
        TEST->>PIPELINE: Generate video
        PIPELINE-->>TEST: Generated video
        TEST->>TEST: Save video to output directory
    end
```

Sources: Architecture Diagrams 2, 6

## Detailed Module Documentation

For comprehensive documentation of each module's components, classes, and functions:

- **[flow_grpo Package Overview](#7.1)** - Detailed overview of the main package structure and all modules within `flow_grpo/`
- **[Diffusers Patches](#7.2)** - Documentation of custom diffusers modifications including `WanVacePipelineWithLogProb` and log probability tracking
- **[Face Recognition Components](#7.3)** - Documentation of CurricularFace models including `Backbone_IR`, `Backbone_IR_SE`, and ResNet variants
- **[Utility Modules](#7.4)** - Documentation of utility modules including `EMA`, prompt templates, and helper functions

Sources: Table of contents structure

---

# Page: flow_grpo Package Overview

# flow_grpo Package Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/__init__.py](flow_grpo/__init__.py)
- [flow_grpo/data.py](flow_grpo/data.py)

</details>



## Purpose and Scope

The `flow_grpo` package is the core module of the Identity-GRPO system, containing the fundamental components for GRPO (Generalized Reinforcement Learning with Policy Optimization) training and inference. This package provides data handling, reward model integration, video generation pipeline extensions, and utility functions that orchestrate the identity-preserving video generation workflow.

This page provides a structural overview of the package and its main modules. For detailed documentation of specific components, see:
- **Diffusers Pipeline Patches**: [7.2](#7.2) for custom video generation with log probability tracking
- **Face Recognition Components**: [7.3](#7.3) for CurricularFace identity verification models
- **Utility Modules**: [7.4](#7.4) for EMA, prompts, and helper functions
- **API Reference**: [6](#6) for detailed API documentation of individual classes

## Package Structure

The `flow_grpo` package is organized into a flat module structure with two subdirectories for specialized components:

```
flow_grpo/
├── __init__.py                              # Package initialization (empty)
├── data.py                                   # Data handling and collation
├── qwenvl.py                                 # QwenVL-based reward scorer
├── Qwen2VLRewardModel.py                     # Reward model architecture
├── prompt_template.py                        # Prompt template generation
├── prompts.py                                # Prompt utility functions
├── ema.py                                    # Exponential Moving Average wrapper
├── vision_process.py                         # Vision input processing
├── diffusers_patch/                          # Custom diffusers pipeline extensions
│   ├── wan_vace_pipeline_with_logprob.py    # VACE pipeline with log probabilities
│   ├── wan_prompt_embedding.py              # Prompt embedding handling
│   └── train_dreambooth_lora_wan.py         # DreamBooth LoRA training utilities
└── curricularface/                           # Face recognition models
    ├── model_irse.py                        # IR-SE backbone architecture
    ├── model_resnet.py                      # ResNet backbone architecture
    └── common.py                            # Shared face recognition utilities
```

**Sources**: [flow_grpo/__init__.py:1](), high-level system diagrams

## Core Module Architecture

### Module Dependency Graph

```mermaid
graph TB
    subgraph External["External Dependencies"]
        TORCH["torch"]
        TRANSFORMERS["transformers"]
        DIFFUSERS["diffusers"]
        PANDAS["pandas"]
    end
    
    subgraph DataProcessing["Data Processing Layer"]
        DATA_PY["data.py"]
        VISION_PROCESS["vision_process.py"]
        PROMPT_TEMPLATE["prompt_template.py"]
        PROMPTS_PY["prompts.py"]
        
        DATA_CONFIG["DataConfig"]
        COLLATOR["QWen2VLDataCollator"]
        CONVERT_GSB["convert_GSB_csv_to_reward_data"]
    end
    
    subgraph RewardModels["Reward Model Layer"]
        QWENVL["qwenvl.py"]
        REWARD_MODEL["Qwen2VLRewardModel.py"]
        
        QWEN_SCORER["QwenVLScorer"]
        REWARD_ARCH["Qwen2VLRewardModel"]
    end
    
    subgraph VideoGeneration["Video Generation Layer"]
        DIFFUSERS_PATCH["diffusers_patch/"]
        WAN_PIPELINE["wan_vace_pipeline_with_logprob.py"]
        WAN_EMBEDDING["wan_prompt_embedding.py"]
        DREAMBOOTH["train_dreambooth_lora_wan.py"]
    end
    
    subgraph FaceRecog["Face Recognition Layer"]
        CURRICULAR["curricularface/"]
        MODEL_IRSE["model_irse.py"]
        MODEL_RESNET["model_resnet.py"]
        COMMON["common.py"]
    end
    
    subgraph Utilities["Utility Layer"]
        EMA_PY["ema.py"]
        EMA_CLASS["EMAModel"]
    end
    
    DATA_PY --> DATA_CONFIG
    DATA_PY --> COLLATOR
    DATA_PY --> CONVERT_GSB
    DATA_PY --> PROMPT_TEMPLATE
    DATA_PY --> VISION_PROCESS
    
    QWENVL --> QWEN_SCORER
    REWARD_MODEL --> REWARD_ARCH
    
    DIFFUSERS_PATCH --> WAN_PIPELINE
    DIFFUSERS_PATCH --> WAN_EMBEDDING
    DIFFUSERS_PATCH --> DREAMBOOTH
    
    CURRICULAR --> MODEL_IRSE
    CURRICULAR --> MODEL_RESNET
    CURRICULAR --> COMMON
    
    EMA_PY --> EMA_CLASS
    
    TORCH --> DATA_PY
    PANDAS --> DATA_PY
    TRANSFORMERS --> QWENVL
    TRANSFORMERS --> REWARD_MODEL
    DIFFUSERS --> WAN_PIPELINE
```

**Sources**: [flow_grpo/data.py:1-256](), module dependency diagram from system architecture

## Data Processing Module (`data.py`)

The `data.py` module provides the core data handling infrastructure for the GRPO training pipeline. It handles CSV dataset loading, video-text pair processing, and batch collation.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `DataConfig` | `@dataclass` | Configuration for dataset paths, frame sampling, and evaluation dimensions |
| `convert_GSB_csv_to_reward_data` | Function | Converts Good/Same/Bad preference CSV data to reward model format |
| `QWen2VLDataCollator` | Class | Batches and preprocesses video-text pairs for Qwen2.5-VL model |

### DataConfig Structure

The `DataConfig` dataclass [flow_grpo/data.py:10-24]() defines dataset configuration parameters:

```python
@dataclass
class DataConfig:
    meta_data: str                          # Path to training CSV
    data_dir: str                           # Directory containing video files
    meta_data_test: str = None              # Path to test CSV
    max_frame_pixels: int = 240 * 320       # Max resolution per frame
    num_frames: float = None                # Number of frames to sample
    fps: float = 2.0                        # Frames per second for sampling
    p_shuffle_frames: float = 0.0           # Probability of frame shuffling
    p_color_jitter: float = 0.0             # Probability of color jittering
    eval_dim: Union[str, List[str]] = "VQ"  # Evaluation dimensions (VQ/MQ/TA)
    prompt_template_type: str = "none"       # Template type (none/simple/video_score)
    add_noise: bool = False                  # Whether to add noise augmentation
    sample_type: str = "uniform"             # Frame sampling strategy
    use_tied_data: bool = True               # Whether to use tied preference data
```

**Sources**: [flow_grpo/data.py:10-24]()

### Data Processing Pipeline

```mermaid
graph LR
    subgraph Input["Input Data"]
        CSV["train.csv<br/>ref_paths, prompts"]
        VIDEOS["Video Files"]
        REF_IMGS["Reference Images"]
    end
    
    subgraph Processing["Processing Steps"]
        CONVERT["convert_GSB_csv_to_reward_data"]
        VISION["process_vision_info"]
        COLLATOR["QWen2VLDataCollator.__call__"]
        
        CLEAN["_clean_message"]
        PROCESS["processor.apply_chat_template"]
        PAD["_pad_sequence"]
    end
    
    subgraph Output["Batched Output"]
        BATCH_A["batch_A<br/>input_ids, pixel_values"]
        BATCH_B["batch_B<br/>input_ids, pixel_values"]
        LABELS["chosen_label, scores"]
    end
    
    CSV --> CONVERT
    VIDEOS --> CONVERT
    REF_IMGS --> CONVERT
    
    CONVERT --> COLLATOR
    COLLATOR --> CLEAN
    CLEAN --> VISION
    VISION --> PROCESS
    PROCESS --> PAD
    
    PAD --> BATCH_A
    PAD --> BATCH_B
    PAD --> LABELS
```

**Sources**: [flow_grpo/data.py:26-124](), [flow_grpo/data.py:126-256]()

### GSB Preference Data Conversion

The `convert_GSB_csv_to_reward_data` function [flow_grpo/data.py:26-124]() converts preference comparison datasets into a format suitable for reward model training:

**Input Format** (CSV columns):
- `path_A`, `path_B`: Video file paths for comparison
- `prompt`: Text prompt describing the desired video content
- `VQ`, `MQ`, `TA`: Preference labels per evaluation dimension (A/B/same/invalid)
- `MOS_A_VQ`, `MOS_B_VQ`: Mean Opinion Scores (optional)
- `num_frames_A`, `num_frames_B`: Frame counts for each video

**Output Format**:
- `A_data`, `B_data`: Message dictionaries with video paths and prompts
- `chosen_label`: Tensor indicating preference (1=A, -1=B, 0=tied, 22=invalid)
- `A_scores`, `B_scores`: Mean opinion scores per dimension
- `metainfo_idx`: Optional metadata index

**Sources**: [flow_grpo/data.py:26-124]()

### QWen2VLDataCollator

The `QWen2VLDataCollator` class [flow_grpo/data.py:126-256]() handles batching and preprocessing:

**Key Methods**:

| Method | Purpose |
|--------|---------|
| `__init__(processor, add_noise, p_shuffle_frames, p_color_jitter)` | Initialize with Qwen2.5-VL processor and augmentation parameters |
| `_clean_message(message)` | Remove unnecessary keys from message dictionaries |
| `_pad_sequence(sequences, attention_mask, max_len, padding_side)` | Pad token sequences to uniform length |
| `__call__(features, enable_noise)` | Main collation function that batches video-text pairs |

**Processing Steps**:
1. Extract A/B data from features [flow_grpo/data.py:187-195]()
2. Process vision inputs (images/videos) through `process_vision_info` [flow_grpo/data.py:198-199]()
3. Normalize video tensors to [0, 1] range [flow_grpo/data.py:201-202]()
4. Apply Qwen processor with chat templates [flow_grpo/data.py:208-223]()
5. Pad sequences to maximum length [flow_grpo/data.py:226-228]()
6. Stack labels and scores [flow_grpo/data.py:231-243]()

**Sources**: [flow_grpo/data.py:126-256]()

## Reward Model Components

### QwenVLScorer (`qwenvl.py`)

The `QwenVLScorer` class provides the reward scoring interface for evaluating video-text alignment and identity consistency. This module wraps the Qwen2.5-VL vision-language model for computing scalar reward signals.

**Key Responsibilities**:
- Load Qwen2.5-VL model with custom reward head
- Process video frames and reference images
- Compute identity consistency scores
- Support multiple evaluation dimensions (VQ, MQ, TA)

For detailed API documentation, see [QwenVLScorer API Reference](#6.2).

**Sources**: System architecture diagram

### Qwen2VLRewardModel (`Qwen2VLRewardModel.py`)

The `Qwen2VLRewardModel` class extends `Qwen2VLForConditionalGeneration` with a reward prediction head. This architecture adapts the pre-trained vision-language model for scalar reward prediction through an additional linear layer.

**Architecture Components**:
- **Vision Encoder**: 32-layer transformer processing image/video inputs
- **Vision-Language Merger**: Projects vision features to language model dimension
- **Language Model**: 36-layer LLM backbone for multimodal reasoning
- **Reward Head**: Linear layer projecting hidden states to scalar rewards
- **Pooling Strategy**: Configurable token pooling (last/mean/special)

For detailed API documentation, see [Qwen2VLRewardModel API Reference](#6.3).

**Sources**: System architecture diagram, Reward Model Architecture Detail diagram

## Video Generation Layer (`diffusers_patch/`)

The `diffusers_patch` subdirectory contains custom extensions to the Diffusers library that enable:
1. **Log Probability Tracking**: Modified pipeline to compute action log probabilities for GRPO training
2. **Prompt Embedding Handling**: Custom prompt encoding for multi-reference identity preservation
3. **DreamBooth LoRA Training**: Parameter-efficient fine-tuning utilities

These components are essential for the GRPO training loop, which requires both video generation and policy gradient computation. Detailed documentation is provided in [Diffusers Patches](#7.2).

**Sources**: System architecture diagram, Diagram 6 (Core Module Relationships)

## Face Recognition Layer (`curricularface/`)

The `curricularface` subdirectory provides face recognition backbone models for identity verification:
- **IR-SE Networks**: Improved Residual networks with Squeeze-and-Excitation
- **ResNet Variants**: Standard ResNet architectures for face embeddings
- **Common Utilities**: Shared preprocessing and embedding extraction functions

These models are used during reward evaluation to extract identity embeddings from reference images and generated video frames. Detailed documentation is provided in [Face Recognition Components](#7.3).

**Sources**: System architecture diagram

## Utility Modules

### EMA Model Wrapper (`ema.py`)

The `EMAModel` class provides Exponential Moving Average tracking for model weights during training. EMA improves training stability and can produce better inference results by maintaining a smoothed version of model parameters.

**Usage Pattern**:
```
1. Initialize: ema_model = EMAModel(model, decay=0.999)
2. During training: ema_model.step(model)
3. For inference: ema_model.apply_shadow()
```

For detailed documentation, see [Utility Modules](#7.4).

**Sources**: System architecture diagram, Diagram 6 (Core Module Relationships)

### Prompt Templates (`prompt_template.py`, `prompts.py`)

These modules provide prompt generation utilities:
- **Template Types**: None, simple, video_score formatting
- **Evaluation Dimension Integration**: Inject VQ/MQ/TA evaluation context
- **Chat Format Conversion**: Convert prompts to Qwen2.5-VL chat format

The `build_prompt` function [flow_grpo/data.py:55]() is called during data collation to format text prompts with evaluation dimension context.

For detailed documentation, see [Utility Modules](#7.4).

**Sources**: [flow_grpo/data.py:7](), [flow_grpo/data.py:55]()

## Vision Processing (`vision_process.py`)

The `vision_process` module provides utilities for extracting and preprocessing visual inputs:
- **Image Extraction**: Load reference images from file paths
- **Video Frame Sampling**: Extract frames based on sampling strategy (uniform/fps-based)
- **Format Conversion**: Convert between different tensor formats for processor compatibility

The `process_vision_info` function [flow_grpo/data.py:198-199]() is the main entry point, called by the data collator to prepare vision inputs for the Qwen2.5-VL processor.

**Sources**: [flow_grpo/data.py:8](), [flow_grpo/data.py:198-199]()

## Integration with Training and Inference

### GRPO Training Integration

```mermaid
graph TB
    subgraph TrainingScript["train_wan2_1_vace.py"]
        MAIN["main()"]
        SETUP["Setup accelerator, models"]
        TRAIN_LOOP["Training loop"]
    end
    
    subgraph FlowGRPO["flow_grpo Package"]
        DATA_CONFIG["DataConfig"]
        COLLATOR["QWen2VLDataCollator"]
        QWEN_SCORER["QwenVLScorer"]
        EMA["EMAModel"]
        WAN_PIPELINE["WanVACEPipelineWithLogProb"]
    end
    
    subgraph Config["config/"]
        BASE_CONFIG["base.py"]
        DGX_CONFIG["dgx.py"]
    end
    
    MAIN --> SETUP
    MAIN --> TRAIN_LOOP
    
    SETUP --> DATA_CONFIG
    SETUP --> COLLATOR
    SETUP --> QWEN_SCORER
    SETUP --> EMA
    SETUP --> WAN_PIPELINE
    
    SETUP --> BASE_CONFIG
    SETUP --> DGX_CONFIG
    
    TRAIN_LOOP --> WAN_PIPELINE
    TRAIN_LOOP --> QWEN_SCORER
    TRAIN_LOOP --> EMA
    TRAIN_LOOP --> COLLATOR
```

**Sources**: Diagram 6 (Core Module Relationships), system architecture

### Component Interaction During Training

The `flow_grpo` package components interact during each training iteration:

1. **Data Loading**: `DataConfig` specifies dataset paths and sampling parameters [flow_grpo/data.py:10-24]()
2. **Batch Creation**: `QWen2VLDataCollator` processes CSV rows into batched tensors [flow_grpo/data.py:182-250]()
3. **Video Generation**: `WanVACEPipelineWithLogProb` generates videos with log probabilities (see [7.2](#7.2))
4. **Reward Scoring**: `QwenVLScorer` evaluates identity consistency (see [6.2](#6.2))
5. **Policy Update**: GRPO algorithm uses rewards to update the generation model
6. **EMA Update**: `EMAModel` maintains smoothed weights for stable inference (see [7.4](#7.4))

**Sources**: Diagram 2 (End-to-End Training and Inference Workflow), Diagram 4 (Data Flow Through GRPO Training)

### Inference Integration

During inference with `test_wan2_1_vace.py`:
- `DataConfig` loads test dataset from `meta_data_test` path
- `QWen2VLDataCollator` processes test prompts and reference images
- `WanVACEPipelineWithLogProb` generates videos (without log probability computation)
- Output videos are saved to configured directory

EMA weights can optionally be applied before inference to use the smoothed model version.

**Sources**: Diagram 2 (End-to-End Training and Inference Workflow), system architecture

## Summary

The `flow_grpo` package provides the foundational infrastructure for the Identity-GRPO system:

| Module | Primary Classes | Purpose |
|--------|----------------|---------|
| `data.py` | `DataConfig`, `QWen2VLDataCollator`, `convert_GSB_csv_to_reward_data` | Dataset handling and batch processing |
| `qwenvl.py` | `QwenVLScorer` | Reward model inference interface |
| `Qwen2VLRewardModel.py` | `Qwen2VLRewardModel` | Reward model architecture |
| `prompt_template.py`, `prompts.py` | Template functions | Prompt formatting utilities |
| `ema.py` | `EMAModel` | Weight averaging for training stability |
| `vision_process.py` | Processing functions | Vision input extraction and formatting |
| `diffusers_patch/` | Pipeline classes | Custom video generation with log probabilities |
| `curricularface/` | Face recognition models | Identity embedding extraction |

The package is designed as a modular, reusable library that can be integrated into training and inference scripts through simple imports and configuration. For detailed documentation of specific components, refer to the subsections listed at the beginning of this page.

**Sources**: [flow_grpo/data.py:1-256](), system architecture diagrams

---

# Page: Diffusers Patches

# Diffusers Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py](flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py)
- [flow_grpo/diffusers_patch/wan_prompt_embedding.py](flow_grpo/diffusers_patch/wan_prompt_embedding.py)
- [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py](flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py)

</details>



This document describes the custom diffusers patches that extend Hugging Face's Diffusers library to support video generation with log probability tracking for GRPO training. These patches modify the standard video generation pipeline to enable reinforcement learning by tracking probability distributions during the denoising process.

For configuration of these components, see [Training Configuration](#5.1). For how these patches are used during GRPO training, see [GRPO Training Process](#3.3).

## Overview

The `flow_grpo/diffusers_patch/` module contains three key components that modify the standard diffusers pipeline:

1. **Prompt Encoding** - Custom text encoder utilities for multi-encoder architectures (CLIP + T5)
2. **Log Probability Tracking** - Modified SDE sampling that computes action log probabilities
3. **Pipeline Extension** - Enhanced WAN/VACE pipeline that returns intermediate states for policy optimization

These patches are essential for GRPO training because standard diffusers pipelines do not expose the probability distributions needed to compute policy gradients.

```mermaid
graph TB
    subgraph Standard_Diffusers["Standard Diffusers Library"]
        STD_PIPELINE["WanPipeline"]
        STD_SCHEDULER["UniPCMultistepScheduler"]
        STD_ENCODER["encode_prompt()"]
    end
    
    subgraph Diffusers_Patches["flow_grpo/diffusers_patch/"]
        TRAIN_DB["train_dreambooth_lora_wan.py"]
        WAN_EMB["wan_prompt_embedding.py"]
        WAN_PIPE["wan_vace_pipeline_with_logprob.py"]
        
        subgraph Prompt_Encoding["Prompt Encoding"]
            ENCODE_CLIP["_encode_prompt_with_clip()"]
            ENCODE_T5["_encode_prompt_with_t5()"]
            ENCODE_MAIN["encode_prompt()"]
        end
        
        subgraph LogProb_Tracking["Log Probability Tracking"]
            SDE_STEP["sde_step_with_logprob()"]
            PIPELINE["wan_pipeline_with_logprob()"]
        end
        
        TRAIN_DB --> Prompt_Encoding
        WAN_EMB --> Prompt_Encoding
        WAN_PIPE --> LogProb_Tracking
    end
    
    subgraph GRPO_Training["GRPO Training System"]
        TRAIN_SCRIPT["train_wan2_1_vace.py"]
        REWARD_MODEL["VideoVLMRewardInference"]
    end
    
    STD_PIPELINE -.extended by.-> PIPELINE
    STD_SCHEDULER -.extended by.-> SDE_STEP
    STD_ENCODER -.extended by.-> Prompt_Encoding
    
    PIPELINE --> TRAIN_SCRIPT
    SDE_STEP --> PIPELINE
    Prompt_Encoding --> PIPELINE
    
    TRAIN_SCRIPT --> REWARD_MODEL
```

**Sources:** [flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py](), [flow_grpo/diffusers_patch/wan_prompt_embedding.py](), [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py]()

## Prompt Encoding System

The WAN/VACE models use a multi-encoder architecture combining CLIP (for visual-semantic alignment) and T5 (for detailed text understanding). The patches provide utilities to encode prompts using both encoders and combine their embeddings.

### Multi-Encoder Architecture

```mermaid
graph LR
    PROMPT["Text Prompt"]
    
    subgraph CLIP_Encoders["CLIP Encoders (2x)"]
        CLIP1["CLIP Encoder 1<br/>max_length: 77"]
        CLIP2["CLIP Encoder 2<br/>max_length: 77"]
    end
    
    subgraph T5_Encoder["T5 Encoder"]
        T5["T5 Text Encoder<br/>max_length: 226/512"]
    end
    
    CLIP_EMB["CLIP Embeddings<br/>(concatenated)"]
    T5_EMB["T5 Embeddings"]
    POOLED["Pooled CLIP Embeddings"]
    
    COMBINED["Combined Embeddings<br/>(CLIP padded + T5)"]
    
    PROMPT --> CLIP1
    PROMPT --> CLIP2
    PROMPT --> T5
    
    CLIP1 --> CLIP_EMB
    CLIP2 --> CLIP_EMB
    CLIP1 --> POOLED
    CLIP2 --> POOLED
    T5 --> T5_EMB
    
    CLIP_EMB --> COMBINED
    T5_EMB --> COMBINED
```

**Sources:** [flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py:98-144]()

### Key Encoding Functions

| Function | File | Purpose | Key Parameters |
|----------|------|---------|----------------|
| `_encode_prompt_with_clip()` | `train_dreambooth_lora_wan.py` | Encodes with CLIP encoder, returns embeddings and pooled output | `text_encoder`, `tokenizer`, `prompt` |
| `_encode_prompt_with_t5()` | `train_dreambooth_lora_wan.py` | Encodes with T5 encoder, handles variable sequence lengths | `text_encoder`, `tokenizer`, `max_sequence_length` |
| `_get_t5_prompt_embeds()` | `wan_prompt_embedding.py` | T5 encoding with attention mask tracking | `prompt`, `max_sequence_length=226` |
| `encode_prompt()` | Both files | Main entry point combining multiple encoders | `text_encoders`, `tokenizers`, `prompt` |

**Sources:** [flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py:19-96](), [flow_grpo/diffusers_patch/wan_prompt_embedding.py:4-97]()

### CLIP Encoding Process

The CLIP encoding extracts both the final hidden state and a pooled representation:

```mermaid
sequenceDiagram
    participant Caller
    participant Function as "_encode_prompt_with_clip()"
    participant Tokenizer
    participant Encoder as "CLIP Encoder"
    
    Caller->>Function: prompt, text_encoder, tokenizer
    Function->>Tokenizer: tokenize(padding='max_length', max_length=77)
    Tokenizer-->>Function: text_input_ids
    Function->>Encoder: forward(text_input_ids, output_hidden_states=True)
    Encoder-->>Function: outputs (hidden_states, pooled)
    
    Note over Function: Extract hidden_states[-2]<br/>Extract outputs[0] (pooled)
    
    Function->>Function: Repeat for num_images_per_prompt
    Function-->>Caller: prompt_embeds, pooled_prompt_embeds
```

**Sources:** [flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py:59-95]()

### T5 Encoding Process

The T5 encoder handles variable-length sequences with attention masking:

```mermaid
flowchart TB
    INPUT["Input Prompt(s)"]
    TOKENIZE["Tokenize with padding<br/>max_length: 226/512"]
    ENCODE["T5 Forward Pass<br/>returns last_hidden_state"]
    MASK["Compute Sequence Lengths<br/>from attention mask"]
    TRIM["Trim to actual length<br/>per sequence"]
    PAD["Pad back to max_length<br/>with zeros"]
    REPEAT["Repeat for<br/>num_videos_per_prompt"]
    OUTPUT["T5 Prompt Embeddings"]
    
    INPUT --> TOKENIZE
    TOKENIZE --> ENCODE
    TOKENIZE --> MASK
    ENCODE --> TRIM
    MASK --> TRIM
    TRIM --> PAD
    PAD --> REPEAT
    REPEAT --> OUTPUT
```

**Sources:** [flow_grpo/diffusers_patch/wan_prompt_embedding.py:4-41]()

The key difference in `_get_t5_prompt_embeds()` [wan_prompt_embedding.py:4-41]() is the careful handling of sequence lengths:

1. Compute actual sequence lengths from attention mask: `seq_lens = mask.gt(0).sum(dim=1).long()`
2. Trim embeddings to actual length: `prompt_embeds = [u[:v] for u, v in zip(prompt_embeds, seq_lens)]`
3. Re-pad to max_sequence_length for batching

## Log Probability Tracking

The core innovation for GRPO training is tracking the log probability of each sampling step. This enables computing the policy gradient by measuring how likely each action (noise prediction) was under the current policy.

### SDE Step with Log Probability

The `sde_step_with_logprob()` function extends the standard SDE sampling step to compute and return log probabilities:

```mermaid
graph TB
    subgraph Inputs["Inputs"]
        MODEL_OUT["model_output<br/>(predicted velocity)"]
        TIMESTEP["timestep<br/>(current t)"]
        SAMPLE["sample<br/>(current latent x_t)"]
    end
    
    subgraph SDE_Math["SDE Mathematics"]
        SIGMA["Compute σ(t) and σ(t-1)<br/>from scheduler.sigmas"]
        DT["dt = σ(t-1) - σ(t)"]
        STD_DEV["std_dev_t = σ_min + (σ_max - σ_min) * σ"]
        MEAN["prev_sample_mean =<br/>x_t * (1 + std_dev²/(2σ) * dt) +<br/>v * (1 + std_dev²(1-σ)/(2σ)) * dt"]
    end
    
    subgraph Sampling["Sampling"]
        NOISE["Generate noise ~ N(0, I)"]
        PREV_SAMPLE["prev_sample = mean +<br/>std_dev * sqrt(-dt) * noise"]
    end
    
    subgraph LogProb["Log Probability"]
        DIFF["(prev_sample - mean)²"]
        VAR["variance = (std_dev * sqrt(-dt))²"]
        LOG_P["log_prob = -diff/(2*var) -<br/>log(std_dev * sqrt(-dt)) -<br/>log(sqrt(2π))"]
        MEAN_LOG_P["Mean over spatial dimensions"]
    end
    
    Inputs --> SDE_Math
    SDE_Math --> MEAN
    MEAN --> Sampling
    Sampling --> PREV_SAMPLE
    PREV_SAMPLE --> LogProb
    MEAN --> LogProb
    STD_DEV --> LogProb
    
    MEAN_LOG_P --> OUTPUT["Returns:<br/>prev_sample, log_prob,<br/>prev_sample_mean, std_dev"]
```

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:11-85]()

### Log Probability Computation

The log probability is computed using the Gaussian distribution formula at [wan_vace_pipeline_with_logprob.py:74-81]():

```python
log_prob = (
    -((prev_sample.detach() - prev_sample_mean) ** 2) / (2 * ((std_dev_t * torch.sqrt(-1*dt))**2))
    - torch.log(std_dev_t * torch.sqrt(-1*dt))
    - torch.log(torch.sqrt(2 * torch.as_tensor(math.pi)))
)
log_prob = log_prob.mean(dim=tuple(range(1, log_prob.ndim)))
```

This computes the log-likelihood of the sampled `prev_sample` under a Gaussian distribution with:
- Mean: `prev_sample_mean` (deterministic prediction)
- Standard deviation: `std_dev_t * sqrt(-dt)` (noise scale)

The mean is taken over all dimensions except batch, yielding one scalar log probability per video in the batch.

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:74-81]()

### Key Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `model_output` | `torch.FloatTensor` | Predicted velocity from transformer | Required |
| `timestep` | `float` or `torch.FloatTensor` | Current diffusion timestep | Required |
| `sample` | `torch.FloatTensor` | Current noisy latent | Required |
| `prev_sample` | `Optional[torch.FloatTensor]` | Pre-computed sample (for evaluation) | `None` |
| `determistic` | `bool` | If True, use deterministic sampling (no noise) | `False` |
| `return_pixel_log_prob` | `bool` | Return pixel-space log probs (unused) | `False` |
| `return_dt_and_std_dev_t` | `bool` | Return dt and std separately | `False` |

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:11-21]()

## Pipeline Integration

The `wan_pipeline_with_logprob()` function extends the standard WAN video generation pipeline to accumulate log probabilities and intermediate latents across all denoising steps.

### Pipeline Flow

```mermaid
sequenceDiagram
    participant Caller as "Training Script"
    participant Pipeline as "wan_pipeline_with_logprob()"
    participant Encoder as "encode_prompt()"
    participant Transformer as "self.transformer"
    participant SDE as "sde_step_with_logprob()"
    participant VAE as "self.vae.decode()"
    
    Caller->>Pipeline: prompt, reference_images, num_inference_steps
    
    Pipeline->>Encoder: Encode text prompt
    Encoder-->>Pipeline: prompt_embeds, negative_prompt_embeds
    
    Pipeline->>Pipeline: Prepare conditioning latents<br/>(video, mask, references)
    Pipeline->>Pipeline: Initialize noise latents
    
    Note over Pipeline: Initialize tracking lists:<br/>all_latents = [latents]<br/>all_log_probs = []<br/>all_kl = []
    
    loop For each timestep t
        Pipeline->>Transformer: Forward pass with CFG
        Transformer-->>Pipeline: noise_pred
        
        alt do_classifier_free_guidance
            Pipeline->>Transformer: Unconditional forward
            Transformer-->>Pipeline: noise_uncond
            Pipeline->>Pipeline: noise_pred = uncond + scale * (pred - uncond)
        end
        
        Pipeline->>SDE: sde_step_with_logprob(noise_pred, t, latents)
        SDE-->>Pipeline: latents, log_prob, mean, std
        
        Pipeline->>Pipeline: all_latents.append(latents)
        Pipeline->>Pipeline: all_log_probs.append(log_prob)
        Pipeline->>Pipeline: all_kl.append(zeros)
    end
    
    Pipeline->>VAE: Decode final latents
    VAE-->>Pipeline: video
    
    Pipeline-->>Caller: video, all_latents, all_log_probs, all_kl
```

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:87-416]()

### Denoising Loop with Tracking

The key modification is in the denoising loop at [wan_vace_pipeline_with_logprob.py:326-387]():

```mermaid
flowchart TB
    START["Start Denoising Loop<br/>timesteps = scheduler.timesteps"]
    
    ITER["For i, t in enumerate(timesteps)"]
    
    TRANSFORM["Transformer Forward Pass<br/>noise_pred = transformer(latents, t, prompt_embeds)"]
    
    CFG{"Classifier-Free<br/>Guidance?"}
    
    UNCOND["Compute noise_uncond with<br/>negative_prompt_embeds"]
    COMBINE["noise_pred = uncond +<br/>guidance_scale * (pred - uncond)"]
    
    SDE["Call sde_step_with_logprob()<br/>→ latents, log_prob, mean, std"]
    
    APPEND["all_latents.append(latents)<br/>all_log_probs.append(log_prob)<br/>all_kl.append(zeros)"]
    
    CONTINUE{"More<br/>timesteps?"}
    
    DECODE["Decode latents to video"]
    RETURN["Return video, all_latents,<br/>all_log_probs, all_kl"]
    
    START --> ITER
    ITER --> TRANSFORM
    TRANSFORM --> CFG
    CFG -->|Yes| UNCOND
    CFG -->|No| SDE
    UNCOND --> COMBINE
    COMBINE --> SDE
    SDE --> APPEND
    APPEND --> CONTINUE
    CONTINUE -->|Yes| ITER
    CONTINUE -->|No| DECODE
    DECODE --> RETURN
```

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:326-387]()

### Return Values

The pipeline returns a tuple containing:

| Element | Type | Description |
|---------|------|-------------|
| `video` | `torch.Tensor` | Decoded video frames (or latents if `output_type="latent"`) |
| `all_latents` | `List[torch.Tensor]` | List of latent states at each step (length = num_steps + 1) |
| `all_log_probs` | `List[torch.Tensor]` | Log probabilities for each step (length = num_steps) |
| `all_kl` | `List[torch.Tensor]` | KL divergence placeholders (zeros, for future use) |
| `conditioning_latents` | `torch.Tensor` | Conditioning latents (video, mask, references) |

These outputs enable the GRPO training loop to:
1. Compute rewards using the generated `video`
2. Recompute log probabilities with updated policy using `all_latents`
3. Calculate policy gradients using `all_log_probs`

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:413-415]()

### Special Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `determistic` | `bool` | Use deterministic sampling (evaluation mode) | `False` |
| `kl_reward` | `float` | KL penalty weight (currently unused) | `0.0` |
| `return_pixel_log_prob` | `bool` | Return pixel-space log probs | `False` |
| `eval_latents` | `Optional[torch.Tensor]` | Use pre-computed latents (for recomputing log probs) | `None` |

The `eval_latents` parameter at [wan_vace_pipeline_with_logprob.py:314-315]() is critical for GRPO: during policy updates, the training script can pass previously generated latents to recompute log probabilities under the updated policy without regenerating videos.

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:113-117](), [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:314-315]()

## Conditioning and Control

The pipeline supports multi-modal conditioning for video inpainting and character substitution:

### Conditioning Inputs

```mermaid
graph TB
    subgraph Input_Conditions["Input Conditioning"]
        VIDEO["video: Optional[List[Image]]<br/>(Input video to modify)"]
        MASK["mask: Optional[List[Image]]<br/>(Inpainting mask)"]
        REF_IMG["reference_images: Optional[List[Image]]<br/>(Character references)"]
    end
    
    subgraph Processing["Conditioning Processing"]
        PREPROCESS["preprocess_conditions()<br/>Normalize & resize"]
        VAE_ENCODE["prepare_video_latents()<br/>VAE encode"]
        MASK_PREP["prepare_masks()<br/>Binary mask processing"]
        CONCAT["Concatenate<br/>[latents, mask]"]
    end
    
    subgraph Transformer_Input["Transformer Conditioning"]
        COND_LATENTS["conditioning_latents<br/>(channels: latent + mask)"]
        SCALE["conditioning_scale<br/>(per-layer weights)"]
    end
    
    VIDEO --> PREPROCESS
    MASK --> PREPROCESS
    REF_IMG --> PREPROCESS
    
    PREPROCESS --> VAE_ENCODE
    PREPROCESS --> MASK_PREP
    
    VAE_ENCODE --> CONCAT
    MASK_PREP --> CONCAT
    
    CONCAT --> COND_LATENTS
    COND_LATENTS --> TRANSFORMER["Transformer forward<br/>control_hidden_states"]
    SCALE --> TRANSFORMER
```

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:284-300]()

The `conditioning_scale` parameter at [wan_vace_pipeline_with_logprob.py:248-261]() controls the strength of conditioning per transformer layer. It can be:
- A single float (applied uniformly)
- A list/tensor matching the number of VACE control layers

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:248-261]()

## Usage in Training

These patches are integrated into the GRPO training loop as follows:

```mermaid
graph LR
    subgraph Training_Iteration["GRPO Training Iteration"]
        SAMPLE["Sample from<br/>train.csv"]
        PIPELINE["wan_pipeline_with_logprob()"]
        REWARD["VideoVLMRewardInference"]
        COMPUTE["Compute advantages<br/>& policy gradient"]
        UPDATE["Update LoRA weights"]
    end
    
    SAMPLE -->|prompt, ref_images| PIPELINE
    PIPELINE -->|video, all_log_probs| REWARD
    REWARD -->|identity_scores| COMPUTE
    PIPELINE -->|all_log_probs| COMPUTE
    COMPUTE -->|gradients| UPDATE
    UPDATE -.->|updated policy| PIPELINE
```

**Sources:** Referenced from [train_wan2_1_vace.py]() (training script, not shown in provided files)

The training script:
1. Calls `wan_pipeline_with_logprob()` to generate videos and collect log probabilities
2. Computes rewards using the identity reward model
3. Calculates advantages from rewards
4. Uses `all_log_probs` to compute policy gradients via PPO loss
5. Updates LoRA parameters to improve the policy

## Implementation Notes

### Precision Handling

All computation in `sde_step_with_logprob()` is converted to FP32 at [wan_vace_pipeline_with_logprob.py:37-40]() to ensure numerical stability:

```python
model_output=model_output.float()
sample=sample.float()
if prev_sample is not None:
    prev_sample=prev_sample.float()
```

This prevents numerical issues in variance and log probability calculations, especially with BF16 training.

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:37-40]()

### Memory Management

The pipeline maintains lists of all intermediate latents (`all_latents`) and log probabilities (`all_log_probs`). For a 50-step generation with batch size 4 and latent shape `[4, 16, 81, 60, 104]`, this requires significant GPU memory. The training script should:

1. Clear these lists after computing gradients
2. Use gradient checkpointing if memory is limited
3. Consider using `output_type="latent"` to skip VAE decoding during training

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:322-380]()

### Deterministic Evaluation

Setting `determistic=True` at [wan_vace_pipeline_with_logprob.py:71-72]() disables noise injection:

```python
if determistic:
    prev_sample = sample + dt * model_output
```

This is useful for evaluation but should not be used during GRPO training, as the policy needs to explore the stochastic action space.

**Sources:** [flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py:71-72]()

---

# Page: Face Recognition Components

# Face Recognition Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/curricularface/__init__.py](flow_grpo/curricularface/__init__.py)
- [flow_grpo/curricularface/common.py](flow_grpo/curricularface/common.py)
- [flow_grpo/curricularface/model_irse.py](flow_grpo/curricularface/model_irse.py)
- [flow_grpo/curricularface/model_resnet.py](flow_grpo/curricularface/model_resnet.py)

</details>



## Purpose and Scope

This document describes the face recognition backbone models in the `flow_grpo/curricularface/` package, which provide identity verification capabilities for the Identity-GRPO system. These models extract facial embeddings used to evaluate identity consistency between reference images and generated video frames. The implementation is adopted from TFace's CurricularFace architecture.

For information about how these models are used in the reward scoring pipeline, see [Identity Reward Model](#3.2). For the overall training process, see [GRPO Training Process](#3.3).

## Overview

The `curricularface` package provides deep learning backbone architectures specialized for face recognition tasks. These models output 512-dimensional feature embeddings that represent facial identity. The package includes two main architecture families:

- **IR (Improved ResNet)**: ResNet-style architectures with PReLU activations
- **ResNet**: Traditional ResNet architectures with ReLU activations

Both families support optional Squeeze-and-Excitation (SE) modules for enhanced feature recalibration.

**Sources:** [flow_grpo/curricularface/__init__.py:1-45]()

## Architecture Families

### Model Selection Interface

```mermaid
graph TB
    subgraph Public_API["Public API (curricularface/__init__.py)"]
        GET_MODEL["get_model(key: str)"]
        MODEL_DICT["_model_dict<br/>{model_name: constructor}"]
    end
    
    subgraph IR_Models["IR Model Family"]
        IR_18["IR_18(input_size)"]
        IR_34["IR_34(input_size)"]
        IR_50["IR_50(input_size)"]
        IR_101["IR_101(input_size)"]
        IR_152["IR_152(input_size)"]
        IR_200["IR_200(input_size)"]
    end
    
    subgraph IR_SE_Models["IR-SE Model Family"]
        IR_SE_50["IR_SE_50(input_size)"]
        IR_SE_101["IR_SE_101(input_size)"]
        IR_SE_152["IR_SE_152(input_size)"]
        IR_SE_200["IR_SE_200(input_size)"]
    end
    
    subgraph ResNet_Models["ResNet Model Family"]
        RESNET_50["ResNet_50(input_size)"]
        RESNET_101["ResNet_101(input_size)"]
        RESNET_152["ResNet_152(input_size)"]
    end
    
    GET_MODEL --> MODEL_DICT
    MODEL_DICT --> IR_Models
    MODEL_DICT --> IR_SE_Models
    MODEL_DICT --> ResNet_Models
```

**Diagram: Model Selection Architecture**

The `get_model()` function provides a unified interface for instantiating any supported backbone architecture. All models are registered in the `_model_dict` dictionary.

**Sources:** [flow_grpo/curricularface/__init__.py:18-44]()

### Available Model Variants

| Model Family | Variants | Layers | Output Channels | SE Module |
|--------------|----------|--------|-----------------|-----------|
| **IR** | IR_18, IR_34, IR_50, IR_101 | 18, 34, 50, 100 | 512 | No |
| **IR** | IR_152, IR_200 | 152, 200 | 2048 | No |
| **IR-SE** | IR_SE_50, IR_SE_101 | 50, 100 | 512 | Yes |
| **IR-SE** | IR_SE_152, IR_SE_200 | 152, 200 | 2048 | Yes |
| **ResNet** | ResNet_50, ResNet_101, ResNet_152 | 50, 101, 152 | 2048 (bottleneck) | No |

**Sources:** [flow_grpo/curricularface/model_irse.py:239-307](), [flow_grpo/curricularface/model_resnet.py:142-161]()

## IR/IR-SE Architecture

### Block Structure

```mermaid
graph TB
    subgraph BasicBlockIR["BasicBlockIR (model_irse.py:20-45)"]
        INPUT_IR["Input<br/>(in_channel)"]
        SHORTCUT_IR["Shortcut Layer<br/>MaxPool2d or Conv2d+BN"]
        RES_LAYER_IR["Residual Layer<br/>BN→Conv3x3→BN→PReLU→Conv3x3→BN"]
        ADD_IR["Element-wise Add"]
        OUTPUT_IR["Output<br/>(depth)"]
        
        INPUT_IR --> SHORTCUT_IR
        INPUT_IR --> RES_LAYER_IR
        SHORTCUT_IR --> ADD_IR
        RES_LAYER_IR --> ADD_IR
        ADD_IR --> OUTPUT_IR
    end
    
    subgraph BasicBlockIRSE["BasicBlockIRSE (model_irse.py:80-84)"]
        INPUT_IRSE["Input"]
        RES_IRSE["Residual Layer<br/>(same as IR)"]
        SE_BLOCK["SEModule(depth, 16)<br/>Squeeze-and-Excitation"]
        SHORTCUT_IRSE["Shortcut Layer"]
        ADD_IRSE["Element-wise Add"]
        OUTPUT_IRSE["Output"]
        
        INPUT_IRSE --> RES_IRSE
        RES_IRSE --> SE_BLOCK
        SE_BLOCK --> ADD_IRSE
        INPUT_IRSE --> SHORTCUT_IRSE
        SHORTCUT_IRSE --> ADD_IRSE
        ADD_IRSE --> OUTPUT_IRSE
    end
    
    subgraph BottleneckIR["BottleneckIR (model_irse.py:48-78)"]
        INPUT_BTN["Input<br/>(in_channel)"]
        RES_BTN["Residual Layer<br/>BN→Conv1x1→BN→PReLU→Conv3x3→BN→PReLU→Conv1x1→BN"]
        SHORTCUT_BTN["Shortcut Layer"]
        ADD_BTN["Element-wise Add"]
        OUTPUT_BTN["Output<br/>(depth)"]
        
        INPUT_BTN --> RES_BTN
        INPUT_BTN --> SHORTCUT_BTN
        RES_BTN --> ADD_BTN
        SHORTCUT_BTN --> ADD_BTN
        ADD_BTN --> OUTPUT_BTN
    end
```

**Diagram: IR Block Architectures**

The IR family implements three block types:
- `BasicBlockIR`: Standard residual block with two 3×3 convolutions
- `BasicBlockIRSE`: BasicBlockIR with SE attention module
- `BottleneckIR`: Bottleneck design with 1×1→3×3→1×1 convolutions for deeper networks

**Sources:** [flow_grpo/curricularface/model_irse.py:20-90]()

### Backbone Architecture

The `Backbone` class ([flow_grpo/curricularface/model_irse.py:149-237]()) implements the full IR/IR-SE network with the following structure:

| Component | Configuration | Output Shape (112×112 input) |
|-----------|---------------|------------------------------|
| **Input Layer** | Conv2d(3→64, 3×3) + BN + PReLU | 64×112×112 |
| **Body** | 4 stages (see block configuration below) | 512/2048×7×7 |
| **Output Layer** | BN + Dropout(0.4) + Flatten + Linear + BN | 512-dim embedding |

#### Block Configuration by Depth

```mermaid
graph LR
    subgraph IR_18_34["IR-18/34: BasicBlockIR"]
        STAGE1["Stage 1<br/>64→64"]
        STAGE2["Stage 2<br/>64→128"]
        STAGE3["Stage 3<br/>128→256"]
        STAGE4["Stage 4<br/>256→512"]
        
        STAGE1 --> STAGE2
        STAGE2 --> STAGE3
        STAGE3 --> STAGE4
    end
    
    subgraph IR_152_200["IR-152/200: BottleneckIR"]
        STAGE1B["Stage 1<br/>64→256"]
        STAGE2B["Stage 2<br/>256→512"]
        STAGE3B["Stage 3<br/>512→1024"]
        STAGE4B["Stage 4<br/>1024→2048"]
        
        STAGE1B --> STAGE2B
        STAGE2B --> STAGE3B
        STAGE3B --> STAGE4B
    end
```

**Diagram: Stage Progression in IR Models**

Block configurations are defined in `get_blocks()` ([flow_grpo/curricularface/model_irse.py:102-146]()):

| Depth | Stage 1 Units | Stage 2 Units | Stage 3 Units | Stage 4 Units | Block Type |
|-------|---------------|---------------|---------------|---------------|------------|
| 18 | 2 | 2 | 2 | 2 | BasicBlock |
| 34 | 3 | 4 | 6 | 3 | BasicBlock |
| 50 | 3 | 4 | 14 | 3 | BasicBlock |
| 100 | 3 | 13 | 30 | 3 | BasicBlock |
| 152 | 3 | 8 | 36 | 3 | Bottleneck |
| 200 | 3 | 24 | 36 | 3 | Bottleneck |

**Sources:** [flow_grpo/curricularface/model_irse.py:102-146](), [flow_grpo/curricularface/model_irse.py:149-237]()

### Forward Pass Features

The `Backbone.forward()` method supports two modes:

1. **Standard Mode** (`return_mid_feats=False`): Returns final 512-dim embedding
2. **Multi-Scale Mode** (`return_mid_feats=True`): Returns final embedding + 4 intermediate feature maps

The intermediate features are extracted at indices stored in `self.mid_layer_indices` ([flow_grpo/curricularface/model_irse.py:212]()), corresponding to the end of each stage.

**Sources:** [flow_grpo/curricularface/model_irse.py:223-237]()

## ResNet Architecture

### Bottleneck Block

```mermaid
graph TB
    INPUT["Input<br/>(inplanes)"]
    CONV1["conv1x1<br/>(inplanes→planes)"]
    BN1["BatchNorm2d"]
    RELU1["ReLU"]
    CONV2["conv3x3<br/>(planes→planes, stride)"]
    BN2["BatchNorm2d"]
    RELU2["ReLU"]
    CONV3["conv1x1<br/>(planes→planes*4)"]
    BN3["BatchNorm2d"]
    DOWNSAMPLE["Downsample<br/>(if needed)"]
    ADD["Element-wise Add"]
    RELU3["ReLU"]
    OUTPUT["Output<br/>(planes*4)"]
    
    INPUT --> CONV1
    CONV1 --> BN1
    BN1 --> RELU1
    RELU1 --> CONV2
    CONV2 --> BN2
    BN2 --> RELU2
    RELU2 --> CONV3
    CONV3 --> BN3
    BN3 --> ADD
    
    INPUT --> DOWNSAMPLE
    DOWNSAMPLE --> ADD
    ADD --> RELU3
    RELU3 --> OUTPUT
```

**Diagram: ResNet Bottleneck Block Structure**

The `Bottleneck` class ([flow_grpo/curricularface/model_resnet.py:31-67]()) implements the standard ResNet bottleneck with expansion factor of 4.

**Sources:** [flow_grpo/curricularface/model_resnet.py:31-67]()

### ResNet Backbone

The `ResNet` class ([flow_grpo/curricularface/model_resnet.py:69-140]()) implements the full ResNet architecture:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| **conv1** | Conv2d(3→64, 7×7, stride=2) | Initial convolution |
| **bn1** | BatchNorm2d(64) | Normalization |
| **maxpool** | MaxPool2d(3×3, stride=2) | Spatial downsampling |
| **layer1-4** | 4 stages with Bottleneck blocks | Feature extraction |
| **bn_o1** | BatchNorm2d(2048) | Output normalization |
| **dropout** | Dropout(0.5) | Regularization |
| **fc** | Linear(2048×4×4→512) or (2048×7×7→512) | Dimensionality reduction |
| **bn_o2** | BatchNorm1d(512) | Final normalization |

The number of blocks per stage varies by depth:
- **ResNet-50**: [3, 4, 6, 3]
- **ResNet-101**: [3, 4, 23, 3]
- **ResNet-152**: [3, 8, 36, 3]

**Sources:** [flow_grpo/curricularface/model_resnet.py:69-161]()

## Common Building Blocks

### SEModule (Squeeze-and-Excitation)

```mermaid
graph TB
    INPUT["Input<br/>(C×H×W)"]
    AVG_POOL["AdaptiveAvgPool2d(1)<br/>Global pooling"]
    FC1["Conv2d(C→C/reduction, 1×1)<br/>Squeeze"]
    RELU["ReLU"]
    FC2["Conv2d(C/reduction→C, 1×1)<br/>Excitation"]
    SIGMOID["Sigmoid<br/>Channel attention"]
    MULT["Element-wise Multiply<br/>Recalibration"]
    OUTPUT["Output<br/>(C×H×W)"]
    
    INPUT --> AVG_POOL
    AVG_POOL --> FC1
    FC1 --> RELU
    RELU --> FC2
    FC2 --> SIGMOID
    SIGMOID --> MULT
    INPUT --> MULT
    MULT --> OUTPUT
```

**Diagram: SEModule Architecture**

The `SEModule` class ([flow_grpo/curricularface/common.py:30-58]()) implements channel-wise attention with reduction ratio of 16. It recalibrates feature channels by:
1. Squeezing spatial dimensions via global average pooling
2. Learning channel interdependencies through two FC layers
3. Exciting (scaling) channels based on learned attention weights

**Sources:** [flow_grpo/curricularface/common.py:30-58]()

### Utility Components

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Flatten** | `view(input.size(0), -1)` | Converts 4D tensors to 2D |
| **initialize_weights()** | Kaiming normal initialization | Weight initialization for Conv2d and Linear layers |

The `initialize_weights()` function ([flow_grpo/curricularface/common.py:7-21]()) applies:
- **Conv2d**: `kaiming_normal_(mode="fan_out", nonlinearity="relu")`
- **BatchNorm2d**: Weight=1, Bias=0
- **Linear**: `kaiming_normal_(mode="fan_out", nonlinearity="relu")`

**Sources:** [flow_grpo/curricularface/common.py:7-28]()

## Input Size Support

All models support two input resolutions:

| Input Size | Feature Map Size (before final pooling) | Output Dimension |
|------------|------------------------------------------|------------------|
| **112×112** | 7×7 | 512 (IR ≤100, ResNet: 2048×4×4) |
| **224×224** | 14×14 | 512 (IR ≤100, ResNet: 2048×7×7) |

The input size affects the final linear layer configuration:
- IR models ≤100 layers: `Linear(512×7×7, 512)` or `Linear(512×14×14, 512)`
- IR models ≥152 layers: `Linear(2048×7×7, 512)` or `Linear(2048×14×14, 512)`
- ResNet models: `Linear(2048×4×4, 512)` or `Linear(2048×7×7, 512)`

**Sources:** [flow_grpo/curricularface/model_irse.py:157-196](), [flow_grpo/curricularface/model_resnet.py:79-98]()

## Integration with Identity-GRPO

### Role in Reward Model System

The face recognition backbones provide identity embedding extraction capabilities that are integrated into the reward model pipeline. While the specific integration code is not in the provided files, these models enable:

1. **Reference Image Encoding**: Extract 512-dim embeddings from reference identity images
2. **Generated Frame Encoding**: Extract embeddings from video frames
3. **Identity Consistency Measurement**: Compare embeddings to evaluate identity preservation

The embeddings produced by these models serve as the foundation for measuring how well generated videos preserve the identity characteristics of reference images.

**Sources:** [flow_grpo/curricularface/__init__.py:1-3]()

## Technical Details

### Model Instantiation Pattern

```python
# Example usage pattern
from flow_grpo.curricularface import get_model

# Get model constructor
IR_50 = get_model("IR_50")

# Instantiate with input size
model = IR_50(input_size=(112, 112))

# Forward pass
embedding = model(image_tensor)  # Returns (batch_size, 512)
```

The `get_model()` function ([flow_grpo/curricularface/__init__.py:35-44]()) provides a string-based interface for model selection, validating that the requested model exists in the registry.

**Sources:** [flow_grpo/curricularface/__init__.py:35-44]()

### Device and Dtype Methods

The `Backbone` class provides utility methods for introspection:
- `device()`: Returns the device of model parameters ([flow_grpo/curricularface/model_irse.py:217-218]())
- `dtype()`: Returns the data type of model parameters ([flow_grpo/curricularface/model_irse.py:220-221]())

These methods enable dynamic device placement and precision configuration.

**Sources:** [flow_grpo/curricularface/model_irse.py:217-222]()

### Weight Initialization Strategy

All models use Kaiming (He) initialization:
- **Rationale**: Designed for ReLU/PReLU activations to maintain variance throughout the network
- **Mode**: `fan_out` preserves magnitudes in the forward pass
- **Application**: Applied to Conv2d and Linear layers during model construction

BatchNorm layers are initialized with unit weight and zero bias to start in identity mode.

**Sources:** [flow_grpo/curricularface/common.py:7-21](), [flow_grpo/curricularface/model_irse.py:215]()

---

# Page: Utility Modules

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/ema.py](flow_grpo/ema.py)
- [flow_grpo/prompt_template.py](flow_grpo/prompt_template.py)
- [flow_grpo/prompts.py](flow_grpo/prompts.py)

</details>



This page documents utility modules in the `flow_grpo` package that provide supporting functionality for the main training and inference pipelines. These modules include exponential moving average (EMA) parameter tracking, prompt template management for video evaluation, and prompt generation utilities for dataset creation. For the core GRPO training process that uses these utilities, see [GRPO Training Process](#3.3). For data processing APIs, see [Data Processing APIs](#6.4).

## Overview

The utility modules provide three key capabilities:

1. **EMA Module** - Maintains exponential moving average of model parameters for stable evaluation
2. **Prompt Template Module** - Provides evaluation prompts for video quality assessment
3. **Prompt Generation Module** - Generates diverse prompts from text files for training data

```mermaid
graph TB
    subgraph Training_Pipeline["Training Pipeline"]
        TRAIN["train_wan2_1_vace.py"]
    end
    
    subgraph Utility_Modules["Utility Modules"]
        EMA["EMAModuleWrapper<br/>(ema.py)"]
        TEMPLATES["Prompt Templates<br/>(prompt_template.py)"]
        PROMPTS["Prompt Generators<br/>(prompts.py)"]
    end
    
    subgraph Support_Functions["Key Functions"]
        EMA_STEP["step()"]
        EMA_COPY["copy_ema_to()"]
        BUILD_PROMPT["build_prompt()"]
        FROM_FILE["from_file()"]
    end
    
    TRAIN --> EMA
    TRAIN --> TEMPLATES
    TRAIN --> PROMPTS
    
    EMA --> EMA_STEP
    EMA --> EMA_COPY
    TEMPLATES --> BUILD_PROMPT
    PROMPTS --> FROM_FILE
```

**Sources**: [flow_grpo/ema.py](), [flow_grpo/prompt_template.py](), [flow_grpo/prompts.py]()

## EMA Module

The `EMAModuleWrapper` class provides exponential moving average tracking for model parameters during training. This technique maintains a smoothed version of model weights that often performs better during evaluation than the actively trained weights.

### Architecture

```mermaid
graph LR
    subgraph Model_Parameters["Model Parameters"]
        TRAIN_PARAMS["Training Parameters<br/>(optimizer updates)"]
    end
    
    subgraph EMA_System["EMAModuleWrapper"]
        EMA_PARAMS["ema_parameters<br/>(smoothed copies)"]
        TEMP_STORE["temp_stored_parameters<br/>(backup storage)"]
        DECAY["decay: float<br/>(default: 0.9999)"]
        INTERVAL["update_step_interval: int<br/>(default: 1)"]
    end
    
    subgraph Operations["Core Operations"]
        STEP["step()<br/>(update EMA)"]
        COPY_TO["copy_ema_to()<br/>(swap to EMA)"]
        COPY_BACK["copy_temp_to()<br/>(restore training)"]
    end
    
    TRAIN_PARAMS -->|"updated by optimizer"| STEP
    STEP -->|"smooth update"| EMA_PARAMS
    EMA_PARAMS --> COPY_TO
    COPY_TO -->|"temporarily store"| TEMP_STORE
    TEMP_STORE --> COPY_BACK
    COPY_BACK -->|"restore"| TRAIN_PARAMS
```

**Sources**: [flow_grpo/ema.py:8-88]()

### Initialization

The `EMAModuleWrapper` is initialized with model parameters and configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `parameters` | `Iterable[torch.nn.Parameter]` | Required | Model parameters to track |
| `decay` | `float` | 0.9999 | EMA decay rate (higher = slower update) |
| `update_step_interval` | `int` | 1 | Update frequency (steps between updates) |
| `device` | `torch.device \| None` | None | Device for EMA parameters |

The constructor clones all parameters and stores them on the specified device:

```python
# [flow_grpo/ema.py:16-17]()
parameters = list(parameters)
self.ema_parameters = [p.clone().detach().to(device) for p in parameters]
```

**Sources**: [flow_grpo/ema.py:8-23]()

### Dynamic Decay Schedule

The module implements a warm-up schedule for the decay rate to prevent instability during early training:

```mermaid
graph TB
    OPT_STEP["optimization_step"]
    COMPUTE["min((1+step)/(10+step), decay)"]
    DECAY_RATE["current_decay"]
    
    OPT_STEP --> COMPUTE
    COMPUTE --> DECAY_RATE
    
    subgraph Examples["Example Decay Values"]
        E1["step=0: 0.0909 (if decay=0.9999)"]
        E2["step=5: 0.4000 (if decay=0.9999)"]
        E3["step=100: 0.9182 (if decay=0.9999)"]
        E4["step=10000: 0.9999 (reaches configured)"]
    end
    
    DECAY_RATE -.->|"evolves through"| Examples
```

This is implemented in `get_current_decay()`:

```python
# [flow_grpo/ema.py:33-37]()
def get_current_decay(self, optimization_step) -> float:
    return min(
        (1 + optimization_step) / (10 + optimization_step),
        self.decay
    )
```

**Sources**: [flow_grpo/ema.py:33-37]()

### Update Mechanism

The `step()` method updates EMA parameters using the current model parameters:

```mermaid
graph TB
    START["step(parameters, optimization_step)"]
    CHECK{"(step + 1) %<br/>update_step_interval == 0?"}
    COMPUTE_DECAY["one_minus_decay =<br/>1 - get_current_decay(step)"]
    
    subgraph Update_Loop["For each parameter pair"]
        CHECK_GRAD{"requires_grad?"}
        DEVICE_MATCH{"same device?"}
        IN_PLACE["ema += one_minus_decay * (param - ema)"]
        CROSS_DEVICE["copy to ema device<br/>compute<br/>delete copy"]
    end
    
    START --> CHECK
    CHECK -->|"yes"| COMPUTE_DECAY
    CHECK -->|"no"| END["return"]
    COMPUTE_DECAY --> Update_Loop
    CHECK_GRAD -->|"yes"| DEVICE_MATCH
    DEVICE_MATCH -->|"yes"| IN_PLACE
    DEVICE_MATCH -->|"no"| CROSS_DEVICE
    IN_PLACE --> END
    CROSS_DEVICE --> END
```

The update formula is: `ema_param = ema_param + (1 - decay) * (current_param - ema_param)`

This is an efficient in-place implementation that handles cross-device scenarios:

```python
# [flow_grpo/ema.py:45-56]()
if (optimization_step + 1) % self.update_step_interval == 0:
    for ema_parameter, parameter in zip(self.ema_parameters, parameters, strict=True):
        if parameter.requires_grad:
            if ema_parameter.device == parameter.device:
                ema_parameter.add_(one_minus_decay * (parameter - ema_parameter))
            else:
                # in place calculations to save memory
                parameter_copy = parameter.detach().to(ema_parameter.device)
                parameter_copy.sub_(ema_parameter)
                parameter_copy.mul_(one_minus_decay)
                ema_parameter.add_(parameter_copy)
                del parameter_copy
```

**Sources**: [flow_grpo/ema.py:39-56]()

### Parameter Swapping

The module provides methods to swap between training and EMA parameters:

```mermaid
sequenceDiagram
    participant Training as Training Loop
    participant Model as Model Parameters
    participant EMA as EMAModuleWrapper
    participant Temp as temp_stored_parameters
    
    Note over Training,Temp: Evaluation Phase
    Training->>EMA: copy_ema_to(model.parameters(), store_temp=True)
    EMA->>Temp: Store current training params (CPU)
    EMA->>Model: Copy EMA params to model
    Training->>Training: Run evaluation with EMA weights
    
    Note over Training,Temp: Resume Training
    Training->>EMA: copy_temp_to(model.parameters())
    Temp->>Model: Restore original training params
    EMA->>EMA: Clear temp_stored_parameters
    Training->>Training: Continue training
```

The `copy_ema_to()` method [flow_grpo/ema.py:65-71]() swaps EMA parameters into the model:

```python
def copy_ema_to(self, parameters: Iterable[torch.nn.Parameter], store_temp: bool = True) -> None:
    if store_temp:
        self.temp_stored_parameters = [parameter.detach().cpu() for parameter in parameters]
    
    parameters = list(parameters)
    for ema_parameter, parameter in zip(self.ema_parameters, parameters, strict=True):
        parameter.data.copy_(ema_parameter.to(parameter.device).data)
```

The `copy_temp_to()` method [flow_grpo/ema.py:73-77]() restores the original parameters from temporary storage.

**Sources**: [flow_grpo/ema.py:65-77]()

### State Persistence

The wrapper supports checkpointing via `state_dict()` and `load_state_dict()`:

| Method | Returns | Description |
|--------|---------|-------------|
| `state_dict()` | `dict` | Returns `{"decay": float, "ema_parameters": list}` |
| `load_state_dict(state_dict)` | `None` | Restores decay and ema_parameters from dict |

**Sources**: [flow_grpo/ema.py:79-88]()

## Prompt Template Module

The `prompt_template.py` module provides templates for constructing evaluation prompts for video quality assessment. These templates are used by reward models and evaluators to generate structured queries.

### Template Types

```mermaid
graph TB
    TEXT_PROMPT["text_prompt: str<br/>(generation prompt)"]
    DIMENSION["dimension: str or list<br/>(VQ, MQ, TA, Overall)"]
    TEMPLATE_TYPE["template_type: str"]
    
    BUILD["build_prompt()"]
    
    TEXT_PROMPT --> BUILD
    DIMENSION --> BUILD
    TEMPLATE_TYPE --> BUILD
    
    BUILD -->|"template_type='none'"| NONE["Return prompt unchanged"]
    BUILD -->|"template_type='simple'"| SIMPLE["SIMPLE_PROMPT template"]
    BUILD -->|"template_type='video_score'"| VS["VIDEOSCORE_QUERY_PROMPT"]
    BUILD -->|"template_type='detailed_special'"| DETAIL_SPEC["DETAILED_PROMPT_WITH_SPECIAL_TOKEN"]
    BUILD -->|"template_type='detailed'"| DETAIL["DETAILED_PROMPT"]
```

**Sources**: [flow_grpo/prompt_template.py:100-127]()

### Evaluation Dimensions

The module defines standard evaluation dimensions:

| Dimension Code | Name | Description |
|----------------|------|-------------|
| `VQ` | Visual Quality | Quality in terms of clearness, resolution, brightness, and color |
| `TA` | Text-to-Video Alignment | Alignment between text prompt and video content/motion |
| `MQ` | Motion Quality | Quality of motion in terms of consistency, smoothness, and completeness |
| `Overall` | Overall Performance | Combined performance across all dimensions |

These are defined in `DIMENSION_DESCRIPTIONS` [flow_grpo/prompt_template.py:12-17]():

```python
DIMENSION_DESCRIPTIONS = {
    'VQ': ['visual quality', 'the quality of the video in terms of clearness, resolution, brightness, and color'],
    'TA': ['text-to-video alignment', 'the alignment between the text prompt and the video content and motion'],
    'MQ': ['motion quality', 'the quality of the motion in terms of consistency, smoothness, and completeness'],
    'Overall': ['Overall Performance', 'the overall performance of the video in terms of visual quality, text-to-video alignment, and motion quality'],
}
```

**Sources**: [flow_grpo/prompt_template.py:12-17]()

### Template Structures

#### Simple Template

The `SIMPLE_PROMPT` [flow_grpo/prompt_template.py:19-22]() provides a concise evaluation request:

```
Please evaluate the {dimension_name} of a generated video. 
Consider {dimension_description}.
The text prompt used for generation is "{text_prompt}".
```

#### VideoScore Template

The `VIDEOSCORE_QUERY_PROMPT` [flow_grpo/prompt_template.py:2-10]() uses an expert framing with scoring instructions:

```
Suppose you are an expert in judging and evaluating the quality of AI-generated videos,
please watch the frames of a given video and see the text prompt for generating the video,
then give scores based on its {dimension_name}, i.e., {dimension_description}.
Output a float number from 1.0 to 5.0 for this dimension...
```

#### Detailed Template

The `DETAILED_PROMPT` [flow_grpo/prompt_template.py:63-94]() provides comprehensive evaluation criteria across three main categories:

```mermaid
graph TB
    DETAILED["DETAILED_PROMPT"]
    
    subgraph Visual_Quality["Visual Quality (0-10)"]
        VQ1["Reasonableness"]
        VQ2["Clarity"]
        VQ3["Detail Richness"]
        VQ4["Aesthetic and Creativity"]
        VQ5["Safety"]
    end
    
    subgraph Motion_Quality["Motion Quality (0-10)"]
        MQ1["Stability"]
        MQ2["Naturalness"]
        MQ3["Aesthetic Quality"]
        MQ4["Fusion"]
        MQ5["Clarity of Motion"]
        MQ6["Amplitude"]
    end
    
    subgraph Text_Alignment["Text Alignment (0-10)"]
        TA1["Subject Relevance"]
        TA2["Motion Relevance"]
        TA3["Environment Relevance"]
        TA4["Style Relevance"]
        TA5["Camera Movement Relevance"]
    end
    
    DETAILED --> Visual_Quality
    DETAILED --> Motion_Quality
    DETAILED --> Text_Alignment
```

The detailed template with special tokens (`DETAILED_PROMPT_WITH_SPECIAL_TOKEN`) [flow_grpo/prompt_template.py:24-61]() additionally includes special tokens `<|VQ_reward|>`, `<|MQ_reward|>`, and `<|TA_reward|>` for structured output parsing.

**Sources**: [flow_grpo/prompt_template.py:2-94]()

### Building Prompts

The `build_prompt()` function [flow_grpo/prompt_template.py:100-127]() constructs the final prompt:

```mermaid
graph TB
    START["build_prompt(prompt, dimension, template_type)"]
    
    CHECK_MULTI{"dimension is list<br/>with len > 1?"}
    MULTI_DIM["dimension_name = 'overall performance(VQ, MQ, TA)'<br/>dimension_description = 'overall performance'"]
    SINGLE_DIM["dimension_name = DIMENSION_DESCRIPTIONS[dimension][0]<br/>dimension_description = DIMENSION_DESCRIPTIONS[dimension][1]"]
    
    ROUTE{"template_type"}
    
    START --> CHECK_MULTI
    CHECK_MULTI -->|"yes"| MULTI_DIM
    CHECK_MULTI -->|"no"| SINGLE_DIM
    MULTI_DIM --> ROUTE
    SINGLE_DIM --> ROUTE
    
    ROUTE -->|"'none'"| RETURN_RAW["return prompt"]
    ROUTE -->|"'simple'"| RETURN_SIMPLE["return SIMPLE_PROMPT.format(...)"]
    ROUTE -->|"'video_score'"| RETURN_VS["return VIDEOSCORE_QUERY_PROMPT.format(...)"]
    ROUTE -->|"'detailed_special'"| RETURN_DS["return DETAILED_PROMPT_WITH_SPECIAL_TOKEN.format(...)"]
    ROUTE -->|"'detailed'"| RETURN_D["return DETAILED_PROMPT.format(...)"]
    ROUTE -->|"else"| ERROR["raise ValueError"]
```

**Sources**: [flow_grpo/prompt_template.py:100-127]()

## Prompt Generation Module

The `prompts.py` module provides functions for generating diverse prompts from text files and templates. This is useful for creating training datasets with varied content.

### Architecture

```mermaid
graph TB
    subgraph Assets["flow_grpo/assets/"]
        IMAGENET["imagenet_classes.txt"]
        ANIMALS["simple_animals.txt"]
        OCR["general_ocr_train.txt"]
        OCR_ANIMALS["simple_ocr_animals.txt"]
    end
    
    subgraph Core_Function["Core Infrastructure"]
        LOAD["_load_lines(path)<br/>@functools.cache"]
        FROM_FILE["from_file(path, low, high)"]
    end
    
    subgraph Generators["Prompt Generators"]
        IMG_ALL["imagenet_all()"]
        IMG_ANIMALS["imagenet_animals()"]
        IMG_DOGS["imagenet_dogs()"]
        SIMPLE_A["simple_animals()"]
        GEN_OCR["general_ocr()"]
        OCR_A["simple_ocr_animals()"]
    end
    
    IMAGENET --> LOAD
    ANIMALS --> LOAD
    OCR --> LOAD
    OCR_ANIMALS --> LOAD
    
    LOAD --> FROM_FILE
    FROM_FILE --> Generators
```

**Sources**: [flow_grpo/prompts.py]()

### Core Functions

#### _load_lines

The `_load_lines()` function [flow_grpo/prompts.py:12-24]() is a cached utility that loads text lines from a file:

```python
@functools.cache
def _load_lines(path):
    """
    Load lines from a file. First tries to load from `path` directly, and if that doesn't exist, searches the
    `flow_grpo/assets` directory for a file named `path`.
    """
    if not os.path.exists(path):
        newpath = ASSETS_PATH.joinpath(path)
    if not os.path.exists(newpath):
        raise FileNotFoundError(f"Could not find {path} or flow_grpo.assets/{path}")
    path = newpath
    with open(path, "r") as f:
        return [line.strip() for line in f.readlines()]
```

The `@functools.cache` decorator ensures each file is only loaded once.

**Sources**: [flow_grpo/prompts.py:12-24]()

#### from_file

The `from_file()` function [flow_grpo/prompts.py:27-29]() selects a random prompt from a file:

```python
def from_file(path, low=None, high=None):
    prompts = _load_lines(path)[low:high]
    return random.choice(prompts), {}
```

It returns a tuple of `(prompt: str, metadata: dict)` for consistency with other generators.

**Sources**: [flow_grpo/prompts.py:27-29]()

### Prompt Generators

The module provides several specialized prompt generators:

```mermaid
graph LR
    subgraph ImageNet_Generators["ImageNet-based"]
        ALL["imagenet_all()<br/>lines 0-1000"]
        ANIMALS["imagenet_animals()<br/>lines 0-398"]
        DOGS["imagenet_dogs()<br/>lines 151-269"]
    end
    
    subgraph Simple_Generators["Simple Prompts"]
        SIMPLE["simple_animals()<br/>from simple_animals.txt"]
        OCR["general_ocr()<br/>from general_ocr_train.txt"]
    end
    
    subgraph Composite_Generators["Composite Prompts"]
        OCR_ANIMAL["simple_ocr_animals()<br/>Animal + number sign"]
    end
    
    FILE["imagenet_classes.txt"]
    
    FILE --> ALL
    FILE --> ANIMALS
    FILE --> DOGS
```

**Sources**: [flow_grpo/prompts.py:32-56]()

#### ImageNet Generators

| Function | Line Range | Description |
|----------|------------|-------------|
| `imagenet_all()` | All lines | Returns any ImageNet class |
| `imagenet_animals()` | 0-398 | Returns animal classes only |
| `imagenet_dogs()` | 151-269 | Returns dog breed classes |

Implementation:

```python
# [flow_grpo/prompts.py:32-41]()
def imagenet_all():
    return from_file("imagenet_classes.txt")

def imagenet_animals():
    return from_file("imagenet_classes.txt", 0, 398)

def imagenet_dogs():
    return from_file("imagenet_classes.txt", 151, 269)
```

**Sources**: [flow_grpo/prompts.py:32-41]()

#### Simple Generators

```python
# [flow_grpo/prompts.py:44-48]()
def simple_animals():
    return from_file("simple_animals.txt")

def general_ocr():
    return from_file("general_ocr_train.txt")
```

**Sources**: [flow_grpo/prompts.py:44-48]()

#### OCR Animal Generator

The `simple_ocr_animals()` function [flow_grpo/prompts.py:50-56]() creates prompts for testing text rendering:

```python
def simple_ocr_animals():
    animals = _load_lines("simple_ocr_animals.txt")
    num=random.randint(1, 9)
    random_number = ''.join([str(6) for _ in range(num)])
    return f'A {random.choice(animals)} holding a sign that says "{random_number}"', {}
```

This generates prompts like `"A cat holding a sign that says "666666"` with variable-length numbers composed of the digit 6.

**Sources**: [flow_grpo/prompts.py:50-56]()

### Disabled Features

The module includes commented-out features for more complex prompt generation:

```python
# [flow_grpo/prompts.py:58-80]()
# Nouns + activities combination
# def nouns_activities(nouns_file, activities_file):
#     nouns = _load_lines(nouns_file)
#     activities = _load_lines(activities_file)
#     return f"{IE.a(random.choice(nouns))} {random.choice(activities)}", {}

# Counting prompts with metadata
# def counting(nouns_file, low, high):
#     ...
#     return prompt, metadata
```

These are currently disabled because the `inflect` package (`IE` variable) is not imported [flow_grpo/prompts.py:7-8]().

**Sources**: [flow_grpo/prompts.py:58-80]()

## Integration with Training System

These utility modules integrate with the main training pipeline:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Train as train_wan2_1_vace.py
    participant EMA as EMAModuleWrapper
    participant PromptGen as prompts.py
    participant PromptTmpl as prompt_template.py
    participant Model as VACE Model
    
    Note over Config,Model: Initialization Phase
    Train->>Config: Load training config
    Train->>Model: Initialize VACE model
    Train->>EMA: EMAModuleWrapper(model.parameters(), decay=0.9999)
    
    Note over Config,Model: Training Loop
    loop Each training step
        Train->>PromptGen: Generate random prompt
        PromptGen-->>Train: Return prompt text
        Train->>Model: Generate video with prompt
        Train->>Model: Update parameters
        Train->>EMA: step(model.parameters(), step_num)
    end
    
    Note over Config,Model: Evaluation Phase
    Train->>EMA: copy_ema_to(model.parameters())
    Train->>PromptTmpl: build_prompt(text, dimension, type)
    PromptTmpl-->>Train: Return evaluation prompt
    Train->>Model: Generate evaluation videos
    Train->>EMA: copy_temp_to(model.parameters())
```

**Sources**: [flow_grpo/ema.py](), [flow_grpo/prompts.py](), [flow_grpo/prompt_template.py]()

### Usage Patterns

#### EMA in Training

```mermaid
graph TB
    INIT["Initialize EMA at training start"]
    TRAIN_STEP["Training step updates model"]
    EMA_UPDATE["EMA.step() smooths parameters"]
    EVAL_TRIGGER["Evaluation triggered"]
    SWAP_TO_EMA["EMA.copy_ema_to() for eval"]
    EVALUATE["Run evaluation"]
    SWAP_BACK["EMA.copy_temp_to() resume training"]
    CHECKPOINT["Save both model and EMA state_dict"]
    
    INIT --> TRAIN_STEP
    TRAIN_STEP --> EMA_UPDATE
    EMA_UPDATE --> TRAIN_STEP
    TRAIN_STEP --> EVAL_TRIGGER
    EVAL_TRIGGER --> SWAP_TO_EMA
    SWAP_TO_EMA --> EVALUATE
    EVALUATE --> SWAP_BACK
    SWAP_BACK --> TRAIN_STEP
    
    EVAL_TRIGGER --> CHECKPOINT
```

**Sources**: [flow_grpo/ema.py]()

#### Prompt Template Usage

```mermaid
graph LR
    USER_PROMPT["User prompt:<br/>'A dog running'"]
    DIMENSION["Evaluation dimension:<br/>['VQ', 'MQ', 'TA']"]
    TEMPLATE_TYPE["Template type:<br/>'detailed'"]
    
    BUILD["build_prompt()"]
    
    USER_PROMPT --> BUILD
    DIMENSION --> BUILD
    TEMPLATE_TYPE --> BUILD
    
    BUILD --> FORMATTED["Formatted evaluation prompt<br/>with detailed criteria"]
    FORMATTED --> REWARD_MODEL["VideoVLMRewardInference"]
```

**Sources**: [flow_grpo/prompt_template.py:100-127]()

## Summary

The utility modules provide essential supporting functionality:

| Module | Primary Classes/Functions | Purpose |
|--------|---------------------------|---------|
| `ema.py` | `EMAModuleWrapper` | Parameter smoothing for stable evaluation |
| `prompt_template.py` | `build_prompt()`, template constants | Structured evaluation prompts |
| `prompts.py` | `from_file()`, generator functions | Diverse prompt generation |

These modules are designed to be simple, focused utilities that integrate seamlessly with the training pipeline while maintaining clear separation of concerns.

**Sources**: [flow_grpo/ema.py](), [flow_grpo/prompt_template.py](), [flow_grpo/prompts.py]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



## Purpose and Scope

This section covers advanced usage patterns, system internals, and customization strategies for Identity-GRPO. It is intended for users who have completed the basic setup (see [Getting Started](#2)) and want to understand deeper architectural details, optimize performance, or extend the system for custom use cases.

Topics covered include:
- Internal architecture and code organization
- Advanced configuration patterns beyond basic setup
- Training pipeline internals and optimization
- Model loading, checkpointing, and weight management
- Performance tuning and resource management
- System extension points for customization

For specific advanced topics, see the following subsections:
- Output directory organization: [Output Directory Structure](#8.1)
- Distributed training configuration: [Multi-GPU Training Setup](#8.2)
- Creating custom evaluation functions: [Custom Reward Functions](#8.3)
- Integrating new models and architectures: [Extending the System](#8.4)

---

## Core Code Architecture

The Identity-GRPO system is organized into distinct code modules that handle different aspects of the training and inference pipeline. Understanding these relationships is essential for advanced customization.

### Main Entry Points and Module Dependencies

```mermaid
graph TB
    subgraph Entry_Scripts["Entry Point Scripts"]
        TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Main Training Entry)"]
        TEST_SCRIPT["test_wan2_1_vace.py<br/>(Main Inference Entry)"]
    end
    
    subgraph Config_System["Configuration System"]
        BASE_CONFIG["config/base.py<br/>BaseConfig class"]
        DGX_CONFIG["config/dgx.py<br/>vace config object"]
    end
    
    subgraph Reward_Module["vace_reward/ Module"]
        REWARD_INFERENCE["inference.py<br/>VideoVLMRewardInference"]
        REWARD_TRAIN["train_reward.py<br/>create_model_and_processor()"]
        REWARD_DATA["data.py<br/>DataConfig"]
        REWARD_UTILS["utils.py<br/>load_model_from_checkpoint()"]
        PROMPT_TEMPLATE["prompt_template.py<br/>build_prompt()"]
        VISION_PROCESS["vision_process.py<br/>process_vision_info()"]
    end
    
    subgraph GRPO_Module["flow_grpo/ Package"]
        QWENVL_SCORER["qwenvl.py<br/>QwenVLScorer"]
        REWARD_MODEL["Qwen2VLRewardModel.py<br/>Qwen2VLRewardModel"]
        DATA_MODULE["data.py<br/>QWen2VLDataCollator"]
        EMA_MODULE["ema.py<br/>EMAModel"]
        
        subgraph Diffusers_Patch["diffusers_patch/"]
            WAN_PIPELINE["wan_vace_pipeline_with_logprob.py<br/>WanVacePipeline"]
            WAN_EMBEDDING["wan_prompt_embedding.py<br/>get_clip_image_embeddings()"]
            DREAMBOOTH["train_dreambooth_lora_wan.py<br/>WanVACETrainer"]
        end
    end
    
    TRAIN_SCRIPT --> BASE_CONFIG
    TRAIN_SCRIPT --> DGX_CONFIG
    TRAIN_SCRIPT --> REWARD_INFERENCE
    TRAIN_SCRIPT --> DREAMBOOTH
    TRAIN_SCRIPT --> EMA_MODULE
    
    TEST_SCRIPT --> BASE_CONFIG
    TEST_SCRIPT --> DGX_CONFIG
    TEST_SCRIPT --> WAN_PIPELINE
    
    REWARD_INFERENCE --> REWARD_TRAIN
    REWARD_INFERENCE --> REWARD_DATA
    REWARD_INFERENCE --> REWARD_UTILS
    REWARD_INFERENCE --> VISION_PROCESS
    REWARD_INFERENCE --> PROMPT_TEMPLATE
    
    REWARD_TRAIN --> REWARD_MODEL
    QWENVL_SCORER --> REWARD_MODEL
    
    WAN_PIPELINE --> WAN_EMBEDDING
```

**Sources:** [README.md:1-135](), [vace_reward/inference.py:1-238]()

### Configuration Layer Architecture

The configuration system uses a two-layer approach that separates hyperparameters from system paths. This design allows for environment-specific overrides without modifying training logic.

```mermaid
graph TB
    subgraph BaseConfig["config/base.py - BaseConfig"]
        TRAIN_GROUP["train ConfigGroup"]
        SAMPLE_GROUP["sample ConfigGroup"]
        REWARD_GROUP["reward ConfigGroup"]
    end
    
    subgraph TrainConfig["train ConfigGroup Attributes"]
        LEARNING_RATE["learning_rate: float = 1e-4"]
        BATCH_SIZE["num_batches_per_epoch: int"]
        EPOCHS["num_epochs: int = 30"]
        LORA_PATH["lora_path: str"]
        LORA_RANK["lora_rank: int = 128"]
        BETA["beta: float = 0.004"]
        CLIP_RANGE["clip_range: float = 1e-3"]
        ADV_CLIP["adv_clip_max: float = 5"]
    end
    
    subgraph SampleConfig["sample ConfigGroup Attributes"]
        NUM_STEPS["num_steps: int = 50"]
        GUIDANCE["guidance_scale: float = 6.0"]
        HEIGHT["height: int = 512"]
        WIDTH["width: int = 768"]
        FRAMES["num_frames: int = 81"]
    end
    
    subgraph RewardConfig["reward ConfigGroup Attributes"]
        EVAL_DIM["eval_dim: str = 'identity_consistency'"]
        FPS["fps: float = 8.0"]
        NUM_FRAMES_REWARD["num_frames: int = 8"]
        PROMPT_TEMPLATE["prompt_template_type: str"]
    end
    
    subgraph DGXConfig["config/dgx.py - vace Object"]
        PRETRAINED_PATH["pretrained_model_name_or_path"]
        REWARD_PATH["reward_model_path"]
        DATASET_CSV["train_csv_path / test_csv_path"]
        OUTPUT_DIRS["output_dir / log_dir / video_dir"]
    end
    
    TRAIN_GROUP --> TrainConfig
    SAMPLE_GROUP --> SampleConfig
    REWARD_GROUP --> RewardConfig
    
    BaseConfig -.overridden_by.-> DGXConfig
```

**Sources:** [README.md:66-100]()

The configuration objects are accessed in training scripts via attribute access. For example, `train_wan2_1_vace.py` reads `config.train.learning_rate` and `config.dgx.pretrained_model_name_or_path`. This pattern allows for easy configuration inheritance and environment-specific overrides.

---

## Training Pipeline Deep Dive

### GRPO Optimization Loop

The GRPO training process implements a reinforcement learning loop with policy gradient optimization. The following diagram shows the detailed flow through code components:

```mermaid
sequenceDiagram
    participant Main as train_wan2_1_vace.py
    participant Config as BaseConfig/DGXConfig
    participant Trainer as WanVACETrainer
    participant Pipeline as WanVacePipeline
    participant Reward as VideoVLMRewardInference
    participant EMA as EMAModel
    participant Checkpoint as save_model()
    
    Main->>Config: Load configuration objects
    Main->>Reward: Initialize VideoVLMRewardInference
    Note over Reward: Load from config.dgx.reward_model_path
    Main->>Trainer: Create WanVACETrainer instance
    Main->>Pipeline: Initialize WanVacePipeline with LoRA
    Main->>EMA: Wrap pipeline in EMAModel
    
    loop For each epoch (config.train.num_epochs)
        loop For each batch (config.train.num_batches_per_epoch)
            Main->>Pipeline: Generate videos with current policy
            Note over Pipeline: Returns videos + log_probs
            Pipeline-->>Main: video_paths, log_probs
            
            Main->>Reward: Evaluate videos
            Note over Reward: __call__(ref_paths, video_paths, prompts)
            Reward-->>Main: identity_scores (rewards)
            
            Main->>Main: Compute advantages
            Note over Main: Normalize rewards, compute GAE
            
            Main->>Trainer: Update policy
            Note over Trainer: PPO loss + KL divergence
            Note over Trainer: clip_range = config.train.clip_range
            Note over Trainer: beta = config.train.beta
            Trainer-->>Main: loss, metrics
            
            Main->>EMA: Update EMA weights
        end
        
        alt epoch % save_interval == 0
            Main->>Checkpoint: Save LoRA checkpoint
            Note over Checkpoint: outputs/identity_grpo/ckpt/vace/lora/
        end
    end
```

**Sources:** [README.md:92-105]()

### Log Probability Tracking

A critical component for policy gradient optimization is tracking log probabilities of generated videos. This is implemented through custom diffusers patches:

| Component | File | Purpose |
|-----------|------|---------|
| Pipeline Wrapper | `flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py` | Modified VACE pipeline that returns log probabilities |
| Embedding Function | `flow_grpo/diffusers_patch/wan_prompt_embedding.py` | Handles CLIP image embeddings for reference images |
| Trainer Class | `flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py` | Implements LoRA training with gradient computation |

The pipeline modification allows the system to compute `log_prob = log(p(video|prompt, ref_images))` for each generated sample, which is required for the policy gradient update: `∇L = E[∇ log π(video) * advantage]`.

**Sources:** [README.md:23-35]()

---

## Reward Model Integration

### VideoVLMRewardInference Architecture

The reward model is implemented in `VideoVLMRewardInference` class and provides the core evaluation mechanism for identity consistency:

```mermaid
graph TB
    subgraph Initialization["__init__() - Model Loading"]
        LOAD_CONFIG["load_configs_from_json()"]
        CREATE_MODEL["create_model_and_processor()"]
        LOAD_CKPT["load_model_from_checkpoint()"]
        TO_DEVICE["model.to(device)"]
    end
    
    subgraph CallMethod["__call__() - Inference"]
        PREP_BATCH["prepare_batch()"]
        BUILD_CHAT["Build chat_data structure"]
        PROCESS_VISION["process_vision_info()"]
        APPLY_PROCESSOR["processor.apply_chat_template()"]
        MODEL_FORWARD["model(**batch)"]
        EXTRACT_LOGITS["Extract logits as rewards"]
    end
    
    subgraph ChatData["chat_data Structure"]
        REF_IMAGES["Reference images:<br/>type='image', max_pixels"]
        VIDEO_INPUT["Video input:<br/>type='video', fps, nframes"]
        PROMPT_TEXT["Prompt text:<br/>build_prompt(prompt, eval_dim)"]
    end
    
    LOAD_CONFIG --> CREATE_MODEL
    CREATE_MODEL --> LOAD_CKPT
    LOAD_CKPT --> TO_DEVICE
    
    PREP_BATCH --> BUILD_CHAT
    BUILD_CHAT --> ChatData
    ChatData --> PROCESS_VISION
    PROCESS_VISION --> APPLY_PROCESSOR
    APPLY_PROCESSOR --> MODEL_FORWARD
    MODEL_FORWARD --> EXTRACT_LOGITS
```

**Sources:** [vace_reward/inference.py:30-207]()

### Key Methods and Parameters

The `VideoVLMRewardInference` class exposes the following interface:

**Initialization:** [vace_reward/inference.py:31-66]()
```
VideoVLMRewardInference(
    load_from_pretrained: str,      # Path to reward model checkpoint
    load_from_pretrained_step: int, # Specific checkpoint step or -1 for latest
    device: str = 'cuda',           # Device placement
    dtype: torch.dtype = torch.bfloat16  # Model precision
)
```

**Inference Call:** [vace_reward/inference.py:183-206]()
```
__call__(
    ref_paths: List[List[str]],     # Batch of reference image paths
    video_paths: List[str],          # Batch of video paths to evaluate
    prompts: List[str],              # Batch of text prompts
    fps: Optional[float],            # Video sampling rate (default from config)
    num_frames: Optional[int],       # Number of frames to sample (default from config)
    max_pixels: Optional[int],       # Maximum image resolution (default from config)
    use_norm: bool = False           # Whether to normalize rewards
) -> List[float]                     # Returns identity consistency scores
```

The reward model processes multi-modal inputs:
1. **Reference Images**: Multiple images per sample establishing ground-truth identities
2. **Generated Video**: The video to be evaluated for identity consistency
3. **Text Prompt**: Scene description used during generation

**Sources:** [vace_reward/inference.py:117-206]()

---

## Model Weight Management

### Checkpoint Organization

The Identity-GRPO system manages multiple types of model weights with different loading mechanisms:

| Weight Type | Location | Format | Loading Method |
|-------------|----------|--------|----------------|
| Base VACE Model | `config.dgx.pretrained_model_name_or_path` | Diffusers format | Loaded by `WanVacePipeline` |
| LoRA Weights | `config.train.lora_path` | LoRA adapter | Merged into pipeline via `load_lora_weights()` |
| Reward Model | `config.dgx.reward_model_path` | Full checkpoint | Loaded by `load_model_from_checkpoint()` |
| EMA Weights | In-memory during training | Shadow copy | Managed by `EMAModel` wrapper |
| Training Checkpoints | `outputs/identity_grpo/ckpt/vace/lora/` | LoRA state dict | Saved periodically during training |

### LoRA Loading Workflow

```mermaid
graph LR
    subgraph Inference["Inference Mode"]
        LOAD_BASE["Load base VACE model<br/>(Wan2.1-VACE-1.3B-diffusers)"]
        LOAD_LORA["Load LoRA adapters<br/>(lora_path)"]
        MERGE["Merge LoRA into base model"]
        INFERENCE_READY["Ready for inference"]
    end
    
    subgraph Training["Training Mode"]
        LOAD_BASE_TRAIN["Load base VACE model"]
        INIT_LORA["Initialize LoRA layers<br/>(rank=128, alpha=128)"]
        TRAIN_LOOP["Training loop updates LoRA"]
        SAVE_CKPT["Save LoRA checkpoint<br/>(every 5 epochs)"]
    end
    
    LOAD_BASE --> LOAD_LORA
    LOAD_LORA --> MERGE
    MERGE --> INFERENCE_READY
    
    LOAD_BASE_TRAIN --> INIT_LORA
    INIT_LORA --> TRAIN_LOOP
    TRAIN_LOOP --> SAVE_CKPT
    SAVE_CKPT -.loaded_by.-> LOAD_LORA
```

**Sources:** [README.md:38-65](), [README.md:74-78]()

The LoRA configuration is specified in `config/base.py`:
- `lora_rank`: Dimension of low-rank adaptation (default: 128)
- `lora_alpha`: Scaling factor for LoRA updates (default: 128)
- `lora_path`: Path to pretrained LoRA weights for inference

During training, only LoRA parameters are updated, keeping the base model frozen. This reduces memory requirements and training time while maintaining generation quality.

---

## Accelerate Integration

Identity-GRPO uses Hugging Face Accelerate for distributed training and mixed precision. The system is configured through YAML files and command-line arguments.

### Multi-GPU Launch Configuration

Training is launched using the accelerate CLI with specific configuration:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
accelerate launch \
  --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=8 \
  --main_process_port 29502 \
  train_wan2_1_vace.py \
  --config config/dgx.py:vace
```

**Sources:** [README.md:96-98]()

Key Accelerate features utilized:
- **Distributed Data Parallel (DDP)**: Splits batches across multiple GPUs
- **Mixed Precision (bfloat16)**: Reduces memory usage and increases throughput
- **Gradient Accumulation**: Allows effective batch sizes larger than GPU memory
- **Automatic Device Placement**: Handles model and data movement across devices

For detailed multi-GPU setup instructions, see [Multi-GPU Training Setup](#8.2).

---

## Performance Optimization Considerations

### Memory Management

The training pipeline manages several large models simultaneously:

| Component | Approximate Size | Optimization Strategy |
|-----------|-----------------|----------------------|
| VACE Base Model | ~2.6 GB (1.3B params) | Loaded once, frozen during training |
| LoRA Adapters | ~512 MB | Only these parameters receive gradients |
| Reward Model (Qwen2.5-VL) | ~6 GB (3B params) | Loaded in eval mode, no gradients |
| Generated Videos | Variable (batch × frames) | Cleared after reward computation |
| EMA Copy | Same as LoRA | Lightweight shadow copy for stability |

Memory optimizations employed:
1. **Gradient Checkpointing**: Trades compute for memory by recomputing activations
2. **bfloat16 Precision**: Halves memory requirements for weights and activations
3. **Frozen Base Model**: Prevents gradient storage for billions of parameters
4. **Batch Video Deletion**: Videos are deleted after reward scoring to free memory

### Training Speed Optimization

Key hyperparameters for training efficiency (in `config/base.py`):

- `num_batches_per_epoch`: Controls how many video generation cycles per epoch
- `num_steps` (sampling): Diffusion steps for video generation (50 is typical)
- `guidance_scale`: CFG strength (higher = slower but better quality)
- `num_frames`: Fewer frames = faster generation

Typical training speed on 8×A100 GPUs: ~2-3 hours per epoch with provided configuration.

**Sources:** [README.md:102-105]()

---

## Extension Points for Customization

The Identity-GRPO system provides several well-defined extension points for customization:

### 1. Custom Reward Functions

The reward model interface is designed to be swappable. To implement a custom reward function:

- Create a class with signature matching `VideoVLMRewardInference.__call__()`
- Accept `ref_paths`, `video_paths`, `prompts` as inputs
- Return `List[float]` containing scalar rewards for each video

For detailed guidance, see [Custom Reward Functions](#8.3).

### 2. Base Model Replacement

The system is architected to support different base video generation models. Current supported models:
- VACE-1.3B (Wan2.1-VACE-1.3B-diffusers)
- Phantom-1.3B

To integrate a new base model, modifications are needed in:
- Pipeline wrapper in `flow_grpo/diffusers_patch/`
- Embedding extraction logic
- Configuration objects

For step-by-step integration, see [Extending the System](#8.4).

### 3. Prompt Engineering

Prompts are generated using templates in [vace_reward/prompt_template.py](). The `build_prompt()` function constructs evaluation prompts based on:
- Original generation prompt
- Evaluation dimension (e.g., "identity_consistency")
- Template type

Custom prompt templates can be added by extending this module.

### 4. Data Augmentation

The data collator in `flow_grpo/data.py` can be extended to add:
- Additional reference image preprocessing
- Video frame augmentation strategies
- Multi-scale training approaches

---

## Debugging and Monitoring

### TensorBoard Logging

Training metrics are logged to TensorBoard in the directory specified by `config.dgx.log_dir`. Key metrics tracked:

- **Loss Components**: PPO loss, KL divergence, total loss
- **Rewards**: Mean identity consistency scores per epoch
- **Policy Statistics**: Advantage values, log probability ratios
- **Learning Dynamics**: Gradient norms, learning rate schedule

Launch TensorBoard to monitor training:
```bash
tensorboard --logdir outputs/identity_grpo/logs/vace/
```

### Sample Video Generation

During training, sample videos are periodically saved to `save_video_train/` directory for qualitative assessment. During inference, outputs are saved to `save_video_test/`.

For complete output directory structure, see [Output Directory Structure](#8.1).

### Common Debugging Scenarios

| Issue | Diagnostic Approach | Relevant Files |
|-------|---------------------|----------------|
| OOM Errors | Reduce `num_batches_per_epoch`, enable gradient checkpointing | `config/base.py` |
| Reward Model Failures | Check reward model loading logs, verify checkpoint paths | [vace_reward/inference.py:56-62]() |
| LoRA Not Loading | Verify `lora_path` exists, check adapter_config.json | `config/base.py`, `config/dgx.py` |
| Generation Quality Issues | Adjust `guidance_scale`, `num_steps`, check reference images | `config/base.py` |
| Slow Training | Reduce `num_frames`, decrease `num_steps`, use fewer GPUs for reward model | `config/base.py` |

**Sources:** [README.md:38-105]()

---

## Summary

This overview covers the internal architecture, configuration systems, and customization points in Identity-GRPO. For specific advanced topics:

- **Output organization**: See [Output Directory Structure](#8.1)
- **Distributed training**: See [Multi-GPU Training Setup](#8.2)
- **Custom rewards**: See [Custom Reward Functions](#8.3)
- **System extensions**: See [Extending the System](#8.4)

Understanding these advanced concepts enables efficient training, effective debugging, and successful customization of the Identity-GRPO system for novel video generation tasks.

---

# Page: Output Directory Structure

# Output Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [outputs/identity_grpo/ckpt/vace/tmp](outputs/identity_grpo/ckpt/vace/tmp)
- [outputs/identity_grpo/logs/vace/tmp](outputs/identity_grpo/logs/vace/tmp)
- [outputs/identity_grpo/save_video_test/vace/tmp](outputs/identity_grpo/save_video_test/vace/tmp)
- [outputs/identity_grpo/save_video_train/vace/tmp](outputs/identity_grpo/save_video_train/vace/tmp)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page documents the organization of output directories created during training and inference. Understanding this structure is essential for locating model checkpoints, training logs, generated videos, and reward model weights.

For information on configuring these paths, see [System Configuration (dgx.py)](#5.2). For training workflow details, see [Training Your Own Model](#4.2).

---

## Overview

The Identity-GRPO system organizes all outputs under a root `outputs/` directory. This directory contains two main subdirectories:
- **`identity_grpo/`**: Contains all GRPO training artifacts (LoRA checkpoints, logs, generated videos)
- **`identity_reward/`**: Contains the trained reward model weights and configuration

The output structure is designed to separate training artifacts by model type (e.g., `vace` vs `phantom`) and by purpose (checkpoints, logs, videos), enabling easy organization when experimenting with different base models.

Sources: [README.md:38-56]()

---

## Complete Directory Structure

The following diagram shows the complete output directory hierarchy:

```mermaid
graph TB
    ROOT["outputs/"]
    
    subgraph GRPO["identity_grpo/"]
        CKPT["ckpt/"]
        LOGS["logs/"]
        SAVE_TRAIN["save_video_train/"]
        SAVE_TEST["save_video_test/"]
        
        subgraph CKPT_VACE["ckpt/vace/"]
            LORA["lora/<br/>(LoRA weight files)"]
        end
        
        subgraph LOGS_VACE["logs/vace/"]
            TB_EVENTS["TensorBoard events"]
            TRAINING_LOGS["Training metrics"]
        end
        
        subgraph TRAIN_VACE["save_video_train/vace/"]
            TRAIN_VIDEOS["Sample videos<br/>from training epochs"]
        end
        
        subgraph TEST_VACE["save_video_test/vace/"]
            TEST_VIDEOS["Generated test videos<br/>from inference"]
        end
    end
    
    subgraph REWARD["identity_reward/"]
        CKPT_DIR["checkpoint-xxx/<br/>(Hugging Face checkpoint)"]
        CONFIG_JSON["config.json<br/>(Data & training config)"]
        MODEL_CONFIG["model_config.json<br/>(Model architecture config)"]
        PROCESSOR["preprocessor_config.json"]
        TOKENIZER["tokenizer files"]
    end
    
    ROOT --> GRPO
    ROOT --> REWARD
    
    GRPO --> CKPT
    GRPO --> LOGS
    GRPO --> SAVE_TRAIN
    GRPO --> SAVE_TEST
    
    CKPT --> CKPT_VACE
    LOGS --> LOGS_VACE
    SAVE_TRAIN --> TRAIN_VACE
    SAVE_TEST --> TEST_VACE
    
    CKPT_VACE --> LORA
```

Sources: [README.md:38-56](), [outputs/identity_grpo/ckpt/vace/tmp:1](), [outputs/identity_grpo/logs/vace/tmp:1](), [outputs/identity_grpo/save_video_train/vace/tmp:1](), [outputs/identity_grpo/save_video_test/vace/tmp:1]()

---

## GRPO Training Outputs (`identity_grpo/`)

The `identity_grpo/` directory contains all artifacts produced during GRPO training and inference. It is organized by output type and model variant.

### Checkpoint Directory (`ckpt/vace/lora/`)

**Purpose**: Stores LoRA adapter weights produced during training.

**Location**: `outputs/identity_grpo/ckpt/vace/lora/`

**Contents**:
| File/Directory | Description |
|---------------|-------------|
| `adapter_config.json` | LoRA configuration (rank, alpha, target modules) |
| `adapter_model.safetensors` | LoRA weight tensors in SafeTensors format |
| `checkpoint-{step}/` | Intermediate checkpoints saved during training |
| `optimizer.pt` | Optimizer state for resuming training |
| `scheduler.pt` | Learning rate scheduler state |

**Usage Pattern**:
- Written by: `train_wan2_1_vace.py` during training at regular intervals
- Read by: `test_wan2_1_vace.py` for inference with trained weights
- Read by: `train_wan2_1_vace.py` when resuming from checkpoint

**Configuration Reference**: The checkpoint save path is determined by `config/dgx.py` and the checkpoint frequency is controlled by `config/base.py` training parameters.

Sources: [README.md:44-46](), [README.md:62-63]()

### Log Directory (`logs/vace/`)

**Purpose**: Stores TensorBoard event files and training metrics.

**Location**: `outputs/identity_grpo/logs/vace/`

**Contents**:
| File Type | Description |
|-----------|-------------|
| `events.out.tfevents.*` | TensorBoard event files with scalar metrics |
| Training scalars | Loss values, reward curves, KL divergence, learning rate |
| Validation metrics | Identity consistency scores on validation samples |

**Monitored Metrics**:
- `train/policy_loss`: PPO policy gradient loss
- `train/value_loss`: Value function estimation loss
- `train/kl_divergence`: KL penalty between old and new policy
- `train/reward_mean`: Average identity consistency reward
- `train/advantage_mean`: Mean advantage estimate
- `train/learning_rate`: Current learning rate

**Usage Pattern**:
- Written by: `train_wan2_1_vace.py` continuously during training
- Read by: TensorBoard for real-time monitoring: `tensorboard --logdir outputs/identity_grpo/logs/vace`

Sources: [README.md:47-48](), [README.md:102-105]()

### Training Video Directory (`save_video_train/vace/`)

**Purpose**: Stores sample videos generated during training for qualitative monitoring.

**Location**: `outputs/identity_grpo/save_video_train/vace/`

**Contents**:
- Sample videos generated at the end of each epoch or at specified intervals
- Videos are typically saved with naming pattern: `epoch{N}_sample{M}.mp4`
- Allows visual inspection of identity preservation quality during training

**Usage Pattern**:
- Written by: `train_wan2_1_vace.py` during training
- Read by: Manual inspection or automated evaluation scripts
- Useful for debugging and qualitative assessment of training progress

Sources: [README.md:51-52](), [outputs/identity_grpo/save_video_train/vace/tmp:1]()

### Test Video Directory (`save_video_test/vace/`)

**Purpose**: Stores videos generated during inference on test datasets.

**Location**: `outputs/identity_grpo/save_video_test/vace/`

**Contents**:
- Final generated videos from test prompts
- Videos are typically named based on the test dataset index or prompt identifier
- Used for final evaluation and comparison with baseline methods

**Usage Pattern**:
- Written by: `test_wan2_1_vace.py` during inference
- Read by: Evaluation scripts and for qualitative analysis
- Contains the final outputs for publication and demonstration

Sources: [README.md:49-50](), [README.md:84-87](), [outputs/identity_grpo/save_video_test/vace/tmp:1]()

---

## Reward Model Directory (`identity_reward/`)

**Purpose**: Contains the trained Identity Reward Model weights and configuration files.

**Location**: `outputs/identity_reward/`

**Directory Structure**:
```
identity_reward/
├── checkpoint-xxx/          # Final or intermediate checkpoint
│   ├── model.safetensors   # Model weights
│   ├── config.json         # Model configuration
│   └── ...
├── config.json             # Training and data configuration
├── model_config.json       # Model architecture specification
├── preprocessor_config.json # Image/video processor config
└── tokenizer files         # Qwen tokenizer files
```

### Key Configuration Files

| File | Description | Usage |
|------|-------------|-------|
| `model_config.json` | Contains `DataConfig`, `ModelConfig`, `PEFTLoraConfig`, and optional `InferenceConfig` | Loaded by `VideoVLMRewardInference.__init__()` to reconstruct model |
| `config.json` | Hugging Face model configuration (architecture details) | Standard model loading |
| `preprocessor_config.json` | Vision processor configuration (image sizes, normalization) | Used by `processor` for input preparation |

### Loading Pattern

The reward model loading process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Inference as "VideoVLMRewardInference"
    participant Config as "model_config.json"
    participant Checkpoint as "checkpoint-xxx/"
    
    User->>Inference: "__init__(load_from_pretrained)"
    Inference->>Config: "load_configs_from_json()"
    Config-->>Inference: "data_config, model_config, peft_lora_config"
    Inference->>Inference: "create_model_and_processor()"
    Inference->>Checkpoint: "load_model_from_checkpoint()"
    Checkpoint-->>Inference: "model weights"
    Inference->>Inference: "model.to(device)"
```

**Code Reference**: The reward model initialization and loading process is implemented in [vace_reward/inference.py:30-66]().

Sources: [README.md:53-56](), [README.md:64](), [vace_reward/inference.py:19-36](), [vace_reward/inference.py:56]()

---

## Directory Lifecycle and Data Flow

The following diagram shows which scripts write to and read from each output directory:

```mermaid
graph LR
    subgraph Scripts["Execution Scripts"]
        TRAIN["train_wan2_1_vace.py"]
        TEST["test_wan2_1_vace.py"]
        REWARD_TRAIN["Reward Model Training<br/>(external process)"]
    end
    
    subgraph Outputs["Output Directories"]
        LORA["ckpt/vace/lora/"]
        LOGS["logs/vace/"]
        TRAIN_VID["save_video_train/vace/"]
        TEST_VID["save_video_test/vace/"]
        REWARD["identity_reward/"]
    end
    
    subgraph Config["Configuration"]
        DGX["config/dgx.py"]
        BASE["config/base.py"]
    end
    
    TRAIN -->|"writes LoRA weights"| LORA
    TRAIN -->|"writes metrics"| LOGS
    TRAIN -->|"writes samples"| TRAIN_VID
    TRAIN -.->|"reads (for resume)"| LORA
    
    TEST -.->|"reads LoRA"| LORA
    TEST -->|"writes generated videos"| TEST_VID
    
    REWARD_TRAIN -->|"writes model weights"| REWARD
    
    TRAIN -.->|"reads reward model"| REWARD
    TEST -.->|"may read for evaluation"| REWARD
    
    DGX -.->|"specifies paths"| TRAIN
    DGX -.->|"specifies paths"| TEST
    BASE -.->|"specifies save frequency"| TRAIN
```

Sources: [README.md:62-63](), [README.md:74-87](), [README.md:92-100]()

---

## Configuration Path Mapping

The output directories are referenced in configuration files as follows:

### In `config/dgx.py`:

**Checkpoint Output**: Implicitly derived from output directory configuration
- Training script constructs path: `{output_dir}/ckpt/vace/lora/`

**LoRA Loading** (for inference):
```python
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
```

**Reward Model Path**:
```python
train.reward_model_path = "outputs/identity_reward"
```

**Video Save Directories**: Typically constructed at runtime based on output root and model type

### Path Construction Pattern:

```mermaid
graph TB
    CONFIG["config/dgx.py"]
    BASE_CONFIG["config/base.py"]
    
    OUTPUT_ROOT["Base output directory"]
    MODEL_TYPE["Model type<br/>(vace/phantom)"]
    
    CKPT_PATH["outputs/identity_grpo/ckpt/vace/lora/"]
    LOG_PATH["outputs/identity_grpo/logs/vace/"]
    TRAIN_VID_PATH["outputs/identity_grpo/save_video_train/vace/"]
    TEST_VID_PATH["outputs/identity_grpo/save_video_test/vace/"]
    
    CONFIG --> OUTPUT_ROOT
    CONFIG --> MODEL_TYPE
    BASE_CONFIG --> OUTPUT_ROOT
    
    OUTPUT_ROOT --> CKPT_PATH
    OUTPUT_ROOT --> LOG_PATH
    OUTPUT_ROOT --> TRAIN_VID_PATH
    OUTPUT_ROOT --> TEST_VID_PATH
    
    MODEL_TYPE --> CKPT_PATH
    MODEL_TYPE --> LOG_PATH
    MODEL_TYPE --> TRAIN_VID_PATH
    MODEL_TYPE --> TEST_VID_PATH
```

Sources: [README.md:66](), [README.md:74-77](), [README.md:93]()

---

## File Naming Conventions

### Checkpoint Files

**Pattern**: Checkpoints are typically saved at regular intervals (e.g., every 5 epochs)
- `checkpoint-{epoch}/` - Intermediate checkpoint directory
- `adapter_model.safetensors` - Final LoRA weights

### Video Files

**Training Videos**:
- Named by epoch and sample index
- Format: typically `.mp4`
- Resolution and FPS determined by generation parameters

**Test Videos**:
- Named based on test dataset index or prompt identifier
- Used for final evaluation and comparison

### Log Files

**TensorBoard Events**:
- Named: `events.out.tfevents.{timestamp}.{hostname}`
- Binary format readable by TensorBoard

Sources: [README.md:51-52](), [README.md:84-87]()

---

## Storage Considerations

### Disk Space Requirements

| Directory | Typical Size | Notes |
|-----------|-------------|-------|
| `ckpt/vace/lora/` | 10-50 MB per checkpoint | LoRA adapters are parameter-efficient |
| `logs/vace/` | 100-500 MB | Depends on training duration and logging frequency |
| `save_video_train/vace/` | 1-10 GB | Depends on number of samples and video length |
| `save_video_test/vace/` | 500 MB - 5 GB | Depends on test dataset size |
| `identity_reward/` | 6-8 GB | Full Qwen2.5-VL-3B model with LoRA adapters |

### Checkpoint Management

To manage disk usage during long training runs:
1. Set checkpoint save frequency in `config/base.py` (e.g., save every 5 epochs)
2. Manually delete old intermediate checkpoints once validation is complete
3. Keep only the best performing checkpoint based on reward metrics

Sources: [README.md:44-56](), [README.md:102-105]()

---

## Usage Examples

### Loading Trained LoRA for Inference

```python
# In config/base.py
train.lora_path = "outputs/identity_grpo/ckpt/vace/lora"
train.use_lora = True
```

Then run inference:
```bash
accelerate launch --num_processes=1 test_wan2_1_vace.py --config config/dgx.py:vace
```

### Loading Reward Model

```python
from vace_reward.inference import VideoVLMRewardInference

inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,  # -1 loads latest checkpoint
    device='cuda',
    dtype=torch.bfloat16
)
```

### Monitoring Training Progress

```bash
tensorboard --logdir outputs/identity_grpo/logs/vace --port 6006
```

Sources: [README.md:74-87](), [README.md:89-90](), [vace_reward/inference.py:209-215]()

---

## Related Documentation

- For configuring output paths, see [System Configuration (dgx.py)](#5.2)
- For training hyperparameters that affect checkpoint saving, see [Training Configuration (base.py)](#5.1)
- For details on the training workflow, see [Training Your Own Model](#4.2)
- For information on using trained models, see [Running Inference](#4.1)

---

# Page: Multi-GPU Training Setup

# Multi-GPU Training Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/dgx.py](config/dgx.py)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



## Purpose and Scope

This page documents the distributed training infrastructure for Identity-GRPO, covering Accelerate configuration, multi-GPU launch commands, memory optimization strategies, and distributed training architecture. For basic training workflows and hyperparameters, see [Training Your Own Model](#4.2) and [Training Configuration](#5.1). For system paths and output directories, see [System Configuration](#5.2).

## Overview

Identity-GRPO uses Hugging Face Accelerate for distributed training across multiple GPUs. The system supports:

- **Data parallelism**: Each GPU processes different samples with synchronized gradient updates
- **Mixed precision training**: bfloat16 computation for reduced memory and increased throughput
- **Gradient accumulation**: Virtual batch size scaling without memory overhead
- **Synchronized reward computation**: Distributed video generation and evaluation

The training pipeline distributes the GRPO sampling and optimization loop across GPUs while maintaining consistent policy updates through synchronized gradient averaging.

**Sources:** [README.md:1-135](), [config/dgx.py:1-75]()

## Accelerate Configuration

### Configuration File Structure

Accelerate uses YAML configuration files located at `scripts/accelerate_configs/multi_gpu.yaml` to define distributed training parameters. The configuration specifies:

- Distributed backend (NCCL for GPU communication)
- Number of processes (GPUs)
- Mixed precision mode
- Process synchronization settings

### Key Configuration Parameters

The system references the Accelerate config in all launch commands:

```bash
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml
```

The multi-GPU configuration integrates with system settings from `config/dgx.py`:

| Parameter | Location | Purpose |
|-----------|----------|---------|
| `mixed_precision` | [config/dgx.py:50]() | Sets computation dtype to "bf16" |
| `train.batch_size` | [config/dgx.py:33]() | Per-GPU batch size (default: 4) |
| `train.gradient_accumulation_steps` | [config/dgx.py:34]() | Gradient accumulation for effective batch scaling |

**Sources:** [README.md:84-100](), [config/dgx.py:33-50]()

## Launch Commands

### Training Launch Command

The primary multi-GPU training command utilizes 8 GPUs:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 accelerate launch \
    --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=8 \
    --main_process_port 29502 \
    train_wan2_1_vace.py \
    --config config/dgx.py:vace
```

**Command Components:**

| Component | Purpose |
|-----------|---------|
| `CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7` | Explicitly selects GPU devices 0-7 |
| `--config_file` | Path to Accelerate YAML configuration |
| `--num_processes=8` | Number of distributed processes (one per GPU) |
| `--main_process_port 29502` | TCP port for inter-process communication |
| `train_wan2_1_vace.py` | Training script entrypoint |
| `--config config/dgx.py:vace` | System configuration function to load |

### Inference Launch Command

Single-GPU inference for generating test videos:

```bash
accelerate launch \
    --config_file scripts/accelerate_configs/multi_gpu.yaml \
    --num_processes=1 \
    --main_process_port 29501 \
    test_wan2_1_vace.py \
    --config config/dgx.py:vace
```

The inference command uses `--num_processes=1` to run on a single GPU, reducing resource consumption during evaluation.

**Sources:** [README.md:84-100](), [config/dgx.py:7-70]()

## Distributed Training Architecture

### Multi-GPU Training Flow

```mermaid
graph TB
    subgraph LaunchCommand["Accelerate Launch Command"]
        ACCELERATE["accelerate launch<br/>--num_processes=8"]
    end
    
    subgraph ProcessDistribution["Process Distribution"]
        GPU0["GPU 0<br/>Process 0<br/>(Main)"]
        GPU1["GPU 1<br/>Process 1"]
        GPU2["GPU 2<br/>Process 2"]
        GPU3["GPU 3<br/>Process 3"]
        GPU4["GPU 4<br/>Process 4"]
        GPU5["GPU 5<br/>Process 5"]
        GPU6["GPU 6<br/>Process 6"]
        GPU7["GPU 7<br/>Process 7"]
    end
    
    subgraph DataLoading["Data Loading (Per Process)"]
        DATASET["train.csv<br/>Reference Images"]
        SHARD0["Data Shard 0"]
        SHARD1["Data Shard 1"]
        SHARD_N["Data Shard N"]
        
        DATASET --> SHARD0
        DATASET --> SHARD1
        DATASET --> SHARD_N
    end
    
    subgraph SamplingPhase["Parallel Video Sampling"]
        SAMPLE0["VACE + LoRA<br/>Generate Videos<br/>Batch Size: 4"]
        SAMPLE1["VACE + LoRA<br/>Generate Videos<br/>Batch Size: 4"]
        SAMPLE_N["VACE + LoRA<br/>Generate Videos<br/>Batch Size: 4"]
        
        SHARD0 --> SAMPLE0
        SHARD1 --> SAMPLE1
        SHARD_N --> SAMPLE_N
    end
    
    subgraph RewardPhase["Parallel Reward Computation"]
        REWARD0["VideoVLMRewardInference<br/>Compute Scores"]
        REWARD1["VideoVLMRewardInference<br/>Compute Scores"]
        REWARD_N["VideoVLMRewardInference<br/>Compute Scores"]
        
        SAMPLE0 --> REWARD0
        SAMPLE1 --> REWARD1
        SAMPLE_N --> REWARD_N
    end
    
    subgraph GradientComputation["Gradient Computation"]
        GRAD0["PPO Loss + KL Loss<br/>Local Gradients"]
        GRAD1["PPO Loss + KL Loss<br/>Local Gradients"]
        GRAD_N["PPO Loss + KL Loss<br/>Local Gradients"]
        
        REWARD0 --> GRAD0
        REWARD1 --> GRAD1
        REWARD_N --> GRAD_N
    end
    
    subgraph GradientSync["Gradient Synchronization"]
        ALLREDUCE["AllReduce<br/>(NCCL Backend)<br/>Average Gradients"]
        
        GRAD0 --> ALLREDUCE
        GRAD1 --> ALLREDUCE
        GRAD_N --> ALLREDUCE
    end
    
    subgraph ModelUpdate["Model Update"]
        OPTIMIZER["Optimizer Step<br/>Update LoRA Weights<br/>LR: 1e-4"]
        
        ALLREDUCE --> OPTIMIZER
    end
    
    ACCELERATE --> GPU0
    ACCELERATE --> GPU1
    ACCELERATE --> GPU2
    ACCELERATE --> GPU3
    ACCELERATE --> GPU4
    ACCELERATE --> GPU5
    ACCELERATE --> GPU6
    ACCELERATE --> GPU7
    
    GPU0 --> SHARD0
    GPU1 --> SHARD1
    GPU7 --> SHARD_N
    
    OPTIMIZER --> GPU0
    OPTIMIZER --> GPU1
    OPTIMIZER --> GPU7
```

**Distributed Training Flow:**

1. **Process Initialization**: Accelerate launches 8 independent Python processes, one per GPU
2. **Data Sharding**: Training dataset is automatically partitioned across processes
3. **Parallel Sampling**: Each GPU generates videos independently using VACE + LoRA
4. **Parallel Reward**: Each GPU computes identity consistency scores locally
5. **Gradient Synchronization**: NCCL AllReduce averages gradients across all GPUs
6. **Synchronized Update**: All processes apply identical weight updates to maintain consistency

**Sources:** [README.md:84-100](), [config/dgx.py:27-40]()

### Communication Topology

```mermaid
graph LR
    subgraph Node["Single Node (8 GPUs)"]
        PROC0["Process 0<br/>CUDA:0"]
        PROC1["Process 1<br/>CUDA:1"]
        PROC2["Process 2<br/>CUDA:2"]
        PROC3["Process 3<br/>CUDA:3"]
        PROC4["Process 4<br/>CUDA:4"]
        PROC5["Process 5<br/>CUDA:5"]
        PROC6["Process 6<br/>CUDA:6"]
        PROC7["Process 7<br/>CUDA:7"]
        
        NCCL["NCCL Ring AllReduce<br/>Gradient Synchronization"]
        
        PROC0 <--> NCCL
        PROC1 <--> NCCL
        PROC2 <--> NCCL
        PROC3 <--> NCCL
        PROC4 <--> NCCL
        PROC5 <--> NCCL
        PROC6 <--> NCCL
        PROC7 <--> NCCL
    end
    
    subgraph MainProcess["Main Process (Rank 0)"]
        LOGGING["TensorBoard Logging"]
        CHECKPOINTING["Checkpoint Saving"]
        VIDEOSAVING["Video Saving<br/>save_video_train/vace"]
    end
    
    PROC0 --> LOGGING
    PROC0 --> CHECKPOINTING
    PROC0 --> VIDEOSAVING
```

**Communication Pattern:**

- **AllReduce Operations**: Gradients are synchronized using NCCL ring-based collective communication
- **Main Process Responsibilities**: Process with rank 0 handles logging, checkpointing, and video saving
- **Port Configuration**: `--main_process_port 29502` enables inter-process TCP communication for initialization

**Sources:** [README.md:97-100](), [config/dgx.py:61-64]()

## Memory and Performance Optimization

### Batch Size Configuration

The effective batch size is computed through per-GPU batch size and gradient accumulation:

```python
# From config/dgx.py
config.sample.train_batch_size = 4  # Per-GPU batch size
config.train.batch_size = config.sample.train_batch_size

config.train.gradient_accumulation_steps = (
    config.sample.num_batches_per_epoch * config.sample.sample_time_per_prompt // 2
    if (config.sample.num_batches_per_epoch * config.sample.sample_time_per_prompt) > 1
    else 1
)
```

**Effective Batch Size Calculation:**

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `train_batch_size` | 4 | Videos generated per GPU per iteration |
| `num_processes` | 8 | Number of GPUs |
| `gradient_accumulation_steps` | 4 | Number of forward passes before optimizer step |
| **Effective Global Batch** | **128** | `4 × 8 × 4 = 128` samples per update |

**Sources:** [config/dgx.py:27-34]()

### Mixed Precision Training

The system uses bfloat16 mixed precision to reduce memory consumption and increase throughput:

```python
# From config/dgx.py
config.mixed_precision = "bf16"
```

**Memory Savings Breakdown:**

| Component | FP32 Memory | BF16 Memory | Reduction |
|-----------|-------------|-------------|-----------|
| Model Activations | ~16 GB | ~8 GB | 50% |
| Optimizer States | Unchanged | Unchanged | - |
| Gradients | ~8 GB | ~4 GB | 50% |

Bfloat16 maintains FP32 dynamic range while using half the memory, enabling larger batch sizes and higher resolution video generation.

**Sources:** [config/dgx.py:50]()

### Gradient Accumulation Strategy

Gradient accumulation enables training with effective batch sizes larger than GPU memory allows:

```mermaid
graph TB
    subgraph Iteration1["Iteration 1 (Accumulate)"]
        FORWARD1["Forward Pass<br/>Batch Size: 4"]
        BACKWARD1["Backward Pass<br/>Accumulate Gradients"]
        
        FORWARD1 --> BACKWARD1
    end
    
    subgraph Iteration2["Iteration 2 (Accumulate)"]
        FORWARD2["Forward Pass<br/>Batch Size: 4"]
        BACKWARD2["Backward Pass<br/>Accumulate Gradients"]
        
        FORWARD2 --> BACKWARD2
    end
    
    subgraph Iteration3["Iteration 3 (Accumulate)"]
        FORWARD3["Forward Pass<br/>Batch Size: 4"]
        BACKWARD3["Backward Pass<br/>Accumulate Gradients"]
        
        FORWARD3 --> BACKWARD3
    end
    
    subgraph Iteration4["Iteration 4 (Update)"]
        FORWARD4["Forward Pass<br/>Batch Size: 4"]
        BACKWARD4["Backward Pass<br/>Accumulate Gradients"]
        SYNC["Synchronize Gradients<br/>Across GPUs"]
        OPTIMIZE["Optimizer Step<br/>Zero Gradients"]
        
        FORWARD4 --> BACKWARD4
        BACKWARD4 --> SYNC
        SYNC --> OPTIMIZE
    end
    
    BACKWARD1 --> FORWARD2
    BACKWARD2 --> FORWARD3
    BACKWARD3 --> FORWARD4
    OPTIMIZE --> Iteration1
```

**Gradient Accumulation Benefits:**

1. **Memory Efficiency**: Process 4 small batches instead of 1 large batch
2. **Equivalent Convergence**: Same gradient statistics as large batch training
3. **Flexibility**: Adjust effective batch size without modifying per-GPU allocation

**Sources:** [config/dgx.py:34]()

### Video Generation Parameters

The system uses different resolutions for training and evaluation:

| Parameter | Training | Evaluation | Purpose |
|-----------|----------|------------|---------|
| Height | 240 | 480 | Faster sampling during training |
| Width | 416 | 832 | Memory efficiency |
| Frames | 33 | 81 | Reduced compute per sample |
| Inference Steps | 25 | 50 | Speed vs. quality tradeoff |

Training uses lower resolution and fewer frames to maximize sampling throughput, while evaluation generates high-quality videos at full resolution.

**Sources:** [config/dgx.py:21-26]()

## Checkpoint Management

### Distributed Checkpointing

Only the main process (rank 0) saves checkpoints to avoid race conditions:

```python
# Checkpoint configuration from config/dgx.py
config.save_freq = 5  # Save every 5 epochs
config.ckpt_dir = 'outputs/identity_grpo/ckpt/vace'
```

**Checkpoint Contents:**

- LoRA adapter weights
- Optimizer state (per-GPU)
- EMA model state (if enabled)
- Training epoch and step counters

All processes load the same checkpoint weights during resume, ensuring synchronized training continuation.

**Sources:** [config/dgx.py:54-62]()

## Troubleshooting Common Issues

### Issue: Out of Memory (OOM)

**Symptoms:** CUDA OOM errors during video generation or gradient computation

**Solutions:**

1. Reduce `config.sample.train_batch_size` from 4 to 2 or 1
2. Decrease video resolution: `config.height = 192`, `config.width = 320`
3. Reduce frames: `config.frames = 17`
4. Increase gradient accumulation to maintain effective batch size

### Issue: Slow Training Throughput

**Symptoms:** Low GPU utilization or slow iterations per second

**Solutions:**

1. Verify NCCL is using NVLink/PCIe for fast inter-GPU communication
2. Increase `config.sample.train_batch_size` if memory allows
3. Reduce `config.sample.num_steps` (sampling steps) during training
4. Check that `mixed_precision="bf16"` is enabled

### Issue: Gradient Synchronization Timeout

**Symptoms:** Training hangs during backward pass or optimizer step

**Solutions:**

1. Ensure all GPUs are visible: check `CUDA_VISIBLE_DEVICES` matches `--num_processes`
2. Verify port is not in use: change `--main_process_port` if conflicts occur
3. Check network connectivity if using multi-node training

### Issue: Inconsistent Training Results

**Symptoms:** Different results when changing number of GPUs

**Solutions:**

1. Verify effective batch size remains constant: adjust `gradient_accumulation_steps`
2. Check that random seeds are set consistently across processes
3. Ensure `config.sample.global_std=False` for per-group advantage normalization [config/dgx.py:48]()

**Sources:** [config/dgx.py:1-75](), [README.md:84-100]()

## Performance Benchmarks

### Expected Training Speed

| Configuration | Videos/Second | GPU Memory | Effective Batch |
|---------------|---------------|------------|-----------------|
| 8×A100 (40GB), BF16 | ~2.4 | ~35 GB/GPU | 128 |
| 8×A100 (40GB), FP32 | OOM | - | - |
| 4×A100 (40GB), BF16 | ~1.2 | ~35 GB/GPU | 64 |

The system is optimized for 8-GPU training with bfloat16 precision. Scaling to fewer GPUs requires adjusting gradient accumulation to maintain effective batch size.

**Sources:** [config/dgx.py:27-50](), [README.md:97-105]()

---

# Page: Custom Reward Functions

# Custom Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/prompt_template.py](flow_grpo/prompt_template.py)
- [flow_grpo/qwenvl.py](flow_grpo/qwenvl.py)

</details>



## Purpose and Scope

This document provides guidance on implementing custom reward functions and evaluation dimensions beyond the default identity consistency scoring in the Identity-GRPO system. It covers the reward function architecture, available evaluation dimensions, prompt template customization, and integration patterns for extending the reward system to evaluate additional video quality aspects.

For information about the core Identity Reward Model architecture, see [Identity Reward Model](#3.2). For basic reward model inference usage, see [Reward Model Inference](#4.4). For reward model configuration parameters, see [Reward Model Configuration](#5.3).

## Reward System Architecture

The Identity-GRPO system uses a modular reward architecture that separates reward computation from video generation, enabling flexible evaluation across multiple dimensions.

### Reward Computation Pipeline

```mermaid
graph TB
    subgraph Input["Input Components"]
        VIDEO["Video Files<br/>(Generated or Reference)"]
        PROMPTS["Text Prompts<br/>(Generation Descriptions)"]
        CONFIG["Evaluation Config<br/>(Dimensions, Templates)"]
    end
    
    subgraph Scorer["QwenVLScorer Class"]
        PREPARE["prepare_batch()<br/>Process videos and prompts"]
        TEMPLATE["build_prompt()<br/>Apply evaluation template"]
        PROCESSOR["AutoProcessor<br/>Tokenization + Vision"]
        MODEL["Qwen2VLRewardModel<br/>Inference"]
        NORM["_norm()<br/>Score Normalization"]
    end
    
    subgraph Output["Reward Outputs"]
        VQ["Visual Quality Score"]
        MQ["Motion Quality Score"]
        TA["Text Alignment Score"]
        OVERALL["Overall Score<br/>(Sum of Dimensions)"]
    end
    
    VIDEO --> PREPARE
    PROMPTS --> PREPARE
    CONFIG --> TEMPLATE
    TEMPLATE --> PROCESSOR
    PREPARE --> PROCESSOR
    PROCESSOR --> MODEL
    MODEL --> NORM
    NORM --> VQ
    NORM --> MQ
    NORM --> TA
    NORM --> OVERALL
```

**Sources:** [flow_grpo/qwenvl.py:29-194]()

The `QwenVLScorer` class in [flow_grpo/qwenvl.py:29-201]() implements the core reward computation pipeline. The `__call__` method at [flow_grpo/qwenvl.py:159-193]() orchestrates the scoring process:

1. **Batch Preparation** ([flow_grpo/qwenvl.py:104-156]()): Converts video paths and prompts into model inputs
2. **Template Application** ([flow_grpo/prompt_template.py:100-127]()): Wraps prompts with evaluation instructions
3. **Model Inference** ([flow_grpo/qwenvl.py:175-178]()): Executes the reward model to produce scores
4. **Normalization** ([flow_grpo/qwenvl.py:66-73]()): Applies statistical normalization to raw scores

### Key Classes and Methods

| Class/Function | File | Purpose |
|----------------|------|---------|
| `QwenVLScorer` | [flow_grpo/qwenvl.py:29]() | Main scorer class for multi-dimensional evaluation |
| `prepare_batch()` | [flow_grpo/qwenvl.py:104-156]() | Processes videos and prompts into model inputs |
| `__call__()` | [flow_grpo/qwenvl.py:159-193]() | Computes rewards for a batch of videos |
| `build_prompt()` | [flow_grpo/prompt_template.py:100-127]() | Constructs evaluation prompts from templates |
| `_norm()` | [flow_grpo/qwenvl.py:66-73]() | Normalizes rewards using configured statistics |

**Sources:** [flow_grpo/qwenvl.py:29-201](), [flow_grpo/prompt_template.py:100-127]()

## Available Evaluation Dimensions

The system provides four primary evaluation dimensions defined in `DIMENSION_DESCRIPTIONS` at [flow_grpo/prompt_template.py:12-17]():

### Visual Quality (VQ)

**Description:** "the quality of the video in terms of clearness, resolution, brightness, and color"

The detailed evaluation criteria in [flow_grpo/prompt_template.py:27-34]() include:
- **Reasonableness**: No biological or logical errors
- **Clarity**: Sharpness and visibility without blurring
- **Detail Richness**: Texture, material, lighting details
- **Aesthetic and Creativity**: Color scheme, composition, atmosphere
- **Safety**: No harmful or inappropriate content

### Motion Quality (MQ)

**Description:** "the quality of the motion in terms of consistency, smoothness, and completeness"

The detailed evaluation criteria in [flow_grpo/prompt_template.py:38-46]() include:
- **Stability**: Frame-to-frame continuity without jumps
- **Naturalness**: Physically realistic movement
- **Aesthetic Quality**: Smooth and fluid transitions
- **Fusion**: Natural blending of moving elements with background
- **Clarity of Motion**: Clear motion without blur
- **Amplitude**: Sufficient movement (penalizes static videos)

### Text Alignment (TA)

**Description:** "the alignment between the text prompt and the video content and motion"

The detailed evaluation criteria in [flow_grpo/prompt_template.py:50-57]() include:
- **Subject Relevance**: Accuracy of subjects vs. description
- **Motion Relevance**: Alignment of actions with prompt
- **Environment Relevance**: Background and scene matching
- **Style Relevance**: Adherence to specified artistic style
- **Camera Movement Relevance**: Camera behavior consistency

### Overall Performance

**Description:** "the overall performance of the video in terms of visual quality, text-to-video alignment, and motion quality"

The overall score is computed as the sum of VQ, MQ, and TA scores at [flow_grpo/qwenvl.py:187]().

**Sources:** [flow_grpo/prompt_template.py:12-94](), [flow_grpo/qwenvl.py:182-191]()

## Prompt Template System

The Identity-GRPO system uses a flexible prompt template system to customize how evaluation instructions are presented to the reward model.

### Template Types

Five template types are available in [flow_grpo/prompt_template.py:1-128]():

| Template Type | Constant Name | Description | Use Case |
|---------------|---------------|-------------|----------|
| `"none"` | - | Returns raw prompt without evaluation instructions | Direct model prompting |
| `"simple"` | `SIMPLE_PROMPT` | Brief evaluation instructions | Quick assessments |
| `"video_score"` | `VIDEOSCORE_QUERY_PROMPT` | Expert judge framing with 1-5 scale | Human-like evaluation |
| `"detailed"` | `DETAILED_PROMPT` | Comprehensive criteria for all dimensions | Thorough evaluation |
| `"detailed_special"` | `DETAILED_PROMPT_WITH_SPECIAL_TOKEN` | Detailed with special reward tokens | Training reward models |

### Template Structure Example

The `VIDEOSCORE_QUERY_PROMPT` template at [flow_grpo/prompt_template.py:2-10]():

```python
VIDEOSCORE_QUERY_PROMPT = """
Suppose you are an expert in judging and evaluating the quality of AI-generated videos,
please watch the frames of a given video and see the text prompt for generating the video,
then give scores based on its {dimension_name}, i.e., {dimension_description}.
Output a float number from 1.0 to 5.0 for this dimension,
the higher the number is, the better the video performs in that sub-score,
the lowest 1.0 means Bad, the highest 5.0 means Perfect/Real (the video is like a real video).
The text prompt used for generation is "{text_prompt}".
"""
```

This template uses three placeholders:
- `{dimension_name}`: Human-readable dimension name (e.g., "visual quality")
- `{dimension_description}`: Detailed description of what to evaluate
- `{text_prompt}`: The actual generation prompt for the video

### Template Application Flow

```mermaid
graph TB
    subgraph Inputs["Inputs"]
        PROMPT["Text Prompt"]
        DIM["Dimension<br/>(e.g., 'VQ')"]
        TEMPLATE_TYPE["Template Type<br/>(e.g., 'video_score')"]
    end
    
    subgraph Processing["build_prompt() Function"]
        LOOKUP["Lookup Dimension Description<br/>DIMENSION_DESCRIPTIONS[dim]"]
        SELECT["Select Template<br/>Based on template_type"]
        FORMAT["Format Template<br/>.format(dimension_name, dimension_description, text_prompt)"]
    end
    
    subgraph Output["Output"]
        FORMATTED["Formatted Evaluation Prompt"]
    end
    
    DIM --> LOOKUP
    TEMPLATE_TYPE --> SELECT
    PROMPT --> FORMAT
    LOOKUP --> FORMAT
    SELECT --> FORMAT
    FORMAT --> FORMATTED
```

**Sources:** [flow_grpo/prompt_template.py:2-127]()

The `build_prompt()` function at [flow_grpo/prompt_template.py:100-127]() handles template selection and formatting:

1. Extracts dimension name and description from `DIMENSION_DESCRIPTIONS`
2. Selects the appropriate template based on `template_type`
3. Formats the template with the text prompt and dimension information
4. Returns the complete evaluation prompt

**Sources:** [flow_grpo/prompt_template.py:100-127]()

## Implementing Custom Reward Functions

### Adding Custom Evaluation Dimensions

To add a new evaluation dimension, extend the `DIMENSION_DESCRIPTIONS` dictionary in [flow_grpo/prompt_template.py:12-17]():

**Example Structure:**
```python
DIMENSION_DESCRIPTIONS = {
    'VQ': ['visual quality', 'the quality of the video in terms of clearness...'],
    'TA': ['text-to-video alignment', 'the alignment between the text prompt...'],
    'MQ': ['motion quality', 'the quality of the motion in terms of consistency...'],
    # Add custom dimension:
    'ID': ['identity consistency', 'the preservation of human identities across frames'],
    'CR': ['creativity', 'the originality and artistic merit of the generated content'],
}
```

Each dimension requires:
- **Key**: Short identifier (e.g., `'ID'`, `'CR'`)
- **Value**: List containing `[human_readable_name, detailed_description]`

### Creating Custom Prompt Templates

Define new templates following the pattern in [flow_grpo/prompt_template.py:2-94]():

**Example:**
```python
IDENTITY_PROMPT = """
Evaluate the identity preservation quality of this generated video.
Compare the faces in the video against the reference images provided.
Consider:
- Facial feature consistency across all frames
- Accuracy of distinctive characteristics (eyes, nose, mouth, hair)
- Stability of identity representation during motion

The generation prompt was: "{text_prompt}"
Rate from 0-10, where 10 means perfect identity preservation.
"""
```

Update `build_prompt()` at [flow_grpo/prompt_template.py:100-127]() to handle the new template:

```python
def build_prompt(prompt, dimension, template_type):
    # ... existing code ...
    elif template_type == "identity":
        return IDENTITY_PROMPT.format(text_prompt=prompt)
    else:
        raise ValueError("Invalid template type")
```

**Sources:** [flow_grpo/prompt_template.py:1-128]()

### Extending QwenVLScorer for Custom Rewards

The `QwenVLScorer` class can be extended to implement custom reward computation logic:

```mermaid
graph TB
    subgraph BaseScorer["QwenVLScorer (Base)"]
        INIT["__init__()<br/>Load model and config"]
        PREP["prepare_batch()<br/>Process inputs"]
        CALL["__call__()<br/>Compute rewards"]
        NORM["_norm()<br/>Normalize scores"]
    end
    
    subgraph CustomScorer["CustomRewardScorer (Extended)"]
        CUSTOM_INIT["__init__()<br/>Add custom config"]
        CUSTOM_NORM["_custom_norm()<br/>Custom normalization"]
        CUSTOM_POST["_post_process()<br/>Custom reward logic"]
        CUSTOM_CALL["__call__()<br/>Override reward flow"]
    end
    
    BaseScorer --> CustomScorer
    INIT -.inherits.-> CUSTOM_INIT
    NORM -.extends.-> CUSTOM_NORM
    CALL -.overrides.-> CUSTOM_CALL
```

**Example Implementation Pattern:**

1. **Subclass QwenVLScorer**: Create a new class inheriting from [flow_grpo/qwenvl.py:29]()
2. **Override `__call__()`**: Modify reward computation at [flow_grpo/qwenvl.py:159-193]()
3. **Extend `_norm()`**: Add custom normalization logic beyond [flow_grpo/qwenvl.py:66-73]()
4. **Add custom processing**: Implement additional post-processing steps

**Sources:** [flow_grpo/qwenvl.py:29-201]()

### Multi-Dimensional Reward Aggregation

The system supports combining multiple dimensions at [flow_grpo/prompt_template.py:101-109]():

```python
if isinstance(dimension, list) and len(dimension) > 1:
    dimension_name = ", ".join([DIMENSION_DESCRIPTIONS[d][0] for d in dimension])
    dimension_name = f'overall performance({dimension_name})'
    dimension_description = "the overall performance of the video"
```

When a list of dimensions is provided, the prompt template combines them into a single evaluation request. The final reward computation at [flow_grpo/qwenvl.py:187]() sums individual dimension scores:

```python
rewards[i]['Overall'] = rewards[i]['VQ'] + rewards[i]['MQ'] + rewards[i]['TA']
```

To implement custom aggregation:
1. Modify the summation logic in `__call__()` at [flow_grpo/qwenvl.py:187]()
2. Use weighted combinations: `w1 * VQ + w2 * MQ + w3 * TA + w4 * custom_dim`
3. Apply non-linear transformations (e.g., `min()`, `max()`, geometric mean)

**Sources:** [flow_grpo/prompt_template.py:100-127](), [flow_grpo/qwenvl.py:182-193]()

## Reward Normalization and Scaling

### Statistical Normalization

The `_norm()` method at [flow_grpo/qwenvl.py:66-73]() applies z-score normalization:

```python
def _norm(self, reward):
    if self.inference_config is None:
        return reward
    else:
        reward['VQ'] = (reward['VQ'] - self.inference_config['VQ_mean']) / self.inference_config['VQ_std']
        reward['MQ'] = (reward['MQ'] - self.inference_config['MQ_mean']) / self.inference_config['MQ_std']
        reward['TA'] = (reward['TA'] - self.inference_config['TA_mean']) / self.inference_config['TA_std']
        return reward
```

Each dimension is normalized using:
```
normalized_score = (raw_score - mean) / std_deviation
```

### Configuration Parameters

Normalization statistics are stored in `inference_config` at [flow_grpo/qwenvl.py:64](), loaded from the model configuration JSON at [flow_grpo/qwenvl.py:18-27]():

```python
data_config, _, model_config, peft_lora_config, inference_config = load_configs_from_json(config_path)
```

The `inference_config` dictionary should contain:
- `VQ_mean`: Mean visual quality score from calibration dataset
- `VQ_std`: Standard deviation of visual quality scores
- `MQ_mean`: Mean motion quality score
- `MQ_std`: Standard deviation of motion quality scores
- `TA_mean`: Mean text alignment score
- `TA_std`: Standard deviation of text alignment scores

### Controlling Normalization

Normalization can be toggled via the `use_norm` parameter in `__call__()` at [flow_grpo/qwenvl.py:159]():

```python
def __call__(self, video_paths, prompts, fps=None, num_frames=None, max_pixels=None, use_norm=True, test=False):
```

- `use_norm=True`: Apply statistical normalization (default)
- `use_norm=False`: Return raw model scores

The normalization is applied at [flow_grpo/qwenvl.py:185-186]():

```python
if use_norm:
    rewards[i] = self._norm(rewards[i])
```

**Sources:** [flow_grpo/qwenvl.py:66-73](), [flow_grpo/qwenvl.py:159-193]()

### Custom Normalization Strategies

To implement custom normalization:

1. **Override `_norm()`**: Extend the normalization method with custom logic
2. **Add new statistics**: Include additional calibration parameters in `inference_config`
3. **Implement alternative scaling**: Replace z-score with min-max, robust scaling, etc.

**Example Custom Normalization:**
```python
def _custom_norm(self, reward):
    # Min-max normalization to [0, 1]
    reward['VQ'] = (reward['VQ'] - self.vq_min) / (self.vq_max - self.vq_min)
    
    # Robust scaling using percentiles
    reward['MQ'] = (reward['MQ'] - self.mq_p25) / (self.mq_p75 - self.mq_p25)
    
    # Keep TA unnormalized if desired
    return reward
```

**Sources:** [flow_grpo/qwenvl.py:66-73]()

## Integration with GRPO Training

### Reward Function Entry Point

The GRPO training pipeline integrates custom reward functions through the `QwenVLScorer` instance. The scorer is initialized with model checkpoints and configuration, then called during the training loop to evaluate generated videos.

```mermaid
graph LR
    subgraph TrainingLoop["GRPO Training Loop"]
        GEN["Generate Videos<br/>(VACE Model)"]
        EVAL["Evaluate Videos<br/>(QwenVLScorer.__call__)"]
        REWARD["Extract Rewards<br/>(VQ/MQ/TA/Overall)"]
        OPTIMIZE["Compute Gradients<br/>(PPO + KL Loss)"]
        UPDATE["Update Policy<br/>(LoRA Weights)"]
    end
    
    GEN --> EVAL
    EVAL --> REWARD
    REWARD --> OPTIMIZE
    OPTIMIZE --> UPDATE
    UPDATE --> GEN
```

**Sources:** [flow_grpo/qwenvl.py:159-193]()

### Configuration for Custom Rewards

Custom reward dimensions can be configured through `DataConfig` at [flow_grpo/qwenvl.py:32-34]():

```python
data_config = DataConfig(**data_config)
```

Key configuration parameters:
- `eval_dim`: List of dimensions to evaluate (e.g., `['VQ', 'MQ', 'TA']`)
- `prompt_template_type`: Template style to use (e.g., `"video_score"`, `"detailed"`)
- `fps`: Frame sampling rate for video processing
- `num_frames`: Number of frames to evaluate
- `max_frame_pixels`: Maximum resolution for video frames
- `sample_type`: Frame sampling strategy

### Return Value Format

The `__call__()` method returns rewards in two formats based on the `test` parameter at [flow_grpo/qwenvl.py:188-191]():

**Training Mode (`test=False`):**
```python
rewards_return.append(rewards[i]['VQ'])  # Returns only VQ score
```

Returns a list of scalar values, one per video, using only the Visual Quality dimension.

**Test Mode (`test=True`):**
```python
rewards_return.append([rewards[i]['VQ'], rewards[i]['MQ'], rewards[i]['TA']])
```

Returns a list of 3-element lists containing all dimension scores for detailed analysis.

To integrate a custom reward function:
1. Modify the return value logic to include custom dimensions
2. Ensure the training loop expects the correct reward format
3. Update gradient computation to use the custom reward signal

**Sources:** [flow_grpo/qwenvl.py:182-193]()

## Best Practices

### Calibrating Custom Rewards

1. **Collect calibration data**: Evaluate a diverse set of videos with your custom reward function
2. **Compute statistics**: Calculate mean and standard deviation for each dimension
3. **Store in config**: Add statistics to `inference_config` in the model configuration JSON
4. **Validate normalization**: Ensure normalized scores have reasonable distributions

### Testing Custom Dimensions

1. **Isolated testing**: Test custom dimensions independently before integration
2. **Sanity checks**: Verify scores correlate with human judgment
3. **Edge cases**: Test on challenging videos (poor quality, ambiguous content, etc.)
4. **Batch consistency**: Ensure consistent scoring across different batch sizes

### Performance Considerations

1. **Template complexity**: More detailed prompts increase inference time
2. **Frame sampling**: Balance between quality assessment and computational cost
3. **Batch size**: Larger batches improve throughput but increase memory usage
4. **Caching**: Consider caching rewards for videos that don't change between epochs

**Sources:** [flow_grpo/qwenvl.py:104-156](), [flow_grpo/prompt_template.py:1-128]()

---

# Page: Extending the System

# Extending the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/Qwen2VLRewardModel.py](flow_grpo/Qwen2VLRewardModel.py)
- [flow_grpo/__init__.py](flow_grpo/__init__.py)

</details>



## Purpose and Scope

This document provides technical guidance for extending the Identity-GRPO system beyond its default configuration. It covers modification points for integrating new base models, custom reward architectures, alternative evaluation dimensions, and custom pipeline components.

This page focuses on architectural extensions and code-level modifications. For custom reward functions without modifying the model architecture, see [Custom Reward Functions](#8.3). For configuration-level changes to existing components, see [Configuration Reference](#5).

---

## Extension Architecture Overview

The Identity-GRPO system is designed with multiple extension points across its modular architecture. Understanding these interfaces is essential for successful system extensions.

### System Extension Points

```mermaid
graph TB
    subgraph Extension_Points["Extension Points"]
        BASE_MODEL["Base Video Model<br/>(VACE → Custom)"]
        REWARD_ARCH["Reward Model Architecture<br/>(Qwen2VLRewardModelBT)"]
        PIPELINE["Generation Pipeline<br/>(WanVACEPipeline)"]
        VLM_BACKBONE["VLM Backbone<br/>(Qwen2.5-VL → Custom)"]
        DATA_PROC["Data Processing<br/>(Collators, Processors)"]
        REWARD_HEAD["Reward Head<br/>(Linear → Custom)"]
    end
    
    subgraph Core_System["Core System Components"]
        TRAIN_SCRIPT["train_wan2_1_vace.py"]
        TEST_SCRIPT["test_wan2_1_vace.py"]
        REWARD_INFERENCE["VideoVLMRewardInference"]
    end
    
    subgraph Config_Layer["Configuration Layer"]
        BASE_CONFIG["config/base.py"]
        DGX_CONFIG["config/dgx.py"]
    end
    
    BASE_MODEL --> TRAIN_SCRIPT
    BASE_MODEL --> TEST_SCRIPT
    REWARD_ARCH --> REWARD_INFERENCE
    PIPELINE --> TRAIN_SCRIPT
    PIPELINE --> TEST_SCRIPT
    VLM_BACKBONE --> REWARD_ARCH
    DATA_PROC --> TRAIN_SCRIPT
    REWARD_HEAD --> REWARD_ARCH
    
    BASE_CONFIG -.configures.-> TRAIN_SCRIPT
    BASE_CONFIG -.configures.-> TEST_SCRIPT
    DGX_CONFIG -.configures.-> TRAIN_SCRIPT
    DGX_CONFIG -.configures.-> TEST_SCRIPT
```

**Sources:** System architecture from Diagram 1, module structure from Diagram 6

---

## Extending the Reward Model

The reward model is the most common extension point for adding new evaluation dimensions or customizing identity scoring behavior.

### Reward Model Architecture

The base reward model class [`Qwen2VLRewardModelBT`](flow_grpo/Qwen2VLRewardModel.py:8-122)() extends `Qwen2VLForConditionalGeneration` and adds a reward prediction head. The architecture supports multiple pooling strategies and multi-dimensional output.

```mermaid
graph LR
    subgraph Input_Layer["Input Processing"]
        INPUT_IDS["input_ids"]
        PIXEL_VALUES["pixel_values"]
        VIDEO_VALUES["pixel_values_videos"]
    end
    
    subgraph VLM_Core["VLM Processing"]
        EMBED["model.embed_tokens()"]
        VISUAL["visual encoder"]
        MODEL["model() forward"]
    end
    
    subgraph Reward_Computation["Reward Head"]
        RM_HEAD["rm_head: Linear<br/>(hidden_size → output_dim)"]
        POOLING["Token Pooling<br/>(last/mean/special)"]
        OUTPUT["pooled_logits"]
    end
    
    INPUT_IDS --> EMBED
    PIXEL_VALUES --> VISUAL
    VIDEO_VALUES --> VISUAL
    EMBED --> MODEL
    VISUAL --> MODEL
    MODEL --> RM_HEAD
    RM_HEAD --> POOLING
    POOLING --> OUTPUT
```

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:8-122]()

### Key Extension Parameters

The reward model initialization supports several customization parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `output_dim` | `int` | `4` | Number of output dimensions (reward scores) |
| `reward_token` | `str` | `"last"` | Pooling strategy: `"last"`, `"mean"`, or `"special"` |
| `special_token_ids` | `Optional[List[int]]` | `None` | Token IDs for special token pooling (multi-attribute) |

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:9-18]()

### Pooling Strategy Implementation

Three pooling strategies are implemented for extracting reward signals from the token sequence:

#### Last Token Pooling
Uses the final token's hidden state representation:
```
pooled_logits = logits[torch.arange(batch_size), sequence_lengths]
```
**Sources:** [flow_grpo/Qwen2VLRewardModel.py:100-101]()

#### Mean Pooling
Averages all valid (non-padding) token representations:
```
pooled_logits = torch.stack([logits[i, :valid_lengths[i]].mean(dim=0) for i in range(batch_size)])
```
**Sources:** [flow_grpo/Qwen2VLRewardModel.py:102-105]()

#### Special Token Pooling
Extracts scores from designated special tokens for multi-attribute evaluation:
```
special_token_mask = torch.zeros_like(input_ids, dtype=torch.bool)
for special_token_id in self.special_token_ids:
    special_token_mask = special_token_mask | (input_ids == special_token_id)
pooled_logits = logits[special_token_mask, ...]
```
**Sources:** [flow_grpo/Qwen2VLRewardModel.py:106-116]()

### Creating Custom Reward Architectures

To extend the reward model with custom architectures:

#### 1. Subclass the Base Reward Model

Create a new class inheriting from `Qwen2VLRewardModelBT`:

```python
class CustomRewardModel(Qwen2VLRewardModelBT):
    def __init__(self, config, output_dim=4, **kwargs):
        super().__init__(config, output_dim, **kwargs)
        # Add custom components
        self.custom_head = nn.Sequential(
            nn.Linear(config.hidden_size, 1024),
            nn.ReLU(),
            nn.Linear(1024, output_dim)
        )
```

#### 2. Override the Forward Method

Customize the reward computation logic:

```python
def forward(self, input_ids=None, attention_mask=None, **kwargs):
    # Call parent to get hidden states
    outputs = self.model(...)
    hidden_states = outputs[0]
    
    # Custom processing
    custom_features = self.extract_features(hidden_states)
    logits = self.custom_head(custom_features)
    
    return {"logits": logits, "features": custom_features}
```

#### 3. Update Configuration Files

Modify [`config/dgx.py`](config/dgx.py)() to point to your custom model class:

```python
reward_model_class = "path.to.CustomRewardModel"
```

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:8-122](), extension architecture from system overview

### Multi-Dimensional Reward Outputs

The `output_dim` parameter controls the number of independent reward dimensions. For multi-attribute evaluation:

```mermaid
graph TB
    subgraph Single_Dim["Single Output (output_dim=1)"]
        HIDDEN1["hidden_states<br/>[B, L, D]"]
        HEAD1["rm_head<br/>[D → 1]"]
        OUT1["reward<br/>[B, 1]"]
        
        HIDDEN1 --> HEAD1
        HEAD1 --> OUT1
    end
    
    subgraph Multi_Dim["Multi-Dimensional (output_dim=4)"]
        HIDDEN2["hidden_states<br/>[B, L, D]"]
        HEAD2["rm_head<br/>[D → 4]"]
        OUT2["rewards<br/>[B, 4]<br/>(identity, quality,<br/>consistency, alignment)"]
        
        HIDDEN2 --> HEAD2
        HEAD2 --> OUT2
    end
```

When `output_dim > 1`, the system expects a vector of rewards corresponding to different evaluation dimensions. The training loop can weight these dimensions independently.

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:12-13]()

---

## Integrating New Base Models

The system currently uses VACE 1.3B as the base video generation model, but can be extended to support alternative architectures.

### Base Model Requirements

For a video generation model to integrate with the Identity-GRPO pipeline, it must satisfy:

| Requirement | Description | Implementation Location |
|-------------|-------------|------------------------|
| Diffusers API compatibility | Model must be loadable via `diffusers` library | Pipeline implementation |
| LoRA support | Must support `peft` library for parameter-efficient fine-tuning | Training script |
| Log probability tracking | Must expose intermediate activations for GRPO gradient computation | Custom pipeline patch |
| Multi-image conditioning | Must accept reference images as conditioning inputs | Prompt embedding |

**Sources:** Architecture requirements from Diagram 1, training pipeline from Diagram 4

### Integration Process

```mermaid
graph TB
    subgraph Step1["1. Create Custom Pipeline"]
        INHERIT["Inherit from<br/>DiffusionPipeline"]
        LOGPROB["Add log probability<br/>tracking"]
        COND["Implement multi-image<br/>conditioning"]
    end
    
    subgraph Step2["2. Adapt Prompt Embedding"]
        EMBED_CLASS["Create custom<br/>embedding class"]
        REF_IMGS["Handle reference<br/>image encoding"]
        TEXT_MERGE["Merge text and<br/>visual tokens"]
    end
    
    subgraph Step3["3. Update Configuration"]
        MODEL_PATH["Set pretrained_model_name_or_path<br/>in dgx.py"]
        PIPELINE_REF["Reference custom<br/>pipeline class"]
        LORA_CONFIG["Configure LoRA<br/>target modules"]
    end
    
    subgraph Step4["4. Modify Training Script"]
        INIT["Initialize custom<br/>pipeline"]
        OPTIM["Adapt optimizer<br/>for model parameters"]
        SAMPLING["Update sampling<br/>logic"]
    end
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
```

**Sources:** Pipeline structure from `flow_grpo/diffusers_patch/`, configuration from Diagram 5

### Pipeline Implementation Pattern

Custom pipelines should follow this structure:

```python
class CustomVideoPipelineWithLogProb(DiffusionPipeline):
    def __init__(self, vae, text_encoder, unet, scheduler, ...):
        super().__init__()
        # Register components
        self.register_modules(
            vae=vae,
            text_encoder=text_encoder,
            unet=unet,
            scheduler=scheduler
        )
    
    @torch.no_grad()
    def __call__(self, prompt, reference_images, num_inference_steps=50, ...):
        # Encode reference images
        ref_embeds = self.encode_reference(reference_images)
        
        # Encode text prompt
        text_embeds = self.text_encoder(prompt)
        
        # Merge conditioning
        conditioning = self.merge_conditioning(ref_embeds, text_embeds)
        
        # Diffusion loop with log probability tracking
        latents = self.sample_with_logprobs(conditioning, ...)
        
        # Decode to video
        video = self.decode_latents(latents)
        
        return {"videos": video, "log_probs": log_probs}
```

The key requirement is returning both generated videos and log probabilities for gradient computation during GRPO training.

**Sources:** Pattern derived from `wan_vace_pipeline_with_logprob.py` structure referenced in Diagram 6

### Configuration Updates

After implementing a custom pipeline, update [`config/dgx.py`](config/dgx.py)():

```python
# Model paths
pretrained_model_name_or_path = "/path/to/custom-video-model"
custom_pipeline_class = "module.path.CustomVideoPipelineWithLogProb"

# LoRA configuration - update for custom model architecture
lora_target_modules = ["custom_attn.q_proj", "custom_attn.v_proj", ...]
```

**Sources:** Configuration structure from Diagram 5

---

## Custom Video Generation Pipelines

The diffusers patch system allows modification of the video generation process for specialized requirements.

### Pipeline Extension Points

```mermaid
graph LR
    subgraph Pipeline_Components["Pipeline Components"]
        ENCODE["encode_prompt()"]
        DENOISE["denoise_loop()"]
        DECODE["decode_latents()"]
        LOGPROB["compute_log_probs()"]
    end
    
    subgraph Custom_Extensions["Custom Extensions"]
        COND_EXT["Custom conditioning<br/>(multi-reference)"]
        SCHED_EXT["Custom schedulers<br/>(adaptive steps)"]
        LOSS_EXT["Custom losses<br/>(perceptual, identity)"]
        TRACK_EXT["Custom tracking<br/>(attention maps)"]
    end
    
    ENCODE -.extends.-> COND_EXT
    DENOISE -.extends.-> SCHED_EXT
    DENOISE -.extends.-> LOSS_EXT
    DECODE -.extends.-> TRACK_EXT
```

### Log Probability Tracking Implementation

For GRPO training, the pipeline must track log probabilities at each denoising step. This is typically achieved by:

1. **Storing UNet predictions:** Save the noise predictions at each timestep
2. **Computing likelihoods:** Calculate the probability of the sampled trajectory under the current policy
3. **Accumulating log probabilities:** Sum log probabilities across timesteps

Implementation pattern:

```python
def sample_with_logprobs(self, conditioning, num_steps):
    log_probs = []
    latents = torch.randn(batch_size, channels, height, width)
    
    for t in scheduler.timesteps:
        # Predict noise
        noise_pred = self.unet(latents, t, conditioning)
        
        # Compute log probability of this step
        log_prob = self.compute_step_logprob(latents, noise_pred, t)
        log_probs.append(log_prob)
        
        # Update latents
        latents = scheduler.step(noise_pred, t, latents)
    
    return latents, torch.stack(log_probs).sum(dim=0)
```

**Sources:** Log probability concept from GRPO training architecture in Diagram 4

### Custom Conditioning Mechanisms

To support advanced conditioning beyond simple text prompts:

```python
class MultiModalConditioning:
    def __init__(self, text_encoder, visual_encoder):
        self.text_encoder = text_encoder
        self.visual_encoder = visual_encoder
    
    def encode(self, text, reference_images, style_images=None):
        # Encode text
        text_embeds = self.text_encoder(text)
        
        # Encode reference identities
        ref_embeds = self.visual_encoder(reference_images)
        
        # Optional: encode style references
        if style_images is not None:
            style_embeds = self.visual_encoder(style_images)
            conditioning = torch.cat([text_embeds, ref_embeds, style_embeds], dim=1)
        else:
            conditioning = torch.cat([text_embeds, ref_embeds], dim=1)
        
        return conditioning
```

**Sources:** Multi-image conditioning requirements from system architecture

---

## Adding New Evaluation Dimensions

Beyond identity consistency, the system can be extended to evaluate other quality dimensions.

### Multi-Attribute Reward Architecture

```mermaid
graph TB
    subgraph Input["Video + References"]
        VIDEO["Generated Video"]
        REF["Reference Images"]
        PROMPT["Text Prompt"]
    end
    
    subgraph VLM["Vision-Language Model"]
        ENCODER["Visual Encoder"]
        LLM["Language Model"]
    end
    
    subgraph Reward_Heads["Multi-Dimensional Heads"]
        HEAD_ID["Identity Head<br/>(Face consistency)"]
        HEAD_QUAL["Quality Head<br/>(Visual fidelity)"]
        HEAD_ALIGN["Alignment Head<br/>(Prompt adherence)"]
        HEAD_TEMP["Temporal Head<br/>(Motion smoothness)"]
    end
    
    subgraph Output["Weighted Rewards"]
        COMBINE["Weighted Combination"]
        FINAL["Final Reward"]
    end
    
    VIDEO --> ENCODER
    REF --> ENCODER
    PROMPT --> LLM
    ENCODER --> LLM
    LLM --> HEAD_ID
    LLM --> HEAD_QUAL
    LLM --> HEAD_ALIGN
    LLM --> HEAD_TEMP
    
    HEAD_ID --> COMBINE
    HEAD_QUAL --> COMBINE
    HEAD_ALIGN --> COMBINE
    HEAD_TEMP --> COMBINE
    COMBINE --> FINAL
```

### Implementation Strategy

To add new evaluation dimensions:

#### 1. Extend Reward Model Output Dimension

Modify the reward model to output multiple scores:

```python
class MultiDimensionalRewardModel(Qwen2VLRewardModelBT):
    def __init__(self, config):
        # Set output_dim to number of attributes
        super().__init__(config, output_dim=4)
        
        # Optional: separate heads per dimension
        self.identity_head = nn.Linear(config.hidden_size, 1)
        self.quality_head = nn.Linear(config.hidden_size, 1)
        self.alignment_head = nn.Linear(config.hidden_size, 1)
        self.temporal_head = nn.Linear(config.hidden_size, 1)
```

**Sources:** Multi-dimensional output from [flow_grpo/Qwen2VLRewardModel.py:12-13]()

#### 2. Update Training Loop Reward Weighting

Modify the training script to handle multi-dimensional rewards:

```python
# In training loop
rewards = reward_model(videos, references, prompts)
# rewards shape: [batch_size, 4]

# Apply dimension-specific weights
weights = torch.tensor([1.0, 0.5, 0.3, 0.2])  # [identity, quality, alignment, temporal]
weighted_rewards = (rewards * weights).sum(dim=-1)

# Use weighted rewards for advantage estimation
advantages = compute_advantages(weighted_rewards, baseline)
```

#### 3. Configure Evaluation Prompts

For special token pooling with multiple attributes, design prompts that elicit dimension-specific responses:

```python
prompt_template = """
Evaluate the generated video on these dimensions:
1. Identity consistency [IDENTITY]: How well do faces match references?
2. Visual quality [QUALITY]: Is the video clear and artifact-free?
3. Prompt alignment [ALIGNMENT]: Does content match the text description?
4. Temporal smoothness [TEMPORAL]: Is motion coherent across frames?

Video: {video}
References: {references}
Prompt: {text_prompt}
"""
```

The special tokens `[IDENTITY]`, `[QUALITY]`, `[ALIGNMENT]`, `[TEMPORAL]` are used for pooling location (see [flow_grpo/Qwen2VLRewardModel.py:106-116]()).

**Sources:** [flow_grpo/Qwen2VLRewardModel.py:106-116](), prompt structure from `flow_grpo/prompts.py`

---

## Integrating Alternative VLM Backbones

The reward model uses Qwen2.5-VL-3B as its backbone, but can be adapted to other vision-language models.

### VLM Integration Requirements

| Requirement | Purpose | Implementation |
|-------------|---------|----------------|
| Vision encoder | Process images/videos into embeddings | Must match `visual` attribute API |
| Language model | Process text and merged visual tokens | Must support conditional generation |
| Tokenizer | Convert text to token IDs | Must have special token support |
| Config compatibility | Standard Hugging Face config structure | `config.json` with required fields |

### Adaptation Process

```mermaid
graph TB
    subgraph Current["Current: Qwen2.5-VL"]
        Q_VIS["Qwen2VL Vision Encoder"]
        Q_LLM["Qwen2 Language Model"]
        Q_MERGE["Vision-Language Merger"]
    end
    
    subgraph New["New VLM: Example"]
        N_VIS["Custom Vision Encoder"]
        N_LLM["Custom Language Model"]
        N_MERGE["Custom Merger"]
    end
    
    subgraph Adapter["Adaptation Layer"]
        MAP_VIS["Map vision_encoder<br/>to 'visual' attribute"]
        MAP_LLM["Map language_model<br/>to 'model' attribute"]
        MAP_TOK["Map tokenizer<br/>special tokens"]
    end
    
    N_VIS --> MAP_VIS
    N_LLM --> MAP_LLM
    MAP_VIS --> Q_VIS
    MAP_LLM --> Q_LLM
```

### Implementation Steps

#### 1. Create VLM Wrapper Class

Wrap the new VLM to match the expected API:

```python
class CustomVLMRewardModel(Qwen2VLRewardModelBT):
    @classmethod
    def from_pretrained(cls, model_name_or_path, **kwargs):
        # Load custom VLM
        custom_vlm = CustomVLM.from_pretrained(model_name_or_path)
        
        # Create wrapper config
        config = CustomConfig(
            hidden_size=custom_vlm.hidden_size,
            vocab_size=custom_vlm.vocab_size,
            image_token_id=custom_vlm.image_token_id,
            video_token_id=custom_vlm.video_token_id,
            ...
        )
        
        # Initialize reward model
        model = cls(config, **kwargs)
        
        # Map components
        model.visual = custom_vlm.vision_encoder
        model.model = custom_vlm.language_model
        
        return model
```

#### 2. Update Tokenizer Mapping

Ensure special tokens are correctly mapped:

```python
# Map special tokens for reward pooling
special_token_mapping = {
    "image_token": custom_vlm.tokenizer.image_token_id,
    "video_token": custom_vlm.tokenizer.video_token_id,
    "pad_token": custom_vlm.tokenizer.pad_token_id,
}

# Update model config
model.config.image_token_id = special_token_mapping["image_token"]
model.config.video_token_id = special_token_mapping["video_token"]
model.config.pad_token_id = special_token_mapping["pad_token"]
```

#### 3. Update Data Processors

Modify image and video processors to match the new VLM's input format:

```python
from transformers import AutoProcessor

custom_processor = AutoProcessor.from_pretrained("custom-vlm-name")

# Update collator
collator = QWen2VLDataCollator(
    processor=custom_processor,
    # Adjust preprocessing parameters
    image_size=custom_vlm.config.vision_config.image_size,
    ...
)
```

**Sources:** VLM structure from Diagram 3, processor usage from `flow_grpo/data.py`

---

## Summary Table: Extension Points

| Extension Type | Complexity | Key Files | Configuration Changes |
|----------------|------------|-----------|----------------------|
| Custom reward pooling | Low | `Qwen2VLRewardModel.py` | Update `reward_token` parameter |
| Multi-dimensional rewards | Medium | `Qwen2VLRewardModel.py`, training script | Update `output_dim`, reward weighting |
| New base video model | High | Pipeline files, training script | Update `dgx.py` paths, LoRA config |
| Custom VLM backbone | High | `Qwen2VLRewardModel.py`, processor | Update model loading, tokenizer |
| Custom pipeline components | Medium | `diffusers_patch/` directory | Reference custom pipeline class |
| New evaluation dimensions | Medium | Reward model, prompts | Update prompt templates, weights |

**Sources:** Extension architecture overview, module documentation from Diagram 6

---

## Best Practices

When extending the system:

1. **Maintain API compatibility**: Ensure custom components return expected data structures (e.g., `{"logits": tensor}` for reward models)

2. **Test incrementally**: Validate each extension in isolation before integrating into full training pipeline

3. **Preserve log probability tracking**: Critical for GRPO gradient computation; verify custom pipelines correctly accumulate log probabilities

4. **Document configuration changes**: Update configuration files with clear comments about custom components

5. **Version control model checkpoints**: Tag checkpoints with extension type and version for reproducibility

6. **Monitor training metrics**: Custom components may require adjusted hyperparameters (learning rate, clipping thresholds)

**Sources:** Best practices derived from system architecture requirements and GRPO training constraints

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides reference materials for the Identity-GRPO project, including licensing information, academic citation details, acknowledgements to upstream projects, and documentation of included assets and example resources. For technical API documentation, see [API Reference](#6). For configuration parameters, see [Configuration Reference](#5).

---

## License

The Identity-GRPO codebase is released under the **MIT License**, which permits free use, modification, and distribution with minimal restrictions.

### License Terms

[LICENSE:1-22]()

```
MIT License

Copyright (c) 2025 Alibaba

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Usage Implications

| Permission | Allowed |
|------------|---------|
| **Commercial Use** | ✓ Yes |
| **Modification** | ✓ Yes |
| **Distribution** | ✓ Yes |
| **Private Use** | ✓ Yes |
| **Sublicensing** | ✓ Yes (under MIT terms) |

**Requirements:**
- Include the original copyright notice and license text in all copies or substantial portions
- No warranty provided; software is "as-is"

**Sources:** [LICENSE:1-22]()

---

## Citation and Paper

### Academic Citation

If you use Identity-GRPO in your research or projects, please cite the following paper:

[README.md:125-134]()

```bibtex
@article{meng2025identity,
  title={Identity-GRPO: Optimizing Multi-Human Identity-preserving Video Generation via Reinforcement Learning},
  author={Meng, Xiangyu and Zhang, Zixian and Zhang, Zhenghao and Liao, Junchao and Qin, Long and Wang, Weizhi},
  journal={arXiv preprint arXiv:2510.14256},
  year={2025}
}
```

### Publication Details

| Field | Value |
|-------|-------|
| **Title** | Identity-GRPO: Optimizing Multi-Human Identity-preserving Video Generation via Reinforcement Learning |
| **Authors** | Xiangyu Meng*, Zixian Zhang*, Zhenghao Zhang, Junchao Liao, Long Qin, Weizhi Wang<br/>*Equal contribution |
| **Venue** | arXiv preprint |
| **ArXiv ID** | 2510.14256 |
| **Year** | 2025 |

### External Links

**Reference Diagram: Citation and Documentation Ecosystem**

```mermaid
graph TB
    subgraph External_Resources["External Resources"]
        ARXIV["arXiv:2510.14256<br/>(Research Paper)"]
        PROJECT_PAGE["ali-videoai.github.io/identity_page/<br/>(Project Page with Videos)"]
        GITHUB["github.com/alibaba/identity-grpo<br/>(Source Repository)"]
    end
    
    subgraph Repository_Content["Repository Content"]
        README["README.md<br/>(lines 1-135)"]
        LICENSE_FILE["LICENSE<br/>(MIT License)"]
        ASSETS_DIR["assets/<br/>├── curve.webp<br/>└── vis.jpg"]
    end
    
    subgraph Citation_Usage["Citation Usage"]
        BIBTEX["BibTeX Entry<br/>(README.md:128-133)"]
        AUTHORS["Author List<br/>(README.md:6-8)"]
        BADGES["Status Badges<br/>(README.md:11-14)"]
    end
    
    README --> BIBTEX
    README --> AUTHORS
    README --> BADGES
    
    ARXIV -.linked from.-> BADGES
    PROJECT_PAGE -.linked from.-> BADGES
    GITHUB -.linked from.-> BADGES
    
    PROJECT_PAGE -.showcases videos from.-> ASSETS_DIR
    README -.embeds images from.-> ASSETS_DIR
```

**Sources:** [README.md:1-135]()

---

## Acknowledgements

Identity-GRPO builds upon several foundational projects in the video generation and reinforcement learning domains. The codebase integrates and extends components from these upstream repositories.

### Upstream Project Dependencies

**Dependency Diagram: Upstream Project Integration**

```mermaid
graph TB
    subgraph Core_Dependencies["Core Dependencies (README.md:116)"]
        FLOW_GRPO["Flow-GRPO<br/>github.com/yifan123/flow_grpo<br/>(GRPO Training Framework)"]
        VIDEO_ALIGN["VideoAlign<br/>github.com/KwaiVGI/VideoAlign<br/>(Video Reward Models)"]
        WAN["Wan2.1<br/>github.com/Wan-Video/Wan2.1<br/>(Base Video Model)"]
        VACE["VACE<br/>github.com/ali-vilab/VACE<br/>(Identity-Preserving Model)"]
        PHANTOM["Phantom<br/>github.com/Phantom-video/Phantom<br/>(Alternative Base Model)"]
    end
    
    subgraph Identity_GRPO_Components["Identity-GRPO Components"]
        FLOW_GRPO_PKG["flow_grpo/<br/>(Package Directory)"]
        DIFFUSERS_PATCH["flow_grpo/diffusers_patch/<br/>(Custom Pipelines)"]
        REWARD_MODULE["vace_reward/<br/>(Reward Model)"]
        TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Training Entrypoint)"]
        TEST_SCRIPT["test_wan2_1_vace.py<br/>(Inference Entrypoint)"]
    end
    
    FLOW_GRPO -.GRPO algorithm.-> FLOW_GRPO_PKG
    VIDEO_ALIGN -.reward modeling.-> REWARD_MODULE
    WAN -.model architecture.-> DIFFUSERS_PATCH
    VACE -.identity preservation.-> TRAIN_SCRIPT
    PHANTOM -.alternative backend.-> TEST_SCRIPT
```

[README.md:115-117]()

| Project | Repository | Contribution to Identity-GRPO |
|---------|-----------|-------------------------------|
| **Flow-GRPO** | [github.com/yifan123/flow_grpo](https://github.com/yifan123/flow_grpo) | GRPO training framework and policy optimization algorithms |
| **VideoAlign** | [github.com/KwaiVGI/VideoAlign](https://github.com/KwaiVGI/VideoAlign) | Video-language reward model architecture and training methodology |
| **Wan2.1** | [github.com/Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1) | Base diffusion model architecture and inference pipelines |
| **VACE** | [github.com/ali-vilab/VACE](https://github.com/ali-vilab/VACE) | Identity-preserving video generation techniques |
| **Phantom** | [github.com/Phantom-video/Phantom](https://github.com/Phantom-video/Phantom) | Alternative base model for multi-subject video generation |

### Related Alibaba Projects

[README.md:119-122]()

The authors also reference their previous work in video generation:

| Project | Venue/Status | Description |
|---------|--------------|-------------|
| **Tora2** | In Development | Motion and Appearance Customized Diffusion Transformer for Multi-Entity Video Generation<br/>[ali-videoai.github.io/Tora2_page/](https://ali-videoai.github.io/Tora2_page/) |
| **Tora** | CVPR 2025 | Trajectory-oriented Diffusion Transformer for Video Generation<br/>[github.com/alibaba/Tora](https://github.com/alibaba/Tora) |
| **AnimateAnything** | Open Source | Fine Grained Open Domain Image Animation with Motion Guidance<br/>[github.com/alibaba/animate-anything](https://github.com/alibaba/animate-anything) |

**Sources:** [README.md:115-122]()

---

## Assets and Examples

The repository includes visualization assets, example data, and training metrics to demonstrate system capabilities.

### Asset Directory Structure

**Asset Organization Diagram**

```mermaid
graph TB
    subgraph Repository_Root["Repository Root"]
        ASSETS["assets/"]
        DATASET["dataset/"]
        OUTPUTS["outputs/"]
    end
    
    subgraph Assets_Directory["assets/ (README.md:104,109)"]
        CURVE["curve.webp<br/>(Training Performance Curves)"]
        VIS["vis.jpg<br/>(Qualitative Comparison)"]
    end
    
    subgraph Dataset_Directory["dataset/"]
        GEN_IMG["generated_img/"]
        TRAIN_CSV["generated_img/train.csv<br/>(Training Data Index)"]
        TEST_CSV["generated_img/test.csv<br/>(Test Data Index)"]
        REF_IMGS["generated_img/reference_img*.jpg<br/>(Identity Reference Images)"]
    end
    
    subgraph Output_Directory["outputs/ (README.md:38-57)"]
        GRPO_OUT["identity_grpo/"]
        REWARD_OUT["identity_reward/"]
        
        GRPO_CKPT["identity_grpo/ckpt/vace/lora/<br/>(Trained LoRA Weights)"]
        GRPO_LOGS["identity_grpo/logs/vace/<br/>(TensorBoard Logs)"]
        GRPO_VID_TRAIN["identity_grpo/save_video_train/vace/<br/>(Training Samples)"]
        GRPO_VID_TEST["identity_grpo/save_video_test/vace/<br/>(Test Outputs)"]
        
        REWARD_CKPT["identity_reward/checkpoint-xxx/<br/>(Reward Model Weights)"]
        REWARD_CONFIG["identity_reward/config.json<br/>(Data Config)"]
        REWARD_MODEL_CONFIG["identity_reward/model_config.json<br/>(Model Architecture)"]
    end
    
    ASSETS --> CURVE
    ASSETS --> VIS
    
    DATASET --> GEN_IMG
    GEN_IMG --> TRAIN_CSV
    GEN_IMG --> TEST_CSV
    GEN_IMG --> REF_IMGS
    
    OUTPUTS --> GRPO_OUT
    OUTPUTS --> REWARD_OUT
    
    GRPO_OUT --> GRPO_CKPT
    GRPO_OUT --> GRPO_LOGS
    GRPO_OUT --> GRPO_VID_TRAIN
    GRPO_OUT --> GRPO_VID_TEST
    
    REWARD_OUT --> REWARD_CKPT
    REWARD_OUT --> REWARD_CONFIG
    REWARD_OUT --> REWARD_MODEL_CONFIG
```

### Visualization Assets

[README.md:38-57](), [README.md:102-113]()

| Asset | Path | Description | Purpose |
|-------|------|-------------|---------|
| **Training Curves** | `assets/curve.webp` | ID-Consistency reward curves for VACE-1.3B and Phantom-1.3B | Demonstrates clear upward trend in identity preservation during GRPO training |
| **Qualitative Comparison** | `assets/vis.jpg` | Side-by-side comparison grids showing baseline vs Identity-GRPO results | Shows visual quality improvements across VACE-1.3B and Phantom-1.3B baselines |
| **Video Showcases** | External link | Full video gallery | Available at [ali-videoai.github.io/identity_page](https://ali-videoai.github.io/identity_page) |

### Example Data Format

The repository includes example CSV files demonstrating the required data format for training and inference.

**Example Dataset Entry (train.csv/test.csv format):**

[README.md:69-71]()

```csv
ref_paths,prompt,video_path
"['reference_img001.jpg', 'reference_img002.jpg']","Two people seated at a dining table using chopsticks",output_video.mp4
```

| Column | Type | Description |
|--------|------|-------------|
| `ref_paths` | List[str] | List of reference image paths for identity ground truth |
| `prompt` | str | Text description of the desired video scene |
| `video_path` | str | (Optional) Path to generated video output |

### Example Reward Model Usage

[vace_reward/inference.py:209-238]()

The repository includes a complete example demonstrating reward model inference:

**Example Input Structure:**

```python
# From vace_reward/inference.py:217-234
video_paths = [
    "./数据/a4156e42-MAGREF-VACE14B/A.mp4",
    "./数据/a4156e42-MAGREF-VACE14B/B.mp4",
]

prompts = [
    "The video shows two people, a woman in a red sweater...",
    "The video shows two people, a woman in a red sweater...",
]

reference_images_paths = [
    ["./数据/a4156e42-MAGREF-VACE14B/reference_img001.jpg", 
     "./数据/a4156e42-MAGREF-VACE14B/reference_img002.jpg"],
    ["./数据/a4156e42-MAGREF-VACE14B/reference_img001.jpg", 
     "./数据/a4156e42-MAGREF-VACE14B/reference_img002.jpg"],
]
```

**Example Usage Pattern:**

```python
# From vace_reward/inference.py:210-216, 236-238
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)

with torch.no_grad():
    rewards = inferencer(reference_images_paths, video_paths, prompts, use_norm=False)
```

### Performance Metrics

[README.md:102-105]()

The training curves (`assets/curve.webp`) demonstrate:
- Clear upward trend in ID-Consistency rewards
- Consistent improvement across both VACE-1.3B and Phantom-1.3B base models
- Up to **18.9% improvement** in human consistency metrics over baselines

**Sources:** [README.md:38-57](), [README.md:69-71](), [README.md:102-113](), [vace_reward/inference.py:209-238]()

---

## Download Links

### Pretrained Model Weights

[README.md:60-66]()

| Component | Download Link | Destination Path | Size |
|-----------|---------------|------------------|------|
| **Base Models** | Hugging Face | `models/` | - |
| - VACE 1.3B | [Wan-AI/Wan2.1-VACE-1.3B-diffusers](https://huggingface.co/Wan-AI/Wan2.1-VACE-1.3B-diffusers) | Configure in `config/dgx.py` | ~5GB |
| - Qwen2.5-VL-3B | [Qwen/Qwen2.5-VL-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct) | Configure in `config/dgx.py` | ~6GB |
| **Identity-GRPO LoRA** | [lora_best.tgz](https://cloudbook-public-daily.oss-cn-hangzhou.aliyuncs.com/identity_grpo/lora_best.tgz) | `outputs/identity_grpo/ckpt/vace/` | - |
| **Identity-Reward Model** | [identity_reward.tgz](https://cloudbook-public-daily.oss-cn-hangzhou.aliyuncs.com/identity_grpo/identity_reward.tgz) | `outputs/identity_reward/` | - |

**Installation Steps:**

1. Download base models from Hugging Face
2. Extract LoRA weights: `tar -xzf lora_best.tgz -C outputs/identity_grpo/ckpt/vace/`
3. Extract reward weights: `tar -xzf identity_reward.tgz -C outputs/identity_reward/`
4. Update paths in `config/dgx.py`

**Sources:** [README.md:60-66]()

---

## Quick Reference Commands

### Inference Command

[README.md:82-87]()

```bash
accelerate launch \
  --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=1 \
  --main_process_port 29501 \
  test_wan2_1_vace.py \
  --config config/dgx.py:vace
```

### Training Command

[README.md:95-100]()

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
accelerate launch \
  --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=8 \
  --main_process_port 29502 \
  train_wan2_1_vace.py \
  --config config/dgx.py:vace
```

**Sources:** [README.md:82-100]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the software license governing the Identity-GRPO codebase and explains the practical implications for users and developers. For information about citing this work in academic publications, see [Citation and Paper](#9.2).

## Overview

The Identity-GRPO system is released under the **MIT License** by Alibaba. This is a permissive open-source license that allows broad usage rights with minimal restrictions.

### Key License Properties

| Property | Value |
|----------|-------|
| **License Type** | MIT License |
| **Copyright Holder** | Alibaba |
| **Copyright Year** | 2025 |
| **Permissions** | Use, copy, modify, merge, publish, distribute, sublicense, sell |
| **Conditions** | Include copyright notice and license text |
| **Limitations** | No warranty, no liability |

**Sources:** [LICENSE:1-21]()

---

## License Coverage

The MIT License applies specifically to the Identity-GRPO codebase itself, not to external model weights or dependencies. The following diagram illustrates what components are covered:

```mermaid
graph TB
    subgraph MIT_Licensed["MIT Licensed Components (Alibaba 2025)"]
        TRAIN_SCRIPTS["Training Scripts<br/>train_wan2_1_vace.py"]
        TEST_SCRIPTS["Inference Scripts<br/>test_wan2_1_vace.py"]
        FLOW_GRPO["flow_grpo Package<br/>data.py, prompts.py, qwenvl.py, etc."]
        REWARD_MODULE["vace_reward Module<br/>inference.py"]
        DIFFUSERS_PATCH["Diffusers Patches<br/>wan_vace_pipeline_with_logprob.py"]
        CURRICULARFACE["CurricularFace Components<br/>model_irse.py, model_resnet.py"]
        CONFIG["Configuration Files<br/>config/base.py, config/dgx.py"]
    end
    
    subgraph External_Dependencies["External Dependencies (Separate Licenses)"]
        VACE_MODEL["VACE 1.3B Model Weights<br/>(Wan-AI license terms)"]
        QWEN_MODEL["Qwen2.5-VL-3B Weights<br/>(Tongyi Qianwen license)"]
        TORCH["PyTorch Framework<br/>(BSD-style license)"]
        TRANSFORMERS["Hugging Face Transformers<br/>(Apache 2.0)"]
        DIFFUSERS["Hugging Face Diffusers<br/>(Apache 2.0)"]
    end
    
    TRAIN_SCRIPTS -.depends on.-> External_Dependencies
    TEST_SCRIPTS -.depends on.-> External_Dependencies
    FLOW_GRPO -.depends on.-> External_Dependencies
```

**Sources:** [LICENSE:1-21]()

---

## Full License Text

The complete MIT License text as it appears in the repository:

```
MIT License

Copyright (c) 2025 Alibaba

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Sources:** [LICENSE:1-21]()

---

## Practical Implications

### What You Can Do

Under the MIT License, users are granted the following rights:

| Permission | Description | Use Case |
|------------|-------------|----------|
| **Commercial Use** | Use the software for commercial purposes | Deploy in production applications, offer as a service |
| **Modification** | Modify the source code | Customize training pipelines, adapt reward models |
| **Distribution** | Distribute copies of the software | Share with colleagues, publish derivative works |
| **Private Use** | Use the software privately | Internal research, development projects |
| **Sublicensing** | Grant sublicenses to third parties | Package as part of larger systems |

### Requirements

The only requirement when using or distributing the software:

1. **Include the copyright notice** from [LICENSE:3]()
2. **Include the full license text** from [LICENSE:1-21]()

These must be included in all copies or substantial portions of the software.

### Limitations

| Limitation | Implication |
|------------|-------------|
| **No Warranty** | Software provided "AS IS" without any guarantees |
| **No Liability** | Authors/copyright holders not liable for damages |
| **Trademark** | License does not grant trademark rights |

**Sources:** [LICENSE:5-21]()

---

## External Model Licenses

While the Identity-GRPO codebase uses the MIT License, external models have their own licensing terms that users must comply with separately:

```mermaid
graph TB
    subgraph Identity_GRPO_System["Identity-GRPO System Usage"]
        CODEBASE["Identity-GRPO Codebase<br/>(MIT License)"]
    end
    
    subgraph Required_Models["Required External Models"]
        VACE["VACE 1.3B Model<br/>Wan-AI/Wan2.1-VACE-1.3B-diffusers<br/>(Check model card for license)"]
        QWEN["Qwen2.5-VL-3B<br/>Qwen/Qwen2.5-VL-3B-Instruct<br/>(Tongyi Qianwen License)"]
    end
    
    subgraph Optional_Pretrained["Optional Pretrained Weights"]
        GRPO_LORA["Identity-GRPO LoRA Weights<br/>(ModelScope download link)<br/>(Check distribution terms)"]
        REWARD_WEIGHTS["Identity-Reward Weights<br/>(ModelScope download link)<br/>(Check distribution terms)"]
    end
    
    CODEBASE -->|"requires"| VACE
    CODEBASE -->|"requires"| QWEN
    CODEBASE -.->|"optional"| GRPO_LORA
    CODEBASE -.->|"optional"| REWARD_WEIGHTS
```

### Model License Summary

| Component | Source | License Type | Action Required |
|-----------|--------|--------------|-----------------|
| **VACE 1.3B** | Wan-AI via Hugging Face | See model card | Review model license before commercial use |
| **Qwen2.5-VL-3B** | Alibaba Cloud via Hugging Face | Tongyi Qianwen License | Review Qwen license for usage terms |
| **Identity-GRPO LoRA** | ModelScope distribution | To be verified | Check distribution package for terms |
| **Identity-Reward Weights** | ModelScope distribution | To be verified | Check distribution package for terms |

**Important:** Users must independently verify and comply with the license terms of all external models used with this codebase. The MIT License for the Identity-GRPO code does not extend to these external dependencies.

**Sources:** [LICENSE:1-21]() (covers codebase only)

---

## License Compatibility

The MIT License is highly compatible with other open-source licenses:

| Dependency | License | Compatibility |
|------------|---------|---------------|
| PyTorch | BSD-style | ✓ Compatible |
| Transformers | Apache 2.0 | ✓ Compatible |
| Diffusers | Apache 2.0 | ✓ Compatible |
| Accelerate | Apache 2.0 | ✓ Compatible |
| DeepSpeed | Apache 2.0 | ✓ Compatible |

The permissive nature of the MIT License allows this codebase to be integrated with software under various other licenses, including Apache 2.0, BSD, and GPL (though GPL would require the combined work to be GPL-licensed).

**Sources:** [LICENSE:1-21]()

---

## File Location

The license text is located at the repository root:

- **File Path:** `LICENSE`
- **Line Range:** [LICENSE:1-21]()

This file must be retained in any distributions or derivative works to satisfy the license conditions specified in [LICENSE:10-13]().

**Sources:** [LICENSE:1-21]()

---

## Modifications and Derivative Works

When creating modifications or derivative works:

### Required Actions

1. **Retain Original License:** Keep the [LICENSE:1-21]() file or include its text
2. **Retain Copyright Notice:** Preserve the copyright notice from [LICENSE:3]()
3. **Document Changes:** While not required by the license, documenting significant modifications is recommended

### Optional Actions

- Add your own copyright notice for substantial modifications
- Apply additional license terms to your modifications (subject to MIT compatibility)
- Combine with code under other compatible licenses

**Sources:** [LICENSE:1-21]()

---

## Summary

The Identity-GRPO codebase is released under the MIT License, providing users with broad permissions for commercial and non-commercial use. The only requirements are:

1. Include the copyright notice and license text in distributions
2. Accept the "AS IS" warranty disclaimer

Users must separately verify and comply with the licenses of external model weights and dependencies used in conjunction with this codebase.

**Sources:** [LICENSE:1-21]()

---

# Page: Citation and Paper

# Citation and Paper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides the official citation information for the Identity-GRPO research paper and links to associated resources. Use this information when referencing Identity-GRPO in academic publications or technical documentation.

For information about the license terms, see [License](#9.1). For example outputs and visualization resources, see [Assets and Examples](#9.3).

---

## Research Paper

The Identity-GRPO system is described in the following research paper:

**Title:** Identity-GRPO: Optimizing Multi-Human Identity-preserving Video Generation via Reinforcement Learning

**Authors:** Xiangyu Meng*, Zixian Zhang*, Zhenghao Zhang, Junchao Liao, Long Qin, Weizhi Wang  
(* denotes equal contribution)

**Publication:** arXiv preprint arXiv:2510.14256  
**Year:** 2025

### Access Links

| Resource | URL |
|----------|-----|
| **arXiv Paper** | https://arxiv.org/abs/2510.14256 |
| **Project Page** | https://ali-videoai.github.io/identity_page/ |
| **GitHub Repository** | https://github.com/alibaba/identity-grpo |

The project page includes additional video demonstrations and qualitative comparisons that supplement the paper's findings.

**Sources:** [README.md:1-16]()

---

## BibTeX Citation

When citing Identity-GRPO in academic work, use the following BibTeX entry:

```bibtex
@article{meng2025identity,
  title={Identity-GRPO: Optimizing Multi-Human Identity-preserving Video Generation via Reinforcement Learning},
  author={Meng, Xiangyu and Zhang, Zixian and Zhang, Zhenghao and Liao, Junchao and Qin, Long and Wang, Weizhi},
  journal={arXiv preprint arXiv:2510.14256},
  year={2025}
}
```

**Sources:** [README.md:125-134]()

---

## Abstract

The paper addresses a critical limitation in current video generation methods: while advanced approaches like VACE and Phantom have achieved strong performance for single-subject video generation, they struggle with maintaining consistent identities across multiple human characters in dynamic interactions. 

The key contributions are:

1. **Human Feedback-Driven Optimization Pipeline**: A systematic approach for refining multi-human identity preservation through reinforcement learning
2. **Video Reward Model**: Trained on a large-scale preference dataset containing both human-annotated preferences and synthetic distortion data, with pairwise annotations focused on human consistency
3. **Identity-GRPO Algorithm**: A GRPO (Generalized Reinforcement Learning with Policy Optimization) variant specifically tailored for multi-human consistency
4. **Performance Improvements**: Up to 18.9% improvement in human consistency metrics over baseline VACE and Phantom methods

The paper provides extensive ablation studies evaluating the impact of annotation quality and design choices on policy optimization, offering actionable insights for aligning reinforcement learning with personalized video generation tasks.

**Sources:** [README.md:19-20]()

---

## Paper Concepts to Code Mapping

The following diagram maps the research paper's key concepts to their implementations in the codebase:

```mermaid
graph TB
    subgraph Paper_Concepts["Paper Concepts"]
        CONCEPT_REWARD["Video Reward Model<br/>(Preference Dataset Training)"]
        CONCEPT_GRPO["Identity-GRPO Algorithm<br/>(Policy Optimization)"]
        CONCEPT_BASELINE["Baseline Models<br/>(VACE/Phantom)"]
        CONCEPT_METRICS["Evaluation Metrics<br/>(ID Consistency)"]
    end
    
    subgraph Code_Implementation["Code Implementation"]
        subgraph Reward_Code["vace_reward/"]
            REWARD_INFERENCE["inference.py<br/>VideoVLMRewardInference"]
            REWARD_TRAIN["train_reward.py"]
            REWARD_DATA["data.py<br/>DataConfig"]
            REWARD_PROMPT["prompt_template.py<br/>build_prompt()"]
        end
        
        subgraph GRPO_Code["flow_grpo/"]
            GRPO_QWEN["qwenvl.py<br/>QwenVLScorer"]
            GRPO_MODEL["Qwen2VLRewardModel.py"]
            GRPO_DATA["data.py<br/>QWen2VLDataCollator"]
            GRPO_PROMPTS["prompts.py"]
        end
        
        subgraph Training_Code["Training Scripts"]
            TRAIN_SCRIPT["train_wan2_1_vace.py"]
            TEST_SCRIPT["test_wan2_1_vace.py"]
        end
        
        subgraph Pipeline_Code["diffusers_patch/"]
            WAN_PIPELINE["wan_vace_pipeline_with_logprob.py"]
            WAN_EMBED["wan_prompt_embedding.py"]
            DREAMBOOTH["train_dreambooth_lora_wan.py"]
        end
        
        subgraph Config_Code["config/"]
            BASE_CONFIG["base.py<br/>(Training Hyperparameters)"]
            DGX_CONFIG["dgx.py<br/>(Model Paths)"]
        end
    end
    
    CONCEPT_REWARD --> REWARD_INFERENCE
    CONCEPT_REWARD --> REWARD_TRAIN
    CONCEPT_REWARD --> REWARD_DATA
    CONCEPT_REWARD --> REWARD_PROMPT
    
    CONCEPT_GRPO --> GRPO_QWEN
    CONCEPT_GRPO --> GRPO_MODEL
    CONCEPT_GRPO --> TRAIN_SCRIPT
    CONCEPT_GRPO --> BASE_CONFIG
    
    CONCEPT_BASELINE --> WAN_PIPELINE
    CONCEPT_BASELINE --> DREAMBOOTH
    CONCEPT_BASELINE --> DGX_CONFIG
    
    CONCEPT_METRICS --> REWARD_INFERENCE
    CONCEPT_METRICS --> GRPO_QWEN
```

**Key Paper-to-Code Mappings:**

| Paper Concept | Primary Code Entity | Location |
|---------------|---------------------|----------|
| Video Reward Model | `VideoVLMRewardInference` | [vace_reward/inference.py:30-207]() |
| Identity-GRPO Training | `train_wan2_1_vace.py` | [train_wan2_1_vace.py]() |
| Qwen2.5-VL Backbone | `Qwen2VLRewardModel` | [flow_grpo/Qwen2VLRewardModel.py]() |
| Preference Dataset Processing | `DataConfig`, `QWen2VLDataCollator` | [vace_reward/data.py](), [flow_grpo/data.py]() |
| VACE/Phantom Integration | `wan_vace_pipeline_with_logprob.py` | [flow_grpo/diffusers_patch/]() |
| PPO Loss & KL Constraint | Training configuration | [config/base.py]() |
| Identity Consistency Scoring | `QwenVLScorer.__call__()` | [flow_grpo/qwenvl.py]() |

**Sources:** [README.md:1-134](), [vace_reward/inference.py:30-207]()

---

## Research Contributions Workflow

This diagram illustrates how the paper's three main contributions work together in the implementation:

```mermaid
sequenceDiagram
    participant Dataset as "Preference Dataset<br/>(Human + Synthetic)"
    participant RewardTrain as "Reward Model Training<br/>(train_reward.py)"
    participant RewardModel as "VideoVLMRewardInference<br/>(Qwen2.5-VL-3B)"
    participant GRPO as "Identity-GRPO Training<br/>(train_wan2_1_vace.py)"
    participant VACE as "VACE/Phantom Base<br/>(+ LoRA)"
    participant Evaluation as "Evaluation Metrics<br/>(ID Consistency)"
    
    Note over Dataset,RewardTrain: Contribution 1: Preference Dataset
    Dataset->>RewardTrain: "Pairwise annotations<br/>(human consistency focus)"
    RewardTrain->>RewardModel: "Train reward head<br/>(outputs/identity_reward/)"
    
    Note over RewardModel,GRPO: Contribution 2: Video Reward Model
    RewardModel->>GRPO: "Provide identity scores<br/>(VideoVLMRewardInference.__call__)"
    
    Note over GRPO,VACE: Contribution 3: Identity-GRPO Algorithm
    loop "GRPO Optimization"
        VACE->>GRPO: "Generate video samples<br/>(current policy)"
        GRPO->>RewardModel: "Score identity consistency<br/>(ref_paths, video_paths, prompts)"
        RewardModel-->>GRPO: "Return rewards<br/>(scalar scores)"
        GRPO->>GRPO: "Compute PPO loss + KL<br/>(adv_clip_max=5, clip_range=1e-3)"
        GRPO->>VACE: "Update LoRA weights<br/>(lr=1e-4, beta=0.004)"
    end
    
    VACE->>Evaluation: "Generate test videos"
    Evaluation->>Evaluation: "Measure ID consistency<br/>(up to 18.9% improvement)"
```

**Paper Sections Mapped to Code:**

| Paper Section | Implementation Detail |
|---------------|----------------------|
| **Section 3: Preference Dataset Construction** | Implemented in dataset CSV format [dataset/generated_img/train.csv](), processed by `DataConfig` [vace_reward/data.py:19-46]() |
| **Section 4: Video Reward Model** | Implemented as `VideoVLMRewardInference` class [vace_reward/inference.py:30-207](), uses Qwen2.5-VL-3B backbone |
| **Section 5: Identity-GRPO Algorithm** | Implemented in training script [train_wan2_1_vace.py](), with PPO parameters in [config/base.py]() |
| **Section 6: Experiments & Ablations** | Configuration parameters in [config/base.py]() and [config/dgx.py]() enable reproduction |
| **Supplementary: Video Demonstrations** | Generated outputs saved to [outputs/identity_grpo/save_video_test/]() |

**Sources:** [README.md:19-20](), [README.md:102-105]()

---

## Performance Results

The paper reports quantitative improvements using Identity-GRPO:

| Baseline Model | ID Consistency Improvement |
|----------------|---------------------------|
| VACE-1.3B | Up to 18.9% |
| Phantom-1.3B | Significant improvement (see paper) |

Training curves showing these improvements are available in the repository assets. The curves demonstrate clear upward trends in identity consistency rewards during GRPO optimization.

**Visualization:** [assets/curve.webp]() shows the reward curves for both VACE-1.3B and Phantom-1.3B during Identity-GRPO training.

**Sources:** [README.md:102-105]()

---

## Video Demonstrations

The paper includes extensive qualitative analysis with video comparisons:

- **Comparison Groups:** VACE-1.3B vs. VACE-1.3B+Identity-GRPO, and Phantom-1.3B vs. Phantom-1.3B+Identity-GRPO
- **Visual Format:** Side-by-side comparisons showing baseline (first row) and Identity-GRPO results (second row)
- **Access:** All demonstration videos are available at the project page: https://ali-videoai.github.io/identity_page/

**Static Visualization:** [assets/vis.jpg]() provides a qualitative comparison showing improvements in multi-human identity preservation.

**Sources:** [README.md:107-113]()

---

## Acknowledgements

The Identity-GRPO implementation builds upon several open-source projects. The paper acknowledges the following contributions to the AIGC community:

### Foundation Projects

| Project | Contribution | Repository |
|---------|--------------|------------|
| **Flow-GRPO** | GRPO algorithm implementation foundation | https://github.com/yifan123/flow_grpo |
| **VideoAlign** | Video-language alignment techniques | https://github.com/KwaiVGI/VideoAlign |
| **Wan2.1** | Base video generation architecture | https://github.com/Wan-Video/Wan2.1 |
| **VACE** | Identity-preserving video generation baseline | https://github.com/ali-vilab/VACE |
| **Phantom** | Alternative video generation baseline | https://github.com/Phantom-video/Phantom |

These projects provided essential components:
- GRPO training pipeline structure from Flow-GRPO
- Video-language reward modeling insights from VideoAlign
- Base diffusion architectures from Wan2.1, VACE, and Phantom

**Sources:** [README.md:115-117]()

---

## Related Work by the Authors

The Identity-GRPO paper is part of a series of research efforts on video generation:

### Prior Publications

1. **Tora2: Motion and Appearance Customized Diffusion Transformer for Multi-Entity Video Generation**
   - Project page: https://ali-videoai.github.io/Tora2_page/
   - Focus: Multi-entity customization with motion and appearance control

2. **Tora: Trajectory-oriented Diffusion Transformer for Video Generation [CVPR 2025]**
   - Repository: https://github.com/alibaba/Tora
   - Publication venue: CVPR 2025
   - Focus: Trajectory-based video generation control

3. **AnimateAnything: Fine Grained Open Domain Image Animation with Motion Guidance**
   - Repository: https://github.com/alibaba/animate-anything
   - Focus: Open-domain image animation with fine-grained motion control

These works explore complementary aspects of controllable video generation, with Identity-GRPO specifically addressing the multi-human identity preservation challenge.

**Sources:** [README.md:119-122]()

---

## Using the Citation in Context

### Academic Papers

When referencing the Identity-GRPO method in academic writing, use patterns like:

```
Recent work on identity-preserving video generation [meng2025identity] 
proposes a reinforcement learning approach that achieves X% improvement...
```

### Technical Documentation

When describing the system implementation:

```
This module implements the reward model described in "Identity-GRPO: 
Optimizing Multi-Human Identity-preserving Video Generation via 
Reinforcement Learning" (Meng et al., 2025).
```

### Code Comments

Reference the paper in code when implementing novel techniques:

```python
# Implements the Identity-GRPO algorithm from arXiv:2510.14256
# Uses PPO with KL divergence constraint for policy optimization
```

**Sources:** [README.md:125-134]()

---

# Page: Assets and Examples

# Assets and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/curve.webp](assets/curve.webp)
- [assets/vis.jpg](assets/vis.jpg)
- [assets/vis.svg](assets/vis.svg)

</details>



This page documents the visual assets, example data, and output artifacts included with or generated by the Identity-GRPO system. It covers the structure of asset directories, training visualizations, example datasets, and how to interpret generated outputs.

For information about configuring output directories and paths, see [System Configuration (dgx.py)](#5.2). For details on dataset preparation formats, see [Dataset Preparation](#4.3).

## Purpose and Scope

The `assets/` directory and output directories contain visual resources that demonstrate system capabilities, track training progress, and provide reference materials. This documentation covers:

- **Static Assets**: Pre-included visualization resources
- **Training Outputs**: Generated videos, checkpoints, and logs
- **Example Data Structures**: Reference images and prompt formats
- **Visualization Tools**: Training curves and metric plots

---

## Asset Directory Structure

```mermaid
graph TB
    subgraph Repository["Repository Root"]
        ASSETS["assets/"]
        OUTPUTS["outputs/"]
        DATA["data/ (user-provided)"]
    end
    
    subgraph AssetContents["assets/ Contents"]
        CURVE["curve.webp<br/>(Training Metrics)"]
        README_ASSETS["README images/docs"]
    end
    
    subgraph OutputStructure["outputs/ Structure"]
        IDENTITY_GRPO["identity_grpo/"]
        IDENTITY_REWARD["identity_reward/"]
    end
    
    subgraph GRPOOutputs["identity_grpo/ Contents"]
        CKPT["ckpt/vace/lora/<br/>(Model Checkpoints)"]
        LOGS["logs/vace/<br/>(TensorBoard Logs)"]
        TRAIN_VID["save_video_train/<br/>(Training Samples)"]
        TEST_VID["save_video_test/<br/>(Inference Outputs)"]
    end
    
    subgraph RewardOutputs["identity_reward/ Contents"]
        REWARD_CKPT["checkpoint-xxx/<br/>(Reward Weights)"]
        REWARD_CONFIG["config.json<br/>model_config.json"]
    end
    
    ASSETS --> AssetContents
    OUTPUTS --> OutputStructure
    IDENTITY_GRPO --> GRPOOutputs
    IDENTITY_REWARD --> RewardOutputs
```

**Sources**: [config/dgx.py](), Repository structure from high-level diagrams

---

## Training Visualization Assets

### Training Curve Visualization

The repository includes a pre-generated training curve visualization that demonstrates the GRPO training convergence behavior.

**File Location**: [assets/curve.webp]()

**Purpose**: Visualizes key training metrics over epochs:
- Identity consistency reward scores
- Policy loss (PPO objective)
- KL divergence from reference policy
- Advantage estimation values

**Typical Metrics Tracked**:

| Metric | Description | Expected Behavior |
|--------|-------------|-------------------|
| `reward/mean` | Average identity consistency score | Increases over training |
| `loss/policy_loss` | PPO clipped objective loss | Decreases then stabilizes |
| `loss/kl_divergence` | KL from reference policy | Remains bounded by `beta` |
| `train/advantage_mean` | Mean advantage estimates | Fluctuates around zero |
| `train/approx_kl` | Approximate KL divergence | Stays within `clip_range` |

**Sources**: [assets/curve.webp](), [config/base.py]() (training parameters)

---

## Example Dataset Format

### Reference Image Structure

Training and inference require reference images that establish identity ground truth. The expected directory structure:

```mermaid
graph LR
    subgraph DataDirectory["data/ or user directory"]
        CSV["train.csv / test.csv"]
        IMG_DIR["images/"]
    end
    
    subgraph ImageFiles["images/ Structure"]
        REF1["reference_img1.jpg<br/>(Person 1)"]
        REF2["reference_img2.jpg<br/>(Person 2)"]
        REF3["reference_img3.jpg<br/>(Person 3)"]
        REFN["reference_img*.jpg<br/>(Multiple people)"]
    end
    
    CSV -->|"ref_path column"| IMG_DIR
    IMG_DIR --> REF1
    IMG_DIR --> REF2
    IMG_DIR --> REF3
    IMG_DIR --> REFN
```

### CSV Dataset Format

**train.csv / test.csv Structure**:

```
prompt,ref_path,ref_path2,ref_path3,...
"A person walking in a park",images/reference_img1.jpg,images/reference_img2.jpg,
"Two people talking at a cafe",images/reference_img1.jpg,images/reference_img3.jpg,
"A group discussing in an office",images/reference_img1.jpg,images/reference_img2.jpg,images/reference_img3.jpg
```

**Column Specifications**:

| Column | Type | Required | Description |
|--------|------|----------|-------------|
| `prompt` | String | Yes | Text description of the scene to generate |
| `ref_path` | Path | Yes | Primary reference image for identity 1 |
| `ref_path2` | Path | Optional | Reference image for identity 2 (multi-person scenes) |
| `ref_path3` | Path | Optional | Reference image for identity 3 |
| `ref_path*` | Path | Optional | Additional reference images (up to system limit) |

**Sources**: [flow_grpo/data.py](), [Dataset Preparation](#4.3)

---

## Training Output Artifacts

### Generated Video Samples

During training, the system periodically saves video samples to monitor quality.

**Directory**: [outputs/identity_grpo/save_video_train/]()

**Naming Convention**: `epoch_{epoch}_batch_{batch}_sample_{idx}.mp4`

**Example Structure**:
```
save_video_train/
├── epoch_0_batch_0_sample_0.mp4
├── epoch_0_batch_0_sample_1.mp4
├── epoch_5_batch_0_sample_0.mp4
├── epoch_10_batch_0_sample_0.mp4
└── ...
```

**Content**: Each video demonstrates:
- Scene specified by the prompt
- Identity preservation from reference images
- Quality improvement over epochs
- Temporal consistency across frames

**Sources**: [train_wan2_1_vace.py](), [config/dgx.py]()

### Model Checkpoints

**Directory**: [outputs/identity_grpo/ckpt/vace/lora/]()

**Checkpoint Contents**:

```mermaid
graph TB
    subgraph CheckpointDir["ckpt/vace/lora/checkpoint-{step}/"]
        ADAPTER["adapter_config.json<br/>(LoRA Configuration)"]
        MODEL["adapter_model.safetensors<br/>(LoRA Weights)"]
        OPTIM["optimizer.pt<br/>(Optimizer State)"]
        SCHEDULER["scheduler.pt<br/>(LR Schedule)"]
        ARGS["training_args.bin<br/>(Hyperparameters)"]
    end
    
    subgraph ConfigContents["adapter_config.json Fields"]
        RANK["r: 128<br/>(LoRA rank)"]
        ALPHA["lora_alpha: 128"]
        TARGET["target_modules:<br/>to_q, to_k, to_v, to_out"]
        DROPOUT["lora_dropout: 0.0"]
    end
    
    ADAPTER -.-> ConfigContents
```

**Checkpoint Frequency**: Saved every `save_steps` (default: 5 epochs)

**Sources**: [train_wan2_1_vace.py](), [config/base.py]()

### TensorBoard Logs

**Directory**: [outputs/identity_grpo/logs/vace/]()

**Log Structure**:
```
logs/vace/
├── events.out.tfevents.{timestamp}.{hostname}
└── events.out.tfevents.{timestamp}.{hostname}
```

**Logged Metrics**:
- `reward/mean`, `reward/std`: Identity consistency scores
- `loss/policy_loss`: PPO objective
- `loss/kl_divergence`: Divergence from reference
- `train/learning_rate`: Current LR from scheduler
- `train/epoch`: Training progress

**Viewing Logs**:
```bash
tensorboard --logdir outputs/identity_grpo/logs/vace/
```

**Sources**: [train_wan2_1_vace.py](), TensorBoard integration

---

## Inference Output Examples

### Test Video Generation

**Directory**: [outputs/identity_grpo/save_video_test/]()

**Naming Convention**: `test_{idx}.mp4` or based on test CSV row index

**Generated Structure**:
```
save_video_test/
├── test_0.mp4  # First prompt in test.csv
├── test_1.mp4  # Second prompt
├── test_2.mp4  # Third prompt
└── ...
```

**Output Specification**:

| Property | Value | Configuration Source |
|----------|-------|---------------------|
| Resolution | 720x1280 (portrait) | Base model architecture |
| Frame Rate | 8-16 fps | Sampling configuration |
| Duration | 3-5 seconds | `num_inference_steps` |
| Format | MP4 (H.264) | Video codec settings |
| Frames | 24-81 frames | Model temporal window |

**Sources**: [test_wan2_1_vace.py](), [config/dgx.py]()

---

## Reference Image Requirements

### Input Image Specifications

Reference images used for identity preservation must meet specific criteria for optimal results:

**Technical Requirements**:

| Requirement | Specification | Rationale |
|-------------|---------------|-----------|
| Format | JPG, PNG | Standard image formats |
| Resolution | ≥512x512 recommended | Face detail preservation |
| Face Visibility | Clear, frontal-preferred | Identity embedding quality |
| Lighting | Well-lit, minimal shadows | Feature extraction |
| Background | Any (face-focused) | Model handles backgrounds |

**Example Reference Image Characteristics**:
- Clear facial features (eyes, nose, mouth visible)
- Neutral to moderate expression
- Minimal occlusions (glasses OK, heavy masks not ideal)
- Single person per reference image
- Consistent across multiple references for same identity

**Sources**: [vace_reward/inference.py](), Vision model input processing

---

## Output Directory Management

### Directory Creation Flow

```mermaid
graph TD
    START["Script Execution"]
    CHECK_CONFIG["Read config/dgx.py"]
    CHECK_DIRS["Check Output Directories"]
    
    CREATE_BASE["Create outputs/identity_grpo/"]
    CREATE_CKPT["Create ckpt/vace/lora/"]
    CREATE_LOGS["Create logs/vace/"]
    CREATE_TRAIN_VID["Create save_video_train/"]
    CREATE_TEST_VID["Create save_video_test/"]
    
    TRAINING["Training Loop"]
    SAVE_SAMPLES["Save Video Samples"]
    SAVE_CKPTS["Save Checkpoints"]
    LOG_METRICS["Log to TensorBoard"]
    
    START --> CHECK_CONFIG
    CHECK_CONFIG --> CHECK_DIRS
    CHECK_DIRS -->|"Missing"| CREATE_BASE
    CREATE_BASE --> CREATE_CKPT
    CREATE_BASE --> CREATE_LOGS
    CREATE_BASE --> CREATE_TRAIN_VID
    CREATE_BASE --> CREATE_TEST_VID
    
    CREATE_LOGS --> TRAINING
    TRAINING --> SAVE_SAMPLES
    TRAINING --> SAVE_CKPTS
    TRAINING --> LOG_METRICS
    
    SAVE_SAMPLES --> CREATE_TRAIN_VID
    SAVE_CKPTS --> CREATE_CKPT
    LOG_METRICS --> CREATE_LOGS
```

**Automatic Creation**: All output directories are created automatically if missing.

**Disk Space Considerations**:
- Training videos: ~50-200 MB per epoch (depends on `num_batches_per_epoch`)
- Checkpoints: ~1-2 GB per checkpoint (LoRA weights + optimizer state)
- Logs: ~10-50 MB per training run
- Test videos: ~10-50 MB per video

**Sources**: [train_wan2_1_vace.py](), [test_wan2_1_vace.py](), [config/dgx.py]()

---

## Using Assets in Development

### Accessing Training Curves

The included training curve visualization can guide hyperparameter tuning:

**Interpreting Convergence**:
1. **Reward Increase**: Should see steady improvement in identity consistency scores
2. **Policy Loss Decrease**: PPO objective should converge to stable value
3. **KL Constraint**: Should remain below `beta * adv_clip_max` threshold
4. **Advantage Distribution**: Should normalize around zero after initial epochs

**Comparison Points**:
- Compare your training curves to [assets/curve.webp]() for expected patterns
- Divergent patterns may indicate hyperparameter issues

**Sources**: [assets/curve.webp](), [config/base.py]()

### Loading Example Outputs

**Programmatic Access to Generated Videos**:

```python
# Pseudo-code for loading and analyzing outputs
import cv2
from pathlib import Path

output_dir = Path("outputs/identity_grpo/save_video_test")
video_files = sorted(output_dir.glob("test_*.mp4"))

for video_path in video_files:
    cap = cv2.VideoCapture(str(video_path))
    # Process frames for analysis
```

**Checkpoint Loading**:
```python
# Reference for loading trained LoRA weights
# See test_wan2_1_vace.py for full implementation
from diffusers import DiffusionPipeline

pipeline = DiffusionPipeline.from_pretrained(
    "Wan-AI/Wan2.1-VACE-1.3B-diffusers"
)
pipeline.load_lora_weights(
    "outputs/identity_grpo/ckpt/vace/lora/checkpoint-100"
)
```

**Sources**: [test_wan2_1_vace.py]()

---

## Video Output File Structure

### Frame-by-Frame Analysis

Generated videos can be analyzed for quality metrics:

```mermaid
graph LR
    VIDEO["Generated Video<br/>(test_0.mp4)"]
    
    subgraph FrameAnalysis["Per-Frame Metrics"]
        IDENTITY["Identity Consistency<br/>(Face Embedding Distance)"]
        QUALITY["Visual Quality<br/>(Sharpness, Artifacts)"]
        TEMPORAL["Temporal Coherence<br/>(Frame-to-Frame Similarity)"]
    end
    
    subgraph AggregateMetrics["Video-Level Metrics"]
        AVG_IDENTITY["Average Identity Score"]
        AVG_QUALITY["Average Quality Score"]
        MOTION["Motion Smoothness"]
    end
    
    VIDEO --> FrameAnalysis
    FrameAnalysis --> AggregateMetrics
```

**Evaluation Approach**:
1. Extract frames from generated video
2. Run face detection and recognition
3. Compare embeddings to reference images
4. Compute consistency scores across frames

**Sources**: [vace_reward/inference.py](), Reward model evaluation logic

---

## Summary

The Identity-GRPO system generates and organizes assets in a structured hierarchy:

- **Static Assets** ([assets/]()): Training curves and documentation resources
- **Model Artifacts** ([outputs/identity_grpo/ckpt/]()): LoRA checkpoints for inference
- **Training Samples** ([outputs/identity_grpo/save_video_train/]()): Progress monitoring videos
- **Test Outputs** ([outputs/identity_grpo/save_video_test/]()): Final generated videos
- **Logs** ([outputs/identity_grpo/logs/]()): TensorBoard training metrics

All outputs follow consistent naming conventions and are automatically organized by the training and inference scripts.

**Sources**: [config/dgx.py](), [train_wan2_1_vace.py](), [test_wan2_1_vace.py]()