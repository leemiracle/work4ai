<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Supervised Fine-Tuning · fetched 2026-11-22 -->

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



## Purpose and Scope

This page documents the Supervised Fine-Tuning (SFT) phase of the `char_count` recipe, which trains a base language model to solve character counting problems using Chain-of-Thought reasoning. The SFT phase prepares the model for subsequent reinforcement learning with GRPO (documented in section 7.1.4).

The SFT phase uses the dataset generated in `create_dataset.py` (documented in section 7.1.2) to teach the model the task format and reasoning structure. After SFT, the model achieves approximately 43.5% validation accuracy, providing a solid foundation for further improvement through RL.

**Sources:** [char_count/README.md:7-9](), [char_count/README.md:43-44](), [char_count/README.md:60-64]()

## Training Pipeline Overview

The SFT training pipeline processes the generated Chain-of-Thought dataset through the `verl.trainer.sft_trainer` module, supporting two backend options for distributed training: FSDP and Megatron.

### Data Flow and System Components
The following diagram bridges the logical training flow to the specific code entities used in the recipe.

```mermaid
graph TB
    subgraph "Input Data Space"
        TrainData["train.parquet<br/>(Generated SFT dataset)"]
        TestData["test.parquet<br/>(Validation dataset)"]
    end
    
    subgraph "Code Entity: train_sft.sh"
        TrainSFT["train_sft.sh<br/>(Orchestration script)"]
        Backend{BACKEND<br/>Selection}
        FSDPConfig["FSDP_ENGINE_CONFIG<br/>(SP_SIZE, FSDP_SIZE, fsdp2)"]
        MegatronConfig["MEGATRON_ENGINE_CONFIG<br/>(TP_SIZE, PP_SIZE, VPP_SIZE)"]
    end
    
    subgraph "Code Entity: verl.trainer.sft_trainer"
        SFTTrainer["sft_trainer.py<br/>(Core training logic)"]
        Model["SmolLM2-135M-Instruct<br/>(Base model via MODEL_ID)"]
    end
    
    subgraph "Output Space"
        Checkpoints["CKPT_HOME<br/>(Sharded checkpoints)"]
        MergedModel["verl.model_merger<br/>(Merged HF Model)"]
    end
    
    TrainData --> TrainSFT
    TestData --> TrainSFT
    TrainSFT --> Backend
    Backend -->|"BACKEND=fsdp"| FSDPConfig
    Backend -->|"BACKEND=megatron"| MegatronConfig
    FSDPConfig --> SFTTrainer
    MegatronConfig --> SFTTrainer
    Model --> SFTTrainer
    SFTTrainer --> Checkpoints
    Checkpoints --> MergedModel
```

**Sources:** [char_count/README.md:38-53](), [char_count/train_sft.sh:4-97]()

## Running SFT Training

The SFT training is invoked through the `train_sft.sh` script with backend selection via environment variable:

```bash
# Using FSDP backend (default)
BACKEND=fsdp bash train_sft.sh

# Using Megatron backend
BACKEND=megatron bash train_sft.sh
```

The script automatically selects the appropriate configuration based on the `BACKEND` environment variable [char_count/train_sft.sh:61-69]().

**Sources:** [char_count/README.md:45-46](), [char_count/train_sft.sh:9-10](), [char_count/train_sft.sh:61-69]()

## Script Architecture

The script uses `torchrun` to launch the distributed training job, passing Hydra-style configuration overrides to the `sft_trainer` module.

```mermaid
graph TB
    subgraph "Entry Point"
        Torchrun["torchrun<br/>(Distributed launcher)<br/>--nproc-per-node=${NUM_TRAINERS}"]
    end
    
    subgraph "Module Selection"
        Entrypoint["ENTRYPOINT<br/>-m verl.trainer.sft_trainer"]
    end
    
    subgraph "Configuration Overrides"
        DataConfig["data.*<br/>(Dataset paths, batch size, tokenization)"]
        ModelConfig["model.*<br/>(Model path, padding config)"]
        EngineConfig["engine.*, optim.*<br/>(Backend-specific parallelism)"]
        TrainerConfig["trainer.*<br/>(Epochs, checkpointing, logging)"]
    end
    
    Torchrun --> Entrypoint
    Entrypoint --> DataConfig
    Entrypoint --> ModelConfig
    Entrypoint --> EngineConfig
    Entrypoint --> TrainerConfig
```

**Sources:** [char_count/train_sft.sh:4-5](), [char_count/train_sft.sh:74-97]()

## Backend Configurations

