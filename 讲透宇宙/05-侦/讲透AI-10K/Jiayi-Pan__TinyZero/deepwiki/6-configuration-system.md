<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 6 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/config.rst](docs/examples/config.rst)
- [docs/examples/gsm8k_example.rst](docs/examples/gsm8k_example.rst)
- [docs/preparation/prepare_data.rst](docs/preparation/prepare_data.rst)
- [docs/preparation/reward_function.rst](docs/preparation/reward_function.rst)
- [examples/ppo_trainer/run_deepseek7b_llm.sh](examples/ppo_trainer/run_deepseek7b_llm.sh)
- [examples/ppo_trainer/run_gemma.sh](examples/ppo_trainer/run_gemma.sh)
- [examples/ppo_trainer/run_qwen2-7b.sh](examples/ppo_trainer/run_qwen2-7b.sh)
- [examples/split_placement/config/ppo_trainer_split.yaml](examples/split_placement/config/ppo_trainer_split.yaml)
- [examples/split_placement/run_deepseek7b_llm.sh](examples/split_placement/run_deepseek7b_llm.sh)
- [verl/trainer/config/ppo_megatron_trainer.yaml](verl/trainer/config/ppo_megatron_trainer.yaml)
- [verl/workers/rollout/vllm_rollout/vllm_rollout.py](verl/workers/rollout/vllm_rollout/vllm_rollout.py)

</details>



The configuration system in TinyZero provides a flexible, hierarchical approach to controlling all aspects of the reinforcement learning training pipeline. This document explains how the configuration system is structured, how to modify configuration values, and the key configuration sections that drive the training process.

## Overview

TinyZero uses Hydra and OmegaConf to manage configurations through YAML files that define parameters for data processing, model initialization, training algorithms, and resource allocation. The configuration system allows you to:

1. Define all parameters in centralized YAML files
2. Override configuration values via command line arguments
3. Reference configuration values from other parts of the configuration
4. Support different training backends (FSDP and Megatron-LM)

Sources: [verl/trainer/config/ppo_trainer.yaml:1-160](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-149]()

## Configuration Structure and Flow

Configuration Flow in TinyZero

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        ConfigFiles["Base Config Files"] --> |"Load"| YAML["YAML Configs\n(ppo_trainer.yaml,\nppo_megatron_trainer.yaml)"]
        CLI["Command Line\nArguments"] --> |"Override"| RuntimeConfig
        YAML --> |"Load via\nHydra/OmegaConf"| RuntimeConfig["Runtime Configuration"]
    end

    subgraph "Configuration Consumers"
        RuntimeConfig --> |"Initialize"| RayPPOTrainer["RayPPOTrainer"]
        RuntimeConfig --> |"Configure"| DataLoaders["RLHFDataset"]
        RuntimeConfig --> |"Configure"| ActorModel["ActorRolloutRefWorker"]
        RuntimeConfig --> |"Configure"| CriticModel["CriticWorker"]
        RuntimeConfig --> |"Configure"| RolloutEngine["vLLMRollout"]
        RuntimeConfig --> |"Configure"| RewardModel["RewardManager"]
        RuntimeConfig --> |"Configure"| ResourceAllocation["RayResourcePool"]
    end

    RayPPOTrainer --> |"Orchestrate"| Training["Training Process"]
