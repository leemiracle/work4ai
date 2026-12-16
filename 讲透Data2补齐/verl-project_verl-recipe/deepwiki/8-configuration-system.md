<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 8 Configuration System · fetched 2026-11-22 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [rep_exp/config/_generated_ppo_megatron_trainer.yaml](rep_exp/config/_generated_ppo_megatron_trainer.yaml)
- [rep_exp/config/_generated_ppo_trainer.yaml](rep_exp/config/_generated_ppo_trainer.yaml)
- [rep_exp/config/rollout/rollout.yaml](rep_exp/config/rollout/rollout.yaml)
- [rep_exp/rep_exp_trainer.py](rep_exp/rep_exp_trainer.py)

</details>



## Purpose and Scope

This page documents the configuration system used throughout `verl-recipe`. The system is built on [Hydra](https://hydra.cc/), a framework for composing and overriding configurations from YAML files. This page covers configuration file structure, composition mechanisms, parameter definitions, and override patterns used to customize training runs.

For specific algorithm parameters and their effects on training behavior, see [Algorithm Parameters](#8.3). For training-specific parameters like epochs and batch sizes, see [Training Parameters](#8.2). For profiling tool configuration, see [Profiling and Monitoring](#8.4).

---

## Configuration Architecture

The `verl-recipe` configuration system uses Hydra's composition mechanism to build training configurations from modular components. Each component (actor, critic, reward model, rollout, algorithm, etc.) has its own configuration file that can be independently selected and overridden.

### Configuration Composition Flow

```mermaid
graph TB
    UserScript["User Shell Script<br/>(e.g., train_grpo.sh)"]
    HydraEntry["Hydra Entry Point<br/>main_dapo.py or main_ppo.py"]
    BaseConfig["Base Configuration<br/>dapo_trainer.yaml"]
    
    subgraph "Component Configs (defaults:)"
        ActorConfig["actor@actor_rollout_ref.actor:<br/>fsdp_actor.yaml"]
        RefConfig["ref@actor_rollout_ref.ref:<br/>fsdp_ref.yaml"]
        RolloutConfig["rollout@actor_rollout_ref.rollout:<br/>rollout.yaml"]
        DataConfig["data@data:<br/>rl_data.yaml"]
    end
    
    subgraph "Runtime Composition"
        MergedConfig["Merged Configuration<br/>OmegaConf DictConfig"]
        DataclassConfig["Dataclass Instances<br/>RolloutConfig, FSDPActorConfig, etc."]
    end
    
    subgraph "Training Components"
        Trainer["RayDAPOTrainer / RayPPOTrainer"]
        TaskRunner["DAPOTaskRunner / BaseTaskRunner"]
        ResourcePool["ResourcePoolManager"]
    end
    
    UserScript -->|"CLI overrides:<br/>+data.train_files=[...]<br/>trainer.total_epochs=5"| HydraEntry
    HydraEntry --> BaseConfig
    BaseConfig --> ActorConfig
    BaseConfig --> RefConfig
    BaseConfig --> RolloutConfig
    BaseConfig --> DataConfig
    
    ActorConfig --> MergedConfig
    RefConfig --> MergedConfig
    RolloutConfig --> MergedConfig
    DataConfig --> MergedConfig
    BaseConfig --> MergedConfig
    
    MergedConfig --> DataclassConfig
    DataclassConfig --> Trainer
    DataclassConfig --> TaskRunner
    DataclassConfig --> ResourcePool
```

**Diagram: Configuration Composition and Flow** - Shows how Hydra composes configurations from multiple YAML files. The `defaults:` section in the base configuration specifies which component configs to load, and CLI overrides modify parameters at runtime before they are passed to classes like `DAPOTaskRunner` [dapo/main_dapo.py:38-41]().

Sources: [dapo/config/dapo_trainer.yaml:1-7](), [dapo/main_dapo.py:41-50]()

---

## Hydra Configuration Structure

### Search Paths and Defaults Mechanism

The configuration system uses Hydra's search path feature to locate component configurations from the base `verl` framework. This allows recipes to inherit core logic while overriding specific behaviors.

```yaml
hydra:
  searchpath:
    - file://verl/trainer/config
```

The `defaults:` section specifies which component configurations to load and where to mount them. For example, the DAPO recipe inherits from the standard PPO trainer:

```yaml
defaults:
  - ppo_trainer
  - _self_
```

Sources: [dapo/config/dapo_trainer.yaml:1-7](), [dapo/config/dapo_megatron_trainer.yaml:1-7]()

### Configuration File Naming Convention

| Pattern | Description | Example |
|---------|-------------|---------|
| `<backend>_<component>.yaml` | Backend-specific component config | `megatron_actor.yaml`, `fsdp_actor.yaml` |
| `<recipe>_trainer.yaml` | Recipe-specific base configuration | `dapo_trainer.yaml` [dapo/config/dapo_trainer.yaml:1-31]() |
| `_generated_<algo>_trainer.yaml` | Flattened reference configuration | `_generated_ppo_trainer.yaml` [rep_exp/config/_generated_ppo_trainer.yaml:1-5]() |

---

## Configuration Section Hierarchy

### Top-Level Configuration Sections

```mermaid
graph TB
    Root["Configuration Root"]
    
    subgraph "Model Infrastructure"
        ActorRolloutRef["actor_rollout_ref:<br/>- actor (FSDPActorConfig)<br/>- rollout (RolloutConfig)<br/>- ref (FSDPActorConfig)<br/>- model"]
    end
    
    subgraph "Training Configuration"
        Trainer["trainer:<br/>- total_epochs<br/>- project_name<br/>- experiment_name<br/>- logger"]
        Algorithm["algorithm:<br/>- adv_estimator<br/>- kl_ctrl<br/>- filter_groups"]
        Data["data:<br/>- train_files<br/>- val_files<br/>- train_batch_size"]
        Reward["reward:<br/>- reward_manager<br/>- reward_kwargs"]
    end
    
    subgraph "Infrastructure Configuration"
        Profiler["global_profiler:<br/>- tool<br/>- steps<br/>- global_tool_config"]
    end
    
    Root --> ActorRolloutRef
    Root --> Trainer
    Root --> Algorithm
    Root --> Data
    Root --> Reward
    Root --> Profiler
```

**Diagram: Top-Level Configuration Hierarchy** - Shows the major configuration sections. For example, `actor_rollout_ref.rollout` maps to `verl.workers.config.RolloutConfig` [rep_exp/config/rollout/rollout.yaml:1-2]().

Sources: [rep_exp/config/_generated_ppo_trainer.yaml:6-200](), [dapo/config/dapo_trainer.yaml:9-31]()

---

## Training and Algorithm Parameters

For high-level overviews of these sections, please refer to the child pages:

*   **Training Parameters**: Covers epochs, batch sizes, and device settings. For details, see [Training Parameters](#8.2).
*   **Algorithm Parameters**: Covers advantage estimation (e.g., GAE, REMAX), KL control, and PPO clipping. For details, see [Algorithm Parameters](#8.3).

### Example: DAPO Specific Algorithm Config
Recipes often extend the base algorithm configuration with specific features like response filtering:
```yaml
algorithm:
  filter_groups:
    _target_: verl.trainer.config.FilterGroupsConfig
    enable: False
    metric: null # acc / score / seq_reward
```
Sources: [dapo/config/dapo_trainer.yaml:23-29]()

---

## Rollout Configuration

The `rollout` section (mounted under `actor_rollout_ref.rollout`) configures the generation engine, typically vLLM or SGLang.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | `???` | Rollout engine (e.g., `vllm`, `hf`) [rep_exp/config/rollout/rollout.yaml:5]() |
| `temperature` | float | `1.0` | Sampling temperature [rep_exp/config/rollout/rollout.yaml:11]() |
| `n` | int | `1` | Number of responses per prompt (multi-sample for GRPO) [rep_exp/config/rollout/rollout.yaml:102]() |
| `gpu_memory_utilization`| float | `0.5` | KV cache memory fraction [rep_exp/config/rollout/rollout.yaml:32]() |
| `enforce_eager` | bool | `False` | Whether to disable CUDA graphs [rep_exp/config/rollout/rollout.yaml:38]() |

Sources: [rep_exp/config/rollout/rollout.yaml:1-111]()

---

## Profiling and Monitoring

The configuration system includes extensive support for performance profiling across distributed workers.

*   **Tools**: Supports `nsys` (Nsight Systems), `torch` profiler, and `torch_memory` [rep_exp/config/_generated_ppo_trainer.yaml:83-107]().
*   **Logging**: Configurable backends including `console` and `wandb` [dapo/dapo_ray_trainer.py:91-97]().

For details on configuring these tools, see [Profiling and Monitoring](#8.4).

---

## Configuration Override Patterns

### Command-Line Overrides
Hydra allows overriding any parameter at runtime via the CLI:
```bash
python3 dapo/main_dapo.py \
    trainer.total_epochs=5 \
    actor_rollout_ref.rollout.n=4 \
    data.train_batch_size=1024
```

### Variable Interpolation
The configuration uses OmegaConf interpolation to link related parameters:
```yaml
data:
  gen_batch_size: ${data.train_batch_size}
```
Sources: [dapo/config/dapo_trainer.yaml:9-10]()

---

## Configuration Validation

Before training starts, the system validates the composed configuration to ensure compatibility between selected components (e.g., ensuring a reference policy is present if the algorithm requires KL penalty).

*   **Validation Entry**: `verl.utils.config.validate_config` is called within the `TaskRunner` [dapo/main_dapo.py:57-61]().
*   **Device Auto-selection**: `verl.utils.device.auto_set_device` ensures the configuration aligns with available hardware [dapo/main_dapo.py:116]().

Sources: [dapo/main_dapo.py:57-116]()

---

