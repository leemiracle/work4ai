<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 8 Examples and Use Cases · fetched 2026-11-22 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/examples/gsm8k_example.rst](AgentGym-RL/docs/examples/gsm8k_example.rst)

</details>



This page provides practical examples demonstrating how to use the verl framework for specific reinforcement learning tasks with large language models. It covers end-to-end workflows from data preparation through model training, showing how to configure and run complete RLHF pipelines.

For detailed configuration options, see [Configuration](#7). For performance tuning of these examples, see [Performance Optimization](#9).

## Overview of Available Examples

The verl framework currently provides comprehensive examples for mathematical reasoning tasks, with the GSM8K dataset serving as the primary reference implementation. The examples demonstrate key patterns that can be adapted to other domains:

| Example | Task Type | Reward Function | Backend Support | Location |
|---------|-----------|-----------------|-----------------|----------|
| GSM8K | Math Reasoning | Rule-based | FSDP + vLLM | `examples/ppo_trainer/` |
| Custom Tasks | User-defined | Configurable | All backends | Template available |

The GSM8K example provides a complete workflow including data preprocessing, optional SFT training, and PPO training with rule-based rewards.

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:1-169]()

## Training Pipeline Overview

This diagram shows how the key components connect in a typical verl training workflow:

```mermaid
graph TD
    subgraph "Data Preparation"
        RAW_DATA[Raw Dataset]
        PREPROCESS_SCRIPT["data_preprocess/gsm8k.py"]
        PARQUET_FILES["train.parquet, test.parquet"]
    end
    
    subgraph "Model Setup"
        HF_MODEL["HuggingFace Model"]
        LOCAL_MODEL["Local Model Checkpoint"]
        SFT_TRAINER["fsdp_sft_trainer.py"]
    end
    
    subgraph "PPO Training"
        MAIN_PPO["main_ppo.py"]
        CONFIG_PARAMS["Configuration Parameters"]
        
        subgraph "Worker Components"
            ACTOR_WORKER["ActorRolloutRef Workers"]
            CRITIC_WORKER["Critic Workers"] 
            REWARD_MANAGER["RewardManager"]
        end
    end
    
    RAW_DATA --> PREPROCESS_SCRIPT
    PREPROCESS_SCRIPT --> PARQUET_FILES
    
    HF_MODEL --> SFT_TRAINER
    SFT_TRAINER --> LOCAL_MODEL
    
    PARQUET_FILES --> MAIN_PPO
    LOCAL_MODEL --> MAIN_PPO
    CONFIG_PARAMS --> MAIN_PPO
    
    MAIN_PPO --> ACTOR_WORKER
    MAIN_PPO --> CRITIC_WORKER
    MAIN_PPO --> REWARD_MANAGER
    
    ACTOR_WORKER --> CRITIC_WORKER
    CRITIC_WORKER --> REWARD_MANAGER
```

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:41-169]()

## GSM8K Math Reasoning Example

### Data Preparation Workflow

The GSM8K example begins with dataset preparation using a dedicated preprocessing script:

```mermaid
graph LR
    subgraph "Input"
        GSM8K_HF["GSM8K HuggingFace Dataset"]
    end
    
    subgraph "Processing Script"
        GSM8K_PY["gsm8k.py"]
        LOCAL_DIR["--local_dir ~/data/gsm8k"]
    end
    
    subgraph "Output"
        TRAIN_PARQUET["train.parquet"]
        TEST_PARQUET["test.parquet"]
    end
    
    GSM8K_HF --> GSM8K_PY
    LOCAL_DIR --> GSM8K_PY
    GSM8K_PY --> TRAIN_PARQUET
    GSM8K_PY --> TEST_PARQUET
```

The preprocessing script [examples/data_preprocess/gsm8k.py:1-999]() converts the raw GSM8K dataset into the standardized parquet format required by verl's data pipeline.

### Model Preparation Options

The example supports three model preparation approaches:

1. **Direct HuggingFace download**: Using `huggingface-cli download deepseek-ai/deepseek-math-7b-instruct`
2. **Local checkpoint**: Using existing model files in local directories or HDFS
3. **Model name reference**: Directly specifying HuggingFace model names in configuration

### Optional SFT Training Step

Before PPO training, users can optionally perform supervised fine-tuning using the `fsdp_sft_trainer.py`:

```mermaid
graph LR
    subgraph "SFT Configuration"
        TRAIN_FILES["data.train_files"]
        VAL_FILES["data.val_files"]
        PROMPT_KEY["data.prompt_key=question"]
        RESPONSE_KEY["data.response_key=answer"]
    end
    
    subgraph "SFT Trainer"
        FSDP_SFT["fsdp_sft_trainer.py"]
        MODEL_PATH["model.partial_pretrain"]
    end
    
    subgraph "Output"
        SFT_CHECKPOINT["Fine-tuned Model"]
    end
    
    TRAIN_FILES --> FSDP_SFT
    VAL_FILES --> FSDP_SFT
    PROMPT_KEY --> FSDP_SFT
    RESPONSE_KEY --> FSDP_SFT
    MODEL_PATH --> FSDP_SFT
    FSDP_SFT --> SFT_CHECKPOINT
```

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:69-95]()

### PPO Training Configuration

The main PPO training uses `main_ppo.py` with extensive configuration parameters:

