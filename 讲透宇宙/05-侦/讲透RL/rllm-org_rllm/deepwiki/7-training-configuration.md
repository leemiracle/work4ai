<!-- source: DeepWiki mcp.deepwiki.com · repo rllm-org/rllm · page 7 Training Configuration · fetched 2026-11-13 -->

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [scripts/agent/webarena/run_webarena_stepwise.sh](scripts/agent/webarena/run_webarena_stepwise.sh)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

This page documents the training configuration system in rLLM, covering how training parameters are specified, organized, and propagated through the training pipeline. The configuration system uses Hydra and OmegaConf to manage hierarchical YAML configurations with CLI overrides and environment variable forwarding.

For detailed information about specific training scripts and their usage patterns, see [Training Scripts](#7.1). For configuration of the stepwise advantage feature, see [Stepwise Advantage](#7.3). For backend-specific setup and initialization, see [Training Backends](#3).

---

## Configuration Architecture Overview

The rLLM configuration system implements a three-tier hierarchy:

1. **Base YAML Configurations**: Default configuration files stored in the codebase
2. **CLI Overrides**: Runtime parameter modifications using Hydra syntax
3. **Environment Variables**: Infrastructure settings forwarded to Ray workers

This architecture provides flexibility to define sensible defaults while allowing per-experiment customization without modifying code.

### Configuration System Components

```mermaid
graph TB
    subgraph "Configuration Sources"
        YAMLBase["Base YAML Config<br/>agent_ppo_trainer.yaml<br/>tinker_rl_trainer.yaml"]
        CLIArgs["CLI Arguments<br/>Hydra dot notation<br/>data.train_batch_size=32"]
        EnvVars["Environment Variables<br/>VLLM_*, CUDA_*, NCCL_*"]
    end
    
    subgraph "Configuration Processing"
        Hydra["Hydra Framework<br/>initialize_config_module()<br/>compose()"]
        OmegaConf["OmegaConf Object<br/>Hierarchical config dict<br/>merge() operations"]
    end
    
    subgraph "Configuration Consumers"
        AgentTrainer["AgentTrainer.__init__()<br/>Accepts config object"]
        VerlBackend["VerlBackend<br/>get_ppo_ray_runtime_env()"]
        TinkerBackend["TinkerBackend<br/>Config parsing"]
    end
    
    subgraph "Runtime Environment"
        RayWorkers["Ray Worker Groups<br/>Actor, Critic, Rollout, Ref"]
        ForwardedEnv["Forwarded Environment<br/>FORWARD_PREFIXES<br/>_get_forwarded_env_vars()"]
    end
    
    YAMLBase --> Hydra
    CLIArgs --> Hydra
    Hydra --> OmegaConf
    
    OmegaConf --> AgentTrainer
    AgentTrainer --> VerlBackend
    AgentTrainer --> TinkerBackend
    
    EnvVars --> ForwardedEnv
    ForwardedEnv --> RayWorkers
    VerlBackend --> RayWorkers
```

**Configuration Flow from Sources to Runtime**

The configuration flows through several stages: Hydra loads base YAML and applies CLI overrides to create an OmegaConf object, which is passed to `AgentTrainer` and then to backend-specific trainers. Environment variables are handled separately through the Ray runtime environment system.

Sources: [rllm/trainer/verl/ray_runtime_env.py:1-78](), [examples/solver_judge/solver_judge_flow_colab.ipynb:488-635]()

---

## Configuration Sources and Hierarchy

### Base YAML Configurations

Base configuration files are stored in `rllm/trainer/config/` and define default values for all training parameters. The primary configuration file is `agent_ppo_trainer.yaml`, which serves as the foundation for most training runs.

Sources: [pyproject.toml:177]()

### CLI Overrides with Hydra

Training scripts accept CLI arguments using Hydra's dot notation syntax. This allows overriding any nested configuration field:

```bash
python3 -m rllm.trainer.verl.train_agent_ppo \
    data.train_batch_size=32 \
    actor_rollout_ref.model.path=Qwen/Qwen3-0.6B \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    algorithm.adv_estimator=grpo
```

The override syntax supports:
- **Simple values**: `data.train_batch_size=32`
- **Nested fields**: `actor_rollout_ref.actor.optim.lr=1e-6`
- **List fields**: `trainer.logger=['console','wandb']`
- **Boolean values**: `actor_rollout_ref.hybrid_engine=True`
- **Null values**: `trainer.default_hdfs_dir=null`

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:15-77](), [examples/geo3k/train_geo3k.sh:5-57]()

