<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 8 Advanced Topics · fetched 2026-12-07 -->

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