```

Sources: [verl/trainer/config/ppo_trainer.yaml:1-160](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-149](), [examples/ppo_trainer/run_deepseek7b_llm.sh:1-41]()

## Main Configuration Sections

The configuration is organized into several key sections, each controlling different aspects of the training pipeline:

TinyZero Configuration Structure

```mermaid
flowchart TD
    Config["Configuration"] --> Data["data: Dataset settings"]
    Config --> ActorRolloutRef["actor_rollout_ref: Actor, rollout\nand reference policy settings"]
    Config --> Critic["critic: Value function\nmodel settings"]
    Config --> RewardModel["reward_model: Reward model\nsettings"]
    Config --> Algorithm["algorithm: PPO algorithm\nparameters"]
    Config --> Trainer["trainer: Training process\ncontrol"]

    Data --> |"Used by"| RLHFDataset["RLHFDataset class"]
    Data --> |"Used by"| DataLoader["DataLoader initialization"]

    ActorRolloutRef --> ActorConfig["actor: Policy model config"]
    ActorRolloutRef --> RolloutConfig["rollout: Generation settings"]
    ActorRolloutRef --> RefConfig["ref: Reference model config"]
    
    ActorConfig --> |"Used by"| ActorWorker["ActorRolloutRefWorker"]
    RolloutConfig --> |"Used by"| vLLMRollout["vLLM Rollout Engine"]
    RefConfig --> |"Used by"| RefPolicyWorker["Reference Policy Worker"]

    Critic --> |"Used by"| CriticWorker["CriticWorker"]
    RewardModel --> |"Used by"| RewardModelWorker["RewardModelWorker"]
    Algorithm --> |"Used by"| RayPPOTrainer["RayPPOTrainer"]
    Trainer --> |"Used by"| RayPPOTrainer
```

Sources: [verl/trainer/config/ppo_trainer.yaml:1-160](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-149](), [docs/examples/config.rst:1-332]()

## Configuration Files

TinyZero includes three primary configuration files:

1. **FSDP Configuration**: `ppo_trainer.yaml` - For Fully Sharded Data Parallelism backend
2. **Megatron Configuration**: `ppo_megatron_trainer.yaml` - For Megatron-LM backend with tensor/pipeline parallelism
3. **Split Placement Configuration**: `ppo_trainer_split.yaml` - For FSDP with custom resource allocation

### Loading and Overriding Configuration

The configuration is loaded using Hydra and OmegaConf and can be overridden via command-line arguments. This pattern is commonly used in training scripts:

```python
# Example of loading and overriding configuration
from omegaconf import OmegaConf

# Load base configuration
config = OmegaConf.load("verl/trainer/config/ppo_trainer.yaml")

# Override with CLI arguments
config = OmegaConf.merge(config, OmegaConf.from_cli())
```

A common pattern for overriding configuration values in shell scripts:

```bash
python -m verl.trainer.main_ppo \
    data.train_files=~/data/gsm8k/train.parquet \
    data.val_files=~/data/gsm8k/test.parquet \
    data.train_batch_size=1024 \
    data.val_batch_size=1312 \
    data.max_prompt_length=512 \
    data.max_response_length=512 \
    actor_rollout_ref.model.path=deepseek-ai/deepseek-llm-7b-chat \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    critic.optim.lr=1e-5 \
    critic.model.path=deepseek-ai/deepseek-llm-7b-chat \
    algorithm.kl_ctrl.kl_coef=0.001 \
    trainer.project_name=verl_example_gsm8k \
    trainer.experiment_name=deepseek_llm_7b_function_rm