### Programmatic Configuration

Configuration can also be created and modified programmatically using OmegaConf:

```python
from hydra import compose, initialize_config_module
from omegaconf import OmegaConf

# Load base configuration
with initialize_config_module(version_base=None, config_module="rllm.trainer.config"):
    base_config = compose(config_name="agent_ppo_trainer")

# Create overrides
overrides = OmegaConf.create({
    "data": {
        "train_batch_size": 32,
        "max_prompt_length": 1024,
    },
    "actor_rollout_ref": {
        "model": {"path": "Qwen/Qwen3-0.6B"},
    }
})

# Merge configurations
final_config = OmegaConf.merge(base_config, overrides)
```

Sources: [examples/solver_judge/solver_judge_flow_colab.ipynb:514-616]()

---

## Main Configuration Sections

### Configuration Section Structure

```mermaid
graph TB
    subgraph "Top-Level Config"
        Config["OmegaConf Config Object"]
    end
    
    subgraph "Data Section"
        DataConfig["data.*"]
        DataFields["train_files: str<br/>val_files: str<br/>train_batch_size: int<br/>val_batch_size: int<br/>max_prompt_length: int<br/>max_response_length: int<br/>dataloader_num_workers: int"]
    end
    
    subgraph "Model Section"
        ModelConfig["actor_rollout_ref.*"]
        ModelSubsections["model.*<br/>actor.*<br/>rollout.*<br/>ref.*<br/>critic.*<br/>hybrid_engine: bool"]
    end
    
    subgraph "Algorithm Section"
        AlgoConfig["algorithm.*"]
        AlgoFields["adv_estimator: str<br/>kl_ctrl.kl_coef: float<br/>mask_truncated_samples: bool<br/>clip_advantages: bool"]
    end
    
    subgraph "Trainer Section"
        TrainerConfig["trainer.*"]
        TrainerFields["total_epochs: int<br/>n_gpus_per_node: int<br/>nnodes: int<br/>logger: list<br/>project_name: str<br/>experiment_name: str<br/>test_freq: int<br/>save_freq: int"]
    end
    
    subgraph "RLLM-Specific Section"
        RLLMConfig["rllm.*"]
        RLLMSubsections["workflow.*<br/>stepwise_advantage.*<br/>rejection_sample.*<br/>compact_filtering.*"]
    end
    
    Config --> DataConfig
    Config --> ModelConfig
    Config --> AlgoConfig
    Config --> TrainerConfig
    Config --> RLLMConfig
    
    DataConfig --> DataFields
    ModelConfig --> ModelSubsections
    AlgoConfig --> AlgoFields
    TrainerConfig --> TrainerFields
    RLLMConfig --> RLLMSubsections
```

**Configuration Section Hierarchy**

The configuration is organized into five main sections, each controlling different aspects of training.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:1-77](), [examples/geo3k/train_geo3k.sh:1-57]()

### Data Configuration Section

The `data` section controls dataset loading and batching parameters:

| Field | Type | Description |
|-------|------|-------------|
| `train_files` | `str` | Path to training data parquet file |
| `val_files` | `str` | Path to validation data parquet file |
| `train_batch_size` | `int` | Number of tasks per training batch |
| `val_batch_size` | `int` | Number of tasks per validation batch |
| `max_prompt_length` | `int` | Maximum number of tokens in prompt |
| `max_response_length` | `int` | Maximum number of tokens in response |
| `dataloader_num_workers` | `int` | Number of worker processes for data loading |

