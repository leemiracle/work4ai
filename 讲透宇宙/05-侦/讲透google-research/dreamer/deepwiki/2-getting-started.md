<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers how to train and use Dreamer agents, including installation, command-line usage, configuration management, and development workflows. For detailed information about the core architecture and model components, see [Core Architecture](#3). For environment management and control systems, see [Control System](#4).

## Purpose and Scope

Dreamer is a reinforcement learning agent that learns behaviors through latent imagination in a learned world model. This page provides practical instructions for setting up the environment, running training experiments, and configuring the system for different tasks and environments.

## Installation and Dependencies

Dreamer requires specific TensorFlow versions and supporting packages for reinforcement learning environments.

### Required Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorflow-gpu` | 1.13.1 | Core deep learning framework |
| `tensorflow_probability` | 0.6.0 | Probability distributions |
| `dm_control` | Latest | DeepMind Control Suite environments |
| `gym` | Latest | OpenAI Gym environments |
| `imageio` | Latest | Image I/O operations |
| `matplotlib` | Latest | Visualization |
| `ruamel.yaml` | Latest | YAML configuration parsing |
| `scikit-image` | Latest | Image processing |
| `scipy` | Latest | Scientific computing |

The system was tested under Ubuntu 18. For `dm_control`, the `egl` rendering option is recommended for headless operation.

**Sources:** [README.md:89-96]()

## Training Workflow Overview

The Dreamer training system follows a modular workflow from command-line invocation through configuration to model training.

### Training Pipeline

```mermaid
flowchart TD
    CLI["python3 -m dreamer.scripts.train"] --> ARGS["Command Arguments"]
    ARGS --> LOGDIR["--logdir"]
    ARGS --> PARAMS["--params"]
    ARGS --> RUNS["--num_runs / --resume_runs"]
    
    PARAMS --> CONFIG["Configuration System"]
    CONFIG --> DEFAULTS["defaults: [dreamer, debug]"]
    CONFIG --> TASKS["tasks: [dummy, walker_run]"]
    
    CONFIG --> TASKDEF["scripts/tasks.py"]
    CONFIG --> HYPERPARAMS["scripts/configs.py"]
    
    TASKDEF --> ENV["Environment Setup"]
    HYPERPARAMS --> MODEL["Model Configuration"]
    
    ENV --> TRAIN["Training Loop"]
    MODEL --> TRAIN
    LOGDIR --> TRAIN
```

**Sources:** [README.md:51-76]()

## Command-Line Interface

The main entry point is the `dreamer.scripts.train` module, which accepts configuration through command-line parameters.

### Basic Training Command Structure

```bash
python3 -m dreamer.scripts.train --logdir <output_directory> \
  --params '<yaml_configuration>' \
  [--num_runs <number>] [--resume_runs <boolean>]
```

### Parameter Configuration Format

The `--params` argument accepts YAML-formatted configuration with these key sections:

```yaml
{
  defaults: [dreamer, debug],  # Base configuration sets
  tasks: [dummy],             # Environment task names
  # Additional overrides as needed
}
```

**Sources:** [README.md:54-56]()

## Environment-Specific Examples

Dreamer supports multiple environment types through different configuration presets.

### Configuration Examples by Environment Type

```mermaid
graph TD
    TRAIN["dreamer.scripts.train"] --> DEBUG["Debug Environment"]
    TRAIN --> CONTROL["Control Tasks"]
    TRAIN --> ATARI["Atari Games"]
    TRAIN --> DMLAB["DeepMind Lab"]
    
    DEBUG --> DEBUGCONFIG["defaults: [dreamer, debug]<br/>tasks: [dummy]"]
    CONTROL --> CONTROLCONFIG["defaults: [dreamer]<br/>tasks: [walker_run]"]
    ATARI --> ATARICONFIG["defaults: [dreamer, pcont, discrete, atari]<br/>tasks: [atari_boxing]"]
    DMLAB --> DMLABCONFIG["defaults: [dreamer, discrete]<br/>tasks: [dmlab_collect]"]
    
    DEBUGCONFIG --> TASKSFILE["scripts/tasks.py"]
    CONTROLCONFIG --> TASKSFILE
    ATARICONFIG --> TASKSFILE
    DMLABCONFIG --> TASKSFILE
    
    DEBUGCONFIG --> CONFIGSFILE["scripts/configs.py"]
    CONTROLCONFIG --> CONFIGSFILE
    ATARICONFIG --> CONFIGSFILE
    DMLABCONFIG --> CONFIGSFILE
```

### Example Commands

| Environment | Command |
|-------------|---------|
| **Debug/Development** | `python3 -m dreamer.scripts.train --logdir ./logdir/debug --params '{defaults: [dreamer, debug], tasks: [dummy]}' --num_runs 1000 --resume_runs False` |
| **Control Tasks** | `python3 -m dreamer.scripts.train --logdir ./logdir/control --params '{defaults: [dreamer], tasks: [walker_run]}'` |
| **Atari Games** | `python3 -m dreamer.scripts.train --logdir ./logdir/atari --params '{defaults: [dreamer, pcont, discrete, atari], tasks: [atari_boxing]}'` |
| **DeepMind Lab** | `python3 -m dreamer.scripts.train --logdir ./logdir/dmlab --params '{defaults: [dreamer, discrete], tasks: [dmlab_collect]}'` |

**Sources:** [README.md:54-72]()

## Configuration System

The configuration system uses two primary files to define tasks and hyperparameters.

### Configuration File Structure

```mermaid
graph LR
    PARAMS["--params YAML"] --> DEFAULTS["defaults: [...]"]
    PARAMS --> TASKS["tasks: [...]"]
    PARAMS --> OVERRIDES["Direct Overrides"]
    
    DEFAULTS --> CONFIGSPY["scripts/configs.py"]
    TASKS --> TASKSPY["scripts/tasks.py"]
    
    CONFIGSPY --> HYPERPARAMS["Model Parameters<br/>Training Settings<br/>Network Architecture"]
    TASKSPY --> ENVCONFIG["Environment Setup<br/>Task Definitions<br/>Reward Functions"]
    
    OVERRIDES --> HYPERPARAMS
    OVERRIDES --> ENVCONFIG
```

### Key Configuration Files

- **`scripts/tasks.py`**: Contains environment task definitions and setup
- **`scripts/configs.py`**: Contains hyperparameter configurations and model settings

### Configuration Defaults

Common configuration sets include:

| Default Set | Purpose |
|-------------|---------|
| `dreamer` | Base Dreamer configuration |
| `debug` | Smaller config for development |
| `pcont` | Predict continuation for episodic tasks |
| `discrete` | Discrete action space configuration |
| `atari` | Atari-specific preprocessing and settings |

**Sources:** [README.md:74-76]()

## Development Tips and Variants

### Development Optimizations

- **Quick Development**: Add `debug` to defaults list for smaller configuration and faster iteration
- **Unique Logdirs**: Use `--resume_runs False` and `--num_runs 1000` for automatic unique log directories
- **Value Function Ablation**: Add `value_head: False` to disable value function training
- **PlaNet Baseline**: Use specific parameters to train the PlaNet baseline model

### Model Variants

```mermaid
graph TD
    DREAMER["Base Dreamer"] --> VARIANTS["Model Variants"]
    
    VARIANTS --> NOVALUE["No Value Function<br/>value_head: False"]
    VARIANTS --> PLANET["PlaNet Baseline<br/>train_planner: cem<br/>test_planner: cem<br/>planner_objective: reward<br/>action_head: False<br/>value_head: False<br/>imagination_horizon: 0"]
    
    DREAMER --> DEBUG["Debug Mode<br/>defaults: [dreamer, debug]"]
    
    NOVALUE --> CONFIGSPY["scripts/configs.py"]
    PLANET --> CONFIGSPY
    DEBUG --> CONFIGSPY
```

### Parameter Override Examples

For specialized training configurations, parameters can be overridden in the `--params` YAML:

```yaml
{
  defaults: [dreamer],
  tasks: [walker_run],
  value_head: False,              # Disable value function
  train_planner: cem,             # Use CEM planner for training
  imagination_horizon: 0          # Disable imagination rollouts
}
```

**Sources:** [README.md:77-87]()

---