```

Sources: [examples/ppo_trainer/run_deepseek7b_llm.sh:1-41](), [examples/split_placement/run_deepseek7b_llm.sh:1-39](), [examples/split_placement/config/ppo_trainer_split.yaml:1-134]()

## Configuration Sections in Detail

### Data Configuration

Controls dataset loading, preprocessing, and batching:

| Parameter | Description |
|-----------|-------------|
| `tokenizer` | Optional custom tokenizer path |
| `train_files` | Path to training data (Parquet format) |
| `val_files` | Path to validation data (Parquet format) |
| `prompt_key` | Field name for prompts in the dataset (default: "prompt") |
| `max_prompt_length` | Maximum length for input prompts |
| `max_response_length` | Maximum length for generated responses |
| `train_batch_size` | Batch size for training |
| `val_batch_size` | Batch size for validation |
| `return_raw_input_ids` | Whether to return raw input IDs without applying chat templates |
| `return_raw_chat` | Whether to return raw chat format |
| `truncation` | Truncation strategy for inputs exceeding max length |

Sources: [verl/trainer/config/ppo_trainer.yaml:1-11](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-11](), [docs/examples/config.rst:9-54](), [docs/preparation/prepare_data.rst:1-85]()

### Actor/Rollout/Reference Policy Configuration

Controls the policy model, generation process, and reference policy:

#### Actor/Rollout/Reference Configuration

The `actor_rollout_ref` section contains shared model configuration and specific settings for the actor (policy), rollout (generation), and reference (KL baseline) components:

**Common Model Configuration**:

| Parameter | Description |
|-----------|-------------|
| `hybrid_engine` | Whether to use hybrid engine (currently only supports true) |
| `model.path` | Huggingface model path (local or remote) |
| `model.external_lib` | Additional Python packages to import |
| `model.override_config` | Override model's original configurations |
| `model.enable_gradient_checkpointing` | Whether to enable gradient checkpointing |

**Actor Configuration**:

| Parameter | Description |
|-----------|-------------|
| `strategy` | Training strategy (fsdp or megatron) |
| `ppo_mini_batch_size` | Size of minibatches for PPO updates |
| `ppo_micro_batch_size` | Size of microbatches for forward passes |
| `grad_clip` | Gradient clipping value |
| `clip_ratio` | PPO clipping ratio |
| `entropy_coeff` | Entropy coefficient for PPO loss |
| `ppo_epochs` | Number of epochs for PPO updates on sampled data |
| `shuffle` | Whether to shuffle data for multiple epochs |
| `optim.lr` | Learning rate |
| `optim.lr_warmup_steps_ratio` | Ratio of warmup steps to total steps |
| `fsdp_config` | FSDP-specific configuration (for FSDP backend) |
| `megatron` | Megatron-specific configuration (for Megatron backend) |

**Rollout Configuration**:

| Parameter | Description |
|-----------|-------------|
| `name` | Rollout engine name (vllm or hf) |
| `temperature` | Sampling temperature |
| `top_k` | Top-k sampling parameter |
| `top_p` | Top-p (nucleus) sampling parameter |
| `response_length` | Maximum response length |
| `dtype` | Model parameter type (should align with actor) |
| `tensor_model_parallel_size` | Tensor parallelism size for vLLM |
| `gpu_memory_utilization` | GPU memory allocation for KV cache |
| `ignore_eos` | Whether to ignore EOS token during generation |
| `enforce_eager` | Whether to disable CUDAGraph in vLLM |
| `free_cache_engine` | Whether to free cache engine after generation |
| `load_format` | Weight loader format (dummy_dtensor, dummy_hf, dummy_megatron) |
| `log_prob_micro_batch_size` | Batch size for log probability calculation |
| `do_sample` | Whether to use sampling (false for greedy decoding) |

**Reference Model Configuration**:

| Parameter | Description |
|-----------|-------------|
| `fsdp_config` | FSDP configuration for reference model |
| `param_offload` | Whether to offload parameters to CPU |
| `log_prob_micro_batch_size` | Batch size for reference log probability calculation |
| `megatron` | Megatron-specific configuration (for Megatron backend) |

Sources: [verl/trainer/config/ppo_trainer.yaml:13-77](), [verl/trainer/config/ppo_megatron_trainer.yaml:13-77](), [docs/examples/config.rst:56-242](), [verl/workers/rollout/vllm_rollout/vllm_rollout.py:57-101]()

### Critic Configuration

Controls the value function model:

| Parameter | Description |
|-----------|-------------|
| `strategy` | Training strategy (fsdp or megatron) |
| `optim.lr` | Learning rate for critic |
| `optim.lr_warmup_steps_ratio` | Ratio of warmup steps to total steps |
| `optim.clip_grad` | Gradient clipping value (for Megatron) |
| `model.path` | Path to model weights |
| `model.tokenizer_path` | Path to tokenizer (defaults to actor model path) |
| `model.override_config` | Override model's original configurations |
| `model.enable_gradient_checkpointing` | Whether to enable gradient checkpointing |
| `model.fsdp_config` | FSDP-specific configuration (for FSDP backend) |
| `megatron` | Megatron-specific configuration (for Megatron backend) |
| `ppo_mini_batch_size` | Size of minibatches for PPO updates |
| `ppo_micro_batch_size` | Size of microbatches for forward passes |
| `ppo_epochs` | Number of epochs for PPO updates on sampled data |
| `shuffle` | Whether to shuffle data for multiple epochs |
| `grad_clip` | Gradient clipping value (for FSDP) |
| `cliprange_value` | Value clipping range for critic loss |

Sources: [verl/trainer/config/ppo_trainer.yaml:72-99](), [verl/trainer/config/ppo_megatron_trainer.yaml:78-107](), [docs/examples/config.rst:244-248]()

### Reward Model Configuration

Controls the reward model for evaluating generated responses:

| Parameter | Description |
|-----------|-------------|
| `enable` | Whether to use a reward model |
| `strategy` | Training strategy for reward model (fsdp or megatron) |
| `model.input_tokenizer` | Tokenizer for reward model input |
| `model.path` | Path to reward model weights |
| `model.external_lib` | Additional Python packages to import |
| `model.fsdp_config` | FSDP-specific configuration (for FSDP backend) |
| `megatron` | Megatron-specific configuration (for Megatron backend) |
| `load_weight` | Whether to load weights (for Megatron) |
| `param_offload` | Whether to offload parameters to CPU |
| `micro_batch_size` | Batch size for reward calculation |
| `max_length` | Maximum sequence length for reward model |

Sources: [verl/trainer/config/ppo_trainer.yaml:100-111](), [verl/trainer/config/ppo_megatron_trainer.yaml:109-125](), [docs/examples/config.rst:250-280](), [docs/preparation/reward_function.rst:1-39]()

### Algorithm Configuration

Controls PPO algorithm parameters:

| Parameter | Description |
|-----------|-------------|
| `gamma` | Discount factor |
| `lam` | GAE lambda parameter |
| `adv_estimator` | Advantage estimation method (currently only supports gae) |
| `kl_penalty` | KL divergence penalty type (kl, abs, mse, or full) |
| `kl_ctrl.type` | KL control type (fixed or adaptive) |
| `kl_ctrl.kl_coef` | KL coefficient |

Sources: [verl/trainer/config/ppo_trainer.yaml:113-120](), [verl/trainer/config/ppo_megatron_trainer.yaml:127-134](), [docs/examples/config.rst:282-302]()

### Trainer Configuration

Controls the overall training process:

| Parameter | Description |
|-----------|-------------|
| `total_epochs` | Number of training epochs |
| `total_training_steps` | Optional override for total training steps |
| `project_name` | Project name for logging |
| `experiment_name` | Experiment name for logging |
| `logger` | List of loggers to use (console, wandb, mlflow) |
| `nnodes` | Number of nodes for distributed training |
| `n_gpus_per_node` | Number of GPUs per node |
| `save_freq` | Frequency of model checkpoint saving (-1 to disable) |
| `test_freq` | Frequency of model validation |
| `critic_warmup` | Number of warmup iterations for critic |
| `default_hdfs_dir` | HDFS path for checkpoint storage |
| `default_local_dir` | Local path for checkpoint storage |

Sources: [verl/trainer/config/ppo_trainer.yaml:122-133](), [verl/trainer/config/ppo_megatron_trainer.yaml:136-148](), [docs/examples/config.rst:303-331]()

## Configuration Value References

The configuration system supports referencing other configuration values using the `${section.key}` syntax. This allows for maintaining consistency across related parameters:

```yaml
# Example of configuration references
data:
  max_prompt_length: 512
  max_response_length: 512