### FSDP Backend
FSDP (Fully Sharded Data Parallel) is the default backend, suitable for single-node training. The configuration `FSDP_ENGINE_CONFIG` is defined in [char_count/train_sft.sh:29-41]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `engine` | `fsdp` | Backend selection |
| `optim` | `fsdp` | Optimizer backend |
| `optim.lr` | `2e-5` | Learning rate |
| `optim.lr_warmup_steps_ratio` | `0.01` | Warmup ratio |
| `optim.weight_decay` | `0.1` | Weight decay for regularization |
| `optim.betas` | `[0.9, 0.95]` | Adam beta parameters |
| `optim.clip_grad` | `1.0` | Gradient clipping threshold |
| `engine.ulysses_sequence_parallel_size` | `1` | Sequence parallelism degree |
| `engine.strategy` | `fsdp2` | FSDP strategy version |
| `engine.fsdp_size` | `1` | FSDP sharding degree |

### Megatron Backend
Megatron-LM provides advanced parallelism options. The configuration `MEGATRON_ENGINE_CONFIG` is defined in [char_count/train_sft.sh:44-59]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `engine` | `megatron` | Backend selection |
| `optim` | `megatron` | Optimizer backend |
| `optim.lr` | `2e-5` | Learning rate |
| `optim.lr_warmup_init` | `0` | Initial warmup learning rate |
| `optim.lr_decay_style` | `cosine` | LR decay schedule |
| `optim.min_lr` | `2e-6` | Absolute minimum learning rate |
| `engine.tensor_model_parallel_size` | `1` | Tensor parallelism degree |
| `engine.pipeline_model_parallel_size` | `1` | Pipeline parallelism degree |
| `engine.virtual_pipeline_model_parallel_size` | `null` | Virtual pipeline stages |

**Sources:** [char_count/train_sft.sh:29-59]()

## Data and Model Configuration

The training script configures data loading and model parameters passed to `verl.trainer.sft_trainer` [char_count/train_sft.sh:76-86]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `data.train_files` | `TRAIN_FILES` | Training dataset path |
| `data.val_files` | `TEST_FILES` | Validation dataset path |
| `data.train_batch_size` | `64` | Batch size for training |
| `data.max_length` | `256` | Maximum sequence length |
| `data.pad_mode` | `no_padding` | Padding strategy |
| `data.use_dynamic_bsz` | `True` | Enable dynamic batch sizing |
| `data.max_token_len_per_gpu` | `1792` | Max tokens per GPU for dynamic batching |
| `model.path` | `MODEL_ID` | Base model (SmolLM2-135M-Instruct) |
| `model.use_remove_padding` | `True` | Remove padding tokens for efficiency |

**Sources:** [char_count/train_sft.sh:6-7](), [char_count/train_sft.sh:14](), [char_count/train_sft.sh:76-86]()

## Checkpoint Management

### Checkpoint Storage
During training, checkpoints are saved to backend-specific directories defined by `CKPT_HOME` [char_count/train_sft.sh:71-72]():

```
$HOME/experiments/char_count/models/sft/
├── fsdp/
│   └── global_step_140/
└── megatron/
    └── global_step_140/
```
The checkpoint at `global_step_140` corresponds to completion of 1 epoch [char_count/README.md:48]().

### Checkpoint Merging
After training, sharded checkpoints must be merged into a standard HuggingFace format using the `verl.model_merger` utility [char_count/README.md:50-58]().

```bash
# Example for FSDP
python3 -m verl.model_merger merge \
    --backend fsdp \
    --local_dir $CKPT_PATH \
    --target_dir $CKPT_PATH/huggingface/
```

```mermaid
graph LR
    subgraph "Sharded Checkpoint"
        Shard0["global_step_140/<br/>(Sharded model state)"]
    end
    
    subgraph "Code Entity: verl.model_merger"
        Merger["model_merger.py<br/>(merge --backend)"]
    end
    
    subgraph "HuggingFace Format"
        HF["huggingface/<br/>(pytorch_model.bin, config.json)"]
    end
    
    Shard0 --> Merger
    Merger --> HF
```

**Sources:** [char_count/README.md:50-58](), [char_count/train_sft.sh:71-72]()

## Training Results

After training for 1 epoch, the SFT model achieves approximately **43.5% validation accuracy** [char_count/README.md:48](). This merged checkpoint is used as the starting point for GRPO training by setting `actor_rollout_ref.model.path` in `train_grpo.sh` [char_count/train_grpo.sh:13]().

**Sources:** [char_count/README.md:48-49](), [char_count/train_grpo.sh:13]()

---