Example configuration:

```yaml
data:
  train_files: data/rllm-webarena/train.parquet
  val_files: data/rllm-webarena/test.parquet
  train_batch_size: 4
  val_batch_size: 8
  max_prompt_length: 20480
  max_response_length: 10000
  dataloader_num_workers: 0
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:17-23](), [examples/solver_judge/solver_judge_flow_colab.ipynb:519-524]()

### Actor-Rollout-Reference Configuration Section

The `actor_rollout_ref` section is the largest configuration section, containing four major subsections: `model`, `actor`, `rollout`, and `ref`. This section configures the model architecture, training strategy, inference engine, and reference policy.

#### Model Subsection

| Field | Type | Description |
|-------|------|-------------|
| `path` | `str` | HuggingFace model identifier or local path |
| `enable_gradient_checkpointing` | `bool` | Enable gradient checkpointing to save memory |
| `lora_rank` | `int` | LoRA rank (0 disables LoRA) |
| `lora_alpha` | `int` | LoRA alpha parameter |
| `use_remove_padding` | `bool` | Remove padding tokens during training |

#### Actor Subsection

Controls the policy network being trained:

| Field | Type | Description |
|-------|------|-------------|
| `optim.lr` | `float` | Learning rate for actor optimizer |
| `loss_agg_mode` | `str` | Loss aggregation mode (e.g., `"seq-mean-token-sum-norm"`) |
| `ppo_mini_batch_size` | `int` | Mini-batch size for PPO updates |
| `use_dynamic_bsz` | `bool` | Dynamically adjust batch size based on token count |
| `ppo_max_token_len_per_gpu` | `int` | Maximum tokens per GPU for PPO updates |
| `use_kl_loss` | `bool` | Include KL divergence loss in actor objective |
| `kl_loss_coef` | `float` | Coefficient for KL loss term |
| `kl_loss_type` | `str` | Type of KL loss (e.g., `"low_var_kl"`) |
| `entropy_coeff` | `float` | Entropy bonus coefficient |
| `clip_ratio_low` | `float` | Lower bound for PPO clipping |
| `clip_ratio_high` | `float` | Upper bound for PPO clipping |
| `ulysses_sequence_parallel_size` | `int` | Sequence parallelism degree |
| `fsdp_config.param_offload` | `bool` | Offload parameters to CPU |
| `fsdp_config.optimizer_offload` | `bool` | Offload optimizer states to CPU |

#### Rollout Subsection

Configures the inference engine for trajectory generation:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Rollout engine type (`"vllm"` or `"sglang"`) |
| `mode` | `str` | Execution mode (`"sync"` or `"async"`) |
| `tensor_model_parallel_size` | `int` | Tensor parallelism degree |
| `enforce_eager` | `bool` | Disable CUDA graphs for debugging |
| `temperature` | `float` | Sampling temperature |
| `gpu_memory_utilization` | `float` | Fraction of GPU memory to use (0.0-1.0) |
| `n` | `int` | Number of samples per prompt |
| `val_kwargs` | `dict` | Override parameters for validation |

#### Reference Subsection

Configures the reference policy used for KL penalty computation:

| Field | Type | Description |
|-------|------|-------------|
| `fsdp_config.param_offload` | `bool` | Offload reference model parameters to CPU |
| `log_prob_micro_batch_size_per_gpu` | `int` | Micro-batch size for log-probability computation |

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:24-53](), [examples/geo3k/train_geo3k.sh:11-40](), [examples/solver_judge/solver_judge_flow_colab.ipynb:525-571]()

### Algorithm Configuration Section

The `algorithm` section specifies RL algorithm parameters:

| Field | Type | Description |
|-------|------|-------------|
| `adv_estimator` | `str` | Advantage estimation method (`"grpo"`, `"loop"`, `"gae"`) |
| `kl_ctrl.kl_coef` | `float` | KL penalty coefficient |
| `mask_truncated_samples` | `bool` | Mask samples that exceeded maximum length |
| `clip_advantages` | `bool` | Clip advantage values to reduce variance |

Example configuration:

```yaml
algorithm:
  adv_estimator: grpo
  kl_ctrl:
    kl_coef: 0.001
  mask_truncated_samples: false
  clip_advantages: false
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:16](), [scripts/agent/webarena/run_webarena_stepwise.sh:55-57](), [examples/geo3k/train_geo3k.sh:6]()