actor_rollout_ref:
  rollout:
    prompt_length: ${data.max_prompt_length}
    response_length: ${data.max_response_length}
```

Another example of configuration references for model paths and experiment naming:

```yaml
actor_rollout_ref:
  model:
    path: ~/models/deepseek-llm-7b-chat
    external_lib: null

critic:
  model:
    path: ~/models/deepseek-llm-7b-chat
    tokenizer_path: ${actor_rollout_ref.model.path}
    external_lib: ${actor_rollout_ref.model.external_lib}

trainer:
  project_name: verl_examples
  experiment_name: gsm8k
  default_local_dir: checkpoints/${trainer.project_name}/${trainer.experiment_name}
```

Sources: [verl/trainer/config/ppo_trainer.yaml:54-58](), [verl/trainer/config/ppo_trainer.yaml:81-83](), [verl/trainer/config/ppo_trainer.yaml:133]()

## Configuration Usage in Code

Configuration Integration with TinyZero Components

```mermaid
classDiagram
    class "RayPPOTrainer" {
        -config: DictConfig
        -tokenizer
        -reward_fn
        -val_reward_fn
        -kl_ctrl
        -train_dataset
        -val_dataset
        +__init__(config, tokenizer, role_worker_mapping, resource_pool_manager)
        +_create_dataloader()
        +init_workers()
        +fit()
    }

    class "RayResourcePool" {
        -resource_spec: dict
        -name: str
        -ray_remote_config: dict
        +get_resources()
        +create_actor()
    }

    class "RayWorkerGroup" {
        -worker_cls
        -resource_pool
        -num_workers
        -worker_options
        +create_workers()
        +execute_on_all_workers()
    }

    class "ActorRolloutRefWorker" {
        -actor_model
        -ref_model
        -rollout_engine
        -config
        +compute_action()
        +compute_ref_log_probs()
        +generate_sequences()
    }

    class "CriticWorker" {
        -critic_model
        -config
        +compute_values()
        +update_critic()
    }

    class "RewardManager" {
        -reward_model_worker
        -reward_fn_dict
        -tokenizer
        +__call__(data_proto)
        +compute_score_fn()
    }

    RayPPOTrainer --> RayResourcePool: "creates via\nResourcePoolManager"
    RayPPOTrainer --> RayWorkerGroup: "creates for\neach worker type"
    RayWorkerGroup --> ActorRolloutRefWorker: "manages"
    RayWorkerGroup --> CriticWorker: "manages"
    RayPPOTrainer --> RewardManager: "uses for\nreward computation"
