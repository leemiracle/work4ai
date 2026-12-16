<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 7 Configuration · fetched 2026-11-13 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-configuration/configuration.md](docs/02-configuration/configuration.md)
- [docs/09-environment-integrations/nethack.md](docs/09-environment-integrations/nethack.md)
- [docs/10-huggingface/huggingface.md](docs/10-huggingface/huggingface.md)
- [docs/11-release-notes/release-notes.md](docs/11-release-notes/release-notes.md)
- [sample_factory/cfg/cfg.py](sample_factory/cfg/cfg.py)
- [sample_factory/enjoy.py](sample_factory/enjoy.py)
- [sample_factory/huggingface/huggingface_utils.py](sample_factory/huggingface/huggingface_utils.py)
- [sample_factory/huggingface/push_to_hub.py](sample_factory/huggingface/push_to_hub.py)
- [sample_factory/utils/gpu_utils.py](sample_factory/utils/gpu_utils.py)
- [sample_factory/utils/utils.py](sample_factory/utils/utils.py)
- [sf_examples/nethack/models/chaotic_dwarf.py](sf_examples/nethack/models/chaotic_dwarf.py)
- [sf_examples/nethack/nethack_env.py](sf_examples/nethack/nethack_env.py)
- [sf_examples/nethack/train_nethack.py](sf_examples/nethack/train_nethack.py)
- [sf_examples/nethack/utils/task_rewards.py](sf_examples/nethack/utils/task_rewards.py)
- [sf_examples/nethack/utils/wrappers/__init__.py](sf_examples/nethack/utils/wrappers/__init__.py)

</details>



Sample Factory's configuration system provides a comprehensive framework for defining, parsing, and managing experiment parameters through command line arguments. This system supports hierarchical parameter organization, environment-specific extensions, and persistent configuration storage for experiment reproducibility and resumption.

