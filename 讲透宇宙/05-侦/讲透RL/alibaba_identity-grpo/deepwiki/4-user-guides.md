<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 4 User Guides · fetched 2026-12-07 -->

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

