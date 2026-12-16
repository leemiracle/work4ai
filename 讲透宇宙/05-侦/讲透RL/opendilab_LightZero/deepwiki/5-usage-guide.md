<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/LightZero · page 5 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/index_zh.rst](docs/source/index_zh.rst)
- [docs/source/tutorials/config/config.md](docs/source/tutorials/config/config.md)
- [docs/source/tutorials/config/config_zh.md](docs/source/tutorials/config/config_zh.md)
- [docs/source/tutorials/logs/logs.md](docs/source/tutorials/logs/logs.md)
- [docs/source/tutorials/logs/logs_zh.md](docs/source/tutorials/logs/logs_zh.md)
- [lzero/config/meta.py](lzero/config/meta.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)

</details>



## Purpose and Scope

This guide explains how to use LightZero for training MCTS+RL algorithms. It covers the complete workflow from configuration setup through training execution to monitoring results. This page provides an overview of the practical usage patterns, while detailed information about each subsystem can be found in:

- Configuration details: see [Configuration System](#5.1)
- Training pipeline internals: see [Training Pipeline](#5.2)  
- Monitoring and logging: see [Logging and Monitoring](#5.3)
- Simplified Agent API: see [Agent API and HuggingFace Integration](#5.4)

For algorithm-specific details, see [Algorithms](#3). For environment setup, see [Environments](#4).

## Training Workflow Overview

The typical LightZero training workflow follows three stages:

```mermaid
graph LR
    A["1. Configure<br/>(main_config + create_config)"] --> B["2. Train<br/>(train_muzero entry)"]
    B --> C["3. Monitor<br/>(logs + checkpoints)"]
```

**Sources:** [lzero/entry/train_muzero.py:1-241](), [docs/source/tutorials/config/config.md:1-166]()

## End-to-End Training Flow

The following diagram shows how user configuration flows through the training system, mapping high-level concepts to concrete code entities:

```mermaid
graph TB
    subgraph "Configuration Phase"
        UserConfig["User Config Files<br/>zoo/*/config/*_config.py"]
        MainConfig["main_config dict<br/>env + policy params"]
        CreateConfig["create_config dict<br/>class types + import paths"]
        
        UserConfig --> MainConfig
        UserConfig --> CreateConfig
    end
    
    subgraph "Initialization (train_muzero)"
        CompileConfig["compile_config()<br/>line 72"]
        EnvManager["create_env_manager()<br/>collector_env + evaluator_env<br/>lines 75-76"]
        Policy["create_policy()<br/>line 95"]
        GameBuffer["GameBuffer instance<br/>MuZeroGameBuffer /<br/>EfficientZeroGameBuffer<br/>line 111"]
        Learner["BaseLearner<br/>line 103"]
        Collector["MuZeroCollector<br/>lines 112-118"]
        Evaluator["MuZeroEvaluator<br/>lines 119-128"]
        
        MainConfig --> CompileConfig
        CreateConfig --> CompileConfig
        CompileConfig --> EnvManager
        CompileConfig --> Policy
        CompileConfig --> GameBuffer
        CompileConfig --> Learner
        Policy --> Collector
        Policy --> Evaluator
    end
    
    subgraph "Main Training Loop (lines 153-235)"
        CalcTemp["visit_count_temperature()<br/>lines 159-164"]
        CollectData["collector.collect()<br/>line 188"]
        PushBuffer["replay_buffer.push_game_segments()<br/>line 194"]
        SampleBatch["replay_buffer.sample()<br/>line 202"]
        LearnStep["learner.train()<br/>line 216"]
        UpdatePriority["replay_buffer.update_priority()<br/>line 219"]
        EvalCheck["evaluator.should_eval()<br/>line 178"]
        EvalRun["evaluator.eval()<br/>line 183"]
        
        CalcTemp --> CollectData
        CollectData --> PushBuffer
        PushBuffer --> SampleBatch
        SampleBatch --> LearnStep
        LearnStep --> UpdatePriority
        UpdatePriority --> EvalCheck
        EvalCheck -->|periodic| EvalRun
        EvalRun --> CalcTemp
    end
    
    subgraph "Output Artifacts"
        TBLogger["SummaryWriter<br/>(Tensorboard)<br/>line 102"]
        Checkpoints["Model Checkpoints<br/>ckpt_best.pth.tar<br/>iteration_*.pth.tar"]
        Logs["Component Logs<br/>collector_logger.txt<br/>evaluator_logger.txt<br/>learner_logger.txt"]
        
        Learner --> TBLogger
        Learner --> Checkpoints
        Collector --> Logs
        Evaluator --> Logs
        LearnStep --> Logs
    end
    
    Learner --> LearnStep
    EnvManager --> Collector
    EnvManager --> Evaluator
    GameBuffer --> SampleBatch
```

**Sources:** [lzero/entry/train_muzero.py:25-241](), [docs/source/tutorials/config/config.md:1-166]()

## Training Entry Points by Algorithm

LightZero provides a unified training entry point that supports multiple algorithms through configuration. The table below shows how to select different algorithms:

| Algorithm | Policy Type (`create_config.policy.type`) | GameBuffer Class | Policy File |
|-----------|-------------------------------------------|------------------|-------------|
| MuZero | `'muzero'` | `MuZeroGameBuffer` | [lzero/policy/muzero.py]() |
| EfficientZero | `'efficientzero'` | `EfficientZeroGameBuffer` | [lzero/policy/efficientzero.py]() |
| Sampled EfficientZero | `'sampled_efficientzero'` | `SampledEfficientZeroGameBuffer` | [lzero/policy/sampled_efficientzero.py]() |
| Gumbel MuZero | `'gumbel_muzero'` | `GumbelMuZeroGameBuffer` | [lzero/policy/gumbel_muzero.py]() |
| Stochastic MuZero | `'stochastic_muzero'` | `StochasticMuZeroGameBuffer` | [lzero/policy/stochastic_muzero.py]() |
| UniZero | `'unizero'` | `UniZeroGameBuffer` | [lzero/policy/unizero.py]() |

**Sources:** [lzero/entry/train_muzero.py:51-65](), [CHANGELOG.md:41-42]()

## Minimal Working Example

The following code structure shows the minimal components needed to train a policy:

```python
# 1. Define configuration dictionaries
main_config = dict(
    env=dict(
        env_id='CartPole-v0',
        observation_shape=(4,),
        action_space_size=2,
        collector_env_num=8,
        evaluator_env_num=3,
        # ... other env params
    ),
    policy=dict(
        model=dict(
            observation_shape=(4,),
            action_space_size=2,
            # ... model architecture params
        ),
        # ... learning hyperparameters
        cuda=True,
        batch_size=256,
        num_simulations=50,
        # ... other policy params
    )
)

create_config = dict(
    env=dict(
        type='cartpole_lightzero',
        import_names=['zoo.classic_control.cartpole.envs.cartpole_lightzero_env'],
    ),
    policy=dict(
        type='muzero',
        import_names=['lzero.policy.muzero'],
    )
)

# 2. Launch training
from lzero.entry import train_muzero
train_muzero([main_config, create_config], seed=0, max_env_step=100000)
```

**Sources:** [docs/source/tutorials/config/config.md:1-166](), [lzero/entry/train_muzero.py:25-48]()

## Configuration Structure

Configuration in LightZero uses two dictionaries that work together:

```mermaid
graph TB
    subgraph "main_config"
        EnvConfig["env:<br/>- env_id<br/>- observation_shape<br/>- collector_env_num<br/>- evaluator_env_num<br/>- frame_stack_num"]
        PolicyConfig["policy:<br/>- model (architecture)<br/>- cuda, multi_gpu<br/>- batch_size<br/>- learning_rate<br/>- num_simulations<br/>- discount_factor<br/>- td_steps<br/>- num_unroll_steps"]
    end
    
    subgraph "create_config"
        EnvType["env:<br/>- type (class name)<br/>- import_names (path)"]
        PolicyType["policy:<br/>- type (class name)<br/>- import_names (path)"]
    end
    
    subgraph "Runtime Resolution"
        EnvRegistry["ENV_REGISTRY.get(type)"]
        PolicyRegistry["POLICY_REGISTRY.get(type)"]
        ModelRegistry["MODEL_REGISTRY.get(model_type)"]
    end
    
    EnvConfig --> CompileConfig["compile_config()"]
    PolicyConfig --> CompileConfig
    EnvType --> EnvRegistry
    PolicyType --> PolicyRegistry
    PolicyConfig --> ModelRegistry
    
    CompileConfig --> FinalConfig["Merged Configuration"]
    EnvRegistry --> EnvInstance["Environment Instances"]
    PolicyRegistry --> PolicyInstance["Policy Instance"]
    ModelRegistry --> ModelInstance["Model Instance"]
    
    FinalConfig --> EnvInstance
    FinalConfig --> PolicyInstance
    FinalConfig --> ModelInstance
```

**Sources:** [docs/source/tutorials/config/config.md:9-120](), [lzero/policy/muzero.py:38-238]()

## Key Configuration Parameters

The most frequently adjusted parameters during experimentation:

| Parameter | Location | Purpose | Typical Range |
|-----------|----------|---------|---------------|
| `collector_env_num` | `main_config.env` | Parallel collection environments | 4-16 |
| `batch_size` | `main_config.policy` | Training batch size | 64-512 |
| `num_simulations` | `main_config.policy` | MCTS simulations per step | 10-800 |
| `update_per_collect` | `main_config.policy` | Updates after each collection | 50-200 |
| `learning_rate` | `main_config.policy` | Optimizer learning rate | 1e-4 to 0.2 |
| `reanalyze_ratio` | `main_config.policy` | Reuse factor for collected data | 0.0-1.0 |
| `num_unroll_steps` | `main_config.policy` | Unroll depth for dynamics | 3-10 |
| `td_steps` | `main_config.policy` | Bootstrap horizon | 3-10 |

**Sources:** [lzero/policy/muzero.py:38-238](), [docs/source/tutorials/config/config_zh.md:105-118]()

## Policy Lifecycle

Each policy implementation follows a three-mode lifecycle managed by the training entry point:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> CollectMode: policy.collect_mode
    Initialization --> LearnMode: policy.learn_mode
    Initialization --> EvalMode: policy.eval_mode
    
    state CollectMode {
        [*] --> _init_collect
        _init_collect --> _forward_collect
        _forward_collect --> MCTS_Search
        MCTS_Search --> Action_Selection
        Action_Selection --> _forward_collect
    }
    
    state LearnMode {
        [*] --> _init_learn
        _init_learn --> _forward_learn
        _forward_learn --> Model_Update
        Model_Update --> Target_Update
        Target_Update --> _forward_learn
    }
    
    state EvalMode {
        [*] --> _init_eval
        _init_eval --> _forward_eval
        _forward_eval --> MCTS_Search_Eval
        MCTS_Search_Eval --> _forward_eval
    }
```

**Sources:** [lzero/policy/muzero.py:272-673](), [lzero/policy/muzero.py:675-1129]()

## Output Directory Structure

After training starts, LightZero creates the following directory structure:

```
<exp_name>/
├── ckpt/
│   ├── ckpt_best.pth.tar          # Best model by eval performance
│   ├── iteration_0.pth.tar        # Initial checkpoint
│   └── iteration_<N>.pth.tar      # Periodic checkpoints
├── log/
│   ├── collector/
│   │   └── collector_logger.txt   # Collection metrics
│   ├── evaluator/
│   │   └── evaluator_logger.txt   # Evaluation metrics
│   ├── learner/
│   │   └── learner_logger.txt     # Learning metrics
│   └── serial/
│       └── events.out.tfevents.*  # Tensorboard logs
├── total_config.py                # Full config (dict format)
└── formatted_total_config.py      # Formatted config
```

**Sources:** [docs/source/tutorials/logs/logs.md:6-28](), [lzero/entry/train_muzero.py:102]()

## Monitoring Training Progress

LightZero provides three monitoring mechanisms:

1. **Console Logs**: Real-time text output from each component.
2. **Tensorboard**: Interactive visualization of training curves.
3. **Weights & Biases (optional)**: Cloud-based experiment tracking, enabled via `use_wandb`.

```mermaid
graph LR
    subgraph "Data Sources"
        Collector["Collector<br/>collector.collect()"]
        Learner["Learner<br/>learner.train()"]
        Evaluator["Evaluator<br/>evaluator.eval()"]
    end
    
    subgraph "Logging Infrastructure"
        TBLogger["SummaryWriter<br/>(Tensorboard)"]
        TextLogger["Component Loggers<br/>(txt files)"]
        Wandb["wandb logger<br/>(optional)"]
    end
    
    Collector --> TextLogger
    Collector --> TBLogger
    Learner --> TextLogger
    Learner --> TBLogger
    Learner --> Wandb
    Evaluator --> TextLogger
    Evaluator --> TBLogger
```

**Sources:** [lzero/entry/train_muzero.py:102-103](), [lzero/entry/train_muzero.py:85-93](), [docs/source/tutorials/logs/logs.md:1-115](), [CHANGELOG.md:13]()

## Key Metrics to Monitor

During training, monitor these critical metrics:

| Metric | Source | What It Indicates |
|--------|--------|-------------------|
| `reward_mean` | Collector/Evaluator | Episode return (primary objective) |
| `weighted_total_loss_avg` | Learner | Overall training loss |
| `policy_loss_avg` | Learner | Policy head accuracy |
| `value_loss_avg` | Learner | Value head accuracy |
| `reward_loss_avg` | Learner | Reward head accuracy |
| `consistency_loss_avg` | Learner | Self-supervised learning (EfficientZero/UniZero) |
| `visit_entropy` | Collector | MCTS exploration diversity |
| `cur_lr_avg` | Learner | Current learning rate |

**Sources:** [docs/source/tutorials/logs/logs.md:73-99](), [lzero/policy/muzero.py:619-651]()

## Temperature and Exploration Scheduling

Action selection temperature decays during training to shift from exploration to exploitation:

```python
# Automatic temperature scheduling in main loop
collect_kwargs['temperature'] = visit_count_temperature(
    policy_config.manual_temperature_decay,  # Enable manual decay
    policy_config.fixed_temperature_value,    # Fixed value if not decaying
    policy_config.threshold_training_steps_for_final_temperature,
    trained_steps=learner.train_iter
)
```

**Sources:** [lzero/entry/train_muzero.py:159-164](), [lzero/policy/muzero.py:159-163]()

## Next Steps

For detailed information about specific subsystems:
- Configuration file format and parameters: see [Configuration System](#5.1)
- Training loop implementation details: see [Training Pipeline](#5.2)
- Log file formats and monitoring setup: see [Logging and Monitoring](#5.3)
- High-level Agent API for deployment: see [Agent API and HuggingFace Integration](#5.4)

For algorithm-specific details, refer to [Algorithms](#3).

---