For information about training parameters and their effects, see [Training Parameters](#7.2). For details about the argument parsing implementation, see [Configuration System](#7.1).

## Configuration Architecture

Sample Factory organizes configuration parameters into logical groups, each handled by dedicated functions that extend the argument parser with specific parameter sets.

```mermaid
graph TB
    subgraph "Parameter Definition Layer"
        BASIC["add_basic_cli_args()"]
        RL["add_rl_args()"]
        MODEL["add_model_args()"]
        ENV["add_default_env_args()"]
        EVAL["add_eval_args()"]
        WANDB["add_wandb_args()"]
        PBT["add_pbt_args()"]
    end
    
    subgraph "Environment Extensions"
        NETHACK["add_extra_params_nethack_env()"]
        CUSTOM["Environment-specific params"]
    end
    
    subgraph "Parsing & Validation"
        PARSER["ArgumentParser"]
        PARSE_SF["parse_sf_args()"]
        PARSE_FULL["parse_full_cfg()"]
    end
    
    subgraph "Configuration Objects"
        PARTIAL["partial_cfg"]
        FINAL["final_cfg (Config)"]
        JSON["config.json"]
    end
    
    BASIC --> PARSER
    RL --> PARSER
    MODEL --> PARSER
    ENV --> PARSER
    EVAL --> PARSER
    WANDB --> PARSER
    PBT --> PARSER
    
    NETHACK --> PARSER
    CUSTOM --> PARSER
    
    PARSER --> PARSE_SF
    PARSE_SF --> PARTIAL
    PARTIAL --> PARSE_FULL
    PARSE_FULL --> FINAL
    FINAL --> JSON
```

Sources: [sample_factory/cfg/cfg.py:9-755](), [sf_examples/nethack/train_nethack.py:39-46]()

## Parameter Categories

The configuration system groups parameters into well-defined categories, each serving specific aspects of the training and evaluation pipeline.

| Category | Function | Purpose | Key Parameters |
|----------|----------|---------|----------------|
| **Basic CLI** | `add_basic_cli_args` | Core experiment settings | `--algo`, `--env`, `--experiment`, `--train_dir` |
| **RL Training** | `add_rl_args` | Reinforcement learning parameters | `--num_workers`, `--batch_size`, `--rollout`, `--gamma` |
| **Model Architecture** | `add_model_args` | Neural network configuration | `--encoder_mlp_layers`, `--use_rnn`, `--rnn_size` |
| **Environment** | `add_default_env_args` | Environment interaction settings | `--env_frameskip`, `--env_framestack`, `--pixel_format` |
| **Evaluation** | `add_eval_args` | Testing and visualization | `--fps`, `--save_video`, `--max_num_episodes` |
| **Monitoring** | `add_wandb_args` | Experiment tracking | `--with_wandb`, `--wandb_project`, `--wandb_tags` |
| **PBT** | `add_pbt_args` | Population-based training | `--with_pbt`, `--pbt_period_env_steps` |

Sources: [sample_factory/cfg/cfg.py:9-42](), [sample_factory/cfg/cfg.py:43-491](), [sample_factory/cfg/cfg.py:493-596]()

## Configuration Lifecycle

The configuration system follows a structured lifecycle from command line parsing to persistent storage and loading for experiment resumption.

```mermaid
graph TD
    subgraph "1. Definition Phase"
        DEF_BASIC["Basic Parameters<br/>add_basic_cli_args()"]
        DEF_RL["RL Parameters<br/>add_rl_args()"]
        DEF_MODEL["Model Parameters<br/>add_model_args()"]
        DEF_ENV["Environment Parameters<br/>Environment-specific functions"]
    end
    
    subgraph "2. Parsing Phase"
        CMD["Command Line Args<br/>argv"]
        PARSE["parse_sf_args()<br/>parse_full_cfg()"]
        VALIDATE["Parameter Validation<br/>Override Defaults"]
    end
    
    subgraph "3. Storage Phase"
        CONFIG_OBJ["Config Object<br/>(AttrDict/Namespace)"]
        JSON_FILE["config.json<br/>Experiment Directory"]
        CHECKPOINT["Checkpoint Metadata"]
    end
    
    subgraph "4. Loading Phase"
        RESUME["Experiment Resume<br/>load_from_checkpoint()"]
        ENJOY["Evaluation Scripts<br/>enjoy.py"]
        OVERRIDE["CLI Override<br/>Merged Configuration"]
    end
    
    DEF_BASIC --> PARSE
    DEF_RL --> PARSE
    DEF_MODEL --> PARSE
    DEF_ENV --> PARSE
    
    CMD --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> CONFIG_OBJ
    
    CONFIG_OBJ --> JSON_FILE
    CONFIG_OBJ --> CHECKPOINT
    
    JSON_FILE --> RESUME
    JSON_FILE --> ENJOY
    CHECKPOINT --> RESUME
    
    RESUME --> OVERRIDE
    ENJOY --> OVERRIDE
```

Sources: [sample_factory/cfg/arguments.py](), [sample_factory/enjoy.py:106](), [sample_factory/utils/utils.py:419-425]()

## Environment-Specific Configuration

Sample Factory allows environments to extend the base configuration with custom parameters through dedicated parameter definition functions.

```mermaid
graph LR
    subgraph "NetHack Example"
        NETHACK_TRAIN["train_nethack.py"]
        NETHACK_PARAMS["nethack_params.py"]
        NETHACK_ARGS["add_extra_params_nethack_env()<br/>add_extra_params_model()<br/>add_extra_params_general()"]
    end
    
    subgraph "Core Configuration"
        BASE_PARSER["ArgumentParser<br/>Base Parameters"]
        PARSE_SF["parse_sf_args()"]
        PARSE_FULL["parse_full_cfg()"]
    end
    
    subgraph "Environment Parameters"
        ENV_SPECIFIC["--character<br/>--penalty_step<br/>--crop_dim<br/>--use_tty_only"]
        MODEL_SPECIFIC["--model<br/>ChaoticDwarvenGPT5"]
        OVERRIDES["nethack_override_defaults()"]
    end
    
    NETHACK_TRAIN --> PARSE_SF
    PARSE_SF --> BASE_PARSER
    NETHACK_PARAMS --> NETHACK_ARGS
    NETHACK_ARGS --> BASE_PARSER
    BASE_PARSER --> ENV_SPECIFIC
    BASE_PARSER --> MODEL_SPECIFIC
    BASE_PARSER --> OVERRIDES
    OVERRIDES --> PARSE_FULL
```

Sources: [sf_examples/nethack/train_nethack.py:39-46](), [sf_examples/nethack/nethack_params.py]()

## Configuration Loading and Checkpoints

Sample Factory provides robust configuration loading mechanisms for experiment resumption and evaluation, with automatic parameter merging and validation.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["Command Line Arguments"]
        CHECKPOINT_CFG["Checkpoint Config"]
        JSON_CFG["config.json File"]
        DEFAULTS["Default Values"]
    end
    
    subgraph "Loading Functions"
        LOAD_CHECKPOINT["load_from_checkpoint()"]
        LOAD_JSON["JSON.load()"]
        MERGE["Parameter Merging"]
    end
    
    subgraph "Resolution Order"
        ORDER1["1. CLI Arguments (Highest Priority)"]
        ORDER2["2. Checkpoint/JSON Config"]
        ORDER3["3. Default Values (Lowest Priority)"]
    end
    
    subgraph "Output"
        FINAL_CFG["Final Configuration"]
        OVERRIDE_WARN["Override Warnings"]
    end
    
    CLI --> MERGE
    CHECKPOINT_CFG --> LOAD_CHECKPOINT
    JSON_CFG --> LOAD_JSON
    LOAD_CHECKPOINT --> MERGE
    LOAD_JSON --> MERGE
    DEFAULTS --> MERGE
    
    MERGE --> ORDER1
    ORDER1 --> ORDER2
    ORDER2 --> ORDER3
    ORDER3 --> FINAL_CFG
    
    MERGE --> OVERRIDE_WARN
```

Sources: [sample_factory/cfg/arguments.py](), [sample_factory/enjoy.py:106]()

## Key Configuration Files

The configuration system relies on several key files that define parameters, handle parsing, and manage configuration persistence.

| File | Purpose | Key Functions/Classes |
|------|---------|----------------------|
| `sample_factory/cfg/cfg.py` | Core parameter definitions | `add_basic_cli_args()`, `add_rl_args()`, `add_model_args()` |
| `sample_factory/cfg/arguments.py` | Argument parsing logic | `parse_sf_args()`, `parse_full_cfg()`, `load_from_checkpoint()` |
| `sample_factory/utils/utils.py` | Configuration utilities | `cfg_file()`, `experiment_dir()`, `str2bool()` |
| `sf_examples/*/train_*.py` | Environment training scripts | `parse_*_args()`, parameter registration |
| `config.json` | Persisted experiment configuration | All resolved parameter values |

Sources: [sample_factory/cfg/cfg.py:1-810](), [sample_factory/utils/utils.py:419-425]()

## Configuration Usage Patterns

### Training Script Configuration

Training scripts follow a standard pattern for configuration setup:

```python
# From sf_examples/nethack/train_nethack.py
def parse_nethack_args(argv=None, evaluation=False):
    parser, partial_cfg = parse_sf_args(argv=argv, evaluation=evaluation)
    add_extra_params_nethack_env(parser)  # Environment-specific params
    add_extra_params_model(parser)        # Model-specific params 
    add_extra_params_general(parser)      # Additional params
    nethack_override_defaults(partial_cfg.env, parser)  # Override defaults
    final_cfg = parse_full_cfg(parser, argv)
    return final_cfg
```

### Evaluation Script Configuration

Evaluation scripts reuse training configuration with additional evaluation parameters:

```python
# From sample_factory/enjoy.py
def enjoy(cfg: Config) -> Tuple[StatusCode, float]:
    cfg = load_from_checkpoint(cfg)  # Load saved configuration
    # Override specific parameters for evaluation
    cfg.num_envs = 1
    render_mode = "human" if not cfg.no_render else None
    # ... rest of evaluation logic
```

Sources: [sf_examples/nethack/train_nethack.py:39-46](), [sample_factory/enjoy.py:103-124]()

## Configuration Parameter Categories

### Critical Training Parameters

| Parameter | Default | Purpose | Impact |
|-----------|---------|---------|---------|
| `--num_workers` | `cpu_count()` | Parallel environment workers | Throughput, resource usage |
| `--num_envs_per_worker` | `2` | Environments per worker process | Memory, policy lag |
| `--batch_size` | `1024` | SGD minibatch size | Training stability, convergence |
| `--rollout` | `32` | Trajectory length per worker | Bias-variance tradeoff |
| `--learning_rate` | `1e-4` | Optimizer learning rate | Convergence speed, stability |

### Environment Configuration

| Parameter | Default | Purpose | Usage |
|-----------|---------|---------|-------|
| `--env_frameskip` | `1` | Action repeat count | Performance optimization |
| `--env_framestack` | `1` | Frame history length | Temporal information |
| `--pixel_format` | `"CHW"` | Image dimension order | PyTorch/TensorFlow compatibility |

Sources: [sample_factory/cfg/cfg.py:114-171](), [sample_factory/cfg/cfg.py:615-644]()

---

