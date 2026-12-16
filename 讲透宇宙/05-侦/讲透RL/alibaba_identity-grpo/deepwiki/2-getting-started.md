<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 2 Getting Started · fetched 2026-12-07 -->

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

