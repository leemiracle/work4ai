<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 4 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/vit.py](models/vit.py)
- [train_continual.py](train_continual.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the L2P/DualPrompt system architecture, describing how the major components interact to enable continual learning experiments. This page focuses on the high-level organization of modules, execution flow, and component interactions.

For detailed information about specific subsystems, see:
- Model architecture details: [Model Architecture](#4.1)
- Training loop internals: [Training Pipeline](#4.2)
- Dataset processing: [Data Pipeline](#4.3)
- Evaluation mechanisms: [Evaluation System](#4.4)

## System Overview

The L2P/DualPrompt codebase is organized into five primary layers that separate concerns and enable modular experimentation:

1. **Execution Layer**: Entry point and orchestration ([main.py]())
2. **Configuration Layer**: Experiment parameters ([configs/]() directory)
3. **Data Layer**: Dataset loading and preprocessing ([libml/input_pipeline.py]())
4. **Model Layer**: Vision Transformer with prompting mechanisms ([models/]() directory)
5. **Training Layer**: Continual learning loop and optimization ([train_continual.py]())

### System Component Architecture

```mermaid
graph TB
    subgraph "Execution Layer"
        MAIN[main.py]
    end
    
    subgraph "Configuration Layer"
        CFG_L2P["configs/cifar100_l2p.py<br/>configs/five_datasets_l2p.py<br/>configs/core50_l2p.py"]
        CFG_DUAL["configs/imr_dualprompt.py<br/>configs/cifar100_dualprompt.py"]
    end
    
    subgraph "Data Layer"
        INPUT_PIPE["libml/input_pipeline.py"]
        FUNCS["create_split_imagenet_r()<br/>create_continual_datasets()<br/>create_5datasets()<br/>create_core50()<br/>create_gaussian_cifar100()"]
        AUG["libml/augment_ops.py<br/>AutoAugment, Mixup, CutMix"]
    end
    
    subgraph "Model Layer"
        VIT_MOD["models/vit.py"]
        VIT_CLS["VisionTransformer<br/>Encoder<br/>Encoder1DBlock"]
        PROMPT_MOD["models/prompt.py"]
        PROMPT_CLS["Prompt<br/>expand_to_batch()<br/>prepend_prompt()"]
        PREFIX_MOD["models/prefix_attention.py"]
        PREFIX_CLS["MultiHeadDotProductAttention"]
        RESNET_MOD["models/resnet_v1.py"]
    end
    
    subgraph "Training Layer"
        TRAIN_CONT["train_continual.py"]
        TRAIN_FUNCS["train_and_evaluate()<br/>train_and_evaluate_per_task()<br/>train_step()<br/>eval_step()"]
        TRAIN_STATE["TrainState<br/>create_train_state()<br/>create_optimizer()"]
        REPLAY["libml/continual_buffer.py<br/>ReplayBuffer"]
    end
    
    subgraph "Utilities Layer"
        UTILS_VIT["libml/utils_vit.py<br/>load_pretrained()"]
        UTILS["libml/utils.py<br/>load_and_custom_init_checkpoint()"]
        LOSSES["libml/losses.py<br/>softmax_cross_entropy_loss()"]
    end
    
    MAIN --> CFG_L2P
    MAIN --> CFG_DUAL
    MAIN --> TRAIN_CONT
    
    CFG_L2P --> TRAIN_CONT
    CFG_DUAL --> TRAIN_CONT
    
    TRAIN_CONT --> INPUT_PIPE
    INPUT_PIPE --> FUNCS
    FUNCS --> AUG
    
    TRAIN_CONT --> VIT_MOD
    VIT_MOD --> VIT_CLS
    VIT_CLS --> PROMPT_MOD
    VIT_CLS --> PREFIX_MOD
    PROMPT_MOD --> PROMPT_CLS
    PREFIX_MOD --> PREFIX_CLS
    
    TRAIN_CONT --> TRAIN_FUNCS
    TRAIN_FUNCS --> TRAIN_STATE
    TRAIN_FUNCS --> REPLAY
    
    TRAIN_CONT --> UTILS_VIT
    TRAIN_CONT --> UTILS
    TRAIN_FUNCS --> LOSSES
    
    VIT_MOD -.alternative.-> RESNET_MOD
```

**Sources:** [README.md:1-114](), [main.py](), [train_continual.py:1-1004](), [models/vit.py:1-704]()

## Core Components

### Component Responsibilities

| Component | Primary Module(s) | Key Classes/Functions | Responsibility |
|-----------|-------------------|----------------------|----------------|
| **Entry Point** | `main.py` | `main()` | Parse configuration, initialize system, invoke training |
| **Configuration** | `configs/*.py` | `get_config()` | Define experiment parameters for L2P/DualPrompt |
| **Data Pipeline** | `libml/input_pipeline.py` | `create_split_imagenet_r()`, `create_continual_datasets()` | Load datasets, create task splits, preprocess |
| **Model** | `models/vit.py` | `VisionTransformer`, `Encoder`, `create_model()` | Vision Transformer with prompt integration |
| **Prompting** | `models/prompt.py` | `Prompt` | E-Prompt pool with key-based selection |
| **Prefix Tuning** | `models/prefix_attention.py` | `MultiHeadDotProductAttention` | G-Prompt via prefix tuning |
| **Training Orchestration** | `train_continual.py` | `train_and_evaluate()`, `train_and_evaluate_per_task()` | Task-sequential continual learning loop |
| **Training Step** | `train_continual.py` | `train_step()`, `TrainState` | Single gradient update, optimizer management |
| **Evaluation** | `train_continual.py` | `eval_step()`, `evaluate_tasks_till_now()` | Compute accuracy and forgetting metrics |
| **Replay Buffer** | `libml/continual_buffer.py` | `ReplayBuffer` | Optional experience replay for rehearsal-based methods |
| **Checkpoint Utils** | `libml/utils_vit.py` | `load_pretrained()` | Load pretrained ViT weights, adapt parameters |

**Sources:** [train_continual.py:1-1004](), [models/vit.py:1-704](), [libml/input_pipeline.py]()

## Execution Flow

The system follows a configuration-driven execution model where experiments are defined declaratively in config files and executed through a standardized pipeline.

### End-to-End Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant main.py
    participant Config as configs/get_config()
    participant create_train_state
    participant utils_vit as libml/utils_vit.py
    participant input_pipeline as libml/input_pipeline.py
    participant train_and_evaluate as train_continual.py
    participant TaskLoop as train_and_evaluate_per_task
    participant TrainStep as train_step()
    participant EvalStep as evaluate_tasks_till_now()
    
    User->>main.py: python main.py --my_config configs/cifar100_l2p.py
    main.py->>Config: Load configuration
    Config-->>main.py: ConfigDict
    
    main.py->>input_pipeline: get_train_eval_components(config, rng)
    input_pipeline-->>main.py: train_ds_list, eval_ds_list,<br/>class_stats_list, class_mask_list
    
    main.py->>create_train_state: create_train_state(config, rng, input_shape)
    create_train_state->>models/vit: create_model(config.model_name, config)
    models/vit-->>create_train_state: VisionTransformer, model_config
    create_train_state->>create_train_state: Initialize parameters
    create_train_state->>create_optimizer: create_optimizer(config, params)
    create_optimizer-->>create_train_state: optimizer
    create_train_state-->>main.py: model, TrainState
    
    main.py->>utils_vit: load_pretrained(init_checkpoint, params)
    utils_vit-->>main.py: Adapted parameters
    
    main.py->>train_and_evaluate: train_and_evaluate(config, workdir)
    
    loop For each task_id in range(num_tasks)
        train_and_evaluate->>TaskLoop: train_and_evaluate_per_task(task_id, ...)
        
        loop For each training step
            TaskLoop->>TrainStep: train_step(model, state, batch, ...)
            TrainStep->>TrainStep: Forward pass with prompts
            TrainStep->>TrainStep: Compute loss + gradients
            TrainStep->>TrainStep: Apply gradient update
            TrainStep-->>TaskLoop: Updated state, metrics
        end
        
        TaskLoop->>EvalStep: evaluate_tasks_till_now(cur_task_id, ...)
        
        loop For each task 0 to cur_task_id
            EvalStep->>eval_step: eval_step(model, state, batch, task_id)
            eval_step-->>EvalStep: EvalMetrics
        end
        
        EvalStep-->>TaskLoop: eval_metrics_list
        TaskLoop->>TaskLoop: Compute forgetting, learning_acc
        TaskLoop->>workdir: Save checkpoint
        TaskLoop-->>train_and_evaluate: Updated state
    end
    
    train_and_evaluate-->>main.py: Final results
```

**Sources:** [main.py](), [train_continual.py:923-1004](), [train_continual.py:107-147](), [train_continual.py:498-871]()

### Initialization Phase

The system initialization occurs in the following order:

1. **Configuration Loading**: [main.py]() loads experiment configuration from `configs/*.py`
2. **Dataset Preparation**: [libml/input_pipeline.py]() creates task-split datasets via functions like `create_split_imagenet_r()` [train_continual.py:873-921]()
3. **Model Creation**: `create_train_state()` [train_continual.py:107-147]() instantiates the model via `vit.create_model()` [models/vit.py:650-694]()
4. **Parameter Initialization**: Model parameters initialized from pretrained checkpoint via `load_pretrained()` [libml/utils_vit.py]()
5. **Optimizer Setup**: `create_optimizer()` [train_continual.py:57-105]() creates optimizer with optional parameter freezing

**Sources:** [train_continual.py:107-147](), [train_continual.py:873-921](), [models/vit.py:650-694]()

### Training Phase

The training phase is organized as a nested loop structure:

```mermaid
graph TD
    START["train_and_evaluate()"] --> TASK_LOOP["Task Loop<br/>for task_id in range(num_tasks)"]
    
    TASK_LOOP --> INIT_TASK["Initialize task:<br/>- Create optimizer (if reinit_optimizer)<br/>- Transfer prompt params (if shared_prompt_pool)<br/>- Setup replay buffer indices"]
    
    INIT_TASK --> STEP_LOOP["Step Loop<br/>for step in range(num_train_steps)"]
    
    STEP_LOOP --> GET_BATCH["Get training batch:<br/>next(train_iter)"]
    
    GET_BATCH --> REPLAY_CHECK{Replay enabled?}
    REPLAY_CHECK -->|Yes| ADD_TO_BUFFER["replay_buffer.add_example()"]
    REPLAY_CHECK -->|No| TRAIN_FORWARD
    ADD_TO_BUFFER --> MIX_CHECK{task_id > 0?}
    MIX_CHECK -->|Yes| MIX_REPLAY["replay_buffer.get_random_batch()<br/>Concatenate with current batch"]
    MIX_CHECK -->|No| TRAIN_FORWARD
    MIX_REPLAY --> TRAIN_FORWARD
    
    TRAIN_FORWARD["train_step():<br/>- Forward pass with prompts<br/>- Compute loss (mask non-current classes)<br/>- Backward pass<br/>- Update parameters"]
    
    TRAIN_FORWARD --> EVAL_CHECK{Eval interval?}
    EVAL_CHECK -->|Yes| EVAL_ALL["evaluate_tasks_till_now():<br/>Evaluate all tasks 0 to cur_task_id"]
    EVAL_CHECK -->|No| STEP_LOOP
    
    EVAL_ALL --> METRICS["Compute metrics:<br/>- avg_acc<br/>- forgetting<br/>- learning_acc"]
    
    METRICS --> CKPT["Save checkpoint"]
    CKPT --> STEP_LOOP
    
    STEP_LOOP --> TASK_COMPLETE{Last step?}
    TASK_COMPLETE -->|Yes| TASK_LOOP
    TASK_COMPLETE -->|No| STEP_LOOP
    
    TASK_LOOP --> END{All tasks done?}
    END -->|No| TASK_LOOP
    END -->|Yes| FINISH["Return final state"]
```

**Sources:** [train_continual.py:498-871](), [train_continual.py:166-336](), [train_continual.py:420-496]()

## Data Flow Architecture

Data flows through the system in a pipeline architecture, with transformations applied at each stage.

### Data Pipeline Stages

```mermaid
graph LR
    subgraph "Raw Data Sources"
        DS_IMR["ImageNet-R<br/>(TFDS)"]
        DS_C100["CIFAR-100<br/>(TFDS)"]
        DS_CORE["CORe50<br/>(Custom)"]
        DS_5D["5-Datasets<br/>(CIFAR10, MNIST, etc.)"]
    end
    
    subgraph "Task Split Creation"
        SPLIT_IMR["create_split_imagenet_r()<br/>10 tasks × 20 classes"]
        SPLIT_C100["create_continual_datasets()<br/>10 tasks × 10 classes"]
        SPLIT_CORE["create_core50()<br/>Task-based splits"]
        SPLIT_5D["create_5datasets()<br/>5 tasks × 1 dataset"]
    end
    
    subgraph "Preprocessing"
        RESIZE["Resize + Normalize"]
        BATCH["Batch + Prefetch"]
    end
    
    subgraph "Augmentation"
        AUG["augment_ops.py:<br/>AutoAugment, Mixup,<br/>CutMix, RandAugment"]
    end
    
    subgraph "Training Consumption"
        TRAIN_ITER["train_iter = iter(train_ds)"]
        BATCH_FETCH["next(train_iter)"]
    end
    
    subgraph "Optional Replay"
        REPLAY_ADD["replay_buffer.add_example()"]
        REPLAY_GET["replay_buffer.get_random_batch()"]
        CONCAT["Concatenate current + replay"]
    end
    
    subgraph "Model Input"
        PMAP["jax.pmap()<br/>Distribute to devices"]
        FORWARD["train_step() forward pass"]
    end
    
    DS_IMR --> SPLIT_IMR
    DS_C100 --> SPLIT_C100
    DS_CORE --> SPLIT_CORE
    DS_5D --> SPLIT_5D
    
    SPLIT_IMR --> RESIZE
    SPLIT_C100 --> RESIZE
    SPLIT_CORE --> RESIZE
    SPLIT_5D --> RESIZE
    
    RESIZE --> BATCH
    BATCH --> AUG
    AUG --> TRAIN_ITER
    TRAIN_ITER --> BATCH_FETCH
    
    BATCH_FETCH --> REPLAY_ADD
    REPLAY_ADD --> REPLAY_GET
    REPLAY_GET --> CONCAT
    CONCAT --> PMAP
    
    BATCH_FETCH -.no replay.-> PMAP
    
    PMAP --> FORWARD
```

**Sources:** [libml/input_pipeline.py](), [train_continual.py:586-765]()

### Task Split Functions

The data pipeline provides specialized functions for creating continual learning task splits:

| Function | Dataset | Task Structure | Key Parameters |
|----------|---------|----------------|----------------|
| `create_split_imagenet_r()` | ImageNet-R | 10 tasks × 20 classes | `num_tasks`, `num_classes_per_task` |
| `create_continual_datasets()` | CIFAR-100 | 10 tasks × 10 classes | `task_id`, class ordering |
| `create_5datasets()` | Mixed | 5 tasks × 1 dataset | Sequential datasets |
| `create_core50()` | CORe50 | 10 tasks (domain-based) | Domain splits |
| `create_gaussian_cifar100()` | CIFAR-100 | Overlapping class distributions | `gaussian_variance` |

**Sources:** [libml/input_pipeline.py](), [train_continual.py:873-921]()

## Model Integration Architecture

The model layer integrates Vision Transformer with prompting mechanisms through a modular design.

### Model Component Integration

```mermaid
graph TB
    subgraph "Model Creation"
        CREATE["vit.create_model(name, config)"]
        FACTORY["MODEL_CONFIGS registry"]
    end
    
    subgraph "VisionTransformer Module"
        VIT["VisionTransformer.__call__()"]
        PATCH["Conv embedding<br/>(patches.size kernel)"]
        CLS_TOKEN["Add cls token<br/>(if use_cls_token)"]
    end
    
    subgraph "G-Prompt (Prefix Tuning)"
        PREFIX_INIT["Initialize prefix params<br/>(n_layers, 2, length, n_heads, emb_size)"]
        PREFIX_EXPAND["expand_to_batch()<br/>Replicate for batch"]
    end
    
    subgraph "E-Prompt (Prompt Pool)"
        PROMPT_MODULE["Prompt.__call__()"]
        POOL["prompt pool<br/>(pool_size, length, hidden_size)"]
        KEYS["prompt keys<br/>(pool_size, embedding_key_dim)"]
        SELECT["Compute similarity<br/>Select top_k prompts"]
    end
    
    subgraph "Encoder"
        ENC["Encoder.__call__()"]
        POS_EMB["AddPositionEmbs"]
        
        subgraph "Layer Loop"
            LAYER_LOOP["for lyr in range(num_layers)"]
            CHECK_G{lyr in<br/>g_prompt_layer_idx?}
            CHECK_E{lyr in<br/>e_prompt_layer_idx?}
            ENC_BLOCK["Encoder1DBlock"]
        end
    end
    
    subgraph "Attention with Prompts"
        ATTN["MultiHeadDotProductAttention"]
        PREFIX_INJECT["Concatenate prefix to K, V"]
        PROMPT_PREPEND["Prepend prompt to input tokens"]
    end
    
    subgraph "Classification"
        EXTRACT["Extract cls token or GAP"]
        HEAD["Dense layer (num_classes)"]
        LOGITS["Return logits"]
    end
    
    CREATE --> FACTORY
    FACTORY --> VIT
    VIT --> PATCH
    PATCH --> PREFIX_INIT
    PATCH --> PROMPT_MODULE
    
    PREFIX_INIT --> PREFIX_EXPAND
    
    PROMPT_MODULE --> POOL
    PROMPT_MODULE --> KEYS
    POOL --> SELECT
    KEYS --> SELECT
    SELECT --> PROMPT_MODULE
    
    PATCH --> CLS_TOKEN
    CLS_TOKEN --> ENC
    ENC --> POS_EMB
    POS_EMB --> LAYER_LOOP
    
    LAYER_LOOP --> CHECK_G
    CHECK_G -->|Yes| PREFIX_EXPAND
    CHECK_G -->|No| CHECK_E
    PREFIX_EXPAND --> CHECK_E
    
    CHECK_E -->|Yes| PROMPT_MODULE
    CHECK_E -->|No| ENC_BLOCK
    PROMPT_MODULE --> ENC_BLOCK
    
    ENC_BLOCK --> ATTN
    ATTN --> PREFIX_INJECT
    ATTN --> PROMPT_PREPEND
    PREFIX_INJECT --> ATTN
    PROMPT_PREPEND --> ENC_BLOCK
    
    ENC_BLOCK --> LAYER_LOOP
    LAYER_LOOP --> EXTRACT
    EXTRACT --> HEAD
    HEAD --> LOGITS
```

**Sources:** [models/vit.py:259-479](), [models/vit.py:162-257](), [models/prompt.py](), [models/prefix_attention.py]()

### Parameter Management

The system maintains different parameter groups with different optimization strategies:

| Parameter Group | Location | Trainable | Weight Decay | Notes |
|----------------|----------|-----------|--------------|-------|
| **ViT Encoder** | `VisionTransformer/Transformer/encoderblock_*` | No (frozen) | N/A | Pretrained weights kept fixed |
| **Patch Embedding** | `VisionTransformer/embedding` | No (frozen) | N/A | Fixed from pretrained model |
| **G-Prompt (Prefix)** | `VisionTransformer/prefix` | Yes | Optional (configurable) | Task-invariant prompts |
| **E-Prompt Pool** | `VisionTransformer/prompt_pool/prompt` | Yes | Optional (configurable) | Task-specific prompt pool |
| **E-Prompt Keys** | `VisionTransformer/prompt_pool/key` | Yes | Optional (configurable) | Keys for prompt selection |
| **Classification Head** | `VisionTransformer/head` | Yes | Yes | Output layer for logits |
| **Position Embeddings** | `VisionTransformer/Transformer/posembed_input/pos_embedding` | No (frozen) | N/A | Loaded from pretrained, may be rescaled |

The `freeze_part` configuration [train_continual.py:85-104]() controls which parameters receive zero gradients, while `optim_wd_ignore` [train_continual.py:68-77]() specifies parameters excluded from weight decay.

**Sources:** [train_continual.py:57-105](), [train_continual.py:166-336](), [models/vit.py:298-479]()

## State Management

The system uses `TrainState` [train_continual.py:50-55]() as the primary container for all training state:

```python
@flax.struct.dataclass
class TrainState:
  step: int                    # Global training step counter
  optimizer: flax.optim.Optimizer  # Contains parameters and optimizer state
  model_state: Any             # BatchNorm statistics (if any)
```

### State Lifecycle

1. **Creation**: `create_train_state()` [train_continual.py:107-147]() initializes parameters and optimizer
2. **Checkpoint Loading**: `load_pretrained()` adapts pretrained ViT parameters [libml/utils_vit.py]()
3. **Task Transition**: Optimizer may be reinitialized via `create_optimizer()` [train_continual.py:536-549]()
4. **Prompt Transfer**: Previous task's prompts copied to new slots [train_continual.py:551-584]()
5. **Replication**: `flax_utils.replicate()` distributes state across devices [train_continual.py:662]()
6. **Update**: `train_step()` returns new state with updated parameters [train_continual.py:324-328]()
7. **Unreplication**: `flax_utils.unreplicate()` collects state for checkpointing [train_continual.py:865-867]()

**Sources:** [train_continual.py:50-55](), [train_continual.py:107-147](), [train_continual.py:498-871]()

## Key Design Patterns

### Configuration-Driven Design

All experiment parameters are specified in configuration files that return a `ConfigDict`:

- **L2P Configs**: `cifar100_l2p.py`, `five_datasets_l2p.py`, `core50_l2p.py`
- **DualPrompt Configs**: `imr_dualprompt.py`, `cifar100_dualprompt.py`

The config controls model architecture, training hyperparameters, prompt parameters, and continual learning settings. See [Configuration Guide](#7) for details.

### Functional Training Loop

Training uses pure functions with JAX transformations:

- `train_step()` [train_continual.py:166-336]() is a pure function wrapped with `jax.pmap()` [train_continual.py:664-682]()
- `eval_step()` [train_continual.py:338-418]() evaluates without side effects
- State updates are explicit through return values, not in-place mutations

### Modular Prompting Architecture

Prompts are injected at specific layers defined by configuration:

- **G-Prompt**: `g_prompt_layer_idx` specifies which layers receive shared prefixes [models/vit.py:212-223]()
- **E-Prompt**: `e_prompt_layer_idx` specifies which layers receive pool-selected prompts [models/vit.py:224-244]()
- Each mechanism can use either prefix-tuning (in attention) or prepending (to input tokens)

**Sources:** [models/vit.py:186-257](), [train_continual.py:664-682]()

---

