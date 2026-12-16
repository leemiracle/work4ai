<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 3 Core Concepts · fetched 2026-12-07 -->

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