### Trainer Configuration Section

The `trainer` section controls training loop parameters and logging:

| Field | Type | Description |
|-------|------|-------------|
| `total_epochs` | `int` | Number of training epochs |
| `n_gpus_per_node` | `int` | GPUs per node for distributed training |
| `nnodes` | `int` | Number of nodes for distributed training |
| `critic_warmup` | `int` | Warmup steps for critic before actor training |
| `logger` | `list[str]` | List of loggers (`"console"`, `"wandb"`, `"tensorboard"`) |
| `project_name` | `str` | Project name for experiment tracking |
| `experiment_name` | `str` | Experiment name for this run |
| `val_before_train` | `bool` | Run validation before training starts |
| `test_freq` | `int` | Run validation every N epochs |
| `save_freq` | `int` | Save checkpoint every N steps |
| `default_hdfs_dir` | `str` | HDFS directory for checkpoints (use `null` for local) |

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:58-68](), [examples/geo3k/train_geo3k.sh:44-53](), [examples/solver_judge/solver_judge_flow_colab.ipynb:598-610]()

### RLLM-Specific Configuration Section

The `rllm` section contains rLLM-specific features:

#### Workflow Subsection

| Field | Type | Description |
|-------|------|-------------|
| `workflow.use_workflow` | `bool` | Use workflow engine instead of agent-environment loop |
| `workflow.n_parallel_tasks` | `int` | Number of parallel workflow executions |
| `workflow.retry_limit` | `int` | Maximum retries for failed workflow executions |

#### Stepwise Advantage Subsection

| Field | Type | Description |
|-------|------|-------------|
| `stepwise_advantage.enable` | `bool` | Enable stepwise advantage computation |
| `stepwise_advantage.mode` | `str` | Mode (`"broadcast"` or `"per_step"`) |

