<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 3 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)

</details>



This page explains the fundamental abstractions and design patterns that form the foundation of BenchMARL. These concepts provide the building blocks for creating reproducible multi-agent reinforcement learning experiments. For detailed information about specific components, see [Experiment System](#3.1), [Configuration Management](#3.2), and [Component Architecture](#3.3).

## Core Abstractions

BenchMARL is built around four primary abstractions that work together to enable modular, configurable experiments:

### Experiment Class

The `Experiment` class serves as the central orchestrator for all training runs. It coordinates the interaction between algorithms, environments, models, and logging systems throughout the experiment lifecycle.

```mermaid
graph TD
    EXP["Experiment<br/>(experiment.py:317)"] --> CONFIG["ExperimentConfig<br/>(experiment.py:55)"]
    EXP --> ALG["Algorithm<br/>(algorithms/common.py:36)"]
    EXP --> TASK["TaskClass<br/>(environments/common.py)"]
    EXP --> MODEL["ModelConfig<br/>(models/common.py)"]
    EXP --> LOGGER["Logger<br/>(logger.py:29)"]
    
    CONFIG --> VALIDATE["validate()<br/>(experiment.py:280)"]
    CONFIG --> METHODS["train_batch_size()<br/>n_optimizer_steps()<br/>collected_frames_per_batch()"]
    
    EXP --> SETUP["_setup()<br/>(experiment.py:384)"]
    EXP --> RUN["run()<br/>(experiment.py:647)"]
    EXP --> EVAL["evaluate()<br/>(experiment.py:662)"]
```

**Experiment Class Responsibilities**

Sources: [benchmarl/experiment/experiment.py:317-394]()

### ExperimentConfig Dataclass

The `ExperimentConfig` dataclass defines the schema for experiment parameters, supporting both on-policy and off-policy algorithms with automatic validation.

```mermaid
graph LR
    EXPCONFIG["ExperimentConfig"] --> ONPOLICY["On-Policy Parameters<br/>on_policy_collected_frames_per_batch<br/>on_policy_n_envs_per_worker<br/>on_policy_n_minibatch_iters"]
    EXPCONFIG --> OFFPOLICY["Off-Policy Parameters<br/>off_policy_train_batch_size<br/>off_policy_memory_size<br/>off_policy_n_optimizer_steps"]
    EXPCONFIG --> SHARED["Shared Parameters<br/>gamma<br/>lr<br/>max_n_frames<br/>evaluation_interval"]
    EXPCONFIG --> DEVICES["Device Configuration<br/>sampling_device<br/>train_device<br/>buffer_device"]
```

Sources: [benchmarl/experiment/experiment.py:54-315](), [benchmarl/conf/experiment/base_experiment.yaml:1-131]()

### Algorithm Abstraction

The `Algorithm` base class and `AlgorithmConfig` dataclass provide a unified interface for different MARL algorithms, handling policy creation, loss computation, and replay buffers.

```mermaid
graph TD
    ALGCONFIG["AlgorithmConfig"] --> ASSOCIATED["associated_class()<br/>(common.py:428)"]
    ALGCONFIG --> PROPERTIES["on_policy()<br/>supports_continuous_actions()<br/>supports_discrete_actions()"]
    
    ALG["Algorithm"] --> LOSS["get_loss_and_updater()<br/>(common.py:110)"]
    ALG --> POLICY["get_policy_for_collection()<br/>(common.py:225)"]
    ALG --> BUFFER["get_replay_buffer()<br/>(common.py:144)"]
    ALG --> PARAMS["get_parameters()<br/>(common.py:248)"]
    
    ALGCONFIG --> ALG
```

Sources: [benchmarl/algorithms/common.py:36-481]()

### Task and Model Systems

Tasks represent environment scenarios while Models define neural network architectures. Both follow the same config-to-implementation pattern.

```mermaid
graph LR
    TASKCLASS["TaskClass"] --> ENV["get_env_fun()"]
    TASKCLASS --> SPECS["observation_spec()<br/>action_spec()<br/>state_spec()"]
    
    MODELCONFIG["ModelConfig"] --> MODEL["Model"]
    MODEL --> FORWARD["forward()"]
    MODEL --> SPECS2["input_spec<br/>output_spec"]
```

Sources: [benchmarl/models/common.py](), [benchmarl/environments/common.py]()

## Configuration-Driven Design

BenchMARL uses a configuration-driven architecture where YAML files define component parameters and Python dataclasses provide type validation and schema enforcement.

### Configuration Flow

```mermaid
graph TD
    YAML["YAML Config Files<br/>(benchmarl/conf/)"] --> HYDRA["Hydra Framework<br/>Config Composition"]
    HYDRA --> DATACLASS["Python Dataclasses<br/>Type Validation"]
    DATACLASS --> OBJECTS["Runtime Objects<br/>Experiment/Algorithm/Model"]
    
    subgraph "Config Types"
        YAML --> EXPYAML["experiment/<br/>base_experiment.yaml"]
        YAML --> ALGYAML["algorithm/<br/>mappo.yaml, qmix.yaml"]
        YAML --> TASKYAML["task/<br/>vmas/balance.yaml"]
        YAML --> MODELYAML["model/layers/<br/>mlp.yaml, gnn.yaml"]
    end
```

Sources: [benchmarl/conf/](), [benchmarl/experiment/experiment.py:256-278](), [benchmarl/algorithms/common.py:394-425]()

### Schema Validation Pattern

All configuration classes follow a consistent pattern:

1. **YAML Definition**: Parameters defined in YAML files with defaults
2. **Dataclass Schema**: Python dataclass with type annotations and validation  
3. **Factory Methods**: `get_from_yaml()` methods load and validate configs
4. **Runtime Objects**: Configs instantiate their associated classes

```mermaid
graph LR
    PATTERN["Configuration Pattern"] --> YAML2["YAML File<br/>defaults + overrides"]
    PATTERN --> DATACLASS2["@dataclass<br/>Type annotations<br/>MISSING fields"]
    PATTERN --> FACTORY["get_from_yaml()<br/>_read_yaml_config()"]
    PATTERN --> VALIDATE["validate()<br/>associated_class()"]
```

Sources: [benchmarl/experiment/experiment.py:54-63](), [benchmarl/algorithms/common.py:367-425]()

## Component Lifecycle

The experiment lifecycle demonstrates how core concepts interact during training:

### Initialization Phase

```mermaid
graph TD
    START["Experiment.__init__"] --> LOADCONFIG["Load Configurations<br/>ExperimentConfig<br/>AlgorithmConfig<br/>ModelConfig"]
    LOADCONFIG --> SETUP["_setup()<br/>(experiment.py:384)"]
    SETUP --> VALIDATE["config.validate()<br/>(experiment.py:385)"]
    VALIDATE --> SEED["seed_everything()<br/>(experiment.py:386)"]
    SEED --> TASK["_setup_task()<br/>(experiment.py:445)"]
    TASK --> ALG["_setup_algorithm()<br/>(experiment.py:503)"]
    ALG --> COLLECTOR["_setup_collector()<br/>(experiment.py:534)"]
    COLLECTOR --> LOG["_setup_logger()<br/>(experiment.py:613)"]
```

Sources: [benchmarl/experiment/experiment.py:335-394]()

### Training Loop Integration

```mermaid
graph TD
    COLLECT["Data Collection<br/>SyncDataCollector"] --> PROCESS["Algorithm.process_batch()<br/>(common.py:338)"]
    PROCESS --> BUFFER["ReplayBuffer.extend()"]
    BUFFER --> SAMPLE["ReplayBuffer.sample()"]
    SAMPLE --> LOSS["Loss.forward()"]
    LOSS --> OPTIM["Optimizer.step()"]
    OPTIM --> UPDATE["TargetNetUpdater.step()"]
    UPDATE --> LOG2["Logger.log_training()"]
```

Sources: [benchmarl/experiment/experiment.py:672-805](), [benchmarl/algorithms/common.py:144-198]()

## Registry and Factory Pattern

BenchMARL uses registries to map configuration names to implementation classes, enabling dynamic component instantiation:

```mermaid
graph LR
    REGISTRY["Component Registries"] --> ALGMAP["algorithm_config_registry<br/>mappo -> MappoConfig"]
    REGISTRY --> MODELMAP["model_config_registry<br/>mlp -> MlpConfig"]
    REGISTRY --> TASKMAP["task_registry<br/>VmasTask.BALANCE"]
    
    FACTORY["Factory Pattern"] --> GETFROM["get_from_yaml()"]
    GETFROM --> ASSOCIATED["associated_class()"]
    ASSOCIATED --> INSTANCE["Class Instantiation"]
```

Sources: [benchmarl/models/__init__.py:36-43](), [benchmarl/algorithms/common.py:379-393]()

This design enables BenchMARL's core principle of configuration-driven experimentation, where users can compose experiments declaratively through YAML files while maintaining type safety and modularity through the Python dataclass schema system.

---

