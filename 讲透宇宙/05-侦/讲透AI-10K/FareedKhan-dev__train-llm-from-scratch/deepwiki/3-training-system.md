<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 3 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.py](config/config.py)
- [scripts/train_transformer.py](scripts/train_transformer.py)

</details>



## Introduction

The Training System orchestrates the end-to-end process of training transformer-based language models. It manages model initialization, optimization, batch processing, evaluation, and model checkpointing. This system ties together the model architecture components with the data pipeline to facilitate effective training, ranging from large-scale pretraining to post-training alignment.

For information about the model architecture itself, see [Model Architecture](#2). For details on how data is prepared and loaded, see [Data Pipeline](#4).

## Training Process Overview

The training system is primarily implemented in `scripts/train_transformer.py`, with configuration parameters defined in `config/config.py` [config/config.py:1-68](). It supports modern training techniques such as Automatic Mixed Precision (AMP), gradient accumulation, and gradient checkpointing to manage VRAM budgets on various hardware [config/config.py:30-36]().

```mermaid
flowchart TD
    subgraph "Training System (train_transformer.py)"
        A["resolve_resume_path()"] --> B["model = Transformer()"]
        B --> C["optimizer = AdamW()"]
        C --> D["Training Loop<br/>for step in range(t_train_steps)"]
        D --> E["estimate_loss()<br/>Evaluation"]
        D --> F["save_training_checkpoint()<br/>Periodic/Final Saving"]
        D --> G["lr_for_step()<br/>LR Decay"]
    end
```

Sources: [scripts/train_transformer.py:138-154](), [scripts/train_transformer.py:160-165](), [scripts/train_transformer.py:173-200]()

For details, see [Training Loop](#3.1).

## Model and Optimizer Configuration

The training process begins by initializing the `Transformer` model with parameters from the configuration. The system includes diagnostic helpers like `estimate_memory_budget` to predict VRAM usage based on parameter count and optimizer state (approx. 16 bytes/param for AdamW) [scripts/train_transformer.py:72-91]().

```mermaid
graph TD
    subgraph "Natural Language Space: config.py"
        A["VOCAB_SIZE: 50304"] --> TI["Model Config"]
        B["N_EMBED: 2048"] --> TI
        C["CONTEXT_LENGTH: 512"] --> TI
        D["N_BLOCKS: 64"] --> TI
    end
    
    subgraph "Code Entity Space: train_transformer.py"
        TI --> F["model = Transformer(config)"]
        F --> G["get_device_report()"]
        G --> H["optimizer = torch.optim.AdamW()"]
    end
```

Sources: [scripts/train_transformer.py:32-57](), [scripts/train_transformer.py:72-91](), [config/config.py:6-11]()

The system uses the AdamW optimizer with a decay strategy where the learning rate transitions from `t_lr` to `t_lr_decayed` after `t_lr_decay_step` [config/config.py:22-24]().

## Training Loop Implementation

The core training loop in `scripts/train_transformer.py` handles the forward and backward passes. It supports `GRAD_ACCUM_STEPS` to simulate larger batch sizes and `USE_AMP` for accelerated training using `bf16` or `fp16` [config/config.py:32-35]().

```mermaid
sequenceDiagram
    participant BI as "get_batch_iterator()"
    participant M as "Transformer"
    participant O as "AdamW Optimizer"
    participant CH as "Checkpoint Logic"
    
    BI->>BI: "Initialize data"
    loop For step in t_train_steps
        BI->>M: "xb, yb = next(iterator)"
        M->>M: "loss = model(xb, yb)"
        M->>O: "loss.backward() / step()"
        
        alt Every t_eval_steps
            M->>CH: "estimate_loss()"
        end
        
        alt Every t_checkpoint_steps
            CH->>CH: "save_training_checkpoint()"
        end
    end
```

Sources: [scripts/train_transformer.py:173-200](), [config/config.py:17-21](), [config/config.py:59-60]()

For details, see [Training Loop](#3.1).

## Configuration System

The repository utilizes two configuration styles:
1.  **Legacy Config**: A dictionary-based `default_config` in `config/config.py` used for standard pretraining [config/config.py:42-68]().
2.  **Post-Training Config**: A structured `dataclass` approach used in alignment stages (SFT, DPO, PPO, etc.), which supports JSON loading and fine-grained control over RLHF hyperparameters.

| Category | Parameter | Description |
| :--- | :--- | :--- |
| **Hardware** | `USE_AMP` | Enables bf16/fp16 autocast [config/config.py:32]() |
| **Memory** | `USE_GRADIENT_CHECKPOINTING` | Recomputes activations to save VRAM [config/config.py:34]() |
| **Optimization** | `GRAD_ACCUM_STEPS` | Micro-batches per optimizer step [config/config.py:35]() |
| **Checkpoints** | `T_KEEP_LAST_CHECKPOINTS` | Retention policy for periodic saves [config/config.py:27]() |

For details, see [Configuration System](#3.2).

## Checkpoint Management

The system implements a robust checkpointing mechanism. `resolve_resume_path` allows training to continue from the "latest" available checkpoint or a specific file [scripts/train_transformer.py:138-154](). Checkpoints include the `model_state_dict`, `optimizer_state_dict`, and training metadata such as the `last_completed_step` [scripts/train_transformer.py:192-200]().

```mermaid
flowchart LR
    subgraph "Storage: T_CHECKPOINT_DIR"
        A["checkpoint_step_00001000.pt"]
        B["checkpoint_step_00002000.pt"]
        C["checkpoint_step_00003000.pt"]
    end
    
    subgraph "Logic: list_checkpoints()"
        D["Sort by step number"]
        E["Apply T_KEEP_LAST_CHECKPOINTS"]
    end
    
    A & B & C --> D --> E
```

Sources: [scripts/train_transformer.py:113-135](), [config/config.py:26-28]()

## Conclusion

The Training System provides the infrastructure required to scale from simple character-level models to 3B+ parameter transformers. By centralizing logic for optimization, memory management, and checkpointing, it ensures consistency across different training stages.

For more detailed information, see:
- [Training Loop](#3.1) — Detailed explanation of the training process, including optimizer settings, loss calculation, and VRAM optimization.
- [Configuration System](#3.2) — Description of the configuration parameters and how they affect model architecture and training.

---

