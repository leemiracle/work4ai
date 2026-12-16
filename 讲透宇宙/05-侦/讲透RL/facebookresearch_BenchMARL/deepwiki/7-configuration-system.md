<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 7 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/hydra_config.py](benchmarl/hydra_config.py)
- [examples/extending/task/README.md](examples/extending/task/README.md)
- [examples/extending/task/environments/customenv/common.py](examples/extending/task/environments/customenv/common.py)
- [fine_tuned/smacv2/conf/config.yaml](fine_tuned/smacv2/conf/config.yaml)
- [fine_tuned/vmas/conf/config.yaml](fine_tuned/vmas/conf/config.yaml)

</details>



## Purpose and Scope

The Configuration System is BenchMARL's implementation of declarative experiment configuration using the Hydra framework. It enables users to define experiments, algorithms, tasks, and models through YAML configuration files that are automatically composed and validated. This system provides the bridge between user-defined configurations and the instantiation of Python objects for training and evaluation.

For information about specific experiment configuration parameters, see [Experiment System](#3.1). For details about model configuration schemas, see [Models](#6).

## Configuration Architecture Overview

The configuration system operates through a layered architecture where Hydra manages composition of YAML files and BenchMARL provides specialized loading functions for different component types.

```mermaid
graph TB
    subgraph "Configuration Files Layer"
        CONFIG_YAML["config.yaml<br/>Main Configuration"]
        EXP_YAML["experiment/<br/>base_experiment.yaml"]
        ALGO_YAML["algorithm/<br/>mappo.yaml, qmix.yaml, etc."]
        TASK_YAML["task/<br/>vmas/balance.yaml, etc."]
        MODEL_YAML["model/<br/>layers/mlp.yaml, etc."]
    end
    
    subgraph "Hydra Framework"
        HYDRA_COMPOSE["hydra.compose()<br/>Configuration Composition"]
        HYDRA_INIT["hydra.initialize()<br/>Search Path Setup"]
        OMEGA_CONF["OmegaConf<br/>Config Object Management"]
    end
    
    subgraph "BenchMARL Loading Layer"
        LOAD_EXP["load_experiment_from_hydra()<br/>Main Entry Point"]
        LOAD_ALGO["load_algorithm_config_from_hydra()<br/>Algorithm Configs"]
        LOAD_TASK["load_task_config_from_hydra()<br/>Task Configs"]
        LOAD_MODEL["load_model_config_from_hydra()<br/>Model Configs"]
        LOAD_EXP_CONFIG["load_experiment_config_from_hydra()<br/>Experiment Configs"]
    end
    
    subgraph "Python Objects"
        EXPERIMENT["Experiment<br/>Main Orchestrator"]
        ALGO_CONFIG["AlgorithmConfig<br/>MAPPO/QMIX/etc."]
        TASK_CONFIG["TaskClass<br/>Environment Wrapper"]
        MODEL_CONFIG["ModelConfig<br/>MLP/CNN/etc."]
        EXP_CONFIG["ExperimentConfig<br/>Training Parameters"]
    end
    
    CONFIG_YAML --> HYDRA_COMPOSE
    EXP_YAML --> HYDRA_COMPOSE
    ALGO_YAML --> HYDRA_COMPOSE
    TASK_YAML --> HYDRA_COMPOSE
    MODEL_YAML --> HYDRA_COMPOSE
    
    HYDRA_COMPOSE --> OMEGA_CONF
    HYDRA_INIT --> HYDRA_COMPOSE
    
    OMEGA_CONF --> LOAD_EXP
    LOAD_EXP --> LOAD_ALGO
    LOAD_EXP --> LOAD_TASK
    LOAD_EXP --> LOAD_MODEL
    LOAD_EXP --> LOAD_EXP_CONFIG
    
    LOAD_ALGO --> ALGO_CONFIG
    LOAD_TASK --> TASK_CONFIG
    LOAD_MODEL --> MODEL_CONFIG
    LOAD_EXP_CONFIG --> EXP_CONFIG
    
    ALGO_CONFIG --> EXPERIMENT
    TASK_CONFIG --> EXPERIMENT
    MODEL_CONFIG --> EXPERIMENT
    EXP_CONFIG --> EXPERIMENT
```

**Sources:** [benchmarl/hydra_config.py:33-61](), [fine_tuned/vmas/conf/config.yaml:1-63]()

## Configuration File Structure

BenchMARL uses a hierarchical configuration structure where a main configuration file composes multiple specialized configuration files through Hydra's defaults mechanism.

### Main Configuration File

The main configuration file defines the composition structure and global parameters:

```yaml
defaults:
  - experiment: base_experiment
  - algorithm: ???
  - task: ???
  - model: layers/mlp
  - model@critic_model: layers/mlp
  - _self_

hydra:
  searchpath:
    - pkg://benchmarl/conf

seed: 0
experiment:
  # Experiment-specific overrides
```

| Configuration Section | Purpose | Required |
|----------------------|---------|----------|
| `defaults` | Defines which config files to compose | Yes |
| `hydra.searchpath` | Tells Hydra where to find BenchMARL configs | Yes |
| `seed` | Random seed for reproducibility | Yes |
| `experiment` | Experiment parameter overrides | No |

The `???` syntax indicates required values that must be specified when running experiments.

**Sources:** [fine_tuned/vmas/conf/config.yaml:1-17](), [fine_tuned/smacv2/conf/config.yaml:1-17]()

### Configuration Composition Patterns

BenchMARL employs several Hydra composition patterns:

1. **Standard Composition**: `- algorithm: mappo` loads `algorithm/mappo.yaml`
2. **Package Override**: `- model@critic_model: layers/mlp` loads `model/layers/mlp.yaml` into the `critic_model` section
3. **Required Values**: `- algorithm: ???` requires the algorithm to be specified at runtime
4. **Self Reference**: `- _self_` ensures local configurations override defaults

**Sources:** [fine_tuned/vmas/conf/config.yaml:2-7]()

## Configuration Loading Process

The configuration loading process transforms Hydra `DictConfig` objects into typed Python configuration objects through a series of specialized loading functions.

```mermaid
graph TD
    subgraph "Input Layer"
        HYDRA_CFG["DictConfig from Hydra<br/>cfg.experiment, cfg.algorithm, etc."]
        TASK_NAME["task_name: str<br/>environment/task format"]
    end
    
    subgraph "Loading Functions"
        MAIN_LOADER["load_experiment_from_hydra()<br/>orchestrates loading"]
        
        subgraph "Component Loaders"
            EXP_LOADER["load_experiment_config_from_hydra()<br/>OmegaConf.to_object()"]
            ALGO_LOADER["load_algorithm_config_from_hydra()<br/>OmegaConf.to_object()"]
            TASK_LOADER["load_task_config_from_hydra()<br/>task_config_registry lookup"]
            MODEL_LOADER["load_model_config_from_hydra()<br/>model_config_registry lookup"]
        end
    end
    
    subgraph "Registry System"
        TASK_REGISTRY["task_config_registry<br/>Maps task names to TaskClass"]
        MODEL_REGISTRY["model_config_registry<br/>Maps model names to ModelConfig"]
        TYPE_CHECK["_type_check_task_config()<br/>Validates task parameters"]
    end
    
    subgraph "Output Objects"
        EXP_OBJ["Experiment<br/>Fully configured instance"]
        CONFIGS["AlgorithmConfig<br/>ExperimentConfig<br/>TaskClass<br/>ModelConfig"]
    end
    
    HYDRA_CFG --> MAIN_LOADER
    TASK_NAME --> MAIN_LOADER
    
    MAIN_LOADER --> EXP_LOADER
    MAIN_LOADER --> ALGO_LOADER
    MAIN_LOADER --> TASK_LOADER
    MAIN_LOADER --> MODEL_LOADER
    
    TASK_LOADER --> TASK_REGISTRY
    TASK_LOADER --> TYPE_CHECK
    MODEL_LOADER --> MODEL_REGISTRY
    
    EXP_LOADER --> CONFIGS
    ALGO_LOADER --> CONFIGS
    TASK_LOADER --> CONFIGS
    MODEL_LOADER --> CONFIGS
    
    CONFIGS --> EXP_OBJ
```

**Sources:** [benchmarl/hydra_config.py:33-61](), [benchmarl/hydra_config.py:63-82](), [benchmarl/hydra_config.py:110-134]()

### Loading Function Details

The configuration loading functions handle different aspects of object creation:

| Function | Input | Output | Registry Used |
|----------|-------|--------|---------------|
| `load_experiment_config_from_hydra` | `DictConfig` | `ExperimentConfig` | None (direct conversion) |
| `load_algorithm_config_from_hydra` | `DictConfig` | `AlgorithmConfig` | None (direct conversion) |
| `load_task_config_from_hydra` | `DictConfig`, `task_name` | `TaskClass` | `task_config_registry` |
| `load_model_config_from_hydra` | `DictConfig` | `ModelConfig` | `model_config_registry` |

**Sources:** [benchmarl/hydra_config.py:84-107](), [benchmarl/hydra_config.py:110-134]()

## Model Configuration Composition

The model configuration system supports both simple and composite model architectures through a recursive loading mechanism.

### Simple Model Configuration

For basic models, the loader directly instantiates the appropriate `ModelConfig`:

```python
model_class = model_config_registry[cfg.name]
return model_class(**parse_model_config(config_dict))
```

### Sequence Model Configuration

For layered architectures, the system creates a `SequenceModelConfig`:

```python
if "layers" in cfg.keys():
    model_configs = [
        load_model_config_from_hydra(cfg.layers[f"l{i}"])
        for i in range(1, len(cfg.layers) + 1)
    ]
    return SequenceModelConfig(
        model_configs=model_configs, 
        intermediate_sizes=cfg.intermediate_sizes
    )
```

**Sources:** [benchmarl/hydra_config.py:120-134]()

## Experiment Reloading System

BenchMARL provides functionality to reload experiments from checkpoint files by reconstructing the original Hydra configuration.

```mermaid
graph TD
    subgraph "Checkpoint Analysis"
        RESTORE_FILE["restore_file: str<br/>Path to checkpoint"]
        HYDRA_SEARCH["_find_hydra_folder()<br/>Search for .hydra directory"]
        HYDRA_FOLDER[".hydra directory<br/>config.yaml, overrides.yaml"]
    end
    
    subgraph "Configuration Reconstruction"
        LOAD_OVERRIDES["OmegaConf.load()<br/>overrides.yaml"]
        HYDRA_COMPOSE["hydra.compose()<br/>Reconstruct original config"]
        CONFIG_MERGE["Configuration merging<br/>Apply loaded parameters"]
    end
    
    subgraph "Experiment Recreation"
        LOAD_EXPERIMENT["load_experiment_from_hydra()<br/>Create experiment instance"]
        SET_RESTORE["Set restore_file parameter<br/>Enable checkpoint loading"]
    end
    
    RESTORE_FILE --> HYDRA_SEARCH
    HYDRA_SEARCH --> HYDRA_FOLDER
    HYDRA_FOLDER --> LOAD_OVERRIDES
    LOAD_OVERRIDES --> HYDRA_COMPOSE
    HYDRA_COMPOSE --> CONFIG_MERGE
    CONFIG_MERGE --> LOAD_EXPERIMENT
    CONFIG_MERGE --> SET_RESTORE
```

The reloading process handles cases where experiments were created both with and without Hydra configuration management.

**Sources:** [benchmarl/hydra_config.py:148-191](), [benchmarl/hydra_config.py:137-146]()

## Task Configuration Validation

The task configuration system includes validation mechanisms to ensure configuration parameters match expected schemas for specific environments and tasks.

### Type Checking Process

1. **Task Name Parsing**: Split `task_name` into `environment_name` and `inner_task_name`
2. **Registry Lookup**: Use `task_config_registry[task_name]` to find the appropriate `TaskClass`
3. **Type Validation**: Call `_type_check_task_config()` to validate configuration parameters
4. **Object Creation**: Instantiate the task with validated configuration

```python
environment_name, inner_task_name = task_name.split("/")
cfg_dict_checked = _type_check_task_config(
    environment_name, inner_task_name, cfg_dict_checked
)
return task_config_registry[task_name].get_task(cfg_dict_checked)
```

**Sources:** [benchmarl/hydra_config.py:74-81](), [examples/extending/task/README.md:27-34]()

---

