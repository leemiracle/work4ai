<!-- source: DeepWiki mcp.deepwiki.com · repo Sea-Snell/Implicit-Language-Q-Learning · page 6 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/visdial/load_objects.py](src/visdial/load_objects.py)

</details>



This document explains the configuration system used in the Implicit Language Q-Learning codebase. It covers how configuration files are structured, how objects are registered and loaded, and how Hydra is used to manage configurations. For information about specific algorithms implemented in the codebase, see [Learning Algorithms](#3).

## Overview

The ILQL codebase uses a flexible configuration system built on the Hydra framework. This system allows researchers to define experiment parameters, model architectures, datasets, and evaluation methods in a modular, reusable way without modifying code.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        TrainConfig["Train Configs\n(train_*.yaml)"]
        EvalConfig["Evaluation Configs\n(eval_*.yaml)"]
        ModelConfig["Model Configs\n(model/*.yaml)"]
        TaskConfig["Task Configs\n(wordle/*.yaml\nvisdial/*.yaml\ntoxicity/*.yaml)"]
    end

    subgraph "Hydra Framework"
        ConfigComposition["Configuration Composition"]
        Override["Command-line Overrides"]
    end

    subgraph "Object Registry"
        RegisterDecorator["@register decorator"]
        ObjectMapping["Name → Object Mapping"]
    end

    subgraph "Object Loading"
        LoadItem["load_item() function"]
        ObjectCache["Object Cache"]
    end

    Scripts["Python Scripts\n(scripts/*.py)"] -->|"@hydra.main"| ConfigComposition
    TrainConfig & EvalConfig & ModelConfig & TaskConfig --> ConfigComposition
    Override -->|"CLI arguments"| ConfigComposition
    ConfigComposition -->|"Resolved Config"| LoadItem
    RegisterDecorator -->|"Registers functions"| ObjectMapping
    ObjectMapping -->|"Looks up constructor"| LoadItem
    LoadItem -->|"Creates or retrieves"| ObjectCache
    ObjectCache -->|"Returns"| RuntimeObjects["Runtime Objects\n(models, datasets, environments)"]
```

Sources: [README.md:83-93]()

## Configuration File Structure

Configurations are defined in YAML files organized by purpose and task:

```
configs/
├── toxicity/             # Reddit comments task
│   ├── train_iql.yaml    # ILQL training configuration
│   ├── train_bc.yaml     # Behavior cloning training configuration
│   ├── eval_policy.yaml  # Policy evaluation configuration
│   ├── model/            # Model-specific configurations
│   │   ├── per_token_iql.yaml
│   │   └── ...
│   └── ...
├── wordle/               # Wordle task configurations
├── visdial/              # Visual Dialogue task configurations
└── ...
```

Each script is associated with a specific config file. The config specifies which models, datasets, and evaluators to load and their hyperparameters. For example, a training configuration might look like:

```yaml
# Example train_iql.yaml (simplified)
model:
  name: per_token_iql     # References a model configuration
  load:
    checkpoint_path: null
    strict_load: true
  # Model-specific parameters...

train_dataset:
  name: toxicity_list_dataset  # References a dataset configuration
  cache_id: train_dataset      # For object caching
  # Dataset parameters...

train:
  epochs: 2
  bsize: 32
  lr: 1e-6
  # Other training parameters...
```

Sources: [README.md:75-82](), [README.md:83-93]()

## Hydra Integration

The codebase uses [Hydra](https://hydra.cc/) for configuration management. Scripts are decorated with `@hydra.main` to integrate with the configuration system:

```python
@hydra.main(config_path="../../config/toxicity", config_name="train_iql")
def main(config):
    # Script implementation using config...
```

Hydra provides powerful features:

1. **Configuration composition**: Combine multiple configuration files
2. **Command-line overrides**: Override config values from the command line
3. **Configuration validation**: Ensure required parameters are provided

To override configuration values when running a script:

```bash
python script_name.py train.bsize=5 train.lr=1e-6 wandb.use_wandb=false
```

Sources: [README.md:41-44]()

## Object Registration and Loading

The configuration system uses a registration mechanism to map configuration names to implementation code:

```mermaid
flowchart LR
    subgraph "Configuration"
        Config["YAML Config\nname: object_type"]
    end

    subgraph "Registration System"
        RegisterDecorator["@register('object_type')"]
        LoadFunction["load_object_type(config, ...)"]
        LoadItem["load_item(config)"]
    end

    subgraph "Runtime"
        Object["Instantiated Object"]
    end

    Config -->|"Parsed by Hydra"| LoadItem
    LoadItem -->|"Looks up by name"| LoadFunction
    RegisterDecorator -->|"Registers"| LoadFunction
    LoadFunction -->|"Constructs"| Object
```

The system works through several key components:

1. **Registration Functions**: The files `src/load_objects.py`, `src/wordle/load_objects.py`, `src/visdial/load_objects.py`, and `src/toxicity/load_objects.py` contain functions decorated with `@register('name')` that define how to load each type of object.

2. **The `load_item` Function**: This central function dispatches to the appropriate registered loader based on the configuration's `name` field.

For example, registering a dataset loader looks like this:

```python
@register('vis_dial_list_dataset')
def load_vis_list_dataset(config, device, verbose=True):
    vd = load_item(config['data'], verbose=verbose)
    token_reward = load_item(config['token_reward'], device, verbose=verbose)
    return VisDialListDataset(vd, max_len=config['max_len'], 
                              token_reward=token_reward, 
                              top_p=config['top_p'], 
                              bottom_p=config['bottom_p'])
```

This pattern ensures that objects can be created dynamically from configuration, with all dependencies properly resolved.

Sources: [README.md:87-93](), [src/visdial/load_objects.py:33-40]()

## Object Caching

The configuration system implements caching to avoid recreating the same objects multiple times. This is controlled through the `cache_id` attribute in configurations:

```yaml
train_dataset:
  name: toxicity_list_dataset
  cache_id: train_dataset  # Caching identifier
  # Other parameters...

eval_dataset:
  name: toxicity_list_dataset
  cache_id: train_dataset  # Same cache_id = reuse the same object
  # Parameters can differ, but only the first loaded instance matters
```

When an object with a specific `cache_id` is first created, it's stored in a cache. Subsequent requests for objects with the same `cache_id` return the cached instance rather than creating a new one. This is particularly useful for large datasets and models that would be expensive to initialize multiple times.

Sources: [README.md:89-91]()

## Creating New Configurations

To create a new configuration for a custom experiment:

1. Create or modify a YAML configuration file in the appropriate directory
2. Ensure all required components (model, dataset, etc.) are properly configured
3. Run your script with the new configuration, providing any additional overrides as needed

For all configurations, paths should be specified relative to the repository root.

Sources: [README.md:93]()

## Example Configuration Workflow

When working with the ILQL codebase, a typical workflow might look like:

1. Train a behavior cloning (BC) model:
   ```bash
   cd scripts/train/toxicity/
   python train_bc.py
   ```

2. Convert the BC checkpoint for use with offline RL:
   ```bash
   cd ../data/
   python convert_bc.py --load ../../outputs/toxicity/model.pkl --save ../../outputs/toxicity/model_converted.pkl
   ```

3. Train an ILQL model starting from the BC checkpoint:
   ```bash
   cd ../train/
   python train_iql.py model.load.checkpoint_path=outputs/toxicity/model_converted.pkl model.load.strict_load=false train.loss.awac_weight=0.0
   ```

This workflow demonstrates how the configuration system makes it easy to define and modify experiments through configuration rather than code changes.

Sources: [README.md:48-73]()

## Task-Specific Configuration Examples

Different tasks in the codebase (Wordle, Visual Dialogue, Reddit/Toxicity) have their own specific configuration structures. Here's an example of how task-specific parameters are configured:

```mermaid
flowchart TD
    subgraph "Task Configuration"
        TaskConfig["Task Config YAML"]
    end

    subgraph "Environment Configuration"
        EnvDataset["Dataset Configuration"]
        EnvParams["Environment Parameters"]
        RewardConfig["Reward Configuration"]
    end

    subgraph "Model Configuration"
        ModelArch["Model Architecture"]
        ModelParams["Model Parameters"]
        TrainingParams["Training Parameters"]
    end

    subgraph "Evaluation Configuration"
        EvalMetrics["Evaluation Metrics"]
        EvalParams["Evaluation Parameters"]
    end

    TaskConfig --> EnvDataset & EnvParams & RewardConfig
    TaskConfig --> ModelArch & ModelParams & TrainingParams
    TaskConfig --> EvalMetrics & EvalParams

    RegistrySystem["Object Registry System"] --> RuntimeObjects["Task-Specific Objects"]
    TaskConfig -->|"Processed by"| RegistrySystem
```

For example, the Visual Dialogue task might have specific environment parameters like `yn_reward` and `yn_reward_kind` that control penalties for yes/no questions, while the Reddit/Toxicity task might have parameters for controlling the toxicity reward function.

Sources: [README.md:772-809](), [README.md:1013-1040]()

## Command-Line Usage

The configuration system integrates with command-line arguments through Hydra, allowing researchers to:

1. Override any configuration parameter via command line:
   ```bash
   python script_name.py train.bsize=5 train.lr=1e-6
   ```

2. Toggle specific features on or off:
   ```bash
   python script_name.py wandb.use_wandb=false
   ```

3. Run distributed training across multiple GPUs:
   ```bash
   python -m torch.distributed.launch --nproc_per_node 4 --use_env script_name.py
   ```

These capabilities make it easy to modify experimental settings without editing configuration files.

Sources: [README.md:41-46]()

---