For detailed documentation on stepwise advantage, see [Stepwise Advantage](#7.3).

#### Rejection Sampling Subsection

| Field | Type | Description |
|-------|------|-------------|
| `rejection_sample.enable` | `bool` | Enable rejection sampling |
| `rejection_sample.multiplier` | `float` | Oversampling multiplier |

For detailed documentation on rejection sampling, see [Rejection Sampling and Filtering](#8.2).

#### Compact Filtering Subsection

| Field | Type | Description |
|-------|------|-------------|
| `compact_filtering.enable` | `bool` | Enable compact filtering |
| `compact_filtering.mask_max_prompt_length_exceeded` | `bool` | Mask prompts exceeding max length |
| `compact_filtering.mask_max_response_length_exceeded` | `bool` | Mask responses exceeding max length |
| `compact_filtering.mask_max_turns_exceeded` | `bool` | Mask episodes exceeding max turns |
| `compact_filtering.mask_timeout` | `bool` | Mask episodes that timed out |

Sources: [examples/solver_judge/solver_judge_flow_colab.ipynb:576-597]()

### Agent and Environment Configuration Sections

Additional configuration sections control agent and environment initialization:

```yaml
env:
  name: browsergym_cloud
  env_args:
    subtask: webarena
    url: "ws://18.234.63.23:9999/send_and_wait"

agent:
  name: webarenaagent
  max_steps: 3
  async_engine: false
  use_stepwise_advantage: true
  stepwise_advantage_mode: "broadcast"
  engine_args:
    disable_thinking: false
```

These sections are passed directly to agent and environment constructors.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:68-76](), [examples/geo3k/train_geo3k.sh:54-56]()

---

## Environment Variable Management

### Ray Runtime Environment System

When using the VERL backend with Ray, environment variables are forwarded to Ray worker processes through the `get_ppo_ray_runtime_env()` function. This system ensures that infrastructure settings (CUDA, NCCL, vLLM) are available in all worker processes.

```mermaid
graph TB
    subgraph "Environment Variable Sources"
        HostEnv["Host Environment<br/>os.environ"]
        RLLMExclude["RLLM_EXCLUDE<br/>Exclusion patterns"]
    end
    
    subgraph "Forwarding System"
        ForwardPrefixes["FORWARD_PREFIXES<br/>List of prefix patterns"]
        GetForwarded["_get_forwarded_env_vars()<br/>Filter and collect"]
        DefaultEnv["PPO_RAY_RUNTIME_ENV<br/>Default env vars"]
        MergeEnv["get_ppo_ray_runtime_env()<br/>Merge defaults + forwarded"]
    end
    
    subgraph "Ray Runtime"
        RayInit["ray.init()<br/>runtime_env parameter"]
        WorkerProcesses["Ray Worker Groups<br/>Actor, Critic, Rollout"]
    end
    
    subgraph "Exclusion Logic"
        CheckExclude["Check RLLM_EXCLUDE"]
        PrefixMatch["Prefix exclusion<br/>VLLM*, CUDA*"]
        NameMatch["Name exclusion<br/>NCCL_IB_DISABLE"]
    end
    
    HostEnv --> GetForwarded
    RLLMExclude --> CheckExclude
    ForwardPrefixes --> GetForwarded
    CheckExclude --> PrefixMatch
    CheckExclude --> NameMatch
    PrefixMatch --> GetForwarded
    NameMatch --> GetForwarded
    
    GetForwarded --> MergeEnv
    DefaultEnv --> MergeEnv
    MergeEnv --> RayInit
    RayInit --> WorkerProcesses
```

**Environment Variable Forwarding System**

Environment variables matching defined prefixes are automatically forwarded to Ray workers, with support for selective exclusion through `RLLM_EXCLUDE`.

Sources: [rllm/trainer/verl/ray_runtime_env.py:1-78]()

### Default Environment Variables

The `PPO_RAY_RUNTIME_ENV` dictionary defines default environment variables set in all Ray workers:

| Variable | Value | Purpose |
|----------|-------|---------|
| `TOKENIZERS_PARALLELISM` | `"true"` | Enable parallel tokenization |
| `NCCL_DEBUG` | `"WARN"` | Set NCCL logging level |
| `VLLM_LOGGING_LEVEL` | `"WARN"` | Set vLLM logging level |
| `VLLM_ALLOW_RUNTIME_LORA_UPDATING` | `"true"` | Enable runtime LoRA updates |
| `CUDA_DEVICE_MAX_CONNECTIONS` | `"1"` | Limit CUDA device connections |
| `VLLM_USE_V1` | `"1"` | Use vLLM v1 API |
| `NCCL_CUMEM_ENABLE` | `"0"` | Disable NCCL CUDA memory management |

Sources: [rllm/trainer/verl/ray_runtime_env.py:3-16]()

### Forwarded Environment Variable Prefixes

The `FORWARD_PREFIXES` list defines which environment variable prefixes are automatically forwarded from the host to Ray workers:

```python
FORWARD_PREFIXES = [
    "VLLM_",
    "SGL_",
    "SGLANG_",
    "HF_",
    "TOKENIZERS_",
    "DATASETS_",
    "TORCH_",
    "PYTORCH_",
    "DEEPSPEED_",
    "MEGATRON_",
    "NCCL_",
    "CUDA_",
    "CUBLAS_",
    "CUDNN_",
    "NV_",
    "NVIDIA_",
]
```

Any environment variable in the host environment that starts with one of these prefixes will be automatically available in Ray worker processes.

Sources: [rllm/trainer/verl/ray_runtime_env.py:20-37]()

### Selective Environment Variable Exclusion

The `RLLM_EXCLUDE` environment variable allows selective exclusion of environment variables from forwarding:

**Exclude specific variable names:**
```bash
export RLLM_EXCLUDE="VLLM_DEBUG,CUDA_VISIBLE_DEVICES,NCCL_IB_DISABLE"
```

**Exclude all variables with a prefix (wildcard pattern):**
```bash
export RLLM_EXCLUDE="VLLM*,CUDA*"
```

**Combine prefix and name exclusions:**
```bash
export RLLM_EXCLUDE="VLLM*,CUDA*,NCCL_IB_DISABLE"
```

The exclusion logic is implemented in `_get_forwarded_env_vars()`:
- Wildcard patterns (`VLLM*`) remove entire prefixes from `FORWARD_PREFIXES`
- Specific names (`NCCL_IB_DISABLE`) are checked individually
- Space handling: `"VAR1, VAR2"` may not work correctly due to leading spaces

Sources: [rllm/trainer/verl/ray_runtime_env.py:40-68](), [tests/trainer/verl/test_ray_runtime_env.py:74-206]()

### Common Environment Variable Settings

Training scripts often set environment variables before launching training:

```bash
# vLLM configuration
export VLLM_ATTENTION_BACKEND=FLASH_ATTN
export VLLM_USE_V1=1
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1
export VLLM_ENGINE_ITERATION_TIMEOUT_S=100000000000

# CUDA configuration
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:False"
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7

# Optional: Disable peer-to-peer communication
# export NCCL_P2P_DISABLE=1
```

These variables control inference engine behavior, memory management, and hardware utilization.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:3-11](), [examples/geo3k/train_geo3k.sh:3]()

