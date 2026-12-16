<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 4 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/config.yaml](examples/config.yaml)
- [verl/trainer/config.py](verl/trainer/config.py)
- [verl/trainer/data_loader.py](verl/trainer/data_loader.py)

</details>



EasyR1 uses a hierarchical YAML-based configuration system that defines all aspects of the training process. The configuration is structured around the `PPOConfig` class, which aggregates four main configuration components: data, algorithm, worker, and trainer settings.

For detailed parameter documentation, see [Configuration Hierarchy](#4.1). For practical examples, see [Example Configurations](#4.2).

## Configuration Structure

The configuration system is organized hierarchically with `PPOConfig` as the root container:

**High-Level Configuration Hierarchy**

```mermaid
graph TB
    config_yaml["config.yaml<br/>(YAML File)"]
    PPOConfig["PPOConfig<br/>(Root Container)"]
    
    DataConfig["DataConfig<br/>Dataset & Processing"]
    AlgorithmConfig["AlgorithmConfig<br/>RL Algorithm Settings"]
    WorkerConfig["WorkerConfig<br/>Worker Roles"]
    TrainerConfig["TrainerConfig<br/>Training Loop"]
    
    ActorConfig["ActorConfig<br/>Policy Model"]
    RolloutConfig["RolloutConfig<br/>vLLM Generation"]
    CriticConfig["CriticConfig<br/>Value Model"]
    RefConfig["RefConfig<br/>Reference Model"]
    RewardConfig["RewardConfig<br/>Reward Function"]
    
    ModelConfig["ModelConfig"]
    OptimConfig["OptimConfig"]
    FSDPConfig["FSDPConfig"]
    OffloadConfig["OffloadConfig"]
    
    config_yaml --> PPOConfig
    PPOConfig --> DataConfig
    PPOConfig --> AlgorithmConfig
    PPOConfig --> WorkerConfig
    PPOConfig --> TrainerConfig
    
    WorkerConfig --> ActorConfig
    WorkerConfig --> RolloutConfig
    WorkerConfig --> CriticConfig
    WorkerConfig --> RefConfig
    WorkerConfig --> RewardConfig
    
    ActorConfig --> ModelConfig
    ActorConfig --> OptimConfig
    ActorConfig --> FSDPConfig
    ActorConfig --> OffloadConfig
    
    CriticConfig --> ModelConfig
    CriticConfig --> OptimConfig
    CriticConfig --> FSDPConfig
    CriticConfig --> OffloadConfig
    
    RefConfig --> FSDPConfig
    RefConfig --> OffloadConfig
```

Sources: [verl/trainer/config.py:149-169](), [verl/workers/config.py:1-50]()
</thinking>

The `PPOConfig` class in [verl/trainer/config.py:149-169]() serves as the root configuration container with four field attributes:
- `data`: `DataConfig` - Dataset paths, preprocessing, and batching
- `algorithm`: `AlgorithmConfig` - RL algorithm parameters (advantage estimation, KL control)
- `worker`: `WorkerConfig` - Worker role configurations (actor, critic, rollout, reference, reward)
- `trainer`: `TrainerConfig` - Training orchestration (epochs, checkpointing, logging)

## YAML Configuration Format

Configuration files use YAML syntax with nested dictionaries that map to the dataclass hierarchy. The top-level keys (`data`, `algorithm`, `worker`, `trainer`) correspond directly to fields in the `PPOConfig` class:

```yaml
data:
  train_files: hiyouga/math12k@train
  val_files: hiyouga/math12k@test
  prompt_key: problem
  max_prompt_length: 2048
  rollout_batch_size: 512

algorithm:
  adv_estimator: grpo
  kl_penalty: low_var_kl
  kl_coef: 1.0e-2
  online_filtering: false

worker:
  actor:
    global_batch_size: 128
    model:
      model_path: Qwen/Qwen2.5-7B-Instruct
      enable_gradient_checkpointing: true
    optim:
      lr: 1.0e-6
  rollout:
    n: 5
    temperature: 1.0
    tensor_parallel_size: 2
  reward:
    reward_function: ./examples/reward_function/math.py:compute_score

trainer:
  total_epochs: 15
  project_name: easy_r1
  experiment_name: qwen2_5_7b_math_grpo
  logger: ["file", "wandb"]
```

Sources: [examples/config.yaml:1-111]()

## Configuration Component Overview

The configuration system consists of four primary components. For detailed parameter documentation, see [Configuration Hierarchy](#4.1).

### DataConfig

The `DataConfig` class in [verl/trainer/config.py:36-63]() controls dataset loading, preprocessing, and batching:
- Dataset paths and keys for accessing fields
- Token length limits and batch sizes
- Multi-modal processing (images, videos)
- Prompt formatting templates

### AlgorithmConfig

The `AlgorithmConfig` class in [verl/trainer/config.py:66-95]() defines RL algorithm parameters:
- Advantage estimator type (`adv_estimator`: grpo, gae, remax, rloo, etc.)
- KL divergence control (`kl_penalty`, `kl_coef`, `kl_type`)
- Online filtering settings for DAPO-style group filtering

### WorkerConfig

The `WorkerConfig` class aggregates configurations for different worker roles:
- **ActorConfig**: Policy model training settings (batch sizes, optimizer, FSDP, LoRA)
- **CriticConfig**: Value model training settings (mirrors actor structure)
- **RolloutConfig**: vLLM generation parameters (sampling, tensor parallelism)
- **RefConfig**: Reference model settings for KL computation
- **RewardConfig**: Reward function specification

### TrainerConfig

The `TrainerConfig` class in [verl/trainer/config.py:98-146]() orchestrates the training loop:
- Training duration (`total_epochs`, `max_steps`)
- Checkpointing (`save_freq`, `save_limit`, `save_checkpoint_path`)
- Validation (`val_freq`, `val_before_train`)
- Logging (`logger`, `project_name`, `experiment_name`)
- Resource allocation (`nnodes`, `n_gpus_per_node`)

Sources: [verl/trainer/config.py:36-169](), [verl/workers/config.py:1-50]()

## Configuration Loading and Post-Initialization

The configuration system uses Python dataclasses with custom post-initialization logic to process and validate configurations:

**Configuration Loading Pipeline**

```mermaid
flowchart LR
    yaml_file["config.yaml<br/>(YAML file)"]
    parse["YAML Parser"]
    dict_repr["dict<br/>(nested dicts)"]
    init["Dataclass<br/>Initialization"]
    ppo_config["PPOConfig<br/>(instance)"]
    deep_post["deep_post_init()"]
    recursive["recursive_post_init()"]
    post_init_funcs["post_init()<br/>(per config)"]
    validated["Validated<br/>Config"]
    trainer["RayPPOTrainer"]
    
    yaml_file --> parse
    parse --> dict_repr
    dict_repr --> init
    init --> ppo_config
    ppo_config --> deep_post
    deep_post --> recursive
    recursive --> post_init_funcs
    post_init_funcs --> validated
    validated --> trainer
```

Sources: [verl/trainer/config.py:149-169](), [verl/trainer/config.py:26-32]()

### Post-Initialization Stages

The configuration undergoes multi-stage processing after dataclass instantiation:

1. **Dataclass Instantiation**: YAML dict converted to `PPOConfig` instance via dataclass constructors
2. **deep_post_init()**: Entry point that triggers `recursive_post_init()` on the config tree
3. **recursive_post_init()**: Traverses the dataclass tree, calling `post_init()` on each node
4. **Individual post_init()**: Each config class performs its specific initialization

The `recursive_post_init()` function in [verl/trainer/config.py:26-32]() traverses nested dataclasses:

```python
def recursive_post_init(dataclass_obj):
    if hasattr(dataclass_obj, "post_init"):
        dataclass_obj.post_init()
    
    for attr in fields(dataclass_obj):
        if is_dataclass(getattr(dataclass_obj, attr.name)):
            recursive_post_init(getattr(dataclass_obj, attr.name))
```

### Post-Initialization Operations

Each config class implements `post_init()` to perform specific operations:

| Config Class | Post-Init Operations |
|--------------|---------------------|
| `DataConfig` | Resolve relative paths (`image_dir`, `format_prompt`, `override_chat_template`) to absolute paths |
| `TrainerConfig` | Set default `save_checkpoint_path` if not specified; resolve `load_checkpoint_path` |
| `ModelConfig` | Set `tokenizer_path` to `model_path` if not specified; resolve model paths |
| `PPOConfig` | Propagate values across config sections (see Configuration Propagation below) |

Sources: [verl/trainer/config.py:59-62](), [verl/trainer/config.py:140-145](), [verl/trainer/config.py:155-162]()

## Configuration Propagation

The `PPOConfig.post_init()` method in [verl/trainer/config.py:155-162]() propagates values across configuration sections to ensure consistency:

**Configuration Value Propagation Flow**

```mermaid
graph LR
    subgraph "Data Section"
        max_prompt["data.max_prompt_length"]
        max_response["data.max_response_length"]
    end
    
    subgraph "Algorithm Section"
        disable_kl["algorithm.disable_kl"]
        use_kl_loss["algorithm.use_kl_loss"]
        kl_penalty["algorithm.kl_penalty"]
        kl_coef["algorithm.kl_coef"]
    end
    
    subgraph "Actor Model"
        trust_code["worker.actor.model.trust_remote_code"]
    end
    
    subgraph "Rollout Config"
        prompt_len["worker.rollout.prompt_length"]
        response_len["worker.rollout.response_length"]
        rollout_trust["worker.rollout.trust_remote_code"]
    end
    
    subgraph "Actor Config"
        actor_disable_kl["worker.actor.disable_kl"]
        actor_use_kl_loss["worker.actor.use_kl_loss"]
        actor_kl_penalty["worker.actor.kl_penalty"]
        actor_kl_coef["worker.actor.kl_coef"]
    end
    
    max_prompt -->|"copy"| prompt_len
    max_response -->|"copy"| response_len
    trust_code -->|"copy"| rollout_trust
    disable_kl -->|"copy"| actor_disable_kl
    use_kl_loss -->|"copy"| actor_use_kl_loss
    kl_penalty -->|"copy"| actor_kl_penalty
    kl_coef -->|"copy"| actor_kl_coef
```

Sources: [verl/trainer/config.py:155-162]()

The propagation logic ensures that:
- Rollout workers use the same length limits as specified in data config
- Actor workers receive algorithm-specific parameters (KL control settings)
- Trust settings are consistent between model loading and inference

This design allows users to specify parameters once in their logical section while ensuring they're available to all components that need them.

## Best Practices

When configuring EasyR1 for your training run, consider the following best practices:

1. **Memory Management**:
   - Balance between `enable_cpu_offload`, `offload_params`, and `offload_optimizer` based on available GPU and CPU memory
   - Use `padding_free: true` to optimize memory usage for variable-length sequences

2. **Batch Size Configuration**:
   - Set `global_batch_size` according to your total available GPUs
   - Adjust `micro_batch_size_per_device_for_update` and `micro_batch_size_per_device_for_experience` based on GPU memory limitations

3. **Resource Allocation**:
   - Configure `tensor_parallel_size` to balance between model parallelism and data parallelism
   - Adjust `ulysses_sequence_parallel_size` for very large models

4. **Algorithm Settings**:
   - Choose appropriate `adv_estimator` for your use case (e.g., "grpo", "reinforce++", "remax", "rloo")
   - Tune KL divergence parameters based on your training stability requirements

Sources: [examples/config.yaml:26-90]()

---

