<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 5 Configuration Reference · fetched 2026-12-07 -->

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