---

## Configuration Usage Patterns

### Backend Selection via Configuration

While configuration does not directly specify the training backend (this is determined by which entry point is used), backend-specific configuration fields exist:

**VERL Backend Entry Point:**
```bash
python3 -m rllm.trainer.verl.train_agent_ppo \
    data.train_batch_size=32 \
    actor_rollout_ref.rollout.name=vllm
```

**Tinker Backend Entry Point:**
```bash
python3 -m rllm.trainer.tinker.train_agent \
    data.train_batch_size=32
```

**AgentTrainer API:**
```python
from rllm.trainer.agent_trainer import AgentTrainer

trainer = AgentTrainer(
    workflow_class=MyWorkflow,
    config=config,
    train_dataset=train_data,
    backend="verl"  # or "tinker" or "fireworks"
)
```

For detailed backend comparison, see [Backend Comparison and Selection](#3.4).

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:15](), [examples/solver_judge/solver_judge_flow_colab.ipynb:623-632]()

### Single-GPU vs Multi-GPU Configuration

Configuration parameters often need adjustment based on hardware availability:

**Single-GPU Configuration:**
```yaml
actor_rollout_ref:
  actor:
    fsdp_config:
      param_offload: true        # Offload to CPU due to limited memory
      optimizer_offload: true
  rollout:
    gpu_memory_utilization: 0.5  # Leave memory for actor
  ref:
    fsdp_config:
      param_offload: true

trainer:
  n_gpus_per_node: 1
  nnodes: 1
```

**Multi-GPU Configuration:**
```yaml
actor_rollout_ref:
  actor:
    fsdp_config:
      param_offload: false       # Keep parameters on GPU
      optimizer_offload: false
  rollout:
    gpu_memory_utilization: 0.8  # Can use more memory
  ref:
    fsdp_config:
      param_offload: false

trainer:
  n_gpus_per_node: 8
  nnodes: 1
```

Sources: [examples/solver_judge/solver_judge_flow_colab.ipynb:546-549](), [examples/solver_judge/solver_judge_flow_colab.ipynb:567-569]()

### Validation Configuration

Validation can use different sampling parameters than training:

```yaml
actor_rollout_ref:
  rollout:
    # Training sampling
    n: 4                          # Sample 4 responses per prompt
    temperature: 0.7
    
    # Validation sampling
    val_kwargs:
      n: 1                        # Sample 1 response per prompt
      temperature: 0.7
      top_p: 0.8
      top_k: 20
```

