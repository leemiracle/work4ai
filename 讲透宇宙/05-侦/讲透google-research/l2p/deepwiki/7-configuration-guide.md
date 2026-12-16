<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 7 Configuration Guide · fetched 2026-11-24 -->

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cifar100_l2p.py](configs/cifar100_l2p.py)
- [configs/imr_dualprompt.py](configs/imr_dualprompt.py)

</details>



This document explains the configuration system used throughout the L2P/DualPrompt repository. It covers the structure of configuration files, common parameters, and how to create custom experiment configurations. For detailed parameter references, see [L2P Configuration Reference](#7.1), [DualPrompt Configuration Reference](#7.2), and [Common Configuration Parameters](#7.3). For information on running experiments with configurations, see [Quick Start](#2.2).

## Configuration System Overview

All experiments in this repository are controlled through configuration files located in the `configs/` directory. Each configuration file implements a `get_config()` function that returns a `ml_collections.ConfigDict` object containing all parameters needed for an experiment.

The configuration system follows these principles:
- **Single source of truth**: All hyperparameters, model settings, and training options are defined in config files
- **Type safety**: Uses `ml_collections.ConfigDict` for structured, validated configurations
- **Composability**: Configurations can reference pretrained checkpoints and build upon base settings
- **Reproducibility**: Each config file fully specifies an experiment, including random seeds

### Configuration Loading Flow

```mermaid
flowchart TD
    User["User invokes:<br/>python main.py<br/>--my_config configs/cifar100_l2p.py<br/>--workdir ./output"]
    
    Main["main.py"]
    GetConfig["get_config() function"]
    ConfigDict["ml_collections.ConfigDict"]
    
    MainParse["Parse command-line flags"]
    MainLoad["Import config module"]
    MainMerge["Merge with CLI overrides"]
    
    Train["train_continual.py:<br/>train_and_evaluate()"]
    Model["models/vit.py:<br/>create_model()"]
    Data["input_pipeline.py:<br/>create_split_imagenet_r()"]
    
    User --> Main
    Main --> MainParse
    MainParse --> MainLoad
    MainLoad --> GetConfig
    GetConfig --> ConfigDict
    ConfigDict --> MainMerge
    
    MainMerge --> Train
    MainMerge --> Model
    MainMerge --> Data
    
    ConfigDict -.->|"config.model_name"| Model
    ConfigDict -.->|"config.continual.*"| Train
    ConfigDict -.->|"config.dataset"| Data
    ConfigDict -.->|"config.prompt_pool_param.*"| Model
```

**Sources**: [configs/cifar100_l2p.py:21-22](), [configs/imr_dualprompt.py:21-22]()

## Configuration Structure

Each configuration file is organized into logical sections. The following diagram shows the hierarchical structure of configuration parameters:

```mermaid
graph TD
    Config["ConfigDict<br/>(root)"]
    
    Model["Model Settings"]
    ModelName["model_name"]
    InitCkpt["init_checkpoint"]
    InputSize["input_size, resize_size"]
    
    Training["Training Settings"]
    LR["learning_rate"]
    Optim["optim, sgd_momentum"]
    Epochs["num_epochs"]
    GradClip["grad_clip_max_norm"]
    BatchSize["per_device_batch_size"]
    
    Continual["config.continual<br/>(ConfigDict)"]
    NumTasks["num_tasks"]
    ClassesPerTask["num_classes_per_task"]
    TrainMask["train_mask"]
    EvalTaskInc["eval_task_inc"]
    
    PromptPool["config.prompt_pool_param<br/>(ConfigDict)"]
    PoolSize["pool_size"]
    Length["length"]
    TopK["top_k"]
    PromptKey["prompt_key"]
    EmbedKey["embedding_key"]
    
    Prompts["Prompt Settings"]
    UseGPrompt["use_g_prompt"]
    UseEPrompt["use_e_prompt"]
    GLength["g_prompt_length"]
    GLayerIdx["g_prompt_layer_idx"]
    ELayerIdx["e_prompt_layer_idx"]
    
    Freeze["Freezing & Constraints"]
    FreezePart["freeze_part"]
    PullConstraint["pull_constraint"]
    PullCoeff["pull_constraint_coeff"]
    
    Config --> Model
    Model --> ModelName
    Model --> InitCkpt
    Model --> InputSize
    
    Config --> Training
    Training --> LR
    Training --> Optim
    Training --> Epochs
    Training --> GradClip
    Training --> BatchSize
    
    Config --> Continual
    Continual --> NumTasks
    Continual --> ClassesPerTask
    Continual --> TrainMask
    Continual --> EvalTaskInc
    
    Config --> PromptPool
    PromptPool --> PoolSize
    PromptPool --> Length
    PromptPool --> TopK
    PromptPool --> PromptKey
    PromptPool --> EmbedKey
    
    Config --> Prompts
    Prompts --> UseGPrompt
    Prompts --> UseEPrompt
    Prompts --> GLength
    Prompts --> GLayerIdx
    Prompts --> ELayerIdx
    
    Config --> Freeze
    Freeze --> FreezePart
    Freeze --> PullConstraint
    Freeze --> PullCoeff
```

**Sources**: [configs/cifar100_l2p.py:23-138](), [configs/imr_dualprompt.py:23-134]()

### Main Configuration Sections

The following table summarizes the primary configuration sections and their purposes:

| Section | Description | Key Parameters |
|---------|-------------|----------------|
| **Model Settings** | Vision Transformer architecture and initialization | `model_name`, `init_checkpoint`, `model_config` |
| **Training Settings** | Optimizer, learning rate, and training loop control | `learning_rate`, `optim`, `num_epochs`, `per_device_batch_size` |
| **Continual Learning** | Task sequencing and evaluation modes | `config.continual.num_tasks`, `config.continual.eval_task_inc` |
| **Prompt Configuration** | G-Prompt and E-Prompt settings | `use_g_prompt`, `use_e_prompt`, `g_prompt_layer_idx`, `e_prompt_layer_idx` |
| **Prompt Pool** | E-Prompt pool parameters for L2P/DualPrompt | `config.prompt_pool_param.pool_size`, `config.prompt_pool_param.top_k` |
| **Freezing & Constraints** | Which model components to freeze and prompt regularization | `freeze_part`, `pull_constraint`, `pull_constraint_coeff` |
| **Data Processing** | Dataset selection and preprocessing | `dataset`, `input_size`, `norm_01` |
| **Evaluation** | Evaluation frequency and modes | `eval_every_steps`, `offline_eval`, `eval_last_only` |
| **Checkpoint Management** | Saving and loading checkpoints | `checkpoint_every_steps`, `save_last_ckpt_only` |

**Sources**: [configs/cifar100_l2p.py:24-127](), [configs/imr_dualprompt.py:24-131]()

## Creating Custom Configurations

To create a custom configuration, follow this pattern:

### Step 1: Create Configuration File

Create a new file in `configs/` (e.g., `configs/my_experiment.py`):

```python
import ml_collections

def get_config():
    """Return config for custom experiment."""
    config = ml_collections.ConfigDict()
    
    # Model settings
    config.model_name = "ViT-B_16"
    config.init_checkpoint = ml_collections.FieldReference(None, field_type=str)
    
    # Add other required parameters...
    
    return config
```

### Step 2: Specify Core Parameters

Every configuration must define these core parameters:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `model_name` | str | ViT model variant | `"ViT-B_16"` |
| `per_device_batch_size` | int | Batch size per device | `16` |
| `dataset` | str | Dataset name | `"cifar100"`, `"imagenet_r"` |
| `learning_rate` | float | Base learning rate | `0.03` |
| `num_epochs` | int | Epochs per task | `5` |
| `continual` | ConfigDict | Continual learning settings | See below |

### Step 3: Configure Continual Learning

The `config.continual` nested dictionary controls task sequencing:

```python
config.continual = ml_collections.ConfigDict()
config.continual.num_tasks = 10
config.continual.num_classes_per_task = 10
config.continual.train_mask = True
config.continual.eval_task_inc = False
```

**Sources**: [configs/cifar100_l2p.py:64-72](), [configs/imr_dualprompt.py:65-72]()

### Step 4: Configure Prompting Strategy

Choose between L2P (E-Prompt only) or DualPrompt (G-Prompt + E-Prompt):

**L2P Configuration**:
```python
config.use_g_prompt = False
config.use_e_prompt = True
config.e_prompt_layer_idx = [0]
config.use_prefix_tune_for_e_prompt = False
config.vit_classifier = "prompt"
```

**DualPrompt Configuration**:
```python
config.use_g_prompt = True
config.g_prompt_length = 5
config.g_prompt_layer_idx = [0, 1]
config.use_prefix_tune_for_g_prompt = True

config.use_e_prompt = True
config.e_prompt_layer_idx = [2, 3, 4]
config.use_prefix_tune_for_e_prompt = True
config.vit_classifier = "token"
```

**Sources**: [configs/cifar100_l2p.py:86-94](), [configs/imr_dualprompt.py:89-98]()

### Step 5: Configure Prompt Pool

For E-Prompt selection via prompt pooling:

```python
config.prompt_pool = True
config.prompt_pool_param = ml_collections.ConfigDict()
config.prompt_pool_param.pool_size = 10          # Number of prompts in pool
config.prompt_pool_param.length = 10             # Tokens per prompt
config.prompt_pool_param.top_k = 4               # Prompts selected per instance
config.prompt_pool_param.prompt_key = True       # Use learnable keys
config.prompt_pool_param.embedding_key = "cls"   # Key query from [CLS] token
config.prompt_pool_param.batchwise_prompt = True # Select per batch vs per sample
```

**Sources**: [configs/cifar100_l2p.py:97-111](), [configs/imr_dualprompt.py:101-115]()

## Configuration Patterns and Best Practices

### Pattern 1: L2P vs DualPrompt Decision Tree

```mermaid
flowchart TD
    Start["Choose prompting<br/>strategy"]
    
    Method{"Which method?"}
    
    L2P["L2P Configuration"]
    L2PSettings["• use_g_prompt = False<br/>• use_e_prompt = True<br/>• vit_classifier = 'prompt'<br/>• batchwise_prompt = True<br/>• top_k = 4"]
    
    Dual["DualPrompt Configuration"]
    DualSettings["• use_g_prompt = True<br/>• use_e_prompt = True<br/>• vit_classifier = 'token'<br/>• batchwise_prompt = False<br/>• top_k = 1"]
    
    FreezeL2P["freeze_part = <br/>['encoder', 'embedding', 'cls']"]
    FreezeDual["freeze_part = <br/>['encoder', 'embedding', 'cls']"]
    
    Start --> Method
    Method -->|"L2P"| L2P
    Method -->|"DualPrompt"| Dual
    
    L2P --> L2PSettings
    L2PSettings --> FreezeL2P
    
    Dual --> DualSettings
    DualSettings --> FreezeDual
```

**Key Differences**:
- **L2P**: Uses only E-Prompt with multiple selections (`top_k > 1`), batch-wise selection
- **DualPrompt**: Uses G-Prompt + E-Prompt with single selection (`top_k = 1`), instance-wise selection
- **Classifier**: L2P uses `"prompt"` classifier (with E-Prompt), DualPrompt uses `"token"` classifier (standard [CLS])

**Sources**: [configs/cifar100_l2p.py:86-115](), [configs/imr_dualprompt.py:89-115]()

### Pattern 2: Freezing Strategy

The `freeze_part` parameter controls which components are frozen during training:

| Freeze Configuration | Components Frozen | Trainable Parameters |
|---------------------|-------------------|---------------------|
| `["encoder", "embedding", "cls"]` | ViT backbone, patch embedding, [CLS] token | Only prompts |
| `[]` | None | All parameters (for replay) |
| `["encoder"]` | Only transformer blocks | Embedding, prompts, classifier |

```python
# Standard configuration (prompt-only training)
config.freeze_part = ["encoder", "embedding", "cls"]

# With replay buffer (allows adaptation)
# config.freeze_part = []
```

**Sources**: [configs/cifar100_l2p.py:115-116](), [configs/imr_dualprompt.py:119-120]()

### Pattern 3: Key Loss (Pull Constraint)

The pull constraint encourages keys to match their selected prompts:

```python
config.pull_constraint = True
config.pull_constraint_coeff = 1.0  # Weight of pull constraint loss
```

This is critical for learning good prompt selection. Disable only for debugging.

**Sources**: [configs/cifar100_l2p.py:121-122](), [configs/imr_dualprompt.py:125-126]()

### Pattern 4: Task-Incremental vs Class-Incremental Evaluation

```python
# Class-incremental (default, harder)
config.continual.eval_task_inc = False
config.continual.train_mask = True  # Mask during training

# Task-incremental (task ID provided at test time)
config.continual.eval_task_inc = True
config.continual.train_mask = True  # Still mask during training
```

**Sources**: [configs/cifar100_l2p.py:69-71](), [configs/imr_dualprompt.py:70-72]()

### Pattern 5: Optimizer Reinitialization

```python
config.reinit_optimizer = True  # Reinitialize optimizer state between tasks
```

Set to `True` (recommended) to prevent momentum from previous tasks affecting new task training.

**Sources**: [configs/cifar100_l2p.py:34](), [configs/imr_dualprompt.py:34]()

## Configuration Usage in Code

The following diagram shows how configuration parameters flow to different system components:

```mermaid
flowchart LR
    Config["ConfigDict<br/>from get_config()"]
    
    subgraph "Model Creation"
        CreateModel["models/vit.py:<br/>create_model(config)"]
        ModelName["config.model_name<br/>→ ViT variant"]
        Prompts["config.use_g_prompt<br/>config.use_e_prompt<br/>→ Prompt modules"]
        PromptPool["config.prompt_pool_param<br/>→ Prompt pool init"]
    end
    
    subgraph "Data Pipeline"
        InputPipe["input_pipeline.py:<br/>create_*_datasets()"]
        Dataset["config.dataset<br/>→ Dataset selection"]
        Continual["config.continual.*<br/>→ Task splits"]
        InputSize["config.input_size<br/>→ Preprocessing"]
    end
    
    subgraph "Training Loop"
        TrainCont["train_continual.py:<br/>train_and_evaluate()"]
        Optimizer["config.optim, config.learning_rate<br/>→ Optimizer creation"]
        Epochs["config.num_epochs<br/>→ Training steps"]
        Freeze["config.freeze_part<br/>→ Parameter filtering"]
    end
    
    Config --> CreateModel
    Config --> InputPipe
    Config --> TrainCont
    
    CreateModel --> ModelName
    CreateModel --> Prompts
    CreateModel --> PromptPool
    
    InputPipe --> Dataset
    InputPipe --> Continual
    InputPipe --> InputSize
    
    TrainCont --> Optimizer
    TrainCont --> Epochs
    TrainCont --> Freeze
```

**Sources**: [configs/cifar100_l2p.py](), [configs/imr_dualprompt.py]()

## Command-Line Overrides

Configuration parameters can be overridden from the command line:

```bash
# Override learning rate
python main.py --my_config configs/cifar100_l2p.py \
  --config.learning_rate=0.01

# Override multiple parameters
python main.py --my_config configs/cifar100_l2p.py \
  --config.learning_rate=0.01 \
  --config.num_epochs=10 \
  --config.per_device_batch_size=32
  
# Override nested parameters
python main.py --my_config configs/cifar100_l2p.py \
  --config.continual.num_tasks=5 \
  --config.prompt_pool_param.pool_size=20
```

This allows quick experimentation without editing configuration files.

## Common Configuration Templates

### Template: CIFAR-100 L2P

```python
config.model_name = "ViT-B_16"
config.dataset = "cifar100"
config.learning_rate = 0.03
config.num_epochs = 5
config.per_device_batch_size = 16

config.continual.num_tasks = 10
config.continual.num_classes_per_task = 10

config.use_g_prompt = False
config.use_e_prompt = True
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.top_k = 4
```

**Sources**: [configs/cifar100_l2p.py:24-101]()

### Template: ImageNet-R DualPrompt

```python
config.model_name = "ViT-B_16"
config.dataset = "imagenet_r"
config.learning_rate = 0.005
config.num_epochs = 50
config.per_device_batch_size = 24

config.continual.num_tasks = 10
config.continual.num_classes_per_task = 20

config.use_g_prompt = True
config.g_prompt_length = 5
config.g_prompt_layer_idx = [0, 1]

config.use_e_prompt = True
config.e_prompt_layer_idx = [2, 3, 4]
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.top_k = 1
```

**Sources**: [configs/imr_dualprompt.py:24-115]()

## Special Configuration Options

### Gaussian Scheduling (Overlapping Tasks)

For experiments with overlapping class distributions:

```python
config.gaussian_schedule = True
config.gaussian_mode = "0.3_0.1"  # 0.3 start std, 0.1 end std
```

This creates tasks with Gaussian-distributed class probabilities instead of uniform splits. See [CIFAR-100](#6.1) for details.

**Sources**: [configs/cifar100_l2p.py:28-30]()

### Replay Buffer Configuration

To enable experience replay (commented out by default):

```python
config.continual.replay = ml_collections.ConfigDict()
config.continual.replay.num_samples_per_task = 100
config.continual.replay.include_new_task = True
config.continual.replay_no_mask = True

# Important: unfreeze model for better adaptation with replay
config.freeze_part = []
```

**Sources**: [configs/cifar100_l2p.py:130-136]()

### Prompt Visualization

```python
config.prompt_histogram = True  # Log prompt selection histograms
config.save_prompts = False      # Save prompt parameters to disk
```

These options enable monitoring of which prompts are selected during training. See [Visualization and Monitoring](#8.4).

**Sources**: [configs/cifar100_l2p.py:125-127](), [configs/imr_dualprompt.py:129-131]()

## Configuration Validation

The `ml_collections.ConfigDict` provides runtime type checking. Use `FieldReference` for nullable fields:

```python
config.init_checkpoint = ml_collections.FieldReference(None, field_type=str)
```

This allows the checkpoint path to be `None` (for training from scratch) or a string path (for loading pretrained weights).

**Sources**: [configs/cifar100_l2p.py:61](), [configs/imr_dualprompt.py:62]()

---

For detailed parameter descriptions and valid values, see:
- [L2P Configuration Reference](#7.1)
- [DualPrompt Configuration Reference](#7.2)  
- [Common Configuration Parameters](#7.3)

For running experiments with these configurations, see [Quick Start](#2.2).

---