```mermaid
graph TD
    subgraph "Data Configuration"
        TRAIN_FILES_PPO["data.train_files"]
        VAL_FILES_PPO["data.val_files"] 
        BATCH_SIZES["data.train_batch_size, data.val_batch_size"]
        LENGTH_LIMITS["data.max_prompt_length, data.max_response_length"]
    end
    
    subgraph "Actor-Rollout-Ref Configuration"
        ACTOR_MODEL_PATH["actor_rollout_ref.model.path"]
        ACTOR_OPTIM["actor_rollout_ref.actor.optim.lr"]
        ROLLOUT_CONFIG["actor_rollout_ref.rollout.name=vllm"]
        REF_CONFIG["actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu"]
    end
    
    subgraph "Critic Configuration"
        CRITIC_MODEL_PATH["critic.model.path"]
        CRITIC_OPTIM["critic.optim.lr"]
        CRITIC_BATCH_SIZE["critic.ppo_micro_batch_size_per_gpu"]
    end
    
    subgraph "Training Parameters"
        ALGORITHM_PARAMS["algorithm.kl_ctrl.kl_coef"]
        TRAINER_PARAMS["trainer.total_epochs, trainer.n_gpus_per_node"]
    end
    
    subgraph "Main PPO Trainer"
        MAIN_PPO_TRAINER["main_ppo.py"]
    end
    
    TRAIN_FILES_PPO --> MAIN_PPO_TRAINER
    VAL_FILES_PPO --> MAIN_PPO_TRAINER
    BATCH_SIZES --> MAIN_PPO_TRAINER
    LENGTH_LIMITS --> MAIN_PPO_TRAINER
    ACTOR_MODEL_PATH --> MAIN_PPO_TRAINER
    ACTOR_OPTIM --> MAIN_PPO_TRAINER
    ROLLOUT_CONFIG --> MAIN_PPO_TRAINER
    REF_CONFIG --> MAIN_PPO_TRAINER
    CRITIC_MODEL_PATH --> MAIN_PPO_TRAINER
    CRITIC_OPTIM --> MAIN_PPO_TRAINER
    CRITIC_BATCH_SIZE --> MAIN_PPO_TRAINER
    ALGORITHM_PARAMS --> MAIN_PPO_TRAINER
    TRAINER_PARAMS --> MAIN_PPO_TRAINER
```

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:129-168]()

### Rule-Based Reward Function

The GSM8K example implements a rule-based reward function that:

1. **Answer Extraction**: Forces models to produce final answers following "####" delimiter
2. **Regex Matching**: Extracts numerical answers using regular expressions  
3. **Scoring Logic**:
   - Correct answer: reward = 1.0
   - Incorrect answer: reward = 0.1  
   - No answer found: reward = 0.0

This approach avoids the need for a separate reward model while providing effective training signals for mathematical reasoning tasks.

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:106-113]()

## Common Configuration Patterns

### Backend Selection Patterns

The examples demonstrate flexible backend combinations:

| Training Backend | Inference Backend | Use Case |
|------------------|-------------------|----------|
| FSDP | vLLM | Research and prototyping |
| Megatron-LM | vLLM | Production scale training |
| FSDP | TGI | HuggingFace-native inference |

### Resource Configuration

Typical resource allocation patterns from the GSM8K example:

```mermaid
graph LR
    subgraph "GPU Allocation"
        ACTOR_GPUS["Actor: FSDP Sharding"]
        ROLLOUT_GPUS["Rollout: tensor_model_parallel_size=4"]
        CRITIC_GPUS["Critic: FSDP Sharding"]
    end
    
    subgraph "Memory Optimization"
        PARAM_OFFLOAD["param_offload=False/True"]
        GRAD_OFFLOAD["grad_offload=False"]
        GPU_MEMORY["gpu_memory_utilization=0.5"]
    end
    
    subgraph "Batch Size Configuration"
        TRAIN_BATCH["train_batch_size=1024"]
        MICRO_BATCH["ppo_micro_batch_size_per_gpu=16/32"]
        MINI_BATCH["ppo_mini_batch_size=256"]
    end
```

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:138-168]()

## Execution Commands

### Complete Workflow Commands

The GSM8K example provides these key execution steps:

**Data Preparation:**
```bash
cd examples/data_preprocess
python3 gsm8k.py --local_dir ~/data/gsm8k
```

**Optional SFT Training:**
```bash
torchrun -m verl.trainer.fsdp_sft_trainer \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    # ... additional parameters
```

**PPO Training:**
```bash
cd examples/ppo_trainer
python3 -m verl.trainer.main_ppo \
    data.train_files=$HOME/data/gsm8k/train.parquet \
    # ... extensive configuration parameters
```

### Script Organization

Training scripts are organized in the repository as:
- Data preprocessing: [examples/data_preprocess/]()
- SFT training: [examples/sft/gsm8k/]()  
- PPO training: [examples/ppo_trainer/]()

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:44-47](), [AgentGym-RL/docs/examples/gsm8k_example.rst:79-94](), [AgentGym-RL/docs/examples/gsm8k_example.rst:118-121]()

## Extending to Custom Tasks

The GSM8K example serves as a template for implementing custom RL training tasks. Key adaptation points include:

1. **Data preprocessing script**: Modify the preprocessing logic in [examples/data_preprocess/]()
2. **Reward function**: Implement custom reward logic in the `RewardManager`
3. **Configuration parameters**: Adjust model paths, batch sizes, and training parameters
4. **Backend selection**: Choose appropriate training and inference backends for the task scale

For detailed information about implementing custom reward functions, see [Reward Functions](#6.2). For specific GSM8K implementation details, see [GSM8K Math Reasoning](#8.1).

**Sources:** [AgentGym-RL/docs/examples/gsm8k_example.rst:1-169]()

---