```

Sources: [verl/trainer/ppo/ray_trainer.py:291-341](), [verl/trainer/ppo/ray_trainer.py:342-377](), [verl/trainer/ppo/ray_trainer.py:444-515](), [docs/preparation/reward_function.rst:11-34]()

## Runtime Configuration Injection

The trainer also injects some configuration values at runtime. For example, it calculates the total number of training steps and injects it into the optimizer configuration:

```python
# Example of runtime configuration modification
total_training_steps = len(self.train_dataloader) * self.config.trainer.total_epochs
if self.config.trainer.total_training_steps is not None:
    total_training_steps = self.config.trainer.total_training_steps

self.total_training_steps = total_training_steps
print(f'Total training steps: {self.total_training_steps}')

OmegaConf.set_struct(self.config, True)
with open_dict(self.config):
    self.config.actor_rollout_ref.actor.optim.total_training_steps = total_training_steps
    self.config.critic.optim.total_training_steps = total_training_steps
```

Configuration Flow in Training Process

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant Hydra as "Hydra/OmegaConf"
    participant Trainer as "RayPPOTrainer"
    participant Workers as "Worker Initialization"
    participant Training as "Training Loop"
    
    Script->>Hydra: Load base config
    Script->>Hydra: Apply CLI overrides
    Script->>Trainer: Initialize with config
    Trainer->>Trainer: Calculate derived values
    Trainer->>Hydra: Inject runtime values
    Note over Trainer,Hydra: Sets total_training_steps
    Trainer->>Workers: Initialize with config sections
    Note over Trainer,Workers: Each worker gets relevant config
    Trainer->>Training: Begin training with config
    Training->>Training: Use config for algorithm parameters
```

