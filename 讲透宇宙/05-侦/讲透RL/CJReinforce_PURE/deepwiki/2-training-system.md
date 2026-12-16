<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · page 2 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)
- [PRM/ds_config_zero2.json](PRM/ds_config_zero2.json)
- [PRM/finetune.py](PRM/finetune.py)

</details>



## Purpose and Scope

The Training System encompasses the core infrastructure for training Process Reward Models (PRMs) and fine-tuning language models for mathematical reasoning. This system is built on the VERL (Versatile Reinforcement Learning) framework and supports multiple training methodologies including supervised fine-tuning, parameter-efficient fine-tuning, and reinforcement learning with various algorithms.

This document provides an architectural overview of the training system. For detailed information about specific training methodologies, see:
- **PRM Training** - [2.1](#2.1) for core PRM training using `PRMTrainer`
- **Supervised Fine-Tuning** - [2.2](#2.2) for SFT workflows and optimizations
- **LoRA & PEFT** - [2.3](#2.3) for parameter-efficient fine-tuning
- **Reinforcement Learning** - [2.4](#2.4) for RL algorithms (PPO, GRPO, ReMax)
- **Large-Scale Training** - [2.5](#2.5) for Megatron-LM integration
- **Training Configurations** - [2.6](#2.6) for comprehensive configuration options

For evaluation of trained models, see [Evaluation System](#3).

## Training System Architecture

The training system consists of three primary layers: the VERL framework integration, the training execution layer, and the optimization layer.

```mermaid
graph TB
    subgraph "Data Layer"
        GSM8K["gsm8k.py<br/>examples/data_preprocess/"]
        MATH500["math500 dataset"]
        SHEPHERD["trl-lib/math_shepherd"]
    end
    
    subgraph "VERL Framework Integration"
        VERL_TRAINER["VERL Trainer<br/>verl.trainer.*"]
        RAY_ENGINE["Ray Distributed<br/>ray.init()"]
        VLLM_ENGINE["vLLM Inference<br/>vllm 0.6.3"]
    end
    
    subgraph "Training Execution"
        PRM_TRAINER["PRMTrainer<br/>trl.PRMTrainer<br/>PRM/finetune.py"]
        SFT_SCRIPTS["SFT Scripts<br/>tests/sft/run_sft.sh<br/>examples/sft/gsm8k/"]
        RL_SCRIPTS["RL Scripts<br/>tests/e2e/run_qwen_gsm8k_*"]
        LORA_SCRIPTS["LoRA Scripts<br/>tests/e2e/run_*_lora.sh"]
        MEGATRON_SCRIPTS["Megatron Scripts<br/>tests/e2e/run_*_megatron.sh"]
    end
    
    subgraph "Optimization Layer"
        DEEPSPEED["DeepSpeed ZeRO-2<br/>ds_config_zero2.json"]
        FLASH_ATTN["Flash Attention<br/>v2.5.8 / latest"]
        LIGER["Liger Kernel<br/>GPU optimization"]
        ULYSSES["Sequence Parallel<br/>Ulysses sp=2"]
    end
    
    subgraph "Configuration"
        YAML_CONFIGS["YAML Configs<br/>verl/trainer/config/*.yaml"]
        CLI_ARGS["CLI Arguments<br/>ModelArguments<br/>DataArguments<br/>TrainingArguments"]
    end
    
    subgraph "Output"
        CHECKPOINTS["Checkpoints<br/>~/ckpt/<br/>~/ckpts/"]
        WANDB_LOGS["WandB Logs<br/>WANDB_PROJECT"]
    end
    
    GSM8K --> PRM_TRAINER
    SHEPHERD --> PRM_TRAINER
    MATH500 --> SFT_SCRIPTS
    
    PRM_TRAINER --> VERL_TRAINER
    SFT_SCRIPTS --> VERL_TRAINER
    RL_SCRIPTS --> VERL_TRAINER
    LORA_SCRIPTS --> VERL_TRAINER
    MEGATRON_SCRIPTS --> VERL_TRAINER
    
    VERL_TRAINER --> RAY_ENGINE
    VERL_TRAINER --> VLLM_ENGINE
    
    YAML_CONFIGS --> VERL_TRAINER
    CLI_ARGS --> PRM_TRAINER
    
    DEEPSPEED --> PRM_TRAINER
    DEEPSPEED --> SFT_SCRIPTS
    FLASH_ATTN --> VERL_TRAINER
    LIGER --> SFT_SCRIPTS
    LIGER --> RL_SCRIPTS
    ULYSSES --> SFT_SCRIPTS
    ULYSSES --> RL_SCRIPTS
    
    PRM_TRAINER --> CHECKPOINTS
    SFT_SCRIPTS --> CHECKPOINTS
    RL_SCRIPTS --> CHECKPOINTS
    
    PRM_TRAINER --> WANDB_LOGS
    VERL_TRAINER --> WANDB_LOGS
```

**Sources:** [PRM/finetune.py:1-111](), [.github/workflows/e2e_gsm8k.yml:1-87](), [.github/workflows/e2e_sft.yml:1-66](), [PRM/ds_config_zero2.json:1-52]()

## Core Training Infrastructure

### PRMTrainer

The `PRMTrainer` class from the TRL library serves as the foundation for PRM training. It is instantiated in [PRM/finetune.py:92-97]() with the following key components:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `model` | `AutoModelForTokenClassification` | [PRM/finetune.py:70-75]() |
| `processing_class` | `AutoTokenizer` | [PRM/finetune.py:81-86]() |
| `args` | `PRMConfig` (extends `TrainingArguments`) | [PRM/finetune.py:24-28]() |
| `train_dataset` | Loaded via `load_dataset()` | [PRM/finetune.py:46]() |
| `eval_dataset` | Loaded via `load_dataset()` | [PRM/finetune.py:47]() |

### Training Arguments

The training system uses a hierarchical argument structure defined through dataclasses:

```mermaid
graph LR
    subgraph "Argument Hierarchy"
        PARSER["HfArgumentParser<br/>transformers.HfArgumentParser"]
        
        MODEL_ARGS["ModelArguments<br/>@dataclass"]
        DATA_ARGS["DataArguments<br/>@dataclass"]
        TRAINING_ARGS["TrainingArguments<br/>extends PRMConfig"]
        
        MODEL_NAME["model_name_or_path<br/>default: Qwen/Qwen2-0.5B"]
        TRAIN_DATA["train_data_path<br/>default: trl-lib/math_shepherd"]
        MAX_LEN["max_length<br/>default: 128000"]
        FIX_LLM["fix_llm<br/>freeze base model"]
        
        PARSER --> MODEL_ARGS
        PARSER --> DATA_ARGS
        PARSER --> TRAINING_ARGS
        
        MODEL_ARGS --> MODEL_NAME
        DATA_ARGS --> TRAIN_DATA
        TRAINING_ARGS --> MAX_LEN
        TRAINING_ARGS --> FIX_LLM
    end
```

**Sources:** [PRM/finetune.py:11-28]()

### DeepSpeed Integration

The training system integrates DeepSpeed ZeRO-2 optimization for memory-efficient training. The configuration in `ds_config_zero2.json` provides:

| Feature | Configuration |
|---------|--------------|
| **Precision** | FP16/BF16 auto-detection |
| **Optimizer** | AdamW with auto learning rate |
| **Scheduler** | WarmupLR with auto parameters |
| **ZeRO Stage** | Stage 2 with gradient/optimizer partitioning |
| **Memory Optimization** | Overlapped communication, contiguous gradients |
| **Bucket Sizes** | 2e8 for allgather and reduce_scatter |

**Sources:** [PRM/ds_config_zero2.json:1-52]()

## Training Methodologies Overview

The training system supports multiple methodologies, each optimized for different use cases:

```mermaid
graph TD
    subgraph "Training Methodologies"
        START["Training Entry Point"]
        
        PRM["PRM Training<br/>PRM/finetune.py<br/>PRMTrainer"]
        SFT["Supervised Fine-Tuning<br/>tests/sft/run_sft.sh<br/>examples/sft/gsm8k/"]
        LORA["LoRA/PEFT<br/>Parameter-Efficient<br/>tests/e2e/*_lora.sh"]
        RL["Reinforcement Learning<br/>PPO/GRPO/ReMax<br/>tests/e2e/run_qwen_gsm8k_*"]
        MEGATRON["Megatron-LM<br/>Large-Scale Training<br/>tests/e2e/*_megatron.sh"]
        
        FUNC_RM["Function-based RM<br/>run_qwen_gsm8k_function_rm.sh"]
        MODEL_RM["Model-based RM<br/>run_qwen_gsm8k_model_rm.sh"]
        PPO_ALG["PPO Algorithm<br/>default"]
        GRPO_ALG["GRPO Algorithm<br/>_grpo.sh"]
        REMAX_ALG["ReMax Algorithm<br/>_remax.sh"]
        
        START --> PRM
        START --> SFT
        START --> LORA
        START --> RL
        START --> MEGATRON
        
        RL --> FUNC_RM
        RL --> MODEL_RM
        
        FUNC_RM --> PPO_ALG
        FUNC_RM --> GRPO_ALG
        FUNC_RM --> REMAX_ALG
        MODEL_RM --> PPO_ALG
    end
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_sft.yml:49-64]()

### Methodology Characteristics

| Methodology | Primary Use Case | Key Scripts | Configuration |
|-------------|------------------|-------------|---------------|
| **PRM Training** | Process reward model training from scratch | `PRM/finetune.py` | `PRMConfig`, DeepSpeed ZeRO-2 |
| **SFT** | Supervised fine-tuning on mathematical reasoning | `tests/sft/run_sft.sh` | Sequence parallelism, Liger kernel |
| **LoRA** | Memory-efficient fine-tuning | `tests/e2e/run_*_lora.sh` | PEFT library integration |
| **RL** | Policy optimization with reward models | `tests/e2e/run_qwen_gsm8k_*` | Function-based or model-based RM |
| **Megatron-LM** | Large-scale distributed training | `tests/e2e/*_megatron.sh` | Tensor/pipeline parallelism |

## Training Execution Flow

```mermaid
sequenceDiagram
    participant Data as "Data Preprocessing<br/>examples/data_preprocess/"
    participant Ray as "Ray Cluster<br/>ray stop/init"
    participant Script as "Training Script<br/>*.sh / finetune.py"
    participant Trainer as "Trainer<br/>PRMTrainer / VERL"
    participant Model as "Model<br/>AutoModelFor*"
    participant Optimizer as "Optimizer<br/>DeepSpeed / AdamW"
    participant Storage as "Storage<br/>~/ckpt/ ~/ckpts/"
    participant Logging as "Logging<br/>WandB"
    
    Data->>Data: "python3 examples/data_preprocess/gsm8k.py"
    Ray->>Ray: "ray stop --force"
    Script->>Ray: "Initialize Ray cluster"
    Script->>Trainer: "Instantiate trainer"
    Trainer->>Model: "Load model from HF Hub"
    Trainer->>Optimizer: "Initialize optimizer/scheduler"
    
    loop Training Loop
        Trainer->>Model: "Forward pass"
        Model->>Trainer: "Loss computation"
        Trainer->>Optimizer: "Backward pass"
        Optimizer->>Model: "Update parameters"
        Trainer->>Logging: "Log metrics to WandB"
    end
    
    Trainer->>Storage: "Save checkpoint"
    Trainer->>Storage: "Save trainer state"
    Script->>Ray: "ray stop --force"
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:46-86](), [PRM/finetune.py:55-107]()

## Training Configuration System

The training system uses multiple configuration mechanisms working in tandem:

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV["Environment Variables<br/>WANDB_PROJECT<br/>HF_HUB_ENABLE_HF_TRANSFER<br/>HTTP_PROXY/HTTPS_PROXY"]
        CLI["CLI Arguments<br/>--model_name_or_path<br/>--train_data_path<br/>--output_dir<br/>--max_length"]
        YAML["YAML Files<br/>verl/trainer/config/*.yaml"]
        JSON["DeepSpeed JSON<br/>ds_config_zero2.json"]
        SCRIPT["Shell Scripts<br/>tests/e2e/*.sh<br/>tests/sft/*.sh"]
    end
    
    subgraph "Configuration Processing"
        PARSER["HfArgumentParser<br/>parse_args_into_dataclasses()"]
        DEEPSPEED_INIT["DeepSpeed Initialize"]
        TRAINER_INIT["Trainer Initialization"]
    end
    
    subgraph "Runtime Configuration"
        MODEL_CONFIG["Model Config<br/>trust_remote_code<br/>use_cache<br/>requires_grad_"]
        TRAINING_CONFIG["Training Config<br/>gradient_accumulation<br/>train_batch_size<br/>learning_rate"]
        OPTIM_CONFIG["Optimization Config<br/>rmpad enabled/disabled<br/>sequence_parallel<br/>liger_kernel"]
    end
    
    ENV --> TRAINER_INIT
    CLI --> PARSER
    YAML --> TRAINER_INIT
    JSON --> DEEPSPEED_INIT
    SCRIPT --> CLI
    SCRIPT --> ENV
    
    PARSER --> TRAINER_INIT
    DEEPSPEED_INIT --> TRAINER_INIT
    
    TRAINER_INIT --> MODEL_CONFIG
    TRAINER_INIT --> TRAINING_CONFIG
    TRAINER_INIT --> OPTIM_CONFIG
```

**Sources:** [PRM/finetune.py:56-67](), [.github/workflows/e2e_gsm8k.yml:30-36](), [PRM/ds_config_zero2.json:1-52]()

### Configuration Workflow by Training Type

| Training Type | Primary Config File | Script Location | Key Parameters |
|--------------|---------------------|-----------------|----------------|
| **PRM** | CLI via `HfArgumentParser` | `PRM/finetune.py` | `model_name_or_path`, `train_data_path`, `max_length`, `fix_llm` |
| **SFT** | YAML + script args | `tests/sft/run_sft.sh` | `sequence_parallel`, `liger_kernel`, `rmpad` |
| **RL (Function RM)** | YAML + script args | `tests/e2e/run_qwen_gsm8k_function_rm*.sh` | RM type, algorithm (PPO/GRPO/ReMax), `rmpad` |
| **RL (Model RM)** | YAML + script args | `tests/e2e/run_qwen_gsm8k_model_rm*.sh` | RM type, `ulysses_sp`, `dynamic_batch`, `liger_kernel` |
| **Megatron** | YAML + Megatron config | `tests/e2e/*_megatron.sh` | Tensor/pipeline parallelism, model size |

## Optimization Techniques

The training system supports multiple optimization strategies that can be combined:

| Optimization | Purpose | Enabled Via | Compatible With |
|--------------|---------|-------------|-----------------|
| **rmpad** | Remove padding tokens for efficiency | Script flag | All RL training types |
| **Sequence Parallelism (Ulysses)** | Distribute long sequences across GPUs | `ulysses_sp=2` | Model-based RM, SFT |
| **Dynamic Batch Size** | Balance sequence lengths in batches | Script flag | Model-based RM |
| **Liger Kernel** | GPU kernel optimization | Script flag | SFT, RL training |
| **Flash Attention** | Memory-efficient attention | Auto-enabled | All training types |
| **DeepSpeed ZeRO-2** | Memory optimization via partitioning | `ds_config_zero2.json` | PRM training |
| **LoRA/PEFT** | Parameter-efficient fine-tuning | Separate scripts | Fine-tuning only |

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_sft.yml:53-64]()

## Checkpoint Management

### Checkpoint Storage Structure

Training produces checkpoints in standardized locations:

- **Default checkpoint directory**: `~/ckpt/`
- **SFT checkpoint directory**: `~/ckpts/`
- **Checkpoint content**: Model state dict, optimizer state, trainer state

### Checkpoint Operations

```mermaid
graph LR
    subgraph "Save Operations"
        TRAIN["Training Step"]
        SAVE_MODEL["safe_save_model_for_hf_trainer()<br/>PRM/finetune.py:31-39"]
        SAVE_STATE["trainer.save_state()"]
        DISK["~/ckpt/<br/>~/ckpts/"]
        
        TRAIN --> SAVE_MODEL
        TRAIN --> SAVE_STATE
        SAVE_MODEL --> DISK
        SAVE_STATE --> DISK
    end
    
    subgraph "Load Operations"
        PREV_CKPT["Previous Checkpoint<br/>~/ckpt/"]
        LOAD_SCRIPT["Training Script<br/>--resume_from_checkpoint"]
        NEXT_TRAIN["Next Training Run"]
        
        PREV_CKPT --> LOAD_SCRIPT
        LOAD_SCRIPT --> NEXT_TRAIN
    end
    
    subgraph "Cleanup"
        RM_CMD["rm -rf ~/ckpt/*<br/>rm -rf ~/ckpts/"]
    end
    
    DISK --> PREV_CKPT
    NEXT_TRAIN --> RM_CMD
```

The E2E test workflow demonstrates checkpoint continuity: [.github/workflows/e2e_gsm8k.yml:54-58]() saves a checkpoint in one step and loads it in the next step, then cleans up afterwards.

**Sources:** [PRM/finetune.py:31-39](), [PRM/finetune.py:99-105](), [.github/workflows/e2e_gsm8k.yml:54-58]()

## Training Execution Environment

### Container and GPU Configuration

Training executes in the `verlai/verl` Docker container with the following specifications:

| Component | Version/Configuration |
|-----------|----------------------|
| **Container Image** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| **PyTorch** | 2.4.0 with CUDA 12.4 |
| **vLLM** | 0.6.3 |
| **Ray** | 2.10 |
| **Transformer Engine** | 1.7 |
| **GPU Access** | `--gpus all` |
| **Shared Memory** | 10GB (`--shm-size=10g`) |
| **Hardware** | 8x L20 GPUs (self-hosted runners) |

**Sources:** [.github/workflows/e2e_gsm8k.yml:34-37](), [.github/workflows/e2e_sft.yml:34-37]()

### Environment Variables

Training scripts set critical environment variables:

```python
os.environ["WANDB_PROJECT"] = "PRM_Math_Shepherd"  # WandB logging
```

Additional environment variables from CI/CD:
- `HF_HUB_ENABLE_HF_TRANSFER=1` - Enables optimized HuggingFace transfers
- `HTTP_PROXY` / `HTTPS_PROXY` - Corporate proxy configuration
- `NO_PROXY="localhost,127.0.0.1"` - Proxy bypass for local services

**Sources:** [PRM/finetune.py:56](), [.github/workflows/e2e_gsm8k.yml:30-34]()

## Ray Cluster Management

Training scripts follow a consistent pattern for Ray cluster lifecycle:

```bash
ray stop --force  # Clean up any existing Ray processes
# ... execute training script ...
ray stop --force  # Clean up after training
```

This pattern ensures:
1. No stale Ray processes interfere with training
2. Clean resource allocation for each training run
3. Proper cleanup after training completion

**Sources:** [.github/workflows/e2e_gsm8k.yml:48-86]()

## Integration with Child Systems

The training system integrates with specialized subsystems documented in detail in child pages:

- **[PRM Training](#2.1)**: Uses `PRMTrainer` from TRL for process reward model training with Math Shepherd dataset
- **[Supervised Fine-Tuning](#2.2)**: Leverages VERL framework for SFT with sequence parallelism and loss matching validation
- **[LoRA & PEFT](#2.3)**: Employs parameter-efficient fine-tuning for memory-constrained scenarios
- **[Reinforcement Learning](#2.4)**: Implements PPO, GRPO, and ReMax algorithms with both function-based and model-based reward models
- **[Megatron-LM Integration](#2.5)**: Provides tensor and pipeline parallelism for training large-scale models (Deepseek, Qwen)
- **[Training Configurations](#2.6)**: Comprehensive configuration options including rmpad, Ulysses sequence parallelism, dynamic batching, and Liger kernel optimizations

For information about evaluating trained models, see the [Evaluation System](#3) documentation.

---