This allows training with diverse exploration (higher `n`) while validating with more conservative sampling.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:46-50](), [examples/solver_judge/solver_judge_flow_colab.ipynb:559-563]()

### Logging Configuration

Multiple logging backends can be enabled simultaneously:

```yaml
trainer:
  logger: ["console", "wandb"]     # or ["console", "tensorboard"]
  project_name: "rllm-agent"
  experiment_name: "webarena-stepwise"
```

To use Weights & Biases, set the `WANDB_API_KEY` environment variable:
```bash
export WANDB_API_KEY="your_api_key"
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:59-61](), [examples/solver_judge/solver_judge_flow_colab.ipynb:491](), [examples/solver_judge/solver_judge_flow_colab.ipynb:605]()

---

## Configuration Best Practices

### Memory Management Configuration

For training on limited GPU memory:

1. **Enable gradient checkpointing**: `actor_rollout_ref.model.enable_gradient_checkpointing=True`
2. **Enable parameter offloading**: `actor_rollout_ref.actor.fsdp_config.param_offload=True`
3. **Enable optimizer offloading**: `actor_rollout_ref.actor.fsdp_config.optimizer_offload=True`
4. **Lower GPU memory utilization**: `actor_rollout_ref.rollout.gpu_memory_utilization=0.5`
5. **Use dynamic batch sizing**: `actor_rollout_ref.actor.use_dynamic_bsz=True`
6. **Set maximum tokens per GPU**: `actor_rollout_ref.actor.ppo_max_token_len_per_gpu=32768`

Sources: [examples/solver_judge/solver_judge_flow_colab.ipynb:528](), [examples/solver_judge/solver_judge_flow_colab.ipynb:537](), [examples/solver_judge/solver_judge_flow_colab.ipynb:546-549]()

### Development vs Production Configuration

**Development configuration** (fast iteration, debugging):
```yaml
data:
  train_batch_size: 1
  val_batch_size: 2

actor_rollout_ref:
  rollout:
    enforce_eager: true          # Disable CUDA graphs for debugging
    mode: "sync"                 # Synchronous mode for easier debugging

trainer:
  val_before_train: true         # Validate before training
  test_freq: 1                   # Validate every epoch
  logger: ["console"]            # Console-only logging
```

**Production configuration** (optimized training):
```yaml
data:
  train_batch_size: 64
  val_batch_size: 512

actor_rollout_ref:
  rollout:
    enforce_eager: false         # Enable CUDA graphs for speed
    mode: "async"                # Async mode for throughput

trainer:
  val_before_train: false        # Skip initial validation
  test_freq: 10                  # Validate every 10 epochs
  logger: ["console", "wandb"]   # Full logging
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:19-20](), [scripts/agent/webarena/run_webarena_stepwise.sh:41-43](), [scripts/agent/webarena/run_webarena_stepwise.sh:62]()

### Algorithm Configuration Guidelines

**For stable training** (conservative updates):
```yaml
algorithm:
  adv_estimator: grpo             # GRPO is more stable than REINFORCE
  kl_ctrl:
    kl_coef: 0.01                 # Higher KL penalty

actor_rollout_ref:
  actor:
    clip_ratio_low: 0.2           # Narrower clip range
    clip_ratio_high: 0.28
    use_kl_loss: true             # Enable KL loss
    kl_loss_coef: 0.001
```

**For faster convergence** (aggressive updates):
```yaml
algorithm:
  adv_estimator: loop             # Loop advantage can be less stable but faster
  kl_ctrl:
    kl_coef: 0.001                # Lower KL penalty

actor_rollout_ref:
  actor:
    clip_ratio_high: 0.4          # Wider clip range
    use_kl_loss: false            # Disable KL loss
```

For details on advantage estimation methods, see [Stepwise Advantage](#7.3).

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:16](), [scripts/agent/webarena/run_webarena_stepwise.sh:31-34](), [scripts/agent/webarena/run_webarena_stepwise.sh:55]()

---