Sources: [verl/trainer/ppo/ray_trainer.py:379-390](), [examples/ppo_trainer/run_deepseek7b_llm.sh:1-41]()

## Configuration for Different Backends

TinyZero supports two primary distributed training backends, each with its own configuration file:

Backend-Specific Configuration Components

```mermaid
flowchart TD
    subgraph "Training Backends"
        FSDP["FSDP Backend\n(ppo_trainer.yaml)"]
        Megatron["Megatron-LM Backend\n(ppo_megatron_trainer.yaml)"]
    end
    
    subgraph "FSDP Configuration"
        FSDPConfig["fsdp_config"]
        FSDPConfig --> WrapPolicy["wrap_policy:\nControls sharding granularity"]
        FSDPConfig --> ParamOffload["param_offload:\nOffload parameters to CPU"]
        FSDPConfig --> GradOffload["grad_offload:\nOffload gradients to CPU"]
        FSDPConfig --> OptimizerOffload["optimizer_offload:\nOffload optimizer states"]
    end
    
    subgraph "Megatron Configuration"
        MegatronConfig["megatron"]
        MegatronConfig --> TP["tensor_model_parallel_size:\nTensor parallelism"]
        MegatronConfig --> PP["pipeline_model_parallel_size:\nPipeline parallelism"]
        MegatronConfig --> SP["sequence_parallel:\nSequence parallelism"]
        MegatronConfig --> VPP["num_layers_per_virtual_pipeline_stage:\nVirtual pipeline stages"]
        MegatronConfig --> Seed["seed:\nRandom seed"]
    end
    
    FSDP --> FSDPConfig
    Megatron --> MegatronConfig
```

### FSDP (Fully Sharded Data Parallelism)

The FSDP backend uses PyTorch's Fully Sharded Data Parallelism for efficient distributed training. Key configuration parameters include:

- `fsdp_config.wrap_policy.min_num_params`: Minimum number of parameters for a module to be wrapped
- `fsdp_config.param_offload`: Whether to offload parameters to CPU
- `fsdp_config.grad_offload`: Whether to offload gradients to CPU
- `fsdp_config.optimizer_offload`: Whether to offload optimizer states to CPU

### Megatron-LM

The Megatron backend implements multiple parallelism strategies. Key configuration parameters include:

- `megatron.tensor_model_parallel_size`: Size of tensor parallelism
- `megatron.pipeline_model_parallel_size`: Size of pipeline parallelism
- `megatron.sequence_parallel`: Whether to use sequence parallelism
- `megatron.num_layers_per_virtual_pipeline_stage`: Layers per virtual pipeline stage
- `megatron.seed`: Random seed for initialization

Sources: [verl/trainer/config/ppo_trainer.yaml:33-42](), [verl/trainer/config/ppo_megatron_trainer.yaml:35-41](), [verl/trainer/config/ppo_megatron_trainer.yaml:93-98]()

## Example Configuration Usage

Here's an example of how to run training with configuration overrides for a GSM8k training task:

```bash
python -m verl.trainer.main_ppo \
    data.train_files=~/data/rlhf/gsm8k/train.parquet \
    data.val_files=~/data/rlhf/gsm8k/test.parquet \
    data.train_batch_size=1024 \
    data.val_batch_size=1312 \
    data.max_prompt_length=512 \
    data.max_response_length=512 \
    actor_rollout_ref.model.path=~/models/deepseek-llm-7b-chat \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    critic.optim.lr=1e-5 \
    critic.model.path=~/models/deepseek-llm-7b-chat \
    algorithm.kl_ctrl.kl_coef=0.001 \
    trainer.logger=['console','wandb'] \
    trainer.project_name='verl_example_gsm8k' \
    trainer.experiment_name='deepseek_llm_7b_function_rm' \
    trainer.total_epochs=15
```

Sources: [docs/examples/gsm8k_example.rst:126-165](), [examples/split_placement/run_deepseek7b_llm.sh:1-39]()

---

