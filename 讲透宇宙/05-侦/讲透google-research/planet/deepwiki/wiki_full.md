# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document introduces PlaNet (Deep Planning Network), a model-based reinforcement learning system for learning control policies from pixel observations. This overview covers the system's purpose, high-level architecture, and key components to provide context for the detailed documentation in subsequent sections.

For specific installation instructions, see [Installation and Setup](#1.1). For getting started with training, see [Quick Start Guide](#1.2). For detailed configuration options, see [Configuration System](#2).

## What is PlaNet

PlaNet is a purely model-based reinforcement learning algorithm that learns to solve control tasks directly from pixel observations. Unlike model-free approaches, PlaNet first learns a latent dynamics model of the environment, then uses this model for planning to select actions.

The system works by:
1. Learning a compact latent representation of environment dynamics
2. Encoding observation history into current latent states  
3. Planning future action sequences by predicting rewards in latent space
4. Executing the first action of the best sequence found
5. Replanning after each new observation

**Key Architecture Components:**

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| State-Space Models | Learn latent dynamics | `planet/models/` |
| Environment Wrappers | Standardize diverse environments | `planet/control/wrappers.py` |
| Planning Algorithm | Cross-entropy method for action optimization | `planet/control/planning.py` |
| Training System | Model learning and data collection | `planet/training/` |
| Configuration System | Orchestrate all components | `planet/scripts/configs.py` |

Sources: [README.md:1-111](), [setup.py:24-50]()

## High-Level System Architecture

The following diagram shows the major subsystems and their relationships:

**PlaNet System Architecture**
```mermaid
graph TB
    subgraph "Entry & Config"
        A["planet.scripts.train.main()"] --> B["planet.scripts.configs"]
        B --> C["Configuration Assembly"]
    end
    
    subgraph "Model Learning"
        D["State-Space Models"] --> E["DRNN/RSSM/SSM Models"]
        F["Encoder/Decoder Networks"] --> G["conv_ha networks"]
        H["Training Loop"] --> I["Objective Computation"]
    end
    
    subgraph "Planning & Control"
        J["MPC Agent"] --> K["Cross-Entropy Planning"]
        K --> L["Model Rollouts"]
        L --> M["Action Selection"]
    end
    
    subgraph "Environment Interface"
        N["Environment Wrappers"] --> O["BatchEnv Processing"]
        O --> P["Episode Collection"]
        P --> Q["Data Storage"]
    end
    
    A --> H
    C --> D
    C --> F
    C --> J
    C --> N
    
    E --> L
    G --> L
    I --> E
    I --> G
    
    M --> O
    Q --> H
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style J fill:#f9f9f9
    style N fill:#f9f9f9
```

Sources: [README.md:26-34](), [README.md:76-82]()

## Core Components

### Model-Based Learning System

PlaNet uses latent state-space models to learn environment dynamics. The system supports three model architectures accessible via the `model` configuration parameter:

- **DRNN**: Doubly Recurrent Neural Network in `planet.models.drnn`
- **RSSM**: Recurrent State-Space Model in `planet.models.rssm` 
- **SSM**: State-Space Model in `planet.models.ssm`

These models encode observations using convolutional networks (`conv_ha` encoder/decoder) and maintain latent state representations for planning.

### Planning and Control

The planning system uses Model Predictive Control (MPC) with cross-entropy method optimization:

- `MPCAgent` class orchestrates planning and action selection
- `cross_entropy_method()` function optimizes action sequences
- Planning occurs in learned latent space for computational efficiency

### Configuration Management  

The `planet.scripts.configs` module provides the central configuration system that orchestrates all components:

- `default()` function returns standard configuration
- `debug()` function provides faster configuration for development
- Task definitions in `planet.scripts.tasks` specify environment setups

Sources: [README.md:46-68](), [README.md:76-83]()

## System Data Flow

**PlaNet Training and Control Flow**
```mermaid
graph LR
    subgraph "Environment"
        A["dm_control/gym envs"] --> B["planet.control.wrappers"]
        B --> C["BatchEnv"]
    end
    
    subgraph "Model Training"  
        D["Episode Data"] --> E["planet.training.trainer"]
        E --> F["Model Forward Pass"]
        F --> G["Objective Loss"]
        G --> H["Parameter Updates"]
    end
    
    subgraph "Control Loop"
        I["Current State"] --> J["planet.control.planning.cross_entropy_method()"]
        J --> K["Action Sequences"]
        K --> L["Model Rollouts"] 
        L --> M["Best Action"]
    end
    
    C --> D
    H --> L
    M --> A
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9  
    style J fill:#f9f9f9
```

The system alternates between:
1. **Model Learning**: Using collected episodes to train latent dynamics models
2. **Planning**: Using learned models to plan optimal action sequences  
3. **Execution**: Taking actions in environment and collecting new data

Sources: [README.md:30-34]()

## Entry Points and Usage

The primary entry point is `planet.scripts.train.main()`, which can be invoked via:

```bash
python3 -m planet.scripts.train --logdir /path/to/logdir --params '{tasks: [cheetah_run]}'
```

Key command-line options:
- `--logdir`: Directory for saving models and summaries
- `--params`: YAML dictionary overriding default configuration
- `--config`: Choose configuration preset (`default` or `debug`)

The `--params` argument allows modifying any configuration value defined in `planet.scripts.configs.default()`.

Sources: [README.md:46-71]()

## Package Structure

PlaNet is organized into focused modules:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `scripts/` | Entry points and configuration | `train.py`, `configs.py`, `tasks.py` |
| `models/` | State-space model architectures | `drnn.py`, `rssm.py`, `ssm.py` |
| `networks/` | Neural network components | `feed_forward.py`, `conv_ha.py` |
| `control/` | Environment and planning systems | `wrappers.py`, `planning.py` |
| `training/` | Training infrastructure | `trainer.py`, `objectives.py` |
| `tools/` | Utilities and data structures | `attr_dict.py`, `summary.py` |

Sources: [README.md:77-82](), [setup.py:42]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/scripts/train.py](planet/scripts/train.py)
- [setup.py](setup.py)

</details>



This document covers the installation of PlaNet (Deep Planning Network) and its dependencies, along with an overview of the basic package structure. It provides the foundational setup required to run model-based reinforcement learning experiments with PlaNet.

For information about running your first experiments, see [Quick Start Guide](#1.2). For detailed configuration options, see [Configuration System](#2).

## System Requirements

PlaNet requires specific versions of TensorFlow and related dependencies for compatibility with its model architectures and training procedures. The system is designed to work with both Python 2 and Python 3 environments.

**Required Python Version:**
- Python 2.7+ or Python 3.6+

**Hardware Requirements:**
- GPU recommended for training (CUDA-compatible)
- Minimum 8GB RAM
- Sufficient disk space for experiment logs and datasets

Sources: [setup.py:44-45]()

## Installation Process

### Standard Installation

Install PlaNet directly from the repository using pip:

```bash
pip install git+https://github.com/google-research/planet.git
```

### Development Installation

For development or modification of PlaNet code:

```bash
git clone https://github.com/google-research/planet.git
cd planet
pip install -e .
```

The package is registered as `planetrl` in the Python package index, as defined in the setup configuration.

Sources: [setup.py:25]()

## Core Dependencies

PlaNet relies on several key dependencies that enable its model-based reinforcement learning capabilities:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `tensorflow-gpu` | 1.13.1 | Core deep learning framework |
| `tensorflow_probability` | 0.6.0 | Probabilistic modeling components |
| `dm_control` | Latest | DeepMind Control Suite environments |
| `gym` | Latest | OpenAI Gym environment interface |
| `matplotlib` | Latest | Visualization and plotting |
| `scikit-image` | Latest | Image processing utilities |
| `scipy` | Latest | Scientific computing functions |
| `ruamel.yaml` | Latest | YAML configuration parsing |

The specific TensorFlow versions are critical for compatibility with PlaNet's model implementations and should not be modified without extensive testing.

Sources: [setup.py:32-41]()

## Package Structure Overview

The PlaNet codebase is organized into a modular structure that separates core functionality from configuration and utilities:

### Package Structure Diagram

```mermaid
graph TD
    root["planet/"] --> scripts["scripts/"]
    root --> control["control/"]  
    root --> models["models/"]
    root --> networks["networks/"]
    root --> tools["tools/"]
    root --> training["training/"]

    scripts --> train_py["train.py"]
    scripts --> configs_py["configs.py"]
    
    models --> cell_py["cell.py"]
    models --> ssm_py["ssm.py"]
    models --> rssm_py["rssm.py"]
    
    control --> wrappers_py["wrappers.py"]
    control --> simulate_py["simulate.py"]
    
    networks --> basic_py["basic.py"]
    networks --> conv_ha_py["conv_ha.py"]
    
    tools --> attr_dict_py["attr_dict.py"]
    tools --> numpy_episodes_py["numpy_episodes.py"]
    
    training --> define_model_py["define_model.py"]
    training --> utility_py["utility.py"]
```

### Key Entry Points

The primary entry point for PlaNet training is the `train.py` script, which orchestrates the entire training process:

```bash
python3 -m planet.scripts.train --logdir /path/to/logdir --config default
```

Sources: [planet/scripts/train.py:19-22]()

## Installation Verification

### Basic Import Test

Verify the installation by testing core imports:

```python
import planet
from planet import tools
from planet import training
from planet.scripts import configs
```

### Training Script Verification

Test that the training script can be invoked with the debug configuration:

```bash
python3 -m planet.scripts.train \
    --logdir /tmp/planet_test \
    --resume_runs False \
    --num_runs 1 \
    --config debug \
    --params '{tasks: [dummy]}'
```

This command uses the debug configuration with minimal resource requirements to verify the installation.

Sources: [planet/scripts/train.py:24-31]()

## System Integration Architecture

The installation connects to PlaNet's modular architecture through well-defined interfaces:

### Installation to System Flow

```mermaid
graph LR
    install["pip install planetrl"] --> import_planet["import planet"]
    import_planet --> train_script["planet.scripts.train"]
    train_script --> config_system["configs.default/debug"]
    config_system --> model_selection["Model Architecture Selection"]
    config_system --> env_setup["Environment Setup"]
    
    model_selection --> drnn["DRNN Cell"]
    model_selection --> rssm["RSSM Cell"]
    model_selection --> ssm["SSM Cell"]
    
    env_setup --> dm_control["dm_control environments"]
    env_setup --> gym_env["gym environments"]
    
    train_script --> training_loop["training.utility.train"]
    training_loop --> model_training["Model Training"]
    training_loop --> episode_collection["Episode Collection"]
```

### Configuration System Integration

The installation enables access to PlaNet's configuration-driven architecture, where all components are orchestrated through the `configs` module:

```mermaid
graph TD
    setup_py["setup.py"] --> dependencies["Install Dependencies"]
    dependencies --> planet_package["planet package available"]
    
    planet_package --> train_main["planet.scripts.train.main"]
    train_main --> config_selection["getattr(configs, args.config)"]
    
    config_selection --> default_config["configs.default"]
    config_selection --> debug_config["configs.debug"]
    
    default_config --> model_config["Model Configuration"]
    default_config --> task_config["Task Configuration"] 
    default_config --> training_config["Training Configuration"]
    
    model_config --> tensorflow_deps["tensorflow-gpu==1.13.1"]
    model_config --> tfp_deps["tensorflow_probability==0.6.0"]
    
    task_config --> dm_control_dep["dm_control"]
    task_config --> gym_dep["gym"]
```

Sources: [setup.py:24-50](), [planet/scripts/train.py:58-75]()

## Environment Dependencies

### DeepMind Control Suite

PlaNet integrates with `dm_control` for continuous control tasks. The installation automatically includes this dependency for tasks like:
- Cheetah running
- Cartpole balancing  
- Walker locomotion

### OpenAI Gym

The `gym` dependency enables compatibility with the broader reinforcement learning ecosystem and provides additional environment options.

### Graphics and Visualization

The `matplotlib` dependency is configured with the 'Agg' backend for headless rendering, enabling summary generation in distributed training environments.

Sources: [setup.py:33-37](), [planet/scripts/train.py:47-48]()

## Next Steps

After successful installation:

1. **Configuration**: Explore the configuration system in [Configuration Overview](#2.1)
2. **First Training Run**: Follow the [Quick Start Guide](#1.2)
3. **Model Selection**: Learn about available models in [Model Architecture Overview](#3.1)
4. **Environment Setup**: Configure environments using [Task and Environment Configuration](#2.3)

The installation provides access to all of PlaNet's capabilities, from basic model training to advanced planning and control experiments.

Sources: [planet/scripts/train.py:90-113]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [planet/scripts/test_planet.py](planet/scripts/test_planet.py)
- [planet/scripts/train.py](planet/scripts/train.py)

</details>



This guide provides the essential steps to get PlaNet running for the first time. It covers basic training commands, configuration options, and common usage patterns. For detailed information about the configuration system, see [Configuration System](#2). For comprehensive model architecture details, see [Models](#3).

## Basic Training Command

The simplest way to start training a PlaNet agent is with the following command:

```bash
python3 -m planet.scripts.train --logdir /path/to/logdir --params '{tasks: [cheetah_run]}'
```

This command initiates training on the `cheetah_run` task with default parameters. The system will:
1. Load the default configuration from `planet.scripts.configs`
2. Initialize the selected model architecture
3. Collect initial episodes for training
4. Begin the training loop with model learning and planning

**Training Command Flow**

```mermaid
graph TD
    A["python3 -m planet.scripts.train"] --> B["train.main()"]
    B --> C["argparse.ArgumentParser"]
    C --> D["args.config = 'default'"]
    C --> E["args.params = yaml.safe_load()"]
    C --> F["args.logdir"]
    
    D --> G["getattr(configs, args.config)"]
    G --> H["configs.default()"]
    
    E --> I["tools.AttrDict(params)"]
    I --> J["config.tasks = [cheetah_run]"]
    
    H --> K["training.utility.collect_initial_episodes()"]
    K --> L["training.utility.train()"]
    L --> M["training.define_model()"]
    
    F --> N["training.Experiment()"]
    N --> O["process() function"]
    O --> K
```

Sources: [planet/scripts/train.py:15-114](), [README.md:46-71]()

## Command Structure

The `train.py` script accepts several command-line arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--logdir` | Required | Directory for logs, checkpoints, and results |
| `--config` | `'default'` | Configuration function from `scripts/configs.py` |
| `--params` | `'{}'` | YAML-formatted parameter overrides |
| `--num_runs` | `1` | Number of training runs to execute |
| `--resume_runs` | `True` | Whether to resume incomplete runs |
| `--ping_every` | `0` | Conflict prevention for multiple workers |

### Parameter Override Format

Parameters are passed as YAML-formatted dictionaries. Common examples:

```bash
# Single task
--params '{tasks: [cheetah_run]}'

# Multiple tasks  
--params '{tasks: [cheetah_run, cup_catch]}'

# Override model architecture
--params '{tasks: [cheetah_run], model: rssm}'

# Debug configuration with custom parameters
--params '{tasks: [cheetah_run], max_steps: 100, batch_size: 10}'
```

Sources: [planet/scripts/train.py:90-113](), [README.md:48-68]()

## Configuration Options

**Configuration System Architecture**

```mermaid
graph TD
    A["--config argument"] --> B{Config Selection}
    B -->|"'default'"| C["configs.default()"]
    B -->|"'debug'"| D["configs.debug()"]
    
    C --> E["Default Parameters"]
    D --> F["Debug Parameters"]
    
    G["--params YAML"] --> H["Parameter Overrides"]
    H --> I["tools.AttrDict.merge()"]
    
    E --> I
    F --> I
    I --> J["Final Configuration"]
    
    J --> K["Model Selection"]
    J --> L["Task Loading"]  
    J --> M["Training Setup"]
    
    K --> N["model: 'drnn'|'rssm'|'ssm'"]
    L --> O["tasks.DMCONTROL_TASKS"]
    L --> P["tasks.GYM_TASKS"]
```

Sources: [planet/scripts/train.py:58-74](), [planet/scripts/configs.py]()

### Available Configurations

- **`default`**: Full training configuration suitable for production runs
- **`debug`**: Reduced episode length, batch size, and frequent data collection for development

### Debug Mode

For development and testing, use the debug configuration:

```bash
python3 -m planet.scripts.train \
    --logdir /path/to/logdir \
    --config debug \
    --params '{tasks: [cheetah_run]}'
```

Debug mode reduces computational requirements by:
- Shorter episode lengths
- Smaller batch sizes  
- More frequent data collection
- Faster iteration through code paths

Sources: [README.md:84-93](), [planet/scripts/test_planet.py:33-79]()

## Common Tasks and Experiments

### Available Tasks

Tasks are defined in `planet.scripts.tasks` and include:

- **DeepMind Control Suite**: `cheetah_run`, `cup_catch`, `walker_walk`, etc.
- **OpenAI Gym**: Various gym environments
- **Dummy Environment**: `dummy` for testing

### Experiment Configurations

The following parameter combinations reproduce experiments from the PlaNet paper:

| Experiment | Parameters |
|------------|------------|
| Standard PlaNet | `'{tasks: [cheetah_run]}'` |
| Random data collection | `'{tasks: [cheetah_run], planner_iterations: 0, train_action_noise: 1.0}'` |
| Purely deterministic | `'{tasks: [cheetah_run], mean_only: True, divergence_scale: 0.0}'` |
| Purely stochastic | `'{tasks: [cheetah_run], model: ssm}'` |
| Multi-task training | `'{tasks: [cheetah_run, cup_catch], collect_every: 30000}'` |

Sources: [README.md:57-71]()

## Environment Isolation Options

PlaNet supports different environment isolation modes:

```bash
# Process isolation (default, recommended)
--params '{isolate_envs: process}'

# Thread isolation (some environments work better)  
--params '{isolate_envs: thread}'

# No isolation (fastest, may have issues)
--params '{isolate_envs: none}'
```

Sources: [README.md:91-93](), [planet/scripts/test_planet.py:40-127]()

## Development Tips

### Multiple Runs
```bash
# Automatically start new runs in subdirectories
--num_runs 1000 --resume_runs False
```

### Quick Debugging
```bash
# Fast iteration for development
python3 -m planet.scripts.train \
    --logdir /path/to/logdir \
    --config debug \
    --num_runs 1000 \
    --resume_runs False \
    --params '{tasks: [dummy], max_steps: 30}'
```

### Output Interpretation

- The system prints `nan` for iterations where no summaries were computed
- Training progress is logged to TensorBoard-compatible summaries
- Model checkpoints are saved in the specified `logdir`

Sources: [README.md:84-93](), [planet/scripts/train.py:77-88]()

## Next Steps

Once you have basic training running:

1. **Configuration Deep Dive**: See [Configuration System](#2) for comprehensive parameter tuning
2. **Model Architecture**: Learn about different models in [Models](#3) 
3. **Custom Environments**: Add new tasks using [Task and Environment Configuration](#2.3)
4. **Training Monitoring**: Understand metrics and summaries in [Monitoring and Summaries](#4.2)
5. **Advanced Planning**: Explore planning algorithms in [Planning and Control](#5.3)

Sources: [README.md:76-83]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/drnn.py](planet/models/drnn.py)
- [planet/scripts/configs.py](planet/scripts/configs.py)

</details>



The Configuration System serves as the central orchestrator for all components in PlaNet, providing a unified interface for configuring models, training schedules, data processing, and task definitions. This system transforms user parameters into a comprehensive configuration object that controls every aspect of the training and evaluation process.

For information about model architectures themselves, see [Models](#3). For details about training execution, see [Training System](#4). For environment handling specifics, see [Control and Environment System](#5).

## Configuration Architecture Overview

The configuration system follows a hierarchical assembly pattern where specialized configuration functions build different aspects of the system configuration:

**Configuration Assembly Architecture**
```mermaid
graph TD
    A["default()"] --> B["_data_processing()"]
    A --> C["_model_components()"]
    A --> D["_tasks()"]  
    A --> E["_loss_functions()"]
    A --> F["_training_schedule()"]
    
    G["debug()"] --> H["Parameter Defaults"]
    G --> A
    
    B --> I["tools.AttrDict config"]
    C --> I
    D --> I
    E --> I
    F --> I
    
    I --> J["Complete Configuration Object"]
    
    subgraph "Data Processing Config"
        K["batch_shape"]
        L["preprocess_fn"] 
        M["data_loader"]
        N["bound_action"]
    end
    
    subgraph "Model Components Config"
        O["cell (SSM/RSSM/DRNN)"]
        P["encoder/decoder"]
        Q["heads"]
        R["activation"]
    end
    
    subgraph "Task Config"
        S["tasks list"]
        T["isolate_envs"]
        U["state_components"]
    end
    
    B --> K
    B --> L
    B --> M  
    B --> N
    
    C --> O
    C --> P
    C --> Q
    C --> R
    
    D --> S
    D --> T
    D --> U
```

The system uses `tools.AttrDict` as the primary configuration container, which provides both dictionary and attribute access patterns. Each configuration function receives the growing configuration object and user parameters, then adds its specific settings.

Sources: [planet/scripts/configs.py:41-49](), [planet/scripts/configs.py:52-77]()

## Configuration Process Flow

The configuration process follows a specific sequence that builds dependencies correctly:

**Configuration Flow and Dependencies**
```mermaid
graph LR
    subgraph "Input"
        A["User Parameters"] --> B["params object"]
    end
    
    subgraph "Core Assembly"
        B --> C["default(config, params)"]
        C --> D["_data_processing()"]
        D --> E["_model_components()"]  
        E --> F["_tasks()"]
        F --> G["_loss_functions()"]
        G --> H["_training_schedule()"]
    end
    
    subgraph "Configuration Binding"
        I["tools.bind()"] --> J["Configured Functions"]
        K["ACTIVATIONS dict"] --> L["Activation Selection"]
        M["getattr(networks, ...)"] --> N["Network Selection"]
        O["getattr(models, ...)"] --> P["Model Selection"]
    end
    
    subgraph "Output"
        H --> Q["Complete config object"]
        Q --> R["Training System"]
        Q --> S["Model System"]
        Q --> T["Environment System"]
    end
    
    E --> I
    E --> K
    E --> M
    E --> O
```

The `tools.bind()` function is extensively used to create partially applied functions with configuration baked in, enabling lazy evaluation and consistent parameterization across the system.

Sources: [planet/scripts/configs.py:41-49](), [planet/scripts/configs.py:84-87](), [planet/scripts/configs.py:112-116]()

## Data Processing Configuration

The `_data_processing()` function configures the entire data pipeline:

| Configuration Item | Purpose | Default/Options |
|-------------------|---------|-----------------|
| `batch_shape` | Batch dimensions for training | `(50, 50)` |
| `num_chunks` | Data chunking strategy | `1` |
| `preprocess_fn` | Image preprocessing | `tools.preprocess.preprocess` with configurable bits |
| `postprocess_fn` | Image postprocessing | `tools.preprocess.postprocess` |
| `data_loader` | Episode loading strategy | `cache`, `recent`, `reload`, `dummy` |
| `bound_action` | Action bounding strategy | `clip` |

The data loader selection supports different loading strategies through a dictionary lookup:

```python
config.data_loader = {
    'cache': tools.bind(tools.numpy_episodes.cache_loader, ...),
    'recent': tools.bind(tools.numpy_episodes.recent_loader, ...),
    'reload': tools.numpy_episodes.reload_loader,
    'dummy': tools.numpy_episodes.dummy_loader,
}[params.get('loader', 'recent')]
```

Sources: [planet/scripts/configs.py:80-103]()

## Model Components Configuration

The `_model_components()` function handles the most complex configuration decisions, selecting and configuring model architectures:

**Model Selection Logic**
```mermaid
graph TD
    A["params.get('model', 'rssm')"] --> B{Model Type}
    
    B -->|"model == 'ssm'"| C["models.SSM"]
    B -->|"model == 'rssm'"| D["models.RSSM"] 
    B -->|"model == 'drnn'"| E["models.DRNN"]
    
    C --> F["tools.bind(models.SSM, state_size, size, ...)"]
    D --> G["tools.bind(models.RSSM, state_size, size, size, ...)"]
    E --> H["tools.bind(models.DRNN, state_size, size, size, ...)"]
    
    F --> I["config.cell"]
    G --> I
    H --> I
    
    subgraph "Network Configuration"
        J["getattr(networks, network_name)"] --> K["Network Selection"]
        K --> L["config.encoder"]
        K --> M["config.decoder"]
    end
    
    subgraph "Head Configuration"
        N["config.heads.image = config.decoder"]
        O["Dynamic head creation for state_components"]
    end
```

The system supports three model architectures with different parameter sets:

- **SSM**: `state_size`, `size`, `mean_only`, `activation`, `min_stddev`
- **RSSM**: `state_size`, `size`, `size`, `future_rnn`, `mean_only`, `min_stddev`, `activation`, `model_layers`
- **DRNN**: `state_size`, `size`, `size`, `mean_only`, `min_stddev`, `activation`, plus connection flags

Sources: [planet/scripts/configs.py:106-151](), [planet/scripts/configs.py:31-38]()

## Task Configuration System

The `_tasks()` function configures RL tasks and environments:

```mermaid
graph TD
    A["params.get('tasks', ['cheetah_run'])"] --> B["Task Name List"]
    B --> C["getattr(tasks_lib, name)"]
    C --> D["Task Object Creation"]
    
    D --> E{Multiple Tasks?}
    E -->|Yes| F["common_spaces_ctor()"]
    E -->|No| G["Single Task Setup"]
    
    F --> H["SelectObservations wrapper"]
    F --> I["PadActions wrapper"]
    F --> J["Unified Action Spaces"]
    
    G --> K["Direct Task Usage"]
    J --> K
    
    K --> L["config.tasks"]
    
    subgraph "Head Configuration"
        M["Task State Components"] --> N{Component Type}
        N -->|reward| O["Head Network Creation"]
        N -->|diagnostic| P["Conditional Head Creation"]
        O --> Q["config.heads[name]"]
        P --> Q
    end
    
    L --> M
```

The task system handles both single and multi-task scenarios. For multi-task setups, it ensures action space compatibility through `PadActions` wrapper and observation consistency through `SelectObservations`.

Sources: [planet/scripts/configs.py:154-176](), [planet/scripts/configs.py:158-168]()

## Training Schedule Configuration

The `_training_schedule()` function sets up comprehensive training and data collection schedules:

| Schedule Component | Purpose | Configuration |
|-------------------|---------|---------------|
| `random_collects` | Initial data collection | `_initial_collection()` |
| `train_collects` | Active training data | `_active_collection()` with train parameters |
| `test_collects` | Evaluation data | `_active_collection()` with test parameters |

**Collection Configuration Structure**
```mermaid
graph TD
    A["_training_schedule()"] --> B["_initial_collection()"]
    A --> C["_active_collection() [train]"]
    A --> D["_active_collection() [test]"]
    
    B --> E["Random seed episodes"]
    E --> F["Per-task train/test splits"]
    
    C --> G["Training collection schedule"]
    D --> H["Test collection schedule"]
    
    G --> I["_define_simulation()"]
    H --> I
    
    I --> J["Planner Configuration"]
    J --> K["control.planning.cross_entropy_method"]
    
    subgraph "Collection Parameters"
        L["horizon"]
        M["batch_size"] 
        N["objective"]
        O["action_noise"]
        P["after/every/until"]
    end
    
    I --> L
    I --> M
    I --> N
    I --> O
    I --> P
```

The collection system uses a sophisticated scheduling mechanism where simulations are defined with specific triggers (`after`, `every`, `until`) and exploration parameters.

Sources: [planet/scripts/configs.py:202-228](), [planet/scripts/configs.py:231-243](), [planet/scripts/configs.py:246-283]()

## Debug Configuration

The `debug()` function provides a fast-running configuration for development and testing:

**Debug Configuration Overrides**
```mermaid
graph LR
    A["debug(config, params)"] --> B["Debug Defaults"]
    B --> C["Small Parameters"]
    C --> D["default(config, params)"]
    D --> E["config.debug = True"]
    
    subgraph "Debug Overrides"
        F["action_repeat = 50"]
        G["num_seed_episodes = 1"]
        H["train_steps = 10"]
        I["test_steps = 10"]
        J["max_steps = 500"]
        K["model_size = 10"]
        L["state_size = 5"]
        M["batch_shape = [5, 10]"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    B --> M
```

The debug configuration dramatically reduces all size parameters while maintaining the same configuration structure, enabling rapid iteration during development.

Sources: [planet/scripts/configs.py:52-77]()

## Configuration Usage Patterns

The configuration system is typically used through the training entry point:

1. **Parameter Assembly**: User provides parameters (command line, config files)
2. **Configuration Selection**: Choose between `default()` or `debug()` 
3. **Component Configuration**: Each subsystem reads its configuration
4. **Lazy Evaluation**: `tools.bind()` creates configured functions for later use

The resulting configuration object serves as a contract between the configuration system and all other components, ensuring consistent parameterization across the entire PlaNet system.

Sources: [planet/scripts/configs.py:1-304]()

---

# Page: Configuration Overview

# Configuration Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/drnn.py](planet/models/drnn.py)
- [planet/scripts/configs.py](planet/scripts/configs.py)

</details>



This document explains PlaNet's central configuration system, which serves as the primary orchestrator for all system components. The configuration system defines how models, training schedules, data processing, tasks, and loss functions are assembled and parameterized.

For specific details about configuring individual model architectures, see [Model Configuration](#2.2). For task and environment setup, see [Task and Environment Configuration](#2.3).

## Purpose and Architecture

The configuration system in PlaNet acts as the central control hub that translates high-level parameters into concrete component specifications. It provides a declarative way to define complete experimental setups without modifying core algorithmic code.

### Configuration Flow Architecture

```mermaid
graph TD
    A["User Parameters"] --> B["configs.default()"]
    A --> C["configs.debug()"]
    
    B --> D["_data_processing()"]
    B --> E["_model_components()"]  
    B --> F["_tasks()"]
    B --> G["_loss_functions()"]
    B --> H["_training_schedule()"]
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    
    D --> I["config.batch_shape"]
    D --> J["config.preprocess_fn"]
    D --> K["config.data_loader"]
    
    E --> L["config.cell"]
    E --> M["config.encoder"]
    E --> N["config.heads"]
    
    F --> O["config.tasks"]
    F --> P["config.isolate_envs"]
    
    G --> Q["config.loss_scales"]
    G --> R["config.optimizers"]
    
    H --> S["config.train_collects"]
    H --> T["config.test_collects"]
    H --> U["config.random_collects"]
```

Sources: [planet/scripts/configs.py:41-49](), [planet/scripts/configs.py:52-77]()

## Configuration Entry Points

The configuration system provides two main entry points that create complete system configurations:

### Default Configuration

The `default()` function creates a production-ready configuration suitable for full training runs. It processes parameters through five subsystem configurators in a specific order:

| Subsystem | Function | Purpose |
|-----------|----------|---------|
| Data Processing | `_data_processing()` | Batch shapes, preprocessing, data loading |
| Model Components | `_model_components()` | Model selection, networks, heads |
| Tasks | `_tasks()` | Environment and task configuration |
| Loss Functions | `_loss_functions()` | Loss scales and optimizers |
| Training Schedule | `_training_schedule()` | Training steps and collection schedules |

### Debug Configuration

The `debug()` function creates a lightweight configuration for testing and development. It overrides key parameters with smaller values to enable rapid iteration:

```mermaid
graph LR
    A["debug()"] --> B["Parameter Overrides"]
    B --> C["action_repeat: 50"]
    B --> D["train_steps: 10"]  
    B --> E["model_size: 10"]
    B --> F["batch_shape: [5,10]"]
    
    A --> G["default()"]
    G --> H["Full Configuration"]
```

Sources: [planet/scripts/configs.py:52-77]()

## Configuration Subsystems

### Model Components Configuration

The `_model_components()` function configures the core model architecture through parameter-driven selection:

```mermaid
graph TD
    A["_model_components()"] --> B["Model Selection"]
    B --> C{"`params.model`"}
    
    C -->|"`'ssm'`"| D["models.SSM"]
    C -->|"`'rssm'`"| E["models.RSSM"] 
    C -->|"`'drnn'`"| F["models.DRNN"]
    
    A --> G["Network Selection"]
    G --> H["networks.conv_ha.encoder"]
    G --> I["networks.conv_ha.decoder"]
    
    A --> J["Head Networks"]
    J --> K["config.heads.image"]
    J --> L["config.heads[state_component]"]
    
    D --> M["config.cell"]
    E --> M
    F --> M
    
    H --> N["config.encoder"]
    I --> O["config.decoder"]
```

Sources: [planet/scripts/configs.py:106-151]()

### Task Configuration 

The `_tasks()` function processes task definitions and creates environment constructors:

```mermaid
graph TD
    A["_tasks()"] --> B["Task Loading"]
    B --> C["tasks_lib[task_name]"]
    
    A --> D["Multi-task Setup"]
    D --> E["Common Action Spaces"]
    E --> F["control.wrappers.PadActions"]
    
    A --> G["State Components"]
    G --> H["Head Network Creation"]
    H --> I["config.heads[component]"]
    
    A --> J["Environment Isolation"]
    J --> K["config.isolate_envs"]
```

Sources: [planet/scripts/configs.py:154-176]()

### Training Schedule Configuration

The `_training_schedule()` function defines the complete training and data collection pipeline:

```mermaid
graph TD
    A["_training_schedule()"] --> B["Training Steps"]
    B --> C["config.train_steps"]
    B --> D["config.test_steps"]
    
    A --> E["Collection Schedules"]
    E --> F["_initial_collection()"]
    E --> G["_active_collection()"]
    
    F --> H["config.random_collects"]
    G --> I["config.train_collects"]
    G --> J["config.test_collects"]
    
    G --> K["_define_simulation()"]
    K --> L["control.planning.cross_entropy_method"]
    K --> M["objectives_lib[objective]"]
```

Sources: [planet/scripts/configs.py:202-228](), [planet/scripts/configs.py:286-303]()

## Parameter Flow and Binding

The configuration system uses `tools.bind()` extensively to create partially applied functions that capture configuration parameters:

| Component | Binding Pattern | Purpose |
|-----------|----------------|---------|
| `config.cell` | `tools.bind(models.RSSM, state_size, ...)` | Model constructor with parameters |
| `config.preprocess_fn` | `tools.bind(tools.preprocess.preprocess, bits=...)` | Data preprocessing pipeline |
| `config.optimizers.main` | `tools.bind(tools.CustomOptimizer, ...)` | Optimizer with learning rate and clipping |
| Simulation planners | `tools.bind(control.planning.cross_entropy_method, ...)` | Planning algorithm configuration |

This binding approach allows the configuration system to prepare function calls without executing them, enabling lazy evaluation and flexible parameter passing throughout the system.

## Key Configuration Components

### AttrDict Structure

The configuration uses `tools.AttrDict` with unlocked access to allow dynamic attribute addition:

- `config.loss_scales`: Loss weighting for different components
- `config.heads`: Output head networks for different state components  
- `config.optimizers`: Optimizer configurations
- Simulation collections: `config.random_collects`, `config.train_collects`, `config.test_collects`

### Activation Functions

The system provides a registry of activation functions accessible by string names:

```python
ACTIVATIONS = {
    'relu': tf.nn.relu,
    'elu': tf.nn.elu, 
    'tanh': tf.tanh,
    'swish': lambda x: x * tf.sigmoid(x),
    'softplus': tf.nn.softplus,
    'none': None,
}
```

This enables activation function selection through the `activation` parameter without code changes.

Sources: [planet/scripts/configs.py:31-38]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/drnn.py](planet/models/drnn.py)
- [planet/models/rssm.py](planet/models/rssm.py)
- [planet/models/ssm.py](planet/models/ssm.py)
- [planet/scripts/configs.py](planet/scripts/configs.py)

</details>



This document covers the configuration of PlaNet's core model components, including state-space model architectures (DRNN, RSSM, SSM) and neural network components (encoders, decoders, head networks). Model configuration is handled through the central configuration system and determines which model architecture is used and how it is parameterized.

For information about the overall configuration system, see [Configuration Overview](#2.1). For detailed explanations of individual model architectures, see [Model Architecture Overview](#3.1) and the specific model pages [DRNN](#3.2), [RSSM](#3.3), and [SSM](#3.4).

## Configuration Flow

The model configuration process transforms user parameters into configured model components through the `_model_components` function in the configuration system.

```mermaid
graph TD
    A["User Parameters"] --> B["_model_components()"]
    B --> C["Model Selection"]
    B --> D["Network Selection"]
    B --> E["Activation Selection"]
    
    C --> F{model parameter}
    F -->|"'rssm'"| G["RSSM Configuration"]
    F -->|"'ssm'"| H["SSM Configuration"]
    F -->|"'drnn'"| I["DRNN Configuration"]
    
    D --> J["Encoder/Decoder Networks"]
    D --> K["Head Networks"]
    
    G --> L["config.cell (RSSM)"]
    H --> M["config.cell (SSM)"]
    I --> N["config.cell (DRNN)"]
    
    J --> O["config.encoder"]
    J --> P["config.decoder"]
    K --> Q["config.heads"]
    
    E --> R["config.activation"]
```

**Model Configuration Process**
Sources: [planet/scripts/configs.py:106-151]()

## Model Architecture Selection

PlaNet supports three different state-space model architectures, each with specific configuration parameters and use cases.

| Model Type | Description | Key Parameters | Configuration Function |
|------------|-------------|----------------|----------------------|
| `rssm` | Recurrent State-Space Model | `state_size`, `belief_size`, `embed_size`, `future_rnn`, `model_layers` | [planet/scripts/configs.py:130-137]() |
| `ssm` | State-Space Model | `state_size`, `embed_size` | [planet/scripts/configs.py:124-129]() |
| `drnn` | Doubly Recurrent Neural Network | `state_size`, `belief_size`, `embed_size`, connection flags | [planet/scripts/configs.py:138-148]() |

```mermaid
graph LR
    A["model parameter"] --> B{Model Type}
    
    B -->|"'rssm'"| C["models.RSSM"]
    B -->|"'ssm'"| D["models.SSM"]
    B -->|"'drnn'"| E["models.DRNN"]
    
    C --> F["RSSM Arguments"]
    F --> G["state_size"]
    F --> H["belief_size"] 
    F --> I["embed_size"]
    F --> J["future_rnn"]
    F --> K["mean_only"]
    F --> L["min_stddev"]
    F --> M["activation"]
    F --> N["model_layers"]
    
    D --> O["SSM Arguments"]
    O --> P["state_size"]
    O --> Q["embed_size"]
    O --> R["mean_only"]
    O --> S["activation"]
    O --> T["min_stddev"]
    
    E --> U["DRNN Arguments"]
    U --> V["state_size"]
    U --> W["belief_size"]
    U --> X["embed_size"]
    U --> Y["Connection Flags"]
    Y --> Z["drnn_encoder_to_decoder"]
    Y --> AA["drnn_sample_to_sample"]
    Y --> BB["drnn_sample_to_encoder"]
    Y --> CC["drnn_decoder_to_encoder"]
    Y --> DD["drnn_decoder_to_sample"]
    Y --> EE["drnn_action_to_decoder"]
```

**Model Architecture Parameter Mapping**
Sources: [planet/scripts/configs.py:124-150](), [planet/models/rssm.py:47-50](), [planet/models/ssm.py:42-44](), [planet/models/drnn.py:46-51]()

## Network Component Configuration

The configuration system sets up encoder, decoder, and head networks that work with the chosen state-space model.

```mermaid
graph TD
    A["Network Configuration"] --> B["network parameter"]
    A --> C["Head Network Setup"]
    A --> D["Activation Selection"]
    
    B --> E["getattr(networks, network)"]
    E --> F["conv_ha (default)"]
    F --> G["config.encoder"]
    F --> H["config.decoder"]
    
    C --> I["feed_forward network"]
    I --> J["num_layers"]
    I --> K["num_units"]
    I --> L["activation"]
    
    D --> M["ACTIVATIONS dict"]
    M --> N["relu (default)"]
    M --> O["elu"]
    M --> P["tanh"]
    M --> Q["swish"]
    M --> R["softplus"]
    M --> S["none"]
    
    I --> T["config.head_network"]
    T --> U["config.heads.image"]
    G --> V["Image Encoding"]
    H --> W["Image Decoding"]
    H --> U
```

**Network Component Configuration Flow**
Sources: [planet/scripts/configs.py:106-118](), [planet/scripts/configs.py:31-38]()

## Configuration Parameters

### Core Model Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | string | `'rssm'` | Model architecture type |
| `model_size` | int | `200` | Size parameter for model components |
| `state_size` | int | `30` | Dimensionality of latent state |
| `network` | string | `'conv_ha'` | Network architecture name |
| `activation` | string | `'relu'` | Activation function |
| `num_layers` | int | `3` | Number of layers in head networks |
| `num_units` | int | `300` | Number of units per layer |

### RSSM-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `future_rnn` | bool | `True` | Use RNN for future prediction |
| `model_layers` | int | `1` | Number of model layers |
| `mean_only` | bool | `False` | Use deterministic sampling |
| `min_stddev` | float | `1e-1` | Minimum standard deviation |

### DRNN-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `drnn_encoder_to_decoder` | bool | `False` | Connect encoder to decoder |
| `drnn_sample_to_sample` | bool | `True` | Connect sample to next sample |
| `drnn_sample_to_encoder` | bool | `True` | Connect sample to encoder |
| `drnn_decoder_to_encoder` | bool | `False` | Connect decoder to encoder |
| `drnn_decoder_to_sample` | bool | `True` | Connect decoder to sample |
| `drnn_action_to_decoder` | bool | `False` | Connect action to decoder |

Sources: [planet/scripts/configs.py:106-151]()

## Head Network Configuration

Head networks are configured based on the task's state components and gradient computation requirements. The system automatically creates head networks for different prediction targets.

```mermaid
graph TD
    A["Task State Components"] --> B["Head Network Creation"]
    B --> C{Component Type}
    
    C -->|"reward"| D["Reward Head"]
    C -->|"image"| E["Image Head (Decoder)"]
    C -->|"other"| F["Generic Head"]
    
    D --> G["config.heads.reward"]
    E --> H["config.heads.image"]
    F --> I["config.heads[name]"]
    
    G --> J["feed_forward network"]
    H --> K["decoder network"]
    I --> J
    
    J --> L["stop_gradient control"]
    K --> M["gradient_heads check"]
    
    L --> N["gradient_heads contains name"]
    M --> N
```

**Head Network Configuration Process**
Sources: [planet/scripts/configs.py:169-174]()

## Activation Functions

The configuration system provides a mapping of activation function names to TensorFlow operations:

```mermaid
graph LR
    A["ACTIVATIONS"] --> B["relu: tf.nn.relu"]
    A --> C["elu: tf.nn.elu"]
    A --> D["tanh: tf.tanh"]
    A --> E["swish: lambda x: x * tf.sigmoid(x)"]
    A --> F["softplus: tf.nn.softplus"]
    A --> G["none: None"]
    
    H["activation parameter"] --> I["ACTIVATIONS lookup"]
    I --> J["config.activation"]
```

**Available Activation Functions**
Sources: [planet/scripts/configs.py:31-38]()

## Configuration Binding

The configuration system uses `tools.bind` to create partially applied functions with the specified parameters. This allows for deferred instantiation of model components during training.

```mermaid
graph TD
    A["Configuration Phase"] --> B["tools.bind calls"]
    B --> C["config.cell"]
    B --> D["config.encoder"]
    B --> E["config.decoder"]
    B --> F["config.head_network"]
    
    C --> G["Bound Model Constructor"]
    D --> H["Bound Encoder Function"]
    E --> I["Bound Decoder Function"]  
    F --> J["Bound Head Network Function"]
    
    K["Training Phase"] --> L["Function Calls"]
    L --> G
    L --> H
    L --> I
    L --> J
    
    G --> M["Model Instance"]
    H --> N["Encoder Instance"]
    I --> O["Decoder Instance"]
    J --> P["Head Network Instance"]
```

**Configuration Binding Process**
Sources: [planet/scripts/configs.py:125-148](), [planet/scripts/configs.py:112-116]()

---

# Page: Task and Environment Configuration

# Task and Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/drnn.py](planet/models/drnn.py)
- [planet/scripts/configs.py](planet/scripts/configs.py)
- [planet/scripts/tasks.py](planet/scripts/tasks.py)

</details>



This document covers how to configure reinforcement learning tasks and environments in PlaNet. It explains the task definition system, available pre-configured tasks, environment wrapper configuration, and how to set up custom tasks and environments.

For information about configuring model architectures, see [Model Configuration](#2.2). For details about environment wrappers and simulation execution, see [Environment Wrappers](#5.1) and [Simulation Engine](#5.2).

## Purpose and Scope

Task and environment configuration in PlaNet handles:
- Defining which RL tasks to train on
- Configuring environment parameters and wrappers
- Setting up multi-task training scenarios
- Specifying state components and observation spaces
- Managing action spaces and episode lengths

## Task Configuration Overview

Task configuration is managed through the `_tasks` function in the configuration system, which processes task specifications and creates standardized task definitions.

```mermaid
graph TD
    A["params.get('tasks', ['cheetah_run'])"] --> B["_tasks(config, params)"]
    B --> C["getattr(tasks_lib, name)"]
    C --> D["Task Construction"]
    D --> E["Environment Wrapping"]
    E --> F["State Component Setup"]
    F --> G["config.tasks"]
    
    H["tasks_lib.cheetah_run"] --> I["_dm_control_env"]
    H --> J["Task namedtuple"]
    J --> K["name: 'cheetah_run'"]
    J --> L["env_ctor: function"]
    J --> M["max_length: 250"]
    J --> N["state_components: ['reward', 'position', 'velocity']"]
    
    C --> H
    I --> D
```

**Task Configuration Flow**

Sources: [planet/scripts/configs.py:154-176](), [planet/scripts/tasks.py:27-28]()

## Task Definition Structure

Tasks in PlaNet are defined using the `Task` namedtuple, which provides a standardized interface for all reinforcement learning environments.

| Field | Type | Purpose |
|-------|------|---------|
| `name` | str | Unique identifier for the task |
| `env_ctor` | callable | Function that constructs the environment |
| `max_length` | int | Maximum episode length in steps |
| `state_components` | list | Names of state components to track |

```mermaid
graph LR
    A["Task Definition"] --> B["name"]
    A --> C["env_ctor"]
    A --> D["max_length"]
    A --> E["state_components"]
    
    C --> F["Environment Constructor"]
    F --> G["Wrapper Pipeline"]
    G --> H["DeepMindWrapper"]
    G --> I["ActionRepeat"]
    G --> J["MaximumDuration"]
    G --> K["PixelObservations"]
    G --> L["ConvertTo32Bit"]
    
    E --> M["reward"]
    E --> N["position"]
    E --> O["velocity"]
    E --> P["other components"]
```

**Task Structure and Environment Pipeline**

Sources: [planet/scripts/tasks.py:27-28](), [planet/scripts/tasks.py:128-146]()

## Available Pre-Configured Tasks

PlaNet includes several pre-configured tasks for common RL benchmarks:

### DeepMind Control Suite Tasks

| Task Function | Domain | Task | Action Repeat | Max Length | State Components |
|---------------|---------|------|--------------|------------|-----------------|
| `dummy` | - | - | 1 | 1000 | `['reward']` |
| `cartpole_balance` | cartpole | balance | 8 | 125 | `['reward', 'position', 'velocity']` |
| `cartpole_swingup` | cartpole | swingup | 8 | 125 | `['reward', 'position', 'velocity']` |
| `finger_spin` | finger | spin | 2 | 500 | `['reward', 'position', 'velocity', 'touch']` |
| `cheetah_run` | cheetah | run | 4 | 250 | `['reward', 'position', 'velocity']` |
| `cup_catch` | ball_in_cup | catch | 4 | 250 | `['reward', 'position', 'velocity']` |
| `walker_walk` | walker | walk | 2 | 500 | `['reward', 'height', 'orientations', 'velocity']` |
| `reacher_easy` | reacher | easy | 4 | 250 | `['reward', 'position', 'velocity', 'to_target']` |

### OpenAI Gym Tasks

| Task Function | Environment | Action Repeat | Max Length | State Components |
|---------------|-------------|--------------|------------|-----------------|
| `gym_cheetah` | HalfCheetah-v3 | 1 | 1000 | `['reward', 'state']` |
| `gym_racecar` | CarRacing-v0 | 1 | 1000 | `['reward']` |

Sources: [planet/scripts/tasks.py:31-126]()

## Environment Configuration

### DeepMind Control Environment Setup

The `_dm_control_env` function creates standardized DeepMind Control Suite environments with consistent preprocessing:

```mermaid
graph TD
    A["suite.load(domain, task)"] --> B["DeepMindWrapper"]
    B --> C["ActionRepeat"]
    C --> D["NormalizeActions (optional)"]
    D --> E["MaximumDuration"]
    E --> F["PixelObservations"]
    F --> G["ConvertTo32Bit"]
    
    H["Parameters"] --> I["action_repeat"]
    H --> J["max_length"]
    H --> K["camera_id"]
    H --> L["normalize"]
    
    I --> C
    J --> E
    K --> B
    L --> D
```

**DeepMind Control Environment Pipeline**

The wrapper pipeline standardizes environments to:
- 64x64 pixel observations
- Consistent action spaces
- Episode duration limits
- 32-bit precision

Sources: [planet/scripts/tasks.py:128-146]()

### OpenAI Gym Environment Setup

The `_gym_env` function handles OpenAI Gym environments with different preprocessing:

```mermaid
graph TD
    A["gym.make(name)"] --> B["ActionRepeat"]
    B --> C["NormalizeActions"]
    C --> D["MinimumDuration"]
    D --> E["MaximumDuration"]
    E --> F{"obs_is_image?"}
    F -->|Yes| G["ObservationToRender"]
    F -->|No| H["ObservationDict('state')"]
    G --> I["PixelObservations"]
    H --> I
    I --> J["ConvertTo32Bit"]
```

**OpenAI Gym Environment Pipeline**

Sources: [planet/scripts/tasks.py:149-163]()

## Multi-Task Configuration

PlaNet supports training on multiple tasks simultaneously. When multiple tasks are specified, the system automatically handles action space alignment:

### Single Task Configuration
```python
# In parameter configuration
params.tasks = ['cheetah_run']
```

### Multi-Task Configuration
```python
# In parameter configuration  
params.tasks = ['cheetah_run', 'cartpole_balance', 'walker_walk']
```

```mermaid
graph TD
    A["Multiple Tasks Specified"] --> B["Extract Action Spaces"]
    B --> C["Create common_spaces_ctor"]
    C --> D["SelectObservations(['image'])"]
    C --> E["PadActions(action_spaces)"]
    
    F["For Each Task"] --> G["Apply common_spaces_ctor"]
    G --> H["Recreate Task with Aligned Spaces"]
    
    B --> F
```

**Multi-Task Action Space Alignment**

When multiple tasks are configured, PlaNet:
1. Extracts action spaces from all tasks
2. Creates a common constructor that pads action spaces
3. Applies consistent observation selection
4. Recreates tasks with aligned action spaces

Sources: [planet/scripts/configs.py:163-168]()

## State Component Configuration

State components define what information the model tracks beyond pixel observations. The system automatically configures network heads for each state component:

```mermaid
graph TD
    A["task.state_components"] --> B["For Each Component"]
    B --> C{"component == 'reward'?"}
    C -->|Yes| D["config.heads[name] = head_network"]
    C -->|No| E{"state_diagnostics enabled?"}
    E -->|Yes| D
    E -->|No| F["Skip Component"]
    
    D --> G["config.loss_scales[name] = 1.0"]
    
    H["gradient_heads"] --> I["stop_gradient Configuration"]
    I --> D
```

**State Component Head Configuration**

The system creates network heads for:
- `reward` components (always included)
- Other state components when `state_diagnostics=True`
- Components specified in `gradient_heads` get gradient flow

Sources: [planet/scripts/configs.py:169-174]()

## Environment Isolation Configuration

PlaNet supports different strategies for isolating environments during parallel execution:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `'thread'` | Thread-based isolation | Most environments, faster |
| `'process'` | Process-based isolation | Environments with global state |

```python
# Configuration
config.isolate_envs = params.get('isolate_envs', 'thread')
```

Sources: [planet/scripts/configs.py:157]()

## Custom Task Configuration

To add a custom task, create a task function in `tasks.py` following the standard pattern:

### Basic Task Function Structure
```python
def my_custom_task(config, params):
    action_repeat = params.get('action_repeat', 4)
    max_length = 1000 // action_repeat
    state_components = ['reward', 'custom_state']
    env_ctor = tools.bind(
        _custom_env_function, action_repeat, max_length, params)
    return Task('my_custom_task', env_ctor, max_length, state_components)
```

### Environment Constructor Requirements
Custom environment constructors should:
1. Apply action repeat if needed
2. Set maximum episode duration
3. Add pixel observation wrapper
4. Convert to 32-bit precision
5. Return standardized observation spaces

Sources: [planet/scripts/tasks.py:40-47]() (example pattern)

## Configuration Parameters

Key parameters for task and environment configuration:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `tasks` | `['cheetah_run']` | List of task names to use |
| `action_repeat` | varies by task | Number of times to repeat each action |
| `camera_id` | 0 | Camera to use for visual observations |
| `isolate_envs` | `'thread'` | Environment isolation strategy |
| `state_diagnostics` | `False` | Whether to track all state components |

Sources: [planet/scripts/configs.py:155](), [planet/scripts/tasks.py:32-138]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/drnn.py](planet/models/drnn.py)
- [planet/models/rssm.py](planet/models/rssm.py)
- [planet/models/ssm.py](planet/models/ssm.py)
- [planet/scripts/configs.py](planet/scripts/configs.py)

</details>



This document covers PlaNet's core state-space model architectures and their implementations. These models serve as the foundation for learning world dynamics from pixel observations in model-based reinforcement learning. For information about neural network architectures used for encoding and decoding, see [Networks](#6). For details on how models are configured and selected, see [Configuration System](#2).

## Purpose and Scope

The models module provides three different state-space model architectures that learn to predict future states and observations given past states and actions. Each model implements a common interface defined in the base class and can be selected through the configuration system. The models are designed to work with sequential data and support both prior (prediction without observation) and posterior (prediction with observation) inference.

## Model Architecture Overview

PlaNet implements three state-space model variants that share a common design pattern but differ in their internal architectures:

```mermaid
graph TB
    subgraph "Common Interface"
        A["Base.transition_tpl"] --> B["Prior State Prediction"]
        C["Base.posterior_tpl"] --> D["Posterior State Update"]
    end
    
    subgraph "Model Implementations"
        E["RSSM"] --> F["GRU + Stochastic States"]
        G["SSM"] --> H["Feed-forward Transition"]
        I["DRNN"] --> J["Dual GRU Architecture"]
    end
    
    subgraph "State Components"
        K["mean"] --> L["Distribution Parameters"]
        M["stddev"] --> L
        N["sample"] --> O["Latent State"]
        P["belief/encoder_state"] --> Q["Deterministic State"]
        R["rnn_state/decoder_state"] --> Q
    end
    
    E --> A
    E --> C
    G --> A
    G --> C
    I --> A
    I --> C
    
    B --> K
    B --> M
    B --> N
    D --> K
    D --> M
    D --> N
    
    F --> P
    F --> R
    H --> N
    J --> P
    J --> R
```

**Model State Prediction Flow**

```mermaid
graph LR
    subgraph "Input Processing"
        A["prev_state"] --> D["Model._transition"]
        B["prev_action"] --> D
        C["zero_obs"] --> D
    end
    
    subgraph "Prior Prediction"
        D --> E["Prior State"]
        E --> F["mean, stddev, sample"]
    end
    
    subgraph "Posterior Update"
        G["prev_state"] --> J["Model._posterior"]
        H["prev_action"] --> J
        I["observation"] --> J
        J --> K["Posterior State"]
        K --> L["mean, stddev, sample"]
    end
    
    subgraph "Feature Extraction"
        F --> M["features_from_state"]
        L --> M
        M --> N["Decoder Features"]
    end
```

Sources: [planet/models/base.py](), [planet/models/rssm.py:26-141](), [planet/models/ssm.py:26-118](), [planet/models/drnn.py:26-145]()

## Model Selection and Configuration

The model type is selected through the configuration system, which creates appropriate model instances based on the `model` parameter:

| Model Type | Configuration Key | Primary Use Case |
|------------|------------------|------------------|
| `RSSM` | `model='rssm'` | Default model with recurrent belief state |
| `SSM` | `model='ssm'` | Simpler feed-forward transitions |
| `DRNN` | `model='drnn'` | Complex dual-recurrent architecture |

```mermaid
graph TD
    subgraph "Configuration Flow"
        A["configs._model_components"] --> B{"params.get('model')"}
        B -->|"'rssm'"| C["models.RSSM"]
        B -->|"'ssm'"| D["models.SSM"] 
        B -->|"'drnn'"| E["models.DRNN"]
    end
    
    subgraph "Parameter Binding"
        C --> F["tools.bind with state_size, belief_size, embed_size"]
        D --> G["tools.bind with state_size, embed_size"]
        E --> H["tools.bind with state_size, belief_size, embed_size"]
    end
    
    subgraph "Configuration Parameters"
        I["state_size: 30"] --> F
        J["model_size: 200"] --> F
        K["future_rnn: True"] --> F
        L["mean_only: False"] --> F
        M["min_stddev: 1e-1"] --> F
        N["activation: relu"] --> F
        O["model_layers: 1"] --> F
    end
```

Sources: [planet/scripts/configs.py:106-151]()

## RSSM (Recurrent State-Space Model)

The `RSSM` class implements a recurrent state-space model that maintains both deterministic (belief) and stochastic (sample) state representations. It uses a GRU cell to maintain temporal dependencies.

### Architecture Components

```mermaid
graph TB
    subgraph "RSSM State Flow"
        A["prev_sample + prev_action"] --> B["Dense Layers"]
        B --> C["GRU Cell"]
        C --> D["belief state"]
        D --> E["Dense Layers"]
        E --> F["mean, stddev"]
        F --> G["sample ~ N(mean, stddev)"]
    end
    
    subgraph "Posterior Update"
        H["belief + observation"] --> I["Dense Layers"]
        I --> J["posterior mean, stddev"]
        J --> K["posterior sample"]
    end
    
    subgraph "State Components"
        L["mean: state_size"]
        M["stddev: state_size"] 
        N["sample: state_size"]
        O["belief: belief_size"]
        P["rnn_state: belief_size"]
    end
```

### Key Methods

- **`_transition`**: Computes prior state prediction from previous state and action
- **`_posterior`**: Updates state estimate given observation  
- **`features_from_state`**: Concatenates sample and belief for decoder input
- **`dist_from_state`**: Creates multivariate normal distribution from state parameters

The RSSM maintains a `belief_size` dimensional deterministic state through a GRU and a `state_size` dimensional stochastic state through sampling.

Sources: [planet/models/rssm.py:26-141]()

## SSM (State-Space Model)

The `SSM` class implements a simpler state-space model using only feed-forward networks for transitions. It lacks the recurrent belief state of RSSM.

### Architecture Components

```mermaid
graph TB
    subgraph "SSM Transition"
        A["prev_sample + prev_action"] --> B["Dense Layer"]
        B --> C["mean, stddev outputs"]
        C --> D["sample ~ N(mean, stddev)"]
    end
    
    subgraph "SSM Posterior"
        E["prior_mean + prior_stddev + observation"] --> F["Dense Layer"]
        F --> G["posterior mean, stddev"]
        G --> H["posterior sample"]
    end
    
    subgraph "State Components"
        I["mean: state_size"]
        J["stddev: state_size"]
        K["sample: state_size"]
    end
```

### Key Differences from RSSM

- No recurrent belief state - only stochastic sample state
- `features_from_state` returns only the sample (no belief concatenation)
- Simpler architecture with fewer parameters
- Faster computation but potentially less expressive

Sources: [planet/models/ssm.py:26-118]()

## DRNN (Doubly Recurrent Neural Network)

The `DRNN` class implements the most complex architecture with separate encoder and decoder GRU cells, allowing for sophisticated information flow patterns.

### Architecture Components

```mermaid
graph TB
    subgraph "DRNN Architecture"
        A["obs + prev_action"] --> B["Encoder GRU"]
        B --> C["encoder_state"]
        C --> D["Sample Generation"]
        D --> E["sample"]
        E --> F["Decoder GRU"]
        F --> G["decoder_state"]
    end
    
    subgraph "Connection Options"
        H["sample_to_sample"] --> I["Recurrent Sample"]
        J["sample_to_encoder"] --> K["Sample to Encoder"]
        L["decoder_to_encoder"] --> M["Decoder to Encoder"]
        N["encoder_to_decoder"] --> O["Encoder to Decoder"]
        P["decoder_to_sample"] --> Q["Decoder to Sample"]
        R["action_to_decoder"] --> S["Action to Decoder"]
    end
    
    subgraph "State Components"
        T["encoder_state: belief_size"]
        U["decoder_state: belief_size"]
        V["mean: state_size"]
        W["stddev: state_size"]
        X["sample: state_size"]
    end
```

### Configurable Connections

The DRNN supports multiple connection patterns controlled by boolean parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `encoder_to_decoder` | Connect encoder to decoder | `False` |
| `sample_to_sample` | Recurrent sample connections | `True` |
| `sample_to_encoder` | Feed sample to encoder | `True` |
| `decoder_to_encoder` | Feed decoder to encoder | `False` |
| `decoder_to_sample` | Feed decoder to sample | `True` |
| `action_to_decoder` | Feed action to decoder | `False` |

### Key Methods

- **`_posterior`**: Handles both prior and posterior inference (same template used for both)
- **`features_from_state`**: Returns decoder state for downstream networks
- Uses two separate GRU cells for encoding and decoding pathways

Sources: [planet/models/drnn.py:26-145]()

## Common Interface and Patterns

All models inherit from `base.Base` and implement a consistent interface:

### Required Methods

```mermaid
graph LR
    subgraph "Base Interface"
        A["transition_tpl"] --> B["Prior State Prediction"]
        C["posterior_tpl"] --> D["Posterior State Update"]
    end
    
    subgraph "Utility Methods"
        E["dist_from_state"] --> F["Distribution Creation"]
        G["features_from_state"] --> H["Decoder Input"]
        I["divergence_from_states"] --> J["KL Divergence"]
    end
    
    subgraph "State Properties"
        K["state_size"] --> L["State Dictionary Structure"]
    end
```

### State Dictionary Structure

All models return state dictionaries containing:

- **`mean`**: Mean parameters for the latent distribution
- **`stddev`**: Standard deviation parameters for the latent distribution  
- **`sample`**: Sampled latent state values
- Additional model-specific components (e.g., `belief`, `encoder_state`, `decoder_state`)

### Common Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `state_size` | Dimensionality of stochastic state | 30 |
| `mean_only` | Disable stochastic sampling | `False` |
| `min_stddev` | Minimum standard deviation | 1e-1 |
| `activation` | Activation function | `tf.nn.elu` |

Sources: [planet/models/base.py](), [planet/scripts/configs.py:121-151]()

---

# Page: Model Architecture Overview

# Model Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/__init__.py](planet/models/__init__.py)
- [planet/models/base.py](planet/models/base.py)

</details>



This document provides an overview of PlaNet's state-space model architectures and their common interface. It covers the base model abstraction and how the different model types (`DRNN`, `RSSM`, `SSM`) integrate into the system. For detailed information about specific model implementations, see [DRNN](#3.2), [RSSM](#3.3), and [SSM](#3.4). For configuration of these models, see [Model Configuration](#2.2).

## State-Space Models in PlaNet

PlaNet implements model-based reinforcement learning using state-space models that learn latent dynamics from high-dimensional observations. All models in PlaNet follow a common pattern where they maintain internal latent states and use these states to predict future observations, rewards, and other task-relevant quantities.

The core concept is that each model maintains two types of state estimates:
- **Prior state**: Predicted based on previous state and action only
- **Posterior state**: Updated using actual observations when available

This dual-state approach enables the models to be used both for planning (using prior states) and for learning from observations (using posterior states).

Sources: [planet/models/base.py:24-66]()

## Model Architecture Hierarchy

```mermaid
graph TD
    Base["Base (tf.nn.rnn_cell.RNNCell)"] --> DRNN["DRNN"]
    Base --> RSSM["RSSM"] 
    Base --> SSM["SSM"]
    
    subgraph "Core Interface"
        BaseInterface["state_size<br/>output_size<br/>zero_state()<br/>call()"]
    end
    
    subgraph "Template Functions"
        Templates["transition_tpl<br/>posterior_tpl"]
    end
    
    Base --> BaseInterface
    Base --> Templates
    
    subgraph "Model Selection"
        Config["Model Configuration"] --> ModelFactory["Model Factory"]
        ModelFactory --> DRNN
        ModelFactory --> RSSM
        ModelFactory --> SSM
    end
```

Sources: [planet/models/__init__.py:19-22](), [planet/models/base.py:24-27]()

## Base Model Interface

The `Base` class in [planet/models/base.py:24-66]() defines the common interface that all PlaNet models implement. It extends TensorFlow's `RNNCell` to provide a standardized way to handle sequential state updates.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `transition_tpl` | Template function for prior state prediction | Passed in constructor |
| `posterior_tpl` | Template function for posterior state update | Passed in constructor |
| `state_size` | Defines the structure of model states | Abstract property |
| `output_size` | Returns `(prior_state, posterior_state)` tuple | Fixed implementation |

### State Management

The base model implements a dual-state system through its `call` method:

```mermaid
graph LR
    Inputs["obs, prev_action, use_obs"] --> Prior["Prior State<br/>(transition_tpl)"]
    Inputs --> Posterior["Posterior State<br/>(posterior_tpl)"]
    
    Prior --> Output["(prior, posterior)"]
    Posterior --> Output
    
    UseObs{"use_obs?"} --> Prior
    UseObs -->|"True"| PosteriorPath["Use Observations"]
    UseObs -->|"False"| PriorPath["Use Prior Only"]
    
    PosteriorPath --> Posterior
    PriorPath --> PriorCopy["posterior = prior"]
    PriorCopy --> Output
```

The `call` method in [planet/models/base.py:53-65]() implements this logic:
1. Computes prior state using `transition_tpl` with zero observations
2. Conditionally computes posterior state using `posterior_tpl` with actual observations
3. Returns both prior and posterior states, with posterior used as the next state

Sources: [planet/models/base.py:53-65]()

### Template Function Pattern

The base model uses a template function pattern where concrete implementations provide:
- `transition_tpl`: Function that predicts next state from `(prev_state, prev_action, zero_obs)`
- `posterior_tpl`: Function that updates state using `(prev_state, prev_action, obs)`

This separation allows the base class to handle the conditional logic of when to use observations while delegating the actual state computation to model-specific implementations.

Sources: [planet/models/base.py:26-29](), [planet/models/base.py:60-64]()

## Model Integration Points

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigSystem["Configuration System"] --> ModelSelection["Model Type Selection"]
        ModelSelection --> ModelParams["Model Parameters"]
    end
    
    subgraph "Model Layer"  
        ModelFactory["Model Construction"] --> BaseModel["Base Model Instance"]
        BaseModel --> TransitionTpl["transition_tpl"]
        BaseModel --> PosteriorTpl["posterior_tpl"]
    end
    
    subgraph "Training Layer"
        TrainingLoop["Training Loop"] --> ModelCall["model.call()"]
        ModelCall --> PriorState["Prior State"]
        ModelCall --> PosteriorState["Posterior State"]
    end
    
    subgraph "Planning Layer"
        PlanningSystem["Planning System"] --> ModelRollouts["Model Rollouts"]
        ModelRollouts --> PriorState
    end
    
    ConfigSystem --> ModelFactory
    PriorState --> TrainingLoop
    PosteriorState --> TrainingLoop
    PriorState --> PlanningSystem
```

The model architecture integrates with the broader PlaNet system at several key points:

1. **Configuration**: Models are selected and configured through the configuration system
2. **Training**: The dual-state output enables both learning from observations and predictive modeling
3. **Planning**: Prior states are used for model-based planning and control
4. **State Management**: The RNN cell interface enables seamless integration with TensorFlow's sequential processing

Sources: [planet/models/base.py:24-66](), [planet/models/__init__.py:19-22]()

## Abstract Interface Requirements

Each concrete model implementation must provide:

| Method/Property | Required Implementation | Purpose |
|----------------|------------------------|---------|
| `state_size` | Abstract property | Define structure of latent states |
| `transition_tpl` | Constructor parameter | Prior state prediction logic |
| `posterior_tpl` | Constructor parameter | Posterior state update logic |

Optional extensions include:
- `updates`: List of update operations [planet/models/base.py:37-38]()
- `losses`: List of additional loss terms [planet/models/base.py:41-42]()

The base class provides default implementations for `zero_state`, `output_size`, and the core `call` method, ensuring consistent behavior across all model types while allowing specialization where needed.

Sources: [planet/models/base.py:33-51]()

---

# Page: DRNN (Doubly Recurrent Neural Network)

# DRNN (Doubly Recurrent Neural Network)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/drnn.py](planet/models/drnn.py)
- [planet/scripts/configs.py](planet/scripts/configs.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the DRNN (Doubly Recurrent Neural Network) model architecture in PlaNet. DRNN is one of three state-space model implementations available in the system, serving as an alternative to RSSM and SSM models for learning latent dynamics from sequential observations.

For information about other model architectures, see [RSSM (Recurrent State-Space Model)](#3.3) and [SSM (State-Space Model)](#3.4). For general model architecture concepts, see [Model Architecture Overview](#3.1).

## Architecture Overview

DRNN implements a doubly recurrent state-space model that maintains separate encoder and decoder RNN cells, allowing for more complex information flow patterns between components. The model processes observations through two parallel recurrent pathways while maintaining a latent state distribution.

### DRNN System Architecture

```mermaid
graph TD
    subgraph "Configuration System"
        A[planet.scripts.configs._model_components] --> B["params.model == 'drnn'"]
        B --> C[models.DRNN instantiation]
    end
    
    subgraph "DRNN Core Components"
        D[DRNN Class] --> E[_encoder_cell]
        D --> F[_decoder_cell]  
        D --> G[_posterior method]
        E --> H["tf.contrib.rnn.GRUBlockCell"]
        F --> I["tf.contrib.rnn.GRUBlockCell"]
    end
    
    subgraph "State Management"
        J[state_size property] --> K["encoder_state"]
        J --> L["decoder_state"]
        J --> M["mean"]
        J --> N["stddev"] 
        J --> O["sample"]
    end
    
    subgraph "Distribution Handling"
        P[dist_from_state] --> Q["tfd.MultivariateNormalDiag"]
        R[features_from_state] --> S["decoder_state extraction"]
        T[divergence_from_states] --> U["tfd.kl_divergence"]
    end
    
    C --> D
    G --> J
    G --> P
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [planet/models/drnn.py:26-68](), [planet/scripts/configs.py:138-148]()

### DRNN Information Flow

```mermaid
graph LR
    subgraph "Input Processing"
        A["prev_state"] --> B["encoder_inputs"]
        C["prev_action"] --> B
        D["obs"] --> B
        B --> E["_encoder_cell"]
    end
    
    subgraph "Latent State Generation"
        E --> F["encoded"]
        F --> G["sample_inputs"]
        H["prev_state['sample']"] --> G
        I["prev_state['decoder_state']"] --> G
        G --> J["tf.layers.dense"]
        J --> K["mean"]
        J --> L["stddev"] 
        K --> M["sample"]
        L --> M
    end
    
    subgraph "Decoder Processing"
        M --> N["decoder_inputs"]
        O["prev_state['encoder_state']"] --> N
        P["prev_action"] --> N
        N --> Q["_decoder_cell"]
        Q --> R["decoder_state"]
    end
    
    subgraph "Output State"
        S["encoder_state"] 
        R
        K
        L
        M
        S --> T["{encoder_state, decoder_state, mean, stddev, sample}"]
        R --> T
        K --> T
        L --> T
        M --> T
    end
    
    style E fill:#f9f9f9
    style J fill:#f9f9f9
    style Q fill:#f9f9f9
    style T fill:#f9f9f9
```

Sources: [planet/models/drnn.py:101-144]()

## Configuration Parameters

The DRNN model is configured through the configuration system with several connectivity options that control information flow between components.

### Configuration Table

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `state_size` | int | 30 | Dimensionality of latent state |
| `belief_size` | int | 200 | Size of encoder/decoder RNN hidden states |
| `embed_size` | int | 200 | Embedding dimension for dense layers |
| `mean_only` | bool | False | Use mean instead of sampling |
| `min_stddev` | float | 1e-1 | Minimum standard deviation |
| `drnn_encoder_to_decoder` | bool | False | Connect encoder state to decoder |
| `drnn_sample_to_sample` | bool | True | Connect previous sample to current sample |
| `drnn_sample_to_encoder` | bool | True | Connect previous sample to encoder |
| `drnn_decoder_to_encoder` | bool | False | Connect decoder state to encoder |
| `drnn_decoder_to_sample` | bool | True | Connect decoder state to sample generation |
| `drnn_action_to_decoder` | bool | False | Connect action to decoder |

Sources: [planet/scripts/configs.py:138-148](), [planet/models/drnn.py:46-51]()

### Configuration Code Structure

```mermaid
graph TD
    A["_model_components()"] --> B{"params.model == 'drnn'"}
    B --> C["tools.bind(models.DRNN, ...)"]
    
    subgraph "DRNN Parameters"
        D["state_size"]
        E["size (belief_size)"]
        F["size (embed_size)"]
        G["mean_only"]
        H["min_stddev"] 
        I["config.activation"]
        J["drnn_encoder_to_decoder"]
        K["drnn_sample_to_sample"]
        L["drnn_sample_to_encoder"]
        M["drnn_decoder_to_encoder"]
        N["drnn_decoder_to_sample"]
        O["drnn_action_to_decoder"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    C --> N
    C --> O
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

Sources: [planet/scripts/configs.py:138-148]()

## Implementation Details

The DRNN class inherits from `base.Base` and implements a doubly recurrent architecture with configurable connectivity patterns between encoder, decoder, and sample generation components.

### Core Class Structure

The `DRNN` class maintains two separate GRU cells and implements several key methods for state management and distribution handling:

```mermaid
graph TD
    subgraph "DRNN Class Hierarchy"
        A["base.Base"] --> B["DRNN"]
    end
    
    subgraph "Core Attributes"
        C["_encoder_cell: GRUBlockCell"]
        D["_decoder_cell: GRUBlockCell"]
        E["_state_size: int"]
        F["_belief_size: int"]
        G["_embed_size: int"]
        H["connectivity flags"]
    end
    
    subgraph "Key Methods"
        I["__init__()"]
        J["state_size @property"]
        K["dist_from_state()"]
        L["features_from_state()"]
        M["divergence_from_states()"]
        N["_posterior()"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    
    B --> I
    B --> J
    B --> K
    B --> L
    B --> M
    B --> N
    
    style B fill:#f9f9f9
    style N fill:#f9f9f9
```

Sources: [planet/models/drnn.py:26-68]()

### State Representation

The DRNN maintains a complex state dictionary with five components:

| Component | Type | Description |
|-----------|------|-------------|
| `encoder_state` | Tensor | Hidden state of encoder GRU cell |
| `decoder_state` | Tensor | Hidden state of decoder GRU cell |
| `mean` | Tensor | Mean of latent state distribution |
| `stddev` | Tensor | Standard deviation of latent state distribution |
| `sample` | Tensor | Sampled latent state |

Sources: [planet/models/drnn.py:69-77]()

## Key Methods and Functionality

### Distribution and Feature Extraction

The DRNN provides several methods for extracting distributions and features from states:

#### `dist_from_state(state, mask=None)`
Extracts a `MultivariateNormalDiag` distribution from the state's mean and standard deviation components. Applies masking when provided.

#### `features_from_state(state)`
Returns the decoder state as features for downstream decoder networks.

#### `divergence_from_states(lhs, rhs, mask=None)`
Computes KL divergence between two states by extracting their distributions and applying `tfd.kl_divergence`.

Sources: [planet/models/drnn.py:79-99]()

### Posterior Computation

The core `_posterior` method implements the forward pass through the doubly recurrent architecture:

```mermaid
graph TD
    subgraph "Posterior Computation Flow"
        A["prev_state, prev_action, obs"] --> B["encoder_inputs assembly"]
        B --> C["_encoder_cell forward"]
        C --> D["encoded, encoder_state"]
        
        D --> E["sample_inputs assembly"]
        E --> F["tf.layers.dense processing"]
        F --> G["mean, stddev computation"]
        G --> H["sample generation"]
        
        H --> I["decoder_inputs assembly"]
        I --> J["_decoder_cell forward"]
        J --> K["decoded, decoder_state"]
        
        K --> L["return state dict"]
    end
    
    subgraph "Connectivity Options"
        M["sample_to_encoder"]
        N["decoder_to_encoder"]
        O["sample_to_sample"]
        P["decoder_to_sample"]
        Q["encoder_to_decoder"]
        R["action_to_decoder"]
    end
    
    M --> B
    N --> B
    O --> E
    P --> E
    Q --> I
    R --> I
    
    style C fill:#f9f9f9
    style F fill:#f9f9f9
    style J fill:#f9f9f9
    style L fill:#f9f9f9
```

Sources: [planet/models/drnn.py:101-144]()

## Integration with PlaNet System

The DRNN model integrates with the broader PlaNet system through the configuration system and shares interfaces with other model types.

### Model Selection and Usage

```mermaid
graph LR
    subgraph "Configuration Selection"
        A["params.model"] --> B{"'drnn'?"}
        B -->|Yes| C["config.cell = tools.bind(models.DRNN, ...)"]
        B -->|No| D["RSSM or SSM selection"]
    end
    
    subgraph "Training Integration"
        E["training loop"] --> F["model.cell (DRNN instance)"]
        F --> G["_posterior() calls"]
        G --> H["state transitions"]
    end
    
    subgraph "Planning Integration"
        I["planning system"] --> J["model rollouts"]
        J --> K["DRNN state predictions"]
        K --> L["action optimization"]
    end
    
    C --> F
    H --> K
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [planet/scripts/configs.py:123-151]()

The DRNN model provides a flexible alternative to RSSM with configurable connectivity patterns that can be tuned for different tasks and environments. Its doubly recurrent structure allows for more sophisticated information flow compared to simpler state-space models while maintaining compatibility with PlaNet's training and planning systems.

Sources: [planet/models/drnn.py:1-145](), [planet/scripts/configs.py:106-151]()

---

# Page: RSSM (Recurrent State-Space Model)

# RSSM (Recurrent State-Space Model)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/rssm.py](planet/models/rssm.py)

</details>



This document covers the Recurrent State-Space Model (RSSM) implementation in PlaNet, which combines deterministic and stochastic state representations for model-based reinforcement learning. The RSSM is one of three model architectures available in PlaNet, alongside DRNN and SSM models.

For information about model selection and configuration, see [Model Configuration](#2.2). For comparison with other model architectures, see [DRNN](#3.2) and [SSM](#3.4).

## Architecture Overview

The RSSM maintains both a deterministic belief state (hidden RNN state) and a stochastic latent state. This dual representation allows the model to capture both deterministic dynamics and stochastic variations in the environment.

### RSSM State Components

The RSSM state contains five key components:

| Component | Description | Size |
|-----------|-------------|------|
| `mean` | Mean of stochastic state distribution | `state_size` |
| `stddev` | Standard deviation of stochastic state | `state_size` |
| `sample` | Sampled stochastic state | `state_size` |
| `belief` | Deterministic belief state (RNN hidden state) | `belief_size` |
| `rnn_state` | Internal RNN cell state | `belief_size` |

### Prior vs Posterior Computation

```mermaid
graph TD
    subgraph "Prior Computation (No Observation)"
        A1["prev_state['sample']"] --> B1["Dense Layers"]
        A2["prev_action"] --> B1
        B1 --> C1["GRU Cell"]
        C1 --> D1["belief state"]
        D1 --> E1["Dense Layers"]
        E1 --> F1["mean, stddev"]
        F1 --> G1["sample ~ N(mean, stddev)"]
    end
    
    subgraph "Posterior Computation (With Observation)"
        H1["Prior belief"] --> I1["Dense Layers"]
        H2["observation"] --> I1
        I1 --> J1["mean, stddev"]
        J1 --> K1["sample ~ N(mean, stddev)"]
    end
    
    D1 --> H1
```

**Diagram: RSSM Prior and Posterior State Computation**

Sources: [planet/models/rssm.py:96-140]()

## Core Implementation

The RSSM class is implemented in `planet.models.rssm.RSSM` and inherits from `planet.models.base.Base`.

### Class Structure

```mermaid
graph TD
    A["RSSM"] --> B["__init__"]
    A --> C["state_size property"]
    A --> D["_transition method"]
    A --> E["_posterior method"]
    A --> F["dist_from_state"]
    A --> G["features_from_state"]
    A --> H["divergence_from_states"]
    
    B --> I["_cell: GRUBlockCell"]
    B --> J["_kwargs: dense layer config"]
    B --> K["Configuration parameters"]
    
    D --> L["Prior state computation"]
    E --> M["Posterior state computation"]
    F --> N["Distribution extraction"]
    G --> O["Feature concatenation"]
    H --> P["KL divergence calculation"]
```

**Diagram: RSSM Class Structure and Methods**

Sources: [planet/models/rssm.py:26-141]()

### Key Parameters

The RSSM constructor accepts several important configuration parameters:

```python
def __init__(
    self, state_size, belief_size, embed_size,
    future_rnn=True, mean_only=False, min_stddev=0.1, 
    activation=tf.nn.elu, num_layers=1)
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `state_size` | Dimensionality of stochastic latent state | Required |
| `belief_size` | Dimensionality of deterministic belief state | Required |
| `embed_size` | Hidden layer size for dense networks | Required |
| `future_rnn` | Use RNN output for state prediction | `True` |
| `mean_only` | Use deterministic sampling (no stochasticity) | `False` |
| `min_stddev` | Minimum standard deviation for numerical stability | `0.1` |
| `activation` | Activation function for dense layers | `tf.nn.elu` |
| `num_layers` | Number of dense layers in networks | `1` |

Sources: [planet/models/rssm.py:47-62]()

## State Transition Process

### Prior State Computation

The `_transition` method computes the prior state distribution without using current observations:

```mermaid
graph LR
    A["prev_state['sample']"] --> D["Concatenate"]
    B["prev_action"] --> D
    D --> E["Dense Layers × num_layers"]
    E --> F["GRU Cell"]
    F --> G["belief, rnn_state"]
    
    G --> H{future_rnn?}
    H -->|True| I["Use belief"]
    H -->|False| J["Use original hidden"]
    
    I --> K["Dense Layers × num_layers"]
    J --> K
    K --> L["Output Heads"]
    L --> M["mean"]
    L --> N["stddev (softplus + min_stddev)"]
    
    M --> O["Sample from N(mean, stddev)"]
    N --> O
```

**Diagram: RSSM Prior State Transition**

The transition process:
1. Concatenates previous stochastic state and action
2. Processes through dense layers with specified activation
3. Updates GRU cell to get new belief state
4. Optionally uses belief state for future prediction (controlled by `future_rnn`)
5. Generates mean and standard deviation for stochastic state
6. Samples new stochastic state from the distribution

Sources: [planet/models/rssm.py:96-119]()

### Posterior State Computation

The `_posterior` method incorporates observations to compute a more accurate state estimate:

```mermaid
graph LR
    A["Get Prior State"] --> B["prior['belief']"]
    C["observation"] --> D["Concatenate"]
    B --> D
    D --> E["Dense Layers × num_layers"]
    E --> F["Output Heads"]
    F --> G["mean"]
    F --> H["stddev (softplus + min_stddev)"]
    
    G --> I["Sample from N(mean, stddev)"]
    H --> I
    
    A --> J["Copy belief, rnn_state from prior"]
```

**Diagram: RSSM Posterior State Computation**

The posterior computation:
1. First computes the prior state using `_transition`
2. Concatenates prior belief with current observation
3. Processes through dense layers to get posterior distribution parameters
4. Samples from posterior distribution
5. Retains belief and RNN state from prior computation

Sources: [planet/models/rssm.py:121-140]()

## Utility Methods

### Distribution and Feature Extraction

The RSSM provides several utility methods for working with states:

#### `dist_from_state`
Extracts a `MultivariateNormalDiag` distribution from state components, with optional masking support for variable-length sequences.

#### `features_from_state`
Concatenates stochastic sample and deterministic belief to create feature vectors for decoder networks:
```python
return tf.concat([state['sample'], state['belief']], -1)
```

#### `divergence_from_states`
Computes KL divergence between two state distributions, commonly used for the regularization term in the PlaNet objective.

Sources: [planet/models/rssm.py:74-94]()

## Integration with PlaNet System

### Model Selection

The RSSM is selected through the configuration system by setting `model='rssm'` in the model configuration. The configuration system instantiates the RSSM with appropriate parameters for the specific task.

### Usage in Training

During training, the RSSM processes sequences of observations and actions:
1. **Prior states** are computed for planning and imagination
2. **Posterior states** are computed when observations are available
3. **KL divergence** between prior and posterior provides a regularization term
4. **Features** are extracted for decoder networks to reconstruct observations and predict rewards

### State Space Properties

The RSSM's `state_size` property defines the structure expected by the training system and other components. This ensures compatibility with batch processing, sequence handling, and gradient computation.

Sources: [planet/models/rssm.py:64-72]()

## Implementation Notes

### Numerical Stability

The RSSM implementation includes several numerical stability measures:
- Minimum standard deviation (`min_stddev`) prevents degenerate distributions
- Softplus activation ensures positive standard deviations
- Optional masking in distribution computations handles variable-length sequences

### Stochastic vs Deterministic Mode

The `mean_only` parameter allows switching between stochastic and deterministic operation:
- **Stochastic mode** (`mean_only=False`): Samples from the learned distribution
- **Deterministic mode** (`mean_only=True`): Uses mean values directly

This flexibility is useful for debugging and analyzing model behavior.

Sources: [planet/models/rssm.py:109-112](), [planet/models/rssm.py:130-133]()

---

# Page: SSM (State-Space Model)

# SSM (State-Space Model)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/ssm.py](planet/models/ssm.py)

</details>



## Purpose and Scope

This document covers the SSM (State-Space Model) implementation in PlaNet, which provides a simplified Gaussian state-space model for learning latent dynamics. The SSM model uses feed-forward networks to implement both transition dynamics and posterior inference, making it a non-recurrent alternative to the RSSM model.

For information about the recurrent variant, see [RSSM (Recurrent State-Space Model)](#3.3). For the doubly recurrent model, see [DRNN (Doubly Recurrent Neural Network)](#3.2). For general model architecture concepts, see [Model Architecture Overview](#3.1).

## Architecture Overview

The SSM model implements a Gaussian state-space model where both the transition function (prior) and the posterior are computed using feed-forward neural networks. Unlike RSSM, it does not maintain any recurrent connections, making it simpler but potentially less expressive for temporal dependencies.

### Model Structure Diagram

```mermaid
graph TD
    subgraph "Prior Computation"
        A["prev_state['sample']"] --> C["Concatenate"]
        B["prev_action"] --> C
        C --> D["Dense Layer"]
        D --> E["Mean Output"]
        D --> F["Stddev Output"]
        E --> G["Prior State"]
        F --> G
    end
    
    subgraph "Posterior Computation"
        H["Prior Mean"] --> I["Concatenate"]
        J["Prior Stddev"] --> I
        K["obs"] --> I
        I --> L["Dense Layer"]
        L --> M["Mean Output"]
        L --> N["Stddev Output"]
        M --> O["Posterior State"]
        N --> O
    end
    
    G --> H
    G --> J
```

Sources: [planet/models/ssm.py:84-117]()

### State Representation

The SSM model represents states as dictionaries containing three components:

| Component | Description | Type |
|-----------|-------------|------|
| `mean` | Mean of the Gaussian distribution | Tensor of shape `[batch, state_size]` |
| `stddev` | Standard deviation of the Gaussian distribution | Tensor of shape `[batch, state_size]` |
| `sample` | Sample drawn from the distribution | Tensor of shape `[batch, state_size]` |

## Implementation Details

### Core SSM Class

The `SSM` class implements the state-space model with the following key components:

```mermaid
classDiagram
    class SSM {
        +__init__(state_size, embed_size, mean_only, activation, min_stddev)
        +state_size : dict
        +dist_from_state(state, mask) : Distribution
        +features_from_state(state) : Tensor
        +divergence_from_states(lhs, rhs, mask) : Tensor
        -_transition(prev_state, prev_action, zero_obs) : dict
        -_posterior(prev_state, prev_action, obs) : dict
    }
    
    class base_Base {
        <<abstract>>
    }
    
    SSM --|> base_Base
```

Sources: [planet/models/ssm.py:26-52]()

### Network Architecture

The SSM uses simple feed-forward networks for both transition and posterior computation:

#### Transition Network (Prior)
- **Input**: Concatenated previous state sample and previous action
- **Architecture**: Single hidden layer with configurable activation (default: ELU)
- **Output**: Mean and standard deviation for next state distribution

#### Posterior Network
- **Input**: Concatenated prior mean, prior standard deviation, and current observation
- **Architecture**: Single hidden layer with configurable activation (default: ELU)  
- **Output**: Mean and standard deviation for posterior state distribution

```mermaid
flowchart TB
    subgraph "Transition Network"
        A["prev_state + prev_action"] --> B["Dense(embed_size, activation)"]
        B --> C["Dense(state_size, None)"]
        B --> D["Dense(state_size, softplus)"]
        C --> E["Prior Mean"]
        D --> F["Prior Stddev"]
    end
    
    subgraph "Posterior Network"
        G["prior_mean + prior_stddev + obs"] --> H["Dense(embed_size, activation)"] 
        H --> I["Dense(state_size, None)"]
        H --> J["Dense(state_size, softplus)"]
        I --> K["Posterior Mean"]
        J --> L["Posterior Stddev"]
    end
```

Sources: [planet/models/ssm.py:84-117]()

## Key Methods

### State Operations

The SSM provides several methods for working with states:

| Method | Purpose | Input | Output |
|--------|---------|--------|--------|
| `dist_from_state()` | Extract TensorFlow distribution from state | State dict, optional mask | `MultivariateNormalDiag` |
| `features_from_state()` | Extract features for decoder | State dict | State sample tensor |
| `divergence_from_states()` | Compute KL divergence between states | Two state dicts, optional mask | Divergence tensor |

### Distribution Handling

The model uses `tfd.MultivariateNormalDiag` distributions throughout, with the following characteristics:

- **Mean**: Directly predicted by the networks
- **Standard Deviation**: Predicted through softplus activation with minimum value constraint
- **Sampling**: Either deterministic (mean-only mode) or stochastic sampling

Sources: [planet/models/ssm.py:62-82]()

## Configuration Parameters

The SSM model accepts the following configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `state_size` | int | - | Dimensionality of the latent state |
| `embed_size` | int | - | Hidden layer size for networks |
| `mean_only` | bool | `False` | Whether to use deterministic (mean) or stochastic sampling |
| `activation` | function | `tf.nn.elu` | Activation function for hidden layers |
| `min_stddev` | float | `1e-5` | Minimum standard deviation to prevent numerical issues |

Sources: [planet/models/ssm.py:42-52]()

## Differences from RSSM

The key differences between SSM and RSSM are:

| Aspect | SSM | RSSM |
|--------|-----|------|
| **Recurrence** | None - uses feed-forward networks only | Recurrent connections in both prior and posterior |
| **Complexity** | Simpler architecture | More complex with recurrent state |
| **Temporal Modeling** | Limited to single-step dependencies | Can model longer temporal dependencies |
| **Memory** | Stateless between timesteps | Maintains recurrent hidden state |
| **Computational Cost** | Lower | Higher due to recurrent computations |

## Usage in PlaNet

The SSM model integrates into the PlaNet system through the standard model interface defined in `base.Base`. It can be selected through the configuration system by setting `model='ssm'` in the model configuration.

The model provides the same interface as other PlaNet models, making it interchangeable for experimentation with different levels of model complexity.

Sources: [planet/models/ssm.py:1-118]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/training/define_model.py](planet/training/define_model.py)
- [planet/training/utility.py](planet/training/utility.py)

</details>



This document provides an overview of PlaNet's training infrastructure, which orchestrates the model learning process, optimization, and active data collection. The training system coordinates between model definition, objective computation, optimization, and monitoring to implement the complete model-based reinforcement learning pipeline.

For detailed information about the training process mechanics, see [Training Process](#4.1). For monitoring and summary generation, see [Monitoring and Summaries](#4.2). For configuration of training parameters, see [Configuration System](#2).

## Architecture Overview

PlaNet's training system is built around a central orchestration pattern that coordinates multiple subsystems. The core training loop integrates model learning with active data collection, enabling the system to learn world models while simultaneously using them for planning and control.

### Training System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["config"]
        LogDir["logdir"]
        Datasets["datasets"]
    end
    
    subgraph "Training Orchestration"
        TrainFunc["utility.train()"]
        Trainer["trainer_.Trainer"]
        DefineModel["define_model.define_model()"]
    end
    
    subgraph "Model Construction"
        Cell["config.cell()"]
        Encoder["config.encoder"]
        Heads["config.heads"]
        Graph["tools.AttrDict(graph)"]
    end
    
    subgraph "Objective System"
        ComputeObj["utility.compute_objectives()"]
        Objectives["Objective namedtuples"]
        ApplyOpt["utility.apply_optimizers()"]
    end
    
    subgraph "Data Management"
        GetBatch["utility.get_batch()"]
        InitialEpisodes["utility.collect_initial_episodes()"]
        SimulateEpisodes["utility.simulate_episodes()"]
    end
    
    subgraph "Monitoring"
        Summaries["TensorFlow summaries"]
        PrintMetrics["utility.print_metrics()"]
        SaveConfig["utility.save_config()"]
    end
    
    Config --> TrainFunc
    LogDir --> TrainFunc
    Datasets --> TrainFunc
    
    TrainFunc --> Trainer
    TrainFunc --> DefineModel
    
    DefineModel --> Cell
    DefineModel --> Encoder  
    DefineModel --> Heads
    Cell --> Graph
    Encoder --> Graph
    Heads --> Graph
    
    Graph --> ComputeObj
    ComputeObj --> Objectives
    Objectives --> ApplyOpt
    
    Datasets --> GetBatch
    GetBatch --> DefineModel
    
    DefineModel --> SimulateEpisodes
    Config --> InitialEpisodes
    
    ApplyOpt --> Summaries
    DefineModel --> PrintMetrics
    Config --> SaveConfig
```

Sources: [planet/training/utility.py:132-190](), [planet/training/define_model.py:28-96]()

## Core Training Components

The training system consists of several key components that work together to implement the complete learning pipeline.

### Training Orchestrator

The `utility.train()` function serves as the main entry point for training, coordinating between configuration loading, dataset management, and the core training loop. It creates a `trainer_.Trainer` instance that manages training phases, checkpointing, and summary generation.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `utility.train()` | Main training orchestration | Configuration management, dataset handling, training loop |
| `trainer_.Trainer` | Training state management | Phase management, checkpointing, logging |
| `define_model.define_model()` | Model graph construction | TensorFlow graph building, objective setup |

### Objective System

The training system uses a flexible objective system based on the `Objective` namedtuple, which allows for multiple loss terms with different optimization targets and variable scoping.

```mermaid
graph LR
    subgraph "Objective Computation"
        Posterior["posterior states"]
        Prior["prior states"] 
        Target["target data"]
        
        ComputeObj["utility.compute_objectives()"]
        
        Posterior --> ComputeObj
        Prior --> ComputeObj
        Target --> ComputeObj
    end
    
    subgraph "Objective Types"
        Divergence["divergence objective"]
        Overshooting["overshooting objective"]
        HeadObj["head prediction objectives"]
        
        ComputeObj --> Divergence
        ComputeObj --> Overshooting  
        ComputeObj --> HeadObj
    end
    
    subgraph "Optimization"
        ObjectiveList["List[Objective]"]
        ApplyOpt["utility.apply_optimizers()"]
        Optimizers["config.optimizers"]
        
        Divergence --> ObjectiveList
        Overshooting --> ObjectiveList
        HeadObj --> ObjectiveList
        
        ObjectiveList --> ApplyOpt
        Optimizers --> ApplyOpt
    end
```

Sources: [planet/training/utility.py:32-34](), [planet/training/utility.py:192-235](), [planet/training/utility.py:237-277]()

### Active Data Collection

A key feature of the training system is active data collection, where the model is used during training to collect new episodes through simulation. This enables continuous improvement of the dataset as the model learns.

The data collection process involves:

1. **Initial Episode Collection**: Random episodes collected before training begins via `utility.collect_initial_episodes()`
2. **Training-time Collection**: Episodes collected using the current model through `utility.simulate_episodes()`
3. **Batch Processing**: Data loading and batching through `utility.get_batch()`

## Training Data Flow

The training system processes data through multiple stages, from initial collection through optimization:

```mermaid
graph TD
    subgraph "Data Sources"
        RandomEps["Random Episodes"]
        TrainEps["Training Episodes"]
        TestData["Test Dataset"]
    end
    
    subgraph "Data Processing"
        InitialCollect["collect_initial_episodes()"]
        GetBatch["get_batch()"]
        DataDict["data dictionary"]
    end
    
    subgraph "Model Processing"
        Embedded["encoder(data)"]
        ClosedLoop["tools.unroll.closed_loop()"]
        PriorPost["prior, posterior states"]
    end
    
    subgraph "Objective Computation"
        CompObj["compute_objectives()"]
        ObjList["objectives list"]
        ApplyOpt["apply_optimizers()"]
    end
    
    subgraph "Outputs"
        Summaries["summaries"]
        Score["score"]
        Updates["parameter updates"]
    end
    
    RandomEps --> InitialCollect
    TrainEps --> GetBatch
    TestData --> GetBatch
    
    InitialCollect --> GetBatch
    GetBatch --> DataDict
    DataDict --> Embedded
    
    Embedded --> ClosedLoop
    ClosedLoop --> PriorPost
    
    PriorPost --> CompObj
    CompObj --> ObjList
    ObjList --> ApplyOpt
    
    ApplyOpt --> Summaries
    ApplyOpt --> Updates
    CompObj --> Score
```

Sources: [planet/training/define_model.py:53-96](), [planet/training/utility.py:102-129](), [planet/training/utility.py:328-344]()

## Configuration Integration

The training system is heavily configuration-driven, with most behavior controlled through the configuration object. Key configuration aspects include:

- **Model Architecture**: Cell type, encoder/decoder specifications, head configurations
- **Training Parameters**: Batch sizes, step counts, learning rates
- **Loss Configuration**: Loss scales, gradient head specifications, free nats
- **Data Collection**: Episode collection schedules, environment parameters
- **Monitoring**: Logging frequencies, checkpoint intervals, summary settings

The configuration system enables flexible experimentation without code changes, supporting different model architectures, training strategies, and hyperparameter settings through declarative configuration.

## Training Phases

The training system supports multiple phases with different behaviors:

| Phase | Purpose | Data Source | Operations |
|-------|---------|-------------|------------|
| `train` | Model learning | Training dataset | Gradient updates, active collection |
| `test` | Evaluation | Test dataset | Forward pass only, metrics computation |

Phase switching is handled automatically by the `trainer_.Trainer` class based on the configured step counts and schedules.

Sources: [planet/training/utility.py:132-190](), [planet/training/define_model.py:28-96](), [planet/training/utility.py:237-277]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/training/define_model.py](planet/training/define_model.py)
- [planet/training/utility.py](planet/training/utility.py)

</details>



This document explains PlaNet's core training process, including the training loop orchestration, model graph construction, objective computation, and optimization. It covers how PlaNet iteratively trains its state-space models using various loss functions and optimizers.

For information about training summaries and monitoring, see [Monitoring and Summaries](#4.2). For details about specific model architectures being trained, see [Models](#3).

## Training Loop Overview

PlaNet's training process is orchestrated by the `train` function in [planet/training/utility.py:132-190](). This function coordinates model definition, data loading, and the iterative training process across multiple phases (training and testing).

```mermaid
graph TD
    A["train()"] --> B["load_config() or save_config()"]
    B --> C["trainer_.Trainer()"]
    C --> D["get_batch()"]
    D --> E["model_fn(data, trainer, config)"]
    E --> F["trainer.add_phase('train')"]
    E --> G["trainer.add_phase('test')"]
    F --> H["trainer.iterate()"]
    G --> H
    H --> I["yield scores"]
    
    E --> J["define_model()"]
    J --> K["compute_objectives()"]
    K --> L["apply_optimizers()"]
```

**Training Loop Architecture**

Sources: [planet/training/utility.py:132-190]()

The training process follows these key steps:

1. **Configuration Management**: Load existing configuration or save new one to logging directory
2. **Trainer Setup**: Create `Trainer` instance to manage training phases and checkpointing
3. **Data Pipeline**: Set up batch data loading for training and test phases
4. **Model Definition**: Build the computational graph via `model_fn` (typically `define_model`)
5. **Phase Configuration**: Configure training and test phases with different step counts and logging frequencies
6. **Training Iteration**: Execute the training loop, yielding test scores

## Model Graph Construction

The `define_model` function in [planet/training/define_model.py:28-95]() builds the complete TensorFlow computational graph for training. This includes model instantiation, forward passes, and optimization setup.

```mermaid
graph TD
    A["define_model(data, trainer, config)"] --> B["config.cell()"]
    A --> C["config.encoder()"]
    A --> D["config.heads creation"]
    
    B --> E["cell"]
    C --> F["encoder"]
    D --> G["heads[key]"]
    
    F --> H["embedded = encoder(data)"]
    H --> I["tools.unroll.closed_loop()"]
    E --> I
    I --> J["prior, posterior"]
    
    J --> K["utility.compute_objectives()"]
    K --> L["utility.apply_optimizers()"]
    L --> M["summaries, grad_norms"]
    
    A --> N["Active data collection"]
    N --> O["utility.simulate_episodes()"]
```

**Model Graph Construction Flow**

Sources: [planet/training/define_model.py:28-95]()

The model definition process includes:

| Component | Purpose | Configuration Source |
|-----------|---------|---------------------|
| `cell` | Core state-space model (DRNN/RSSM/SSM) | `config.cell()` |
| `encoder` | Observation encoding network | `config.encoder` |
| `heads` | Output prediction networks | `config.heads` |

The graph construction creates templates for reusable network components and initializes them with dummy data to establish variable shapes.

## Objective Computation

The `compute_objectives` function in [planet/training/utility.py:192-234]() computes multiple loss objectives that train different aspects of the model. Each objective has specific gradient flow and optimization characteristics.

```mermaid
graph TD
    A["compute_objectives(posterior, prior, target, graph, config)"] --> B["graph.cell.features_from_state(posterior)"]
    B --> C["raw_features"]
    
    C --> D{{"config.loss_scales[name]"}}
    D --> E["divergence"]
    D --> F["overshooting"] 
    D --> G["head objectives"]
    
    E --> H["graph.cell.divergence_from_states()"]
    F --> I["tools.overshooting()"]
    G --> J["heads[name].log_prob()"]
    
    H --> K["Objective('divergence', loss, min)"]
    I --> L["Objective('overshooting', loss, min)"]
    J --> M["Objective(name, logprob, max)"]
    
    K --> N["objectives list"]
    L --> N
    M --> N
```

**Objective Computation Process**

Sources: [planet/training/utility.py:192-234]()

### Objective Types

The system computes several types of objectives:

| Objective | Purpose | Goal | Loss Function |
|-----------|---------|------|---------------|
| `divergence` | Regularize latent states | minimize | KL divergence between posterior and prior |
| `overshooting` | Multi-step prediction consistency | minimize | KL divergence for future states |
| Head objectives | Reconstruct observations/rewards | maximize | Log probability of target data |

### Gradient Flow Control

The function implements sophisticated gradient flow control based on configuration:

- **Stopped gradients**: For heads not in `config.gradient_heads`, gradients are stopped using `tf.stop_gradient(raw_features)`
- **Include/exclude patterns**: Each objective specifies regex patterns for which variables to optimize
- **Free nats**: Minimum KL divergence constraint via `config.free_nats`

## Optimizer Application

The `apply_optimizers` function in [planet/training/utility.py:237-276]() applies different optimizers to different objective components, enabling fine-grained control over training dynamics.

```mermaid
graph TD
    A["apply_optimizers(objectives, trainer, config)"] --> B["Process objectives"]
    B --> C["Apply loss scales"]
    C --> D["Merge whole-model objectives"]
    
    D --> E{{"For each objective"}}
    E --> F["config.optimizers[ob.name]"]
    F --> G["optimizer.maybe_minimize()"]
    
    G --> H["summary"]
    G --> I["grad_norm"]
    
    H --> J["summaries list"]
    I --> K["grad_norms dict"]
    
    E --> L["condition = tf.equal(trainer.phase, 'train')"]
    L --> G
```

**Optimizer Application Flow**

Sources: [planet/training/utility.py:237-276]()

### Optimizer Configuration

Each objective can have its own optimizer configuration:

- **Separate optimizers**: Different learning rates and algorithms per objective
- **Variable selection**: Include/exclude patterns control which variables each optimizer affects
- **Training phase conditioning**: Optimizers only apply during training phase
- **Gradient monitoring**: Gradient norms are tracked for each optimizer

## Data Flow During Training

The training process handles data flow through multiple phases and datasets using the `get_batch` function in [planet/training/utility.py:102-129]().

```mermaid
graph TD
    A["get_batch(datasets, phase, reset)"] --> B["datasets.train.make_one_shot_iterator()"]
    A --> C["datasets.test.make_one_shot_iterator()"]
    
    B --> D["train_iterator"]
    C --> E["test_iterator"]
    
    D --> F["tf.cond(tf.equal(phase, 'train'))"]
    E --> F
    F --> G["data batch"]
    
    G --> H["Add 'length' field if missing"]
    H --> I["return data dict"]
```

**Data Flow Architecture**

Sources: [planet/training/utility.py:102-129]()

### Data Handling Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Phase switching | `tf.cond` based on `phase` tensor | Route to train/test datasets |
| Iterator reset | Test iterator reset each epoch | Consistent test evaluation |
| Length inference | Automatic sequence length detection | Handle variable-length episodes |
| Dictionary normalization | Convert single tensors to dicts | Consistent data interface |

## Active Data Collection

During training, PlaNet actively collects new episodes using the current model for planning. This is implemented in the `define_model` function through scheduled episode simulation.

```mermaid
graph TD
    A["Active Data Collection"] --> B["config.train_collects"]
    B --> C["tools.schedule.binary()"]
    C --> D["Collection schedule"]
    
    D --> E["tf.cond(phase=='train' and schedule)"]
    E --> F["utility.simulate_episodes()"]
    F --> G["control.simulate()"]
    
    G --> H["env_ctor()"]
    G --> I["agent_config"]
    I --> J["cell, encoder, planner"]
    
    H --> K["Environment interaction"]
    J --> K
    K --> L["Episode data"]
    L --> M["Save to dataset"]
```

**Active Data Collection Process**

Sources: [planet/training/define_model.py:64-78](), [planet/training/utility.py:279-307]()

### Collection Configuration

The active collection system supports:

- **Scheduled collection**: Episodes collected at specified intervals using `tools.schedule.binary`
- **Multiple collectors**: Different collection configurations via `config.train_collects`
- **Planning integration**: Uses current model for MPC-based action selection
- **Data persistence**: Episodes saved to dataset directories for reuse

### Agent Configuration

The collection process configures agents with current model components:

| Component | Source | Purpose |
|-----------|--------|---------|
| `cell` | Current trained model | State dynamics |
| `encoder` | Current trained encoder | Observation processing |
| `planner` | `params.planner` function | Action optimization |
| `objective` | `params.objective` function | Planning objective |

Sources: [planet/training/utility.py:279-307](), [planet/training/define_model.py:28-95](), [planet/training/utility.py:132-190](), [planet/training/utility.py:192-234](), [planet/training/utility.py:237-276](), [planet/training/utility.py:102-129]()

---

# Page: Monitoring and Summaries

# Monitoring and Summaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/tools/summary.py](planet/tools/summary.py)
- [planet/training/define_summaries.py](planet/training/define_summaries.py)

</details>



The monitoring and summaries system provides comprehensive tracking and visualization capabilities for PlaNet's training process and model performance. This system generates TensorBoard-compatible summaries that allow users to monitor training progress, analyze model predictions, and evaluate performance across different aspects of the model-based reinforcement learning system.

For information about the training process itself, see [Training Process](#4.1). For visualization tools specifically, see [Summary and Visualization Tools](#7.1).

## Overview

PlaNet's monitoring system is built around two main components: a centralized summary definition system and a collection of specialized summary utilities. The system tracks everything from basic training metrics to complex visual comparisons of predicted versus actual image sequences.

### Summary Generation Architecture

```mermaid
graph TD
    A["define_summaries()"] --> B["General Summaries"]
    A --> C["Closed-loop Summaries"]
    A --> D["Open-loop Summaries"]
    A --> E["Simulation Summaries"]
    
    B --> F["data_summaries()"]
    B --> G["dataset_summaries()"]
    B --> H["objective_summaries()"]
    B --> I["Performance Metrics"]
    
    C --> J["state_summaries()"]
    C --> K["dist_summaries()"]
    C --> L["image_summaries()"]
    
    D --> M["prediction_summaries()"]
    D --> N["plot_summary()"]
    
    E --> O["simulate_episodes()"]
    E --> P["gif_summary()"]
    
    style A fill:#f9f9f9
    style B fill:#e1f5fe
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style E fill:#f3e5f5
```

**Sources:** [planet/training/define_summaries.py:27-117]()

## Core Summary Types

The system generates several categories of summaries, each serving different monitoring purposes:

| Summary Category | Purpose | Key Metrics |
|------------------|---------|-------------|
| General | Basic training metrics | Objectives, timing, dataset statistics |
| Closed-loop | Model performance with ground truth | State distributions, prediction accuracy |
| Open-loop | Long-term prediction capability | Future state predictions, divergence tracking |
| Simulation | Agent performance in environment | Episode returns, behavior analysis |

### General Training Summaries

The general summaries track fundamental training metrics and system performance:

```mermaid
graph LR
    A["Training Data"] --> B["data_summaries()"]
    C["Dataset Directory"] --> D["dataset_summaries()"]
    E["Objective Values"] --> F["objective_summaries()"]
    G["Timing Metrics"] --> H["Performance Tracking"]
    
    B --> I["Image Strips"]
    B --> J["Data Histograms"]
    
    D --> K["Episode Count"]
    
    F --> L["Loss Values"]
    
    H --> M["Steps/Second"]
    H --> N["Seconds/Step"]
    
    style B fill:#e1f5fe
    style D fill:#e8f5e8
    style F fill:#fff3e0
    style H fill:#f3e5f5
```

Key functions for general summaries:
- `data_summaries()` creates visualizations of input data including image strips
- `dataset_summaries()` tracks dataset statistics like episode count
- `objective_summaries()` monitors training loss components
- Performance timing tracks training speed metrics

**Sources:** [planet/training/define_summaries.py:44-58](), [planet/tools/summary.py:75-96](), [planet/tools/summary.py:174-179]()

### State and Distribution Summaries

The system provides detailed monitoring of the model's internal state representations:

```mermaid
graph TB
    A["Model States"] --> B["Prior States"]
    A --> C["Posterior States"]
    
    B --> D["state_summaries()"]
    C --> D
    
    D --> E["Prior Entropy"]
    D --> F["Posterior Entropy"] 
    D --> G["KL Divergence"]
    D --> H["Standard Deviations"]
    
    I["Distribution Predictions"] --> J["dist_summaries()"]
    
    J --> K["Mode Statistics"]
    J --> L["Standard Deviation Stats"]
    J --> M["Log Probabilities"]
    J --> N["Absolute Errors"]
    
    style D fill:#e1f5fe
    style J fill:#e8f5e8
```

The `state_summaries()` function tracks:
- Prior and posterior state entropy measures
- KL divergence between prior and posterior distributions
- Standard deviation statistics for distribution spread analysis

**Sources:** [planet/tools/summary.py:98-124](), [planet/tools/summary.py:127-146]()

## Visual Monitoring Components

### Image Prediction Summaries

PlaNet generates comprehensive visual summaries comparing predicted and actual images:

```mermaid
graph LR
    A["Predicted Images"] --> B["image_summaries()"]
    C["Target Images"] --> B
    
    B --> D["Prediction Strips"]
    B --> E["Change Detection"]
    B --> F["Error Visualization"]
    B --> G["Animation GIFs"]
    
    D --> H["Image Strip Summary"]
    E --> I["Frame Differences"]
    F --> J["Prediction Errors"]
    G --> K["gif_summary()"]
    
    style B fill:#e1f5fe
    style H fill:#e8f5e8
    style K fill:#fff3e0
```

The `image_summaries()` function creates:
- Side-by-side prediction vs target comparisons
- Frame-to-frame change detection visualizations
- Error heatmaps showing prediction mistakes
- Animated GIFs showing temporal sequences

**Sources:** [planet/tools/summary.py:149-171]()

### Prediction Analysis Plots

For non-image predictions, the system generates matplotlib-based plots:

```mermaid
graph TD
    A["Prediction Data"] --> B["prediction_summaries()"]
    
    B --> C["Trajectory Plots"]
    B --> D["Log Probability Plots"]
    
    C --> E["plot_summary()"]
    D --> E
    
    E --> F["Matplotlib Figure"]
    F --> G["TensorFlow Summary"]
    
    H["Control Dependencies"] --> E
    
    style B fill:#e1f5fe
    style E fill:#e8f5e8
    style H fill:#fff3e0
```

The plotting system handles thread-safety concerns by using control dependencies to ensure matplotlib's global state doesn't cause conflicts between concurrent plot generations.

**Sources:** [planet/tools/summary.py:32-72](), [planet/tools/summary.py:182-220]()

## Simulation Performance Monitoring

### Episode Simulation Summaries

The system monitors agent performance through simulated episodes:

```mermaid
graph LR
    A["Test Phase Check"] --> B["simulate_episodes()"]
    B --> C["Episode Collection"]
    C --> D["Performance Metrics"]
    C --> E["Behavior GIFs"]
    
    D --> F["Return Values"]
    E --> G["Visual Summaries"]
    
    F --> H["Score Calculation"]
    G --> I["gif_summary()"]
    
    style B fill:#e1f5fe
    style C fill:#e8f5e8
    style H fill:#fff3e0
```

Simulation summaries are only generated during the test phase to avoid expensive computations during training. The system creates:
- Episode return summaries for performance tracking
- Visual GIF summaries showing agent behavior
- Aggregate score calculations across multiple test environments

**Sources:** [planet/training/define_summaries.py:98-117]()

## Integration with Training System

### Summary Collection and Merging

The `define_summaries()` function orchestrates all summary types:

```mermaid
graph TB
    A["define_summaries()"] --> B["Summary Lists"]
    
    B --> C["General Summaries"]
    B --> D["Closed-loop Summaries"] 
    B --> E["Open-loop Summaries"]
    B --> F["Simulation Summaries"]
    
    C --> G["tf.summary.merge()"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Merged Summary Tensor"]
    
    I["Simulation Returns"] --> J["Score Calculation"]
    J --> K["Performance Score"]
    
    style A fill:#f9f9f9
    style G fill:#e1f5fe
    style J fill:#e8f5e8
```

The function returns both merged summary tensors for TensorBoard visualization and scalar performance scores for training optimization.

**Sources:** [planet/training/define_summaries.py:115-117]()

### Thread Safety and Control Dependencies

The system handles matplotlib's thread-safety limitations through careful use of TensorFlow control dependencies:

| Component | Thread Safety Mechanism | Purpose |
|-----------|-------------------------|---------|
| Plot Summaries | Control Dependencies | Serialize matplotlib operations |
| Summary Collection | Dependency Chains | Ensure proper execution order |
| Performance Metrics | Variable Updates | Thread-safe timing calculations |

**Sources:** [planet/training/define_summaries.py:29](), [planet/tools/summary.py:207-219]()

---

# Page: Control and Environment System

# Control and Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/control/simulate.py](planet/control/simulate.py)
- [planet/control/wrappers.py](planet/control/wrappers.py)

</details>



This document covers PlaNet's control and environment system, which provides a standardized interface between the model-based learning algorithms and diverse reinforcement learning environments. The system handles environment abstraction, batch processing, simulation orchestration, and integration with planning algorithms.

For information about the planning algorithms themselves, see [Planning and Control](#5.3). For details about specific wrapper implementations, see [Environment Wrappers](#5.1). For simulation orchestration details, see [Simulation Engine](#5.2).

## Architecture Overview

The control and environment system serves as the bridge between PlaNet's neural network models and external environments like DeepMind Control Suite and OpenAI Gym. It provides environment standardization, batch processing capabilities, and simulation orchestration.

```mermaid
graph TD
    subgraph "External Environments"
        A[dm_control] --> B["DeepMindWrapper"]
        C[gym] --> D["Gym Environment"]
        E[custom] --> F["Custom Environment"]
    end
    
    subgraph "Wrapper Pipeline"
        G["ObservationDict"] --> H["PixelObservations"]
        H --> I["NormalizeActions"] 
        I --> J["MaximumDuration"]
        J --> K["CollectGymDataset"]
    end
    
    subgraph "Batch Processing"
        L["Async"] --> M["BatchEnv"]
        M --> N["InGraphBatchEnv"]
    end
    
    subgraph "Simulation System"
        O["simulate()"] --> P["collect_rollouts()"]
        P --> Q["simulate_step()"]
        Q --> R["MPCAgent"]
    end
    
    B --> G
    D --> G
    F --> G
    
    K --> L
    N --> O
    R --> S["Model Training"]
    
    style B fill:#f9f9f9
    style N fill:#f9f9f9
    style O fill:#f9f9f9
```

**Title:** Control and Environment System Architecture

Sources: [planet/control/wrappers.py:1-750](), [planet/control/simulate.py:1-246]()

## Environment Wrapper System

The wrapper system provides a composable pipeline for standardizing diverse environments. Each wrapper implements a specific transformation while maintaining the OpenAI Gym interface.

### Core Wrapper Classes

| Wrapper Class | Purpose |
|---------------|---------|
| `ObservationDict` | Converts scalar observations to dictionary format |
| `PixelObservations` | Adds rendered pixel observations to observation space |
| `NormalizeActions` | Normalizes action space to [-1, 1] range |
| `ActionRepeat` | Repeats actions for multiple environment steps |
| `MaximumDuration` | Limits episode length |
| `DeepMindWrapper` | Adapts DeepMind Control Suite to Gym interface |
| `CollectGymDataset` | Collects episodes and saves them as datasets |
| `Async` | Enables asynchronous environment execution |

```mermaid
graph LR
    subgraph "Observation Processing"
        A["ObservationDict"] --> B["SelectObservations"]
        B --> C["ConcatObservation"]
        C --> D["PixelObservations"]
        D --> E["ProcessObservation"]
    end
    
    subgraph "Action Processing"  
        F["NormalizeActions"] --> G["PadActions"]
        G --> H["ActionRepeat"]
    end
    
    subgraph "Episode Control"
        I["MaximumDuration"] --> J["MinimumDuration"]
    end
    
    subgraph "Data Collection"
        K["CollectGymDataset"] --> L["ConvertTo32Bit"]
    end
    
    E --> F
    H --> I  
    J --> K
    L --> M["Final Environment"]
    
    style A fill:#f9f9f9
    style F fill:#f9f9f9
    style I fill:#f9f9f9
    style K fill:#f9f9f9
```

**Title:** Environment Wrapper Pipeline

### Key Wrapper Implementations

The `DeepMindWrapper` class [planet/control/wrappers.py:270-317]() adapts DeepMind Control Suite environments to the OpenAI Gym interface:

```python
class DeepMindWrapper(object):
  def __init__(self, env, render_size=(64, 64), camera_id=0)
  def step(self, action)  # Returns (obs, reward, done, info)
  def reset(self)         # Returns initial observation
```

The `PixelObservations` wrapper [planet/control/wrappers.py:131-181]() adds visual observations by rendering the environment:

```python
class PixelObservations(object):
  def __init__(self, env, size=(64, 64), dtype=np.uint8, key='image')
  def _render_image(self)  # Renders and processes image
```

The `Async` wrapper [planet/control/wrappers.py:560-750]() enables parallel environment execution using either threads or processes:

```python
class Async(object):
  def __init__(self, constructor, strategy='thread')
  def step(self, action, blocking=True)
  def reset(self, blocking=True)
```

Sources: [planet/control/wrappers.py:270-317](), [planet/control/wrappers.py:131-181](), [planet/control/wrappers.py:560-750]()

## Simulation Engine

The simulation engine orchestrates episode collection and provides integration with the planning system. The main entry point is the `simulate()` function [planet/control/simulate.py:33-58]().

```mermaid
graph TD
    subgraph "Simulation Orchestration"
        A["simulate()"] --> B["collect_rollouts()"]
        B --> C["define_batch_env()"]
        B --> D["MPCAgent()"]
        B --> E["tf.scan()"]
    end
    
    subgraph "Batch Environment Setup"
        F["env_ctor"] --> G["factory()"]
        G --> H["BatchEnv()"]
        H --> I["InGraphBatchEnv()"]
    end
    
    subgraph "Episode Collection Loop"
        J["simulate_fn()"] --> K["simulate_step()"]
        K --> L["_define_step()"]
        K --> M["_define_begin_episode()"]
        K --> N["_define_end_episode()"]
    end
    
    C --> F
    I --> J
    E --> J
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style K fill:#f9f9f9
```

**Title:** Simulation Engine Flow

### Core Simulation Functions

The `simulate()` function provides the main interface for episode collection:

- **Parameters**: `step`, `env_ctor`, `duration`, `num_agents`, `agent_config`
- **Returns**: Summary tensors, mean return, cleanup function
- **Purpose**: Orchestrates rollout collection and summary generation

The `collect_rollouts()` function [planet/control/simulate.py:61-91]() implements the core collection logic:

- Creates batch environment using `define_batch_env()`
- Instantiates `MPCAgent` for action selection
- Uses `tf.scan()` to iterate over time steps
- Returns collected episodes, images, actions, rewards

The `simulate_step()` function [planet/control/simulate.py:113-245]() handles individual simulation steps:

- Manages episode beginnings and endings
- Coordinates between batch environment and agent
- Tracks scores and episode lengths
- Generates summaries

Sources: [planet/control/simulate.py:33-58](), [planet/control/simulate.py:61-91](), [planet/control/simulate.py:113-245]()

## Batch Environment Processing

The system supports batch processing of multiple environments with different isolation strategies. The `define_batch_env()` function [planet/control/simulate.py:94-110]() creates batch environments based on the `isolate_envs` parameter.

### Isolation Strategies

| Strategy | Implementation | Blocking | Use Case |
|----------|---------------|----------|----------|
| `'none'` | Direct execution | Yes | Single environment, debugging |
| `'thread'` | Thread-based | No | Multiple environments, shared memory |
| `'process'` | Process-based | No | Multiple environments, isolated memory |

### Batch Environment Classes

The batch processing system uses two main classes:

1. **`BatchEnv`** [planet/control/batch_env.py]() - Manages multiple environment instances
2. **`InGraphBatchEnv`** [planet/control/in_graph_batch_env.py]() - Provides TensorFlow graph integration

```mermaid
graph LR
    subgraph "Environment Creation"
        A["env_ctor"] --> B["factory()"]
        B --> C["Async/Direct"]
        C --> D["Individual Envs"]
    end
    
    subgraph "Batch Processing"
        E["BatchEnv"] --> F["Parallel Execution"]
        F --> G["Result Aggregation"]
    end
    
    subgraph "Graph Integration"
        H["InGraphBatchEnv"] --> I["TensorFlow Ops"]
        I --> J["Graph Execution"]
    end
    
    D --> E
    G --> H
    J --> K["Training System"]
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style H fill:#f9f9f9
```

**Title:** Batch Environment Processing Pipeline

Sources: [planet/control/simulate.py:94-110]()

## Integration with Model Training

The control and environment system integrates closely with PlaNet's model training through several mechanisms:

### Data Collection Pipeline

1. **Episode Generation**: `CollectGymDataset` wrapper saves episodes as compressed NumPy files
2. **Batch Processing**: Multiple environments run in parallel for efficient data collection  
3. **Summary Generation**: Performance metrics and visualizations for monitoring
4. **Model Integration**: Collected data feeds into the training pipeline

### Key Integration Points

- **Environment Constructor**: Used by training system to create standardized environments
- **Observation Processing**: Wrappers ensure observations match model input requirements
- **Action Processing**: Normalization ensures actions work with planning algorithms
- **Episode Management**: Duration control and data collection support training workflows

```mermaid
graph TD
    subgraph "Training Integration"
        A["Training System"] --> B["Environment Constructor"]
        B --> C["Wrapper Pipeline"]
        C --> D["Batch Environment"]
        D --> E["Simulation Engine"]
    end
    
    subgraph "Data Flow"
        F["Episode Collection"] --> G["Dataset Storage"]
        G --> H["Training Data"]
        H --> I["Model Updates"]
    end
    
    subgraph "Control Loop"
        J["Model Predictions"] --> K["MPC Planning"]
        K --> L["Action Selection"]
        L --> M["Environment Step"]
    end
    
    E --> F
    I --> J
    M --> N["Next Observation"]
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style K fill:#f9f9f9
```

**Title:** Control System Integration with Training

The control and environment system provides the foundation for PlaNet's model-based reinforcement learning by standardizing diverse environments, enabling efficient batch processing, and orchestrating the interaction between planning algorithms and environment dynamics.

Sources: [planet/control/wrappers.py:429-523](), [planet/control/simulate.py:33-91]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/control/wrappers.py](planet/control/wrappers.py)

</details>



## Purpose and Scope

The Environment Wrappers system provides a comprehensive set of wrapper classes that standardize diverse reinforcement learning environments for use within the PlaNet framework. These wrappers handle observation format conversion, action space normalization, episode duration control, data collection, and performance optimization. The wrappers follow the OpenAI Gym interface pattern, allowing them to be chained together to create complex preprocessing pipelines.

For information about how environments are used in batch processing, see [Batch Environment Processing](#5.4). For details on the simulation and episode collection process, see [Simulation Engine](#5.2).

## Wrapper Architecture Overview

The wrapper system is designed as a composable pipeline where each wrapper adds specific functionality while maintaining the standard environment interface. All wrappers implement the core methods (`step`, `reset`, `observation_space`, `action_space`) and use delegation via `__getattr__` to pass through other method calls.

```mermaid
graph TB
    subgraph "Raw Environments"
        A[DMControl] --> B["DeepMindWrapper"]
        C[OpenAI_Gym] --> D["ConvertTo32Bit"]
        E[Custom_Env] --> F["ObservationDict"]
    end
    
    subgraph "Observation Processing"
        B --> G["PixelObservations"]
        D --> H["SelectObservations"] 
        F --> I["ConcatObservation"]
        G --> J["ProcessObservation"]
        H --> J
        I --> J
    end
    
    subgraph "Action Processing"
        J --> K["NormalizeActions"]
        K --> L["PadActions"]
        L --> M["ActionRepeat"]
    end
    
    subgraph "Episode Control"
        M --> N["MaximumDuration"]
        N --> O["MinimumDuration"]
    end
    
    subgraph "Data Collection & Performance"
        O --> P["CollectGymDataset"]
        P --> Q["Async"]
    end
    
    Q --> R["Standardized Environment"]
```

Sources: [planet/control/wrappers.py:1-750]()

## Observation Processing Wrappers

These wrappers handle the conversion and standardization of observation formats to ensure compatibility with PlaNet's neural network architectures.

### ObservationDict
Converts single observations into dictionary format with a specified key. Essential for environments that don't naturally provide dictionary observations.

| Property | Description |
|----------|-------------|
| Input | Any observation format |
| Output | Dictionary with single key-value pair |
| Key Parameter | Configurable observation key (default: 'observ') |

### PixelObservations
Adds rendered pixel observations to existing observation dictionary. Crucial for visual learning tasks where the agent needs to learn from pixels.

| Property | Description |
|----------|-------------|
| Size | Configurable image dimensions (default: 64x64) |
| Data Type | Supports uint8 or float formats |
| Key | Configurable image key (default: 'image') |

### SelectObservations and ConcatObservation
Handle observation filtering and combination for environments with complex observation spaces.

```mermaid
graph LR
    subgraph "Observation Processing Pipeline"
        A["Raw_Observations"] --> B["ObservationDict"]
        B --> C["PixelObservations"]
        C --> D["SelectObservations"]
        D --> E["ConcatObservation"]
        E --> F["ProcessObservation"]
    end
    
    subgraph "Processing Functions"
        G["render()"] --> C
        H["key_selection"] --> D
        I["concatenate()"] --> E
        J["process_fn()"] --> F
    end
```

Sources: [planet/control/wrappers.py:37-100](), [planet/control/wrappers.py:131-181](), [planet/control/wrappers.py:102-129](), [planet/control/wrappers.py:66-100](), [planet/control/wrappers.py:368-395]()

## Action Processing Wrappers

These wrappers standardize action spaces across different environments to ensure consistent agent behavior.

### NormalizeActions
Normalizes bounded action spaces to the range [-1, 1], which is essential for neural network training stability. Only normalizes dimensions with finite bounds.

### ActionRepeat
Repeats the same action for multiple environment steps, effectively changing the temporal resolution of control. Useful for environments where fine-grained control isn't necessary.

### PadActions
Pads action spaces to a uniform size across multiple environments, enabling batch processing of environments with different action dimensionalities.

```mermaid
graph TD
    subgraph "Action Processing Flow"
        A["Agent_Action"] --> B["NormalizeActions"]
        B --> C["PadActions"] 
        C --> D["ActionRepeat"]
        D --> E["Environment_Step"]
    end
    
    subgraph "Transformations"
        F["[-1,1] normalization"] --> B
        G["dimension padding"] --> C
        H["temporal repeat"] --> D
    end
```

Sources: [planet/control/wrappers.py:246-268](), [planet/control/wrappers.py:225-244](), [planet/control/wrappers.py:397-427]()

## Episode Control Wrappers

These wrappers manage episode duration and termination conditions to ensure consistent training episodes.

### MaximumDuration
Enforces an upper bound on episode length by terminating episodes after a specified number of steps. Critical for preventing infinite episodes and ensuring consistent batch sizes.

### MinimumDuration
Prevents episodes from terminating too early by overriding the `done` flag until a minimum number of steps is reached. Useful for ensuring sufficient experience collection.

| Wrapper | Purpose | Implementation |
|---------|---------|----------------|
| `MaximumDuration` | Episode upper bound | Sets `done=True` at step limit |
| `MinimumDuration` | Episode lower bound | Overrides `done=False` before limit |

Sources: [planet/control/wrappers.py:319-343](), [planet/control/wrappers.py:345-366]()

## Environment Interface Wrappers

These wrappers provide compatibility layers for different environment APIs and data formats.

### DeepMindWrapper
Converts DeepMind Control Suite environments to the OpenAI Gym interface, handling differences in observation specifications, action spaces, and step return formats.

### ConvertTo32Bit
Ensures all data types are 32-bit for compatibility with TensorFlow operations and memory efficiency. Converts float64 to float32 and int64 to int32.

```mermaid
graph LR
    subgraph "Environment APIs"
        A["DMControl_TimeStep"] --> B["DeepMindWrapper"]
        C["Gym_Environment"] --> D["ConvertTo32Bit"]
    end
    
    subgraph "Standardized Interface"
        B --> E["observation_space"]
        D --> E
        B --> F["action_space"]
        D --> F
        B --> G["step()_method"]
        D --> G
        B --> H["reset()_method"]
        D --> H
    end
```

Sources: [planet/control/wrappers.py:270-317](), [planet/control/wrappers.py:525-558]()

## Data Collection and Performance Wrappers

These wrappers handle episode data collection and performance optimization for training.

### CollectGymDataset
Automatically collects and saves episode data as compressed NumPy files. Each episode is saved with observations, actions, and rewards in the format expected by PlaNet's training system.

| Feature | Description |
|---------|-------------|
| File Format | Compressed NPZ files |
| Naming Convention | Timestamp + UUID |
| Data Structure | Dictionary with observation, action, reward arrays |

### Async
Runs environments in separate processes for lock-free parallelism. Supports both thread-based and process-based execution strategies.

```mermaid
graph TB
    subgraph "Main Process"
        A["Agent"] --> B["Async_Wrapper"]
        B --> C["Pipe_Communication"]
    end
    
    subgraph "Worker Process"
        D["Environment_Constructor"] --> E["Environment_Instance"]
        E --> F["Worker_Loop"]
        F --> G["Message_Handler"]
    end
    
    subgraph "Communication"
        C --> H["_ACCESS"]
        C --> I["_CALL"] 
        C --> J["_RESULT"]
        C --> K["_EXCEPTION"]
        C --> L["_CLOSE"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
```

Sources: [planet/control/wrappers.py:429-523](), [planet/control/wrappers.py:560-750]()

## Wrapper Chain Integration

The wrappers are designed to be composed in chains that transform raw environments into standardized interfaces suitable for PlaNet. A typical wrapper chain might look like:

```mermaid
graph TD
    subgraph "Complete Wrapper Chain"
        A["Raw_Environment"] --> B["DeepMindWrapper"]
        B --> C["PixelObservations"]
        C --> D["NormalizeActions"]
        D --> E["MaximumDuration"]
        E --> F["CollectGymDataset"]
        F --> G["Async"]
        G --> H["Ready_for_PlaNet"]
    end
    
    subgraph "Data Flow"
        I["TimeStep"] --> J["Dict_Observations"]
        J --> K["Pixel_Images"]
        K --> L["Normalized_Actions"]
        L --> M["Episode_Control"]
        M --> N["NPZ_Files"]
        N --> O["Parallel_Execution"]
    end
```

The wrapper system ensures that regardless of the original environment interface (DeepMind Control, OpenAI Gym, custom environments), the final wrapped environment provides a consistent interface with standardized observation formats, normalized action spaces, controlled episode durations, and automatic data collection.

Sources: [planet/control/wrappers.py:1-750]()

---

# Page: Simulation Engine

# Simulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/control/random_episodes.py](planet/control/random_episodes.py)
- [planet/control/simulate.py](planet/control/simulate.py)

</details>



The Simulation Engine is responsible for orchestrating the collection of episode data from environments in PlaNet. It provides the infrastructure for running simulations with MPC agents, collecting rollouts, and generating performance summaries. This system handles both model-based episode collection using trained agents and random episode collection for initialization.

For information about the MPC agents used within simulations, see [Planning and Control](#5.3). For details about environment wrapper configuration, see [Environment Wrappers](#5.1). For batch environment processing mechanics, see [Batch Environment Processing](#5.4).

## Core Simulation Workflow

The simulation engine implements a complete workflow for collecting episodes from environments using model-based agents. The process involves setting up batch environments, instantiating MPC agents, and executing simulation steps while collecting comprehensive statistics and summaries.

```mermaid
graph TD
    A["simulate()"] --> B["collect_rollouts()"]
    B --> C["define_batch_env()"]
    B --> D["mpc_agent.MPCAgent()"]
    B --> E["tf.scan(simulate_fn)"]
    
    C --> F["BatchEnv creation"]
    C --> G["InGraphBatchEnv wrapping"] 
    
    E --> H["simulate_step()"]
    H --> I["_define_begin_episode()"]
    H --> J["_define_step()"]
    H --> K["_define_end_episode()"]
    
    A --> L["Summary generation"]
    A --> M["Performance metrics"]
```

**Simulation Workflow Architecture**

The `simulate()` function serves as the main entry point, coordinating episode collection and summary generation. It calls `collect_rollouts()` to perform the actual data collection, which uses TensorFlow's `tf.scan` to iterate through simulation steps.

Sources: [planet/control/simulate.py:33-58](), [planet/control/simulate.py:61-91]()

## Batch Environment Configuration

The simulation engine supports multiple environment isolation strategies to balance performance and resource usage. Environment isolation is controlled through the `isolate_envs` parameter in the simulation configuration.

| Isolation Strategy | Implementation | Blocking | Use Case |
|-------------------|----------------|----------|----------|
| `'none'` | Direct execution | Yes | Single-threaded, debugging |
| `'thread'` | `wrappers.Async` with thread strategy | No | Parallel execution, shared memory |
| `'process'` | `wrappers.Async` with process strategy | No | Full isolation, CPU-intensive tasks |

```mermaid
graph TD
    A["define_batch_env()"] --> B{isolate_envs}
    B -->|"none"| C["Direct factory()"]
    B -->|"thread"| D["wrappers.Async(strategy='thread')"]
    B -->|"process"| E["wrappers.Async(strategy='process')"]
    
    C --> F["blocking=True"]
    D --> G["blocking=False"]
    E --> H["blocking=False"]
    
    F --> I["batch_env.BatchEnv()"]
    G --> I
    H --> I
    
    I --> J["in_graph_batch_env.InGraphBatchEnv()"]
```

**Environment Isolation Architecture**

The `define_batch_env()` function creates a batch environment with the specified isolation strategy. All strategies ultimately create a `BatchEnv` wrapped by `InGraphBatchEnv` for TensorFlow graph integration.

Sources: [planet/control/simulate.py:94-110]()

## Simulation Step Execution

Each simulation step involves a complex orchestration of episode management, action selection, environment stepping, and statistics tracking. The `simulate_step()` function implements this as a state machine that handles episode boundaries and transitions.

```mermaid
graph TD
    A["simulate_step()"] --> B["Check for reset/done episodes"]
    B --> C["_define_begin_episode()"]
    C --> D["batch_env.reset()"]
    C --> E["algo.begin_episode()"]
    
    A --> F["_define_step()"]
    F --> G["algo.perform()"]
    F --> H["batch_env.step()"]
    F --> I["Update scores/lengths"]
    F --> J["algo.experience()"]
    
    A --> K["_define_end_episode()"]
    K --> L["mean_score.submit()"]
    K --> M["mean_length.submit()"]
    K --> N["algo.end_episode()"]
    
    A --> O["_define_summaries()"]
    O --> P["Summary generation"]
```

**Simulation Step State Machine**

The simulation step manages three key phases: episode initialization for environments that need reset, the core step execution with action selection and environment interaction, and episode finalization for completed episodes.

Key variables tracked during simulation:
- `score_var`: Cumulative rewards for each environment
- `length_var`: Episode lengths for each environment  
- `mean_score`: Streaming mean of completed episode scores
- `mean_length`: Streaming mean of completed episode lengths

Sources: [planet/control/simulate.py:113-245]()

## Episode Collection and Rollouts

The `collect_rollouts()` function implements the core episode collection logic using TensorFlow's `tf.scan` operation to iterate through simulation steps. It manages the temporal structure of episodes and handles data reshaping for batch processing.

```mermaid
graph TD
    A["collect_rollouts()"] --> B["Initialize MPC Agent"]
    B --> C["mpc_agent.MPCAgent(batch_env, step, agent_config)"]
    
    A --> D["Define simulate_fn()"]
    D --> E["simulate_step() call"]
    E --> F["Extract observations"]
    E --> G["Extract actions"] 
    E --> H["Extract rewards"]
    
    A --> I["tf.scan execution"]
    I --> J["Iterate over duration steps"]
    J --> K["Collect temporal sequences"]
    
    A --> L["Data reshaping"]
    L --> M["Transpose time/batch dimensions"]
    L --> N["Extract completed episodes"]
```

**Rollout Collection Architecture**

The function creates an MPC agent and defines a `simulate_fn` that performs individual simulation steps. The `tf.scan` operation iterates this function over the specified duration, collecting sequences of observations, actions, and rewards.

Data flow during rollout collection:
1. Initialize tensors with zeros matching environment dimensions
2. Use `tf.scan` with `parallel_iterations=1` for sequential execution
3. Extract completed episode scores using `tf.boolean_mask`
4. Transpose dimensions from `[time, batch, ...]` to `[batch, time, ...]`

Sources: [planet/control/simulate.py:61-91]()

## Summary Generation and Monitoring

The simulation engine generates comprehensive summaries for monitoring simulation performance. Summary generation is controlled by the `expensive_summaries` and `gif_summary` parameters, allowing users to balance monitoring detail with computational overhead.

| Summary Type | Condition | Content |
|-------------|-----------|---------|
| Basic | Always | Mean return scalar |
| Expensive | `expensive_summaries=True` | Return/reward/action histograms, image strips |
| Animation | `gif_summary=True` | GIF animations of episodes |

```mermaid
graph TD
    A["simulate() summaries"] --> B["tf.summary.scalar('return')"]
    A --> C{expensive_summaries}
    C -->|True| D["tf.summary.histogram('return_hist')"]
    C -->|True| E["tf.summary.histogram('reward_hist')"]
    C -->|True| F["tf.summary.histogram('action_hist')"]
    C -->|True| G["tools.image_strip_summary()"]
    
    A --> H{gif_summary}
    H -->|True| I["tools.gif_summary()"]
    
    J["simulate_step() summaries"] --> K["mean_score.clear()"]
    J --> L["mean_length.clear()"]
    
    B --> M["tf.summary.merge()"]
    D --> M
    E --> M
    F --> M
    G --> M
    I --> M
```

**Summary Generation Pipeline**

Summary generation occurs at two levels: within `simulate()` for rollout-level summaries and within `simulate_step()` for step-level statistics. The streaming mean objects track episode completion statistics across simulation runs.

Sources: [planet/control/simulate.py:46-57](), [planet/control/simulate.py:196-208]()

## Random Episode Collection

The simulation engine includes a utility for collecting random episodes from environments, primarily used for initial data collection before model training begins. The `random_episodes()` function provides a simple interface for this purpose.

```mermaid
graph TD
    A["random_episodes()"] --> B["env_ctor() creation"]
    B --> C["wrappers.CollectGymDataset() wrapping"]
    
    A --> D["Episode loop"]
    D --> E["env.reset()"]
    E --> F["Random policy loop"]
    F --> G["env.action_space.sample()"]
    G --> H["env.step(action)"]
    H --> I{done?}
    I -->|No| F
    I -->|Yes| J["Collect episode data"]
    
    J --> K{outdir specified?}
    K -->|No| L["Append to episodes list"]
    K -->|Yes| M["Save to disk via wrapper"]
    
    A --> N["env.close()"]
    N --> O["Return episodes"]
```

**Random Episode Collection Flow**

The function creates an environment, wraps it with `CollectGymDataset` for data collection, and runs episodes using random actions sampled from the environment's action space. Episodes can be saved to disk or returned as a list depending on the `outdir` parameter.

Key features:
- Uses `env.action_space.sample()` for random action selection
- Supports both in-memory collection and disk storage
- Handles environment cleanup with try/except for `close()`
- Extracts episode data from the `info` dictionary returned by the wrapper

Sources: [planet/control/random_episodes.py:22-39]()

---

# Page: Planning and Control

# Planning and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/control/planning.py](planet/control/planning.py)
- [planet/control/simulate.py](planet/control/simulate.py)

</details>



This document covers PlaNet's planning and control system, which implements model predictive control (MPC) using the cross-entropy method for action optimization. The planning system uses learned models to predict future states and optimize action sequences to maximize expected rewards.

For information about the simulation engine that executes planned actions, see [Simulation Engine](#5.2). For details about environment wrappers and batch processing, see [Environment Wrappers](#5.1) and [Batch Environment Processing](#5.4).

## Planning System Overview

PlaNet's planning system combines model-based rollouts with iterative action optimization. The system uses learned state-space models to predict future trajectories and optimizes action sequences using the cross-entropy method (CEM).

### Planning Architecture

```mermaid
graph TB
    subgraph "Planning Components"
        A[cross_entropy_method] --> B["Action Sampling"]
        B --> C["Model Rollouts"]
        C --> D["Objective Evaluation"]
        D --> E["Belief Refinement"]
        E --> F["Action Selection"]
    end
    
    subgraph "Model Integration"
        G["cell (State-Space Model)"] --> C
        H["objective_fn"] --> D
        I["state (Current State)"] --> A
    end
    
    subgraph "Control Flow"
        J["MPCAgent.perform"] --> A
        F --> K["Optimized Actions"]
        K --> L["Environment Step"]
    end
    
    G --> A
    H --> A
    I --> A
    
    style A fill:#f9f9f9
    style F fill:#f9f9f9
    style K fill:#f9f9f9
```

Sources: [planet/control/planning.py:24-63](), [planet/control/simulate.py:64]()

## Cross-Entropy Method Implementation

The core planning algorithm is implemented in the `cross_entropy_method` function, which performs iterative optimization of action sequences.

### Algorithm Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `amount` | Number of action sequences sampled per iteration | 1000 |
| `topk` | Number of best sequences used for belief update | 100 |
| `iterations` | Number of optimization iterations | 10 |
| `horizon` | Planning horizon length | Configuration dependent |
| `min_action` / `max_action` | Action bounds | -1 / 1 |

### Planning Process Flow

```mermaid
graph TD
    A["cross_entropy_method"] --> B["Initialize Belief"]
    B --> C["mean = zeros, stddev = ones"]
    
    C --> D["Start Iteration Loop"]
    D --> E["Sample Actions from Belief"]
    E --> F["normal = tf.random_normal"]
    F --> G["action = normal * stddev + mean"]
    G --> H["Clip Actions to Bounds"]
    
    H --> I["Execute Model Rollouts"]
    I --> J["tf.nn.dynamic_rnn(cell, ...)"]
    J --> K["Evaluate Objective"]
    K --> L["objective_fn(state)"]
    
    L --> M["Select Top-K Actions"]
    M --> N["tf.nn.top_k(return_, topk)"]
    N --> O["Update Belief"]
    O --> P["tf.nn.moments(best_actions, 1)"]
    P --> Q["New mean, stddev"]
    
    Q --> R{"More Iterations?"}
    R -->|Yes| D
    R -->|No| S["Return Final Mean Actions"]
    
    style A fill:#f9f9f9
    style I fill:#e8f5e8
    style S fill:#f9f9f9
```

Sources: [planet/control/planning.py:35-63]()

### Key Implementation Details

The cross-entropy method implementation includes several important technical aspects:

1. **Batch Processing**: Actions are sampled and evaluated in batches for efficiency [planet/control/planning.py:28-31]()
2. **State Expansion**: The initial state is tiled to match the number of action samples [planet/control/planning.py:29-30]()
3. **Action Clipping**: Actions are clipped to specified bounds to ensure valid control inputs [planet/control/planning.py:40]()
4. **Belief Update**: The action distribution is updated using moments of the top-performing sequences [planet/control/planning.py:52-53]()

## Model Predictive Control Integration

The planning system integrates with PlaNet's MPC framework through the `MPCAgent` class, which coordinates planning with environment interaction.

### Control Loop Integration

```mermaid
graph TB
    subgraph "Simulation Step"
        A["simulate_step"] --> B["algo.perform"]
        B --> C["MPCAgent Planning"]
        C --> D["cross_entropy_method"]
        D --> E["Optimized Action"]
        E --> F["batch_env.step"]
    end
    
    subgraph "Episode Management"
        G["algo.begin_episode"] --> H["Reset State"]
        I["algo.experience"] --> J["Update Model"]
        K["algo.end_episode"] --> L["Episode Cleanup"]
    end
    
    subgraph "State Management"
        M["prevob = batch_env.observ"] --> B
        F --> N["batch_env.reward"]
        F --> O["batch_env.done"]
        F --> P["batch_env.observ"]
        N --> I
        O --> I
        P --> I
    end
    
    A --> G
    F --> I
    O --> K
    
    style C fill:#f9f9f9
    style D fill:#e8f5e8
    style E fill:#f9f9f9
```

Sources: [planet/control/simulate.py:113-245](), [planet/control/simulate.py:64]()

### Algorithm Interface

The MPC agent implements a standard algorithm interface with these key methods:

- **`begin_episode`**: Initialize episode state and planning context [planet/control/simulate.py:148]()
- **`perform`**: Execute planning and return actions [planet/control/simulate.py:162]()
- **`experience`**: Process environment transitions [planet/control/simulate.py:169-174]()
- **`end_episode`**: Clean up episode resources [planet/control/simulate.py:194]()

## Simulation and Control Flow

The control system operates within the broader simulation framework, managing episodes and coordinating with batch environments.

### Episode Collection Process

```mermaid
graph TB
    subgraph "collect_rollouts"
        A["define_batch_env"] --> B["BatchEnv + InGraphBatchEnv"]
        B --> C["MPCAgent Creation"]
        C --> D["tf.scan over Duration"]
    end
    
    subgraph "simulate_fn Loop"
        E["simulate_step"] --> F["Planning + Action"]
        F --> G["Environment Step"]
        G --> H["Collect Observations"]
        H --> I["done, score, image, action, reward"]
    end
    
    subgraph "Data Organization"
        J["Transpose Tensors"] --> K["score, image, action, reward"]
        K --> L["Return to simulate()"]
    end
    
    D --> E
    I --> J
    
    style C fill:#f9f9f9
    style E fill:#e8f5e8
    style F fill:#f9f9f9
```

Sources: [planet/control/simulate.py:61-91]()

### Batch Environment Integration

The planning system works seamlessly with PlaNet's batch environment processing:

1. **Environment Creation**: Multiple environments are wrapped in `BatchEnv` and `InGraphBatchEnv` [planet/control/simulate.py:94-110]()
2. **Parallel Planning**: The MPC agent can plan for multiple environments simultaneously
3. **Synchronized Execution**: All environments step together using planned actions [planet/control/simulate.py:164]()

## Configuration and Usage

### Planning Configuration

Planning behavior is controlled through the `agent_config` parameter passed to simulation functions. Key configuration options include:

- **Horizon Length**: Number of steps to plan ahead
- **Sampling Parameters**: `amount`, `topk`, `iterations` for CEM
- **Action Bounds**: `min_action`, `max_action` constraints
- **Objective Function**: Reward prediction or custom objectives

### Integration with Training

The planning system integrates with the overall training process:

1. **Model Updates**: Planning uses the current learned model for predictions
2. **Experience Collection**: Planned actions generate training data for model improvement
3. **Performance Monitoring**: Planning effectiveness is tracked through return summaries [planet/control/simulate.py:46-47]()

Sources: [planet/control/simulate.py:33-58](), [planet/control/planning.py:24-26]()

---

# Page: Batch Environment Processing

# Batch Environment Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/control/batch_env.py](planet/control/batch_env.py)
- [planet/control/in_graph_batch_env.py](planet/control/in_graph_batch_env.py)

</details>



This page documents PlaNet's batch environment processing system, which enables efficient parallel execution of multiple environment instances during training and simulation. The system consists of two main components: `BatchEnv` for coordinating multiple environments, and `InGraphBatchEnv` for integrating batch environments within TensorFlow computation graphs.

For information about environment wrappers and standardization, see [Environment Wrappers](#5.1). For details about simulation orchestration, see [Simulation Engine](#5.2).

## Overview

The batch environment processing system allows PlaNet to step multiple environment instances simultaneously, significantly improving data collection efficiency during training. The system supports both blocking (sequential) and non-blocking (parallel) execution modes, with additional TensorFlow graph integration for seamless operation within the model's computational pipeline.

```mermaid
graph TB
    subgraph "Batch Environment System"
        A[Multiple_Environment_Instances] --> B[BatchEnv]
        B --> C[InGraphBatchEnv]
        C --> D[TensorFlow_Graph_Integration]
    end
    
    subgraph "Execution Modes"
        E[Blocking_Mode] --> F["Sequential Execution"]
        G[Non_Blocking_Mode] --> H["Parallel Execution"]
    end
    
    subgraph "State Management"
        I[observ_variable] --> J["Current Observations"]
        K[action_variable] --> L["Last Actions"]
        M[reward_variable] --> N["Current Rewards"]
        O[done_variable] --> P["Episode Done Flags"]
    end
    
    B --> E
    B --> G
    C --> I
    C --> K
    C --> M
    C --> O
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

Sources: [planet/control/batch_env.py:1-123](), [planet/control/in_graph_batch_env.py:1-188]()

## BatchEnv Class

The `BatchEnv` class provides the core functionality for coordinating multiple environment instances. It validates environment compatibility, manages batch operations, and supports both synchronous and asynchronous execution patterns.

### Architecture and Validation

```mermaid
graph TD
    A[Environment_List] --> B[BatchEnv.__init__]
    B --> C[observation_space_validation]
    B --> D[action_space_validation]
    C --> E["ValueError if spaces differ"]
    D --> E
    
    F[batch_step_request] --> G[action_validation]
    G --> H[Invalid_Action] --> I["ValueError with index"]
    G --> J[Valid_Actions] --> K[execution_mode_check]
    
    K --> L[blocking_true] --> M[sequential_step]
    K --> N[blocking_false] --> O[parallel_step]
    
    M --> P[collect_results]
    O --> Q[callable_resolution] --> P
    P --> R[stack_observations]
    
    style B fill:#f9f9f9
    style K fill:#f9f9f9
```

The `BatchEnv` constructor performs strict validation to ensure all environments share identical observation and action spaces [planet/control/batch_env.py:41-46](). This requirement is essential for proper batching operations.

### Batch Operations

The `step` method handles batched action execution with comprehensive error checking:

| Operation | Blocking Mode | Non-Blocking Mode |
|-----------|---------------|-------------------|
| Action Validation | Per-environment validation against action space | Same validation applied |
| Execution | Sequential `env.step(action)` calls | Parallel `env.step(action, blocking=False)` |
| Result Collection | Direct result gathering | Callable resolution then gathering |
| Output Format | Stacked numpy arrays for observations, rewards, done flags | Same output format |

Sources: [planet/control/batch_env.py:67-97]()

## InGraphBatchEnv Class

The `InGraphBatchEnv` class wraps a `BatchEnv` instance to enable execution within TensorFlow computation graphs using `tf.py_func`. It maintains persistent state variables and provides graph-compatible operations.

### TensorFlow Integration Architecture

```mermaid
graph TB
    subgraph "Variable Initialization"
        A[batch_env] --> B[parse_observation_space]
        A --> C[parse_action_space]
        B --> D[observ_variable_creation]
        C --> E[action_variable_creation]
        F[batch_dimensions] --> G[reward_variable]
        F --> H[done_variable]
    end
    
    subgraph "Graph Operations"
        I[step_action] --> J[tf.py_func_call]
        J --> K[batch_env.step]
        K --> L[result_unpacking]
        L --> M[variable_assignments]
        
        N[reset_indices] --> O[tf.py_func_reset]
        O --> P[batch_env.reset]
        P --> Q[scatter_update_operations]
    end
    
    subgraph "State Access"
        R[observ_property] --> S["self._observ + 0"]
        T[reward_property] --> U["self._reward + 0"]
        V[done_property] --> W["tf.cast to bool"]
    end
    
    M --> R
    M --> T
    M --> V
    Q --> R
    
    style J fill:#f9f9f9
    style O fill:#f9f9f9
```

Sources: [planet/control/in_graph_batch_env.py:34-61](), [planet/control/in_graph_batch_env.py:81-124]()

### State Variable Management

The class maintains four key state variables within the `env_temporary` variable scope:

- `observ`: Current batch observations with shape `(batch_size,) + observation_shape`
- `action`: Last received actions with shape `(batch_size,) + action_shape`  
- `reward`: Current rewards with shape `(batch_size,)` and dtype `tf.float32`
- `done`: Episode completion flags with shape `(batch_size,)` and dtype `tf.int32`

The `done` variable uses `tf.int32` instead of boolean due to TensorFlow resource variable limitations with `tf.scatter_update` operations [planet/control/in_graph_batch_env.py:56-60]().

### Space Parsing and Type Conversion

The class includes utility methods for converting OpenAI Gym spaces to TensorFlow specifications:

```mermaid
graph LR
    A[gym.spaces.Discrete] --> B["shape: (), dtype: tf.int32"]
    C[gym.spaces.Box] --> D[shape_from_space]
    D --> E[uint8_check] --> F["tf.uint8"]
    D --> G[other_numeric] --> H["tf.float32"]
    
    I["Unsupported Space"] --> J["NotImplementedError"]
    
    style E fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [planet/control/in_graph_batch_env.py:150-187]()

## Usage Patterns and Integration

The batch environment system integrates with PlaNet's broader architecture through several key usage patterns:

### Environment Lifecycle Management

Both classes provide `close()` methods that properly shut down underlying environments, with `InGraphBatchEnv` delegating to its wrapped `BatchEnv` instance [planet/control/batch_env.py:118-122](), [planet/control/in_graph_batch_env.py:146-148]().

### Attribute Forwarding

Both classes implement `__getattr__` methods to forward unrecognized attributes to underlying environments, enabling transparent access to environment-specific properties and methods [planet/control/batch_env.py:56-65](), [planet/control/in_graph_batch_env.py:62-71]().

### Integration with Training Pipeline

The batch environment system serves as a critical component in PlaNet's data collection pipeline, enabling efficient parallel sampling during both initial episode collection and active learning phases of the training process.

Sources: [planet/control/batch_env.py:1-123](), [planet/control/in_graph_batch_env.py:1-188]()

---

# Page: Networks

# Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/networks/basic.py](planet/networks/basic.py)
- [planet/networks/conv_ha.py](planet/networks/conv_ha.py)

</details>



This document covers the neural network architectures used in PlaNet for encoding observations, decoding reconstructions, and generating probability distributions. The networks serve as fundamental building blocks that connect the system's state-space models to raw observations and enable learning from visual inputs.

For information about how these networks integrate with state-space models, see [Models](#3). For details on how network configurations are specified, see [Model Configuration](#2.2).

## Network Architecture Overview

PlaNet employs two main categories of neural networks that work together to process observations and generate predictions:

**Basic Networks**: Feed-forward networks that map states to probability distributions over various data types. These are used for predicting rewards, values, and other scalar or vector quantities.

**Convolutional Networks**: Specialized encoder-decoder networks designed for processing visual observations, converting between pixel space and latent feature representations.

```mermaid
graph TD
    A["Raw Observations"] --> B["conv_ha.encoder"]
    B --> C["1024-dim Features"]
    C --> D["State-Space Models"]
    D --> E["State Representations"]
    E --> F["conv_ha.decoder"]
    F --> G["Reconstructed Observations"]
    E --> H["basic.feed_forward"]
    H --> I["Reward/Value Distributions"]
```

*Network Data Flow Architecture*

Sources: [planet/networks/basic.py:1-60](), [planet/networks/conv_ha.py:1-55]()

## Basic Networks

The `feed_forward` function in [planet/networks/basic.py:27-59]() creates multi-layer perceptrons that map input states to probability distributions. These networks are primarily used for predicting scalar values like rewards or generating distributions over action spaces.

### Feed-Forward Architecture

```mermaid
graph TD
    A["Input State"] --> B["Stop Gradient?"]
    B --> C["Dense Layer 1"]
    C --> D["ReLU Activation"]
    D --> E["Dense Layer 2"]
    E --> F["ReLU Activation"]
    F --> G["Output Dense Layer"]
    G --> H["Mean Prediction"]
    F --> I["Std Dense Layer?"]
    I --> J["Learned Standard Deviation"]
    H --> K["Distribution Creation"]
    J --> K
    K --> L["Normal/TruncatedNormal/TanhNormal/Deterministic"]
```

*Basic Feed-Forward Network Structure*

### Distribution Types

The `feed_forward` function supports multiple output distribution types:

| Distribution Type | Use Case | Implementation |
|-------------------|----------|----------------|
| `normal` | General continuous predictions | `tfd.Normal(mean, std)` |
| `truncated_normal` | Bounded continuous values | `tfd.TruncatedNormal(mean, std, low, high)` |
| `tanh_normal` | Action distributions | `tfd.TransformedDistribution` with Tanh bijector |
| `deterministic` | Point estimates | `tfd.Deterministic(mean)` |

Key parameters controlled through configuration:
- `num_layers`: Number of hidden layers (default: 2)
- `units`: Hidden layer size (default: 100)
- `activation`: Activation function (default: `tf.nn.relu`)
- `std`: Standard deviation handling ('learned' or fixed value)

Sources: [planet/networks/basic.py:27-59]()

## Convolutional Networks

The convolutional networks in [planet/networks/conv_ha.py:1-55]() handle the encoding and decoding of visual observations. The "conv_ha" name indicates these are convolutional networks with specific architectural choices for handling high-dimensional observations.

### Encoder Architecture

The `encoder` function [planet/networks/conv_ha.py:26-38]() processes 64x64x3 RGB images through a series of convolutional layers:

```mermaid
graph TD
    A["Input: 64x64x3 Image"] --> B["Reshape to [-1, 64, 64, 3]"]
    B --> C["Conv2D: 32 filters, 4x4, stride=2"]
    C --> D["Conv2D: 64 filters, 4x4, stride=2"] 
    D --> E["Conv2D: 128 filters, 4x4, stride=2"]
    E --> F["Conv2D: 256 filters, 4x4, stride=2"]
    F --> G["Flatten"]
    G --> H["Output: 1024-dim features"]
```

*Convolutional Encoder Architecture*

### Decoder Architecture

The `decoder` function [planet/networks/conv_ha.py:41-54]() reconstructs images from 1024-dimensional state representations:

```mermaid
graph TD
    A["Input State"] --> B["Dense: 1024 units"]
    B --> C["Reshape to [1, 1, 1024]"]
    C --> D["Conv2DTranspose: 128 filters, 5x5, stride=2"]
    D --> E["Conv2DTranspose: 64 filters, 5x5, stride=2"]
    E --> F["Conv2DTranspose: 32 filters, 6x6, stride=2"]
    F --> G["Conv2DTranspose: 3 filters, 6x6, stride=2"]
    G --> H["Output: Normal Distribution over 64x64x3"]
```

*Convolutional Decoder Architecture*

### Network Specifications

**Encoder Layers**:
- Layer 1: 32 filters, 4×4 kernel, stride 2, ReLU → 32×32×32
- Layer 2: 64 filters, 4×4 kernel, stride 2, ReLU → 16×16×64  
- Layer 3: 128 filters, 4×4 kernel, stride 2, ReLU → 8×8×128
- Layer 4: 256 filters, 4×4 kernel, stride 2, ReLU → 4×4×256
- Flatten: → 1024 features

**Decoder Layers**:
- Dense: 1024 → 1×1×1024
- Layer 1: 128 filters, 5×5 kernel, stride 2, ReLU → 2×2×128
- Layer 2: 64 filters, 5×5 kernel, stride 2, ReLU → 4×4×64
- Layer 3: 32 filters, 6×6 kernel, stride 2, ReLU → 8×8×32
- Layer 4: 3 filters, 6×6 kernel, stride 2 → 64×64×3

The decoder outputs a `tfd.Normal` distribution with mean from the final layer and fixed standard deviation of 1.0.

Sources: [planet/networks/conv_ha.py:26-54]()

## Integration with PlaNet System

These networks integrate with the broader PlaNet system through the configuration system and model architectures:

```mermaid
graph TD
    A["Model Configuration"] --> B["Network Selection"]
    B --> C["encoder: conv_ha"]
    B --> D["decoder: conv_ha"] 
    B --> E["head: basic.feed_forward"]
    
    F["State-Space Models"] --> G["DRNN/RSSM/SSM Cells"]
    G --> H["State Representations"]
    
    C --> I["Visual Feature Extraction"]
    I --> F
    H --> D
    H --> E
    D --> J["Image Reconstruction Loss"]
    E --> K["Reward/Value Predictions"]
```

*Network Integration in PlaNet System*

The networks are specified in configuration files where:
- `encoder` and `decoder` typically use "conv_ha" for visual tasks
- Various `head` networks use `basic.feed_forward` for different prediction tasks
- Network parameters are configured through the model configuration system

Sources: [planet/networks/basic.py:1-60](), [planet/networks/conv_ha.py:1-55]()

---

# Page: Basic Networks

# Basic Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/networks/basic.py](planet/networks/basic.py)

</details>



This document covers PlaNet's basic neural network building blocks for distribution generation. The `feed_forward` function in [planet/networks/basic.py]() provides a flexible interface for creating feed-forward neural networks that output probability distributions, serving as fundamental components for reward prediction, image reconstruction, and other tasks throughout the PlaNet system.

For convolutional encoder/decoder networks used for visual observations, see [Convolutional Networks](#6.2). For state-space model architectures, see [Models](#3).

## Purpose and Architecture

The basic networks module provides a single core function `feed_forward` that creates multi-layer perceptron networks outputting various probability distributions. This function serves as a building block for head networks that predict different quantities from learned state representations.

### Network Architecture

The `feed_forward` function creates a simple architecture with fully connected layers:

```mermaid
graph TD
    A["Input State"] --> B["Stop Gradient (optional)"]
    B --> C["Hidden Layer 1"]
    C --> D["Hidden Layer 2"]
    D --> E["..."]
    E --> F["Hidden Layer N"]
    F --> G["Mean Output Layer"]
    F --> H["Std Output Layer (optional)"]
    G --> I["Reshape to Data Shape"]
    H --> J["Softplus + Offset"]
    I --> K["Distribution Creation"]
    J --> K
    K --> L["Independent Distribution"]
```

Sources: [planet/networks/basic.py:27-59]()

## Function Parameters

The `feed_forward` function accepts the following configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `state` | Tensor | Required | Input state tensor |
| `data_shape` | Tuple | Required | Shape of output data |
| `num_layers` | int | 2 | Number of hidden layers |
| `activation` | Function | `tf.nn.relu` | Activation function for hidden layers |
| `mean_activation` | Function | None | Activation for mean output |
| `stop_gradient` | bool | False | Whether to stop gradients on input |
| `trainable` | bool | True | Whether layers are trainable |
| `units` | int | 100 | Hidden layer size |
| `std` | float/str | 1.0 | Standard deviation (fixed or 'learned') |
| `low` | float | -1.0 | Lower bound for truncated distributions |
| `high` | float | 1.0 | Upper bound for truncated distributions |
| `dist` | str | 'normal' | Distribution type |

Sources: [planet/networks/basic.py:27-30]()

## Distribution Types

The function supports four types of probability distributions:

### Normal Distribution
Standard Gaussian distribution with learned or fixed standard deviation:
- Uses `tfd.Normal(mean, std)`
- Most common choice for continuous outputs

### Truncated Normal Distribution  
Normal distribution bounded between `low` and `high` values:
- Uses `tfd.TruncatedNormal(mean, std, low, high)`
- Useful for outputs that must stay within specific ranges

### Tanh Normal Distribution
Normal distribution transformed through tanh activation:
- Uses `tfd.TransformedDistribution` with `tfp.bijectors.Tanh()`
- Automatically bounds outputs to (-1, 1) range
- Useful for action spaces

### Deterministic Distribution
Point mass distribution (no stochasticity):
- Uses `tfd.Deterministic(mean)`
- Effectively creates a deterministic neural network

Sources: [planet/networks/basic.py:45-58]()

## Implementation Details

### Standard Deviation Handling

The function supports two approaches for standard deviation:

```mermaid
graph TD
    A["std Parameter"] --> B{"`std == 'learned'`"}
    B -->|Yes| C["Create std layer"]
    C --> D["Apply softplus + 0.55"]
    D --> E["Add 0.01 offset"]
    E --> F["Reshape to data_shape"]
    B -->|No| G["Use fixed std value"]
    F --> H["Distribution Creation"]
    G --> H
```

The learned standard deviation uses `tf.nn.softplus(std + 0.55) + 0.01` to ensure positive values with a minimum bound.

Sources: [planet/networks/basic.py:40-44]()

### Output Reshaping

The mean output is reshaped from flat to the target `data_shape`:
- Dense layer outputs `int(np.prod(data_shape))` units
- Reshaped using `tools.shape(state)[:-1] + data_shape`
- Preserves batch dimensions while matching target shape

Sources: [planet/networks/basic.py:37-39]()

## Integration with PlaNet

The `feed_forward` function serves as a building block throughout PlaNet for creating head networks:

```mermaid
graph TD
    A["State Representations"] --> B["feed_forward"]
    B --> C["Reward Distribution"]
    B --> D["Discount Distribution"] 
    B --> E["Other Task Outputs"]
    
    F["Model Configuration"] --> G["Head Network Selection"]
    G --> B
    
    H["Training Loop"] --> I["Sample from Distributions"]
    C --> I
    D --> I
    E --> I
```

These networks are typically configured through the configuration system and used in model architectures to predict various quantities from learned state representations.

Sources: [planet/networks/basic.py:27-59]()

## Usage Pattern

The typical usage pattern involves:
1. Receiving state representations from state-space models
2. Configuring appropriate distribution type and parameters
3. Creating head networks for specific prediction tasks
4. Using distribution samples or log probabilities in loss computation

The `Independent` wrapper at the end makes the distribution treat each dimension independently, which is appropriate for most multi-dimensional prediction tasks in PlaNet.

Sources: [planet/networks/basic.py:58]()

---

# Page: Convolutional Networks

# Convolutional Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/networks/conv_ha.py](planet/networks/conv_ha.py)

</details>



This page documents PlaNet's convolutional neural networks for visual processing, specifically the encoder and decoder networks that handle pixel-based observations. These networks form the visual processing pipeline that converts raw images to compact feature representations and reconstructs images from learned state representations.

For information about other neural network architectures used in PlaNet, see [Basic Networks](#6.1). For details on how these networks integrate with the complete model architecture, see [Models](#3).

## Architecture Overview

PlaNet's convolutional networks consist of two complementary components implemented in the `conv_ha` module:

- **Encoder**: Compresses 64×64×3 RGB images into 1024-dimensional feature vectors
- **Decoder**: Reconstructs images from state representations using learned generative modeling

These networks enable PlaNet to work directly with high-dimensional visual observations while maintaining computational efficiency through learned compression.

### Convolutional Network Pipeline

```mermaid
graph LR
    A["Raw Image<br/>(64x64x3)"] --> B["encoder()"]
    B --> C["Feature Vector<br/>(1024-dim)"]
    C --> D["State Space<br/>Model"]
    D --> E["State<br/>Representation"]
    E --> F["decoder()"]
    F --> G["Reconstructed<br/>Image Distribution"]
    G --> H["Loss<br/>Computation"]
```

Sources: [planet/networks/conv_ha.py:26-54]()

## Encoder Network

The `encoder` function processes visual observations through a hierarchical convolutional architecture that progressively reduces spatial dimensions while increasing feature depth.

### Encoder Architecture

```mermaid
graph TD
    A["Input Image<br/>(batch, time, 64, 64, 3)"] --> B["Reshape<br/>(-1, 64, 64, 3)"]
    B --> C["Conv2D<br/>32 filters, 4x4, stride=2"]
    C --> D["Conv2D<br/>64 filters, 4x4, stride=2"]
    D --> E["Conv2D<br/>128 filters, 4x4, stride=2"]
    E --> F["Conv2D<br/>256 filters, 4x4, stride=2"]
    F --> G["Flatten<br/>(1024 features)"]
    G --> H["Reshape<br/>(batch, time, 1024)"]
```

The encoder implements the following processing stages:

| Layer | Filters | Kernel Size | Stride | Activation | Output Shape |
|-------|---------|-------------|--------|------------|--------------|
| Input | - | - | - | - | (64, 64, 3) |
| Conv1 | 32 | 4×4 | 2 | ReLU | (32, 32, 32) |
| Conv2 | 64 | 4×4 | 2 | ReLU | (16, 16, 64) |
| Conv3 | 128 | 4×4 | 2 | ReLU | (8, 8, 128) |
| Conv4 | 256 | 4×4 | 2 | ReLU | (4, 4, 256) |
| Flatten | - | - | - | - | (1024,) |

### Key Implementation Details

The encoder maintains batch and time dimensions throughout processing by reshaping inputs and outputs appropriately. The final assertion ensures the flattened representation has exactly 1024 features: [planet/networks/conv_ha.py:35]().

```python
assert hidden.shape[1:].as_list() == [1024], hidden.shape.as_list()
```

Sources: [planet/networks/conv_ha.py:26-38]()

## Decoder Network

The `decoder` function reconstructs images from state representations using transposed convolutions, implementing a generative model that outputs probability distributions over pixel values.

### Decoder Architecture

```mermaid
graph TD
    A["State Input<br/>(batch, time, state_dim)"] --> B["Dense Layer<br/>(1024 units)"]
    B --> C["Reshape<br/>(-1, 1, 1, 1024)"]
    C --> D["ConvTranspose2D<br/>128 filters, 5x5, stride=2"]
    D --> E["ConvTranspose2D<br/>64 filters, 5x5, stride=2"]
    E --> F["ConvTranspose2D<br/>32 filters, 6x6, stride=2"]
    F --> G["ConvTranspose2D<br/>3 filters, 6x6, stride=2"]
    G --> H["Normal Distribution<br/>(mean, std=1.0)"]
```

### Decoder Layer Progression

| Layer | Filters | Kernel Size | Stride | Activation | Output Shape |
|-------|---------|-------------|--------|------------|--------------|
| Dense | 1024 | - | - | None | (1024,) |
| Reshape | - | - | - | - | (1, 1, 1024) |
| ConvT1 | 128 | 5×5 | 2 | ReLU | (5, 5, 128) |
| ConvT2 | 64 | 5×5 | 2 | ReLU | (13, 13, 64) |
| ConvT3 | 32 | 6×6 | 2 | ReLU | (32, 32, 32) |
| ConvT4 | 3 | 6×6 | 2 | None | (64, 64, 3) |

### Probabilistic Output

The decoder outputs a `Normal` distribution with learned mean and fixed standard deviation of 1.0. The distribution is made independent across spatial and channel dimensions using `tfd.Independent`:

```python
dist = tfd.Normal(mean, 1.0)
dist = tfd.Independent(dist, len(data_shape))
```

This allows the model to generate probabilistic reconstructions and compute reconstruction likelihood for training.

Sources: [planet/networks/conv_ha.py:41-54]()

## Integration with Model Pipeline

The convolutional networks integrate with PlaNet's state-space models through the configuration system and training pipeline.

### Network Selection and Usage

```mermaid
graph TD
    A["Configuration<br/>System"] --> B["Model Selection"]
    B --> C["conv_ha.encoder"]
    B --> D["conv_ha.decoder"]
    
    E["Environment<br/>Observations"] --> C
    C --> F["State Space<br/>Models"]
    F --> G["Learned State<br/>Representations"]
    G --> D
    D --> H["Reconstruction<br/>Loss"]
    
    I["Planning &<br/>Control"] --> G
    G --> J["Action<br/>Selection"]
```

### Configuration Integration

The `conv_ha` networks are selected through PlaNet's configuration system as the default visual processing pipeline. The encoder and decoder are specified in model configurations and instantiated during training setup.

### Training Integration

During training, the encoder processes incoming visual observations to create compact representations that feed into the state-space models. The decoder reconstructs observations from predicted states, enabling the computation of reconstruction loss that drives visual representation learning.

Sources: [planet/networks/conv_ha.py:1-55]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/tools/__init__.py](planet/tools/__init__.py)
- [planet/tools/summary.py](planet/tools/summary.py)

</details>



The `planet.tools` module provides a comprehensive collection of supporting utilities and helper functions used throughout the PlaNet system. These tools handle common tasks such as data processing, visualization, summary generation, optimization utilities, and various mathematical operations that support the core model-based reinforcement learning functionality.

This page provides an overview of the tools architecture and organization. For detailed documentation on specific tool categories, see [Summary and Visualization Tools](#7.1) and [Data Structures and Utilities](#7.2).

## Tools Module Organization

The tools module is structured as a centralized utility collection that provides functionality across all PlaNet components. The main entry point [planet/tools/__init__.py:19-40]() exposes the complete API through carefully organized imports.

### Tools Module Structure

```mermaid
graph TD
    subgraph "planet.tools Module"
        A[__init__.py] --> B["Submodules"]
        A --> C["Individual Utilities"]
        
        B --> D[nested]
        B --> E[numpy_episodes]
        B --> F[preprocess]
        B --> G[schedule]
        B --> H[summary]
        B --> I[unroll]
        
        C --> J[AttrDict]
        C --> K[bind]
        C --> L[bound_action]
        C --> M[soft_copy_weights]
        C --> N[count_dataset]
        C --> O[count_weights]
        C --> P[CustomOptimizer]
        C --> Q[filter_variables]
        C --> R[gif_summary]
        C --> S[image_strip_summary]
        C --> T[mask]
        C --> U[overshooting]
        C --> V[reshape_as]
        C --> W[shape]
        C --> X[StreamingMean]
        C --> Y[track_network]
    end
```

Sources: [planet/tools/__init__.py:19-40]()

## Summary and Visualization System

The summary system provides comprehensive monitoring and visualization capabilities for training progress, model behavior, and data analysis. The core functionality is implemented in the `summary` module with specialized functions for different types of summaries.

### Summary Function Categories

```mermaid
graph LR
    subgraph "Summary Functions"
        A[plot_summary] --> B["Matplotlib to TensorFlow"]
        C[data_summaries] --> D["Data Visualization"]
        E[dataset_summaries] --> F["Dataset Statistics"]
        G[state_summaries] --> H["Model State Analysis"]
        I[dist_summaries] --> J["Distribution Analysis"]
        K[image_summaries] --> L["Visual Predictions"]
        M[objective_summaries] --> N["Loss Monitoring"]
        O[prediction_summaries] --> P["Trajectory Visualization"]
    end
    
    subgraph "Output Types"
        B --> Q["TensorBoard Plots"]
        D --> R["Image Strips"]
        F --> S["Scalar Metrics"]
        H --> T["State Statistics"]
        J --> U["Distribution Stats"]
        L --> V["GIF Animations"]
        N --> W["Objective Values"]
        P --> X["Prediction Plots"]
    end
```

Sources: [planet/tools/summary.py:32-221]()

Key summary functions include:

| Function | Purpose | Output Type |
|----------|---------|-------------|
| `plot_summary` | Convert matplotlib plots to TensorFlow summaries | Image summary |
| `data_summaries` | Generate summaries for episode data | Image strips, histograms |
| `state_summaries` | Analyze model state distributions | Scalar metrics |
| `image_summaries` | Visualize image predictions and errors | GIF animations |
| `prediction_summaries` | Plot trajectory predictions vs truth | Line plots |

## Core Utility Functions

The tools module provides essential utility functions used throughout PlaNet for data manipulation, tensor operations, and system management.

### Data Structure Utilities

| Utility | Purpose | Usage Context |
|---------|---------|---------------|
| `AttrDict` | Dictionary with attribute access | Configuration management |
| `nested` | Nested data structure operations | Episode data handling |
| `numpy_episodes` | NumPy-based episode management | Data storage and retrieval |
| `mask` | Masking operations for sequences | Variable-length episode handling |
| `shape` | Tensor shape utilities | Dynamic shape handling |

### Optimization and Training Utilities  

| Utility | Purpose | Usage Context |
|---------|---------|---------------|
| `CustomOptimizer` | Custom optimization strategies | Advanced training control |
| `soft_copy_weights` | Soft parameter updates | Target network updates |
| `filter_variables` | Variable filtering for optimization | Selective parameter updates |
| `StreamingMean` | Online mean computation | Real-time statistics |
| `bound_action` | Action space constraint enforcement | Environment interaction |

### Model and Training Support

| Utility | Purpose | Usage Context |
|---------|---------|---------------|
| `overshooting` | Multi-step prediction utilities | Model training |
| `unroll` | Sequence unrolling operations | RNN-based models |
| `reshape_as` | Dynamic tensor reshaping | Shape compatibility |
| `bind` | Function binding utilities | Configuration application |
| `track_network` | Network parameter tracking | Model monitoring |

Sources: [planet/tools/__init__.py:25-40]()

## Integration with PlaNet System

The tools module serves as a foundational layer that integrates with all major PlaNet components, providing essential functionality for training, monitoring, and data processing.

### System Integration Flow

```mermaid
graph TB
    subgraph "PlaNet Core Components"
        A[Training System] --> E[Tools Module]
        B[Model System] --> E
        C[Environment System] --> E
        D[Configuration System] --> E
    end
    
    subgraph "Tools Module Services"
        E --> F[Summary Generation]
        E --> G[Data Processing]
        E --> H[Optimization Support]
        E --> I[Visualization]
        E --> J[Utility Functions]
    end
    
    subgraph "Output Destinations"
        F --> K[TensorBoard]
        G --> L[Episode Storage]
        H --> M[Training Loop]
        I --> N[Model Analysis]
        J --> O[System Operations]
    end
```

Sources: [planet/tools/__init__.py:19-40](), [planet/tools/summary.py:75-221]()

The tools module's design emphasizes:

- **Modularity**: Each utility is self-contained and focused on specific functionality
- **Reusability**: Common operations are abstracted into general-purpose functions  
- **Integration**: Seamless interaction with TensorFlow and other PlaNet components
- **Extensibility**: Easy addition of new utilities without affecting existing functionality

For detailed information about specific tool categories, see [Summary and Visualization Tools](#7.1) for monitoring and visualization utilities, and [Data Structures and Utilities](#7.2) for core data manipulation and system support functions.

---

# Page: Summary and Visualization Tools

# Summary and Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/tools/gif_summary.py](planet/tools/gif_summary.py)
- [planet/tools/summary.py](planet/tools/summary.py)

</details>



This document covers PlaNet's comprehensive summary and visualization system located in [planet/tools/summary.py]() and [planet/tools/gif_summary.py](). These tools provide rich monitoring capabilities for training progress, model behavior, and performance analysis through integration with TensorBoard.

For information about the broader monitoring infrastructure during training, see [Monitoring and Summaries](#4.2).

## Overview

PlaNet's summary system generates various types of visualizations and metrics to monitor model training and performance:

- **Statistical summaries**: Scalar metrics, histograms, and distribution statistics
- **Visual summaries**: Image strips, error visualizations, and trajectory plots  
- **Animation summaries**: GIF animations of model predictions and environment interactions
- **Comparison summaries**: Side-by-side comparisons of predictions vs ground truth

## Summary Generation Architecture

The summary system follows a modular design where different summary types are generated by specialized functions:

```mermaid
graph TB
    subgraph "Data Sources"
        A[data] --> B["data_summaries()"]
        C[objectives] --> D["objective_summaries()"]
        E[model_states] --> F["state_summaries()"]
        G[distributions] --> H["dist_summaries()"]
        I[predictions] --> J["prediction_summaries()"]
        K[images] --> L["image_summaries()"]
    end
    
    subgraph "Summary Functions"
        B --> M["TensorBoard Scalars"]
        B --> N["Image Strips"]
        D --> M
        F --> M
        F --> O["Histograms"]
        H --> M
        J --> P["Plot Summaries"]
        L --> Q["GIF Animations"]
        L --> N
    end
    
    subgraph "Output Types"
        M --> R["tf.summary.scalar"]
        O --> S["tf.summary.histogram"]
        N --> T["tf.summary.image"]
        P --> U["matplotlib plots"]
        Q --> V["gif_summary"]
    end
```

Sources: [planet/tools/summary.py:32-221](), [planet/tools/gif_summary.py:125-156]()

## Core Summary Functions

### Data and Dataset Summaries

The `data_summaries()` function generates summaries for episode data including optional histograms and image visualizations:

| Function | Purpose | Output Types |
|----------|---------|--------------|
| `data_summaries()` | Process episode data with optional histograms | Image strips, histograms |
| `dataset_summaries()` | Generate dataset metadata summaries | Episode counts |

```mermaid
graph LR
    A[episode_data] --> B["data_summaries()"]
    B --> C["tf.summary.histogram"]
    B --> D["image_strip_summary"]
    
    E[dataset_directory] --> F["dataset_summaries()"]
    F --> G["count_dataset.count_dataset()"]
    G --> H["tf.summary.scalar('episodes')"]
```

Sources: [planet/tools/summary.py:75-96]()

### Model State Summaries

The `state_summaries()` function provides detailed monitoring of model internal states, particularly important for state-space models:

- **Prior and posterior entropy**: Measures uncertainty in model states
- **Standard deviation**: Tracks variability in state predictions  
- **KL divergence**: Monitors difference between prior and posterior distributions

```mermaid
graph TB
    A[cell] --> B["state_summaries()"]
    C[prior_state] --> B
    D[posterior_state] --> B
    E[mask] --> B
    
    B --> F["cell.divergence_from_states()"]
    B --> G["cell.dist_from_state()"]
    
    F --> H["tf.summary.scalar('divergence')"]
    G --> I["tf.summary.scalar('prior_entropy')"]
    G --> J["tf.summary.scalar('posterior_entropy')"]
    G --> K["tf.summary.scalar('prior_std')"]
    G --> L["tf.summary.scalar('posterior_std')"]
```

Sources: [planet/tools/summary.py:98-124]()

### Distribution and Prediction Summaries

The system provides comprehensive analysis of model predictions through distribution summaries and trajectory comparisons:

```mermaid
graph TB
    subgraph "Distribution Analysis"
        A[distributions] --> B["dist_summaries()"]
        B --> C["mode statistics"]
        B --> D["std statistics"] 
        B --> E["log_prob analysis"]
        B --> F["abs_error computation"]
    end
    
    subgraph "Prediction Visualization"
        G[predictions] --> H["prediction_summaries()"]
        I[ground_truth] --> H
        H --> J["plot_summary()"]
        J --> K["matplotlib trajectory plots"]
        J --> L["log probability plots"]
    end
```

Sources: [planet/tools/summary.py:127-221]()

## Image and Animation Summaries

### Image Summary Generation

The `image_summaries()` function creates comprehensive visual analysis of image predictions:

| Visualization Type | Description | Implementation |
|-------------------|-------------|----------------|
| Prediction | Model's reconstructed images | `dist.mode()` |
| Change | Frame-to-frame differences | `image[:, 1:] - image[:, :-1]` |
| Error | Prediction vs ground truth | `image - target` |
| Animation | Combined prediction/target GIF | `gif_summary.gif_summary()` |

```mermaid
graph LR
    A[image_dist] --> B["image_summaries()"]
    C[target_images] --> B
    
    B --> D["image_strip_summary('prediction')"]
    B --> E["image_strip_summary('change')"]
    B --> F["image_strip_summary('error')"]
    B --> G["gif_summary('animation')"]
    
    G --> H["tf.concat([target, image])"]
    H --> I["frame animation"]
```

Sources: [planet/tools/summary.py:149-172]()

### GIF Animation System

The GIF animation system in [planet/tools/gif_summary.py]() provides advanced video visualization capabilities:

#### GIF Encoding Pipeline

```mermaid
graph TB
    A[numpy_images] --> B["encode_gif()"]
    B --> C["ffmpeg subprocess"]
    C --> D["palette generation"]
    C --> E["color optimization"]
    D --> F["encoded_gif_string"]
    E --> F
    
    G["gif_summary()"] --> H["tf.py_func()"]
    H --> I["py_gif_summary()"]
    I --> J["tf.Summary protocol buffer"]
```

The system uses `ffmpeg` with advanced palette generation for high-quality GIF output:

- **Color palette optimization**: `[0:v]split[x][z];[z]palettegen[y];[x]fifo[x];[x][y]paletteuse`
- **Fallback support**: PIL-based static image fallback when ffmpeg is unavailable
- **Batch processing**: Supports multiple batch elements with configurable `max_outputs`

Sources: [planet/tools/gif_summary.py:24-156]()

## Plot Summary Integration

The `plot_summary()` function integrates matplotlib with TensorFlow summaries for custom visualizations:

### Matplotlib Integration Architecture

```mermaid
graph TB
    A[titles] --> B["plot_summary()"]
    C[lines_data] --> B
    D[labels] --> B
    
    B --> E["matplotlib figure creation"]
    E --> F["subplot generation"]
    F --> G["line plotting with labels"]
    G --> H["fig.canvas.draw()"]
    H --> I["RGB buffer extraction"]
    I --> J["tf.summary.image()"]
    
    K[control_dependencies] --> B
```

**Key Features:**
- **Multi-subplot support**: Creates figures with multiple subplots based on titles
- **Legend integration**: Automatic legend generation when labels are provided
- **Thread safety**: Uses control dependencies to prevent matplotlib global state conflicts
- **Memory management**: Automatic figure cleanup with `plt.close(fig)`

Sources: [planet/tools/summary.py:32-72]()

## Integration with TensorBoard

All summary functions generate TensorFlow summary protocol buffers compatible with TensorBoard visualization:

| Summary Type | TensorBoard Display | Key Metrics |
|--------------|-------------------|-------------|
| Scalar summaries | Line plots over time | Loss, entropy, divergence |
| Histogram summaries | Distribution plots | Parameter distributions |
| Image summaries | Image galleries | Reconstructions, errors |
| GIF summaries | Animated sequences | Episode rollouts, predictions |

The summary system integrates seamlessly with PlaNet's training loop to provide comprehensive monitoring of model behavior and training progress.

Sources: [planet/tools/summary.py:1-221](), [planet/tools/gif_summary.py:1-156]()

---

# Page: Data Structures and Utilities

# Data Structures and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/tools/__init__.py](planet/tools/__init__.py)
- [planet/tools/attr_dict.py](planet/tools/attr_dict.py)

</details>



This page documents the core utility classes and data structures provided by PlaNet's tools module. These utilities support the broader PlaNet system by providing common data handling, computation, and helper functionality used across training, modeling, and control components.

For network-specific utilities, see [Networks](#6). For visualization and summary tools, see [Summary and Visualization Tools](#7.1).

## Overview

The `planet/tools` module provides a comprehensive set of utilities organized into several categories:

- **Data Structures**: Enhanced dictionary classes for configuration and data handling
- **Mathematical Utilities**: Functions for tensor operations, reshaping, and statistical computations  
- **Training Utilities**: Optimizers, weight management, and variable filtering
- **Data Processing**: Episode handling, preprocessing, and dataset utilities
- **Summary Generation**: Tools for creating visualizations and monitoring outputs

## Core Data Structures

### AttrDict

The `AttrDict` class is PlaNet's primary configuration and data container, extending Python dictionaries with attribute-style access and safety features.

```mermaid
graph TD
    A[AttrDict] --> B["Attribute Access"]
    A --> C["Locking Mechanism"]  
    A --> D["YAML Serialization"]
    A --> E["Default Values"]
    A --> F["Access Tracking"]
    
    B --> B1["obj.key instead of obj['key']"]
    C --> C1["Prevent accidental modification"]
    C --> C2["unlock() / lock() methods"]
    D --> D1["save() / load() methods"]
    E --> E1["_defaults parameter"]
    F --> F1["Track accessed keys"]
    F --> F2["untouched property"]
```

**Key Features:**

| Feature | Description | Usage |
|---------|-------------|-------|
| Attribute Access | Access dictionary keys as attributes | `config.model_type` instead of `config['model_type']` |
| Locking | Prevent modification after initialization | Use `unlocked` context manager for updates |
| YAML Support | Save/load configurations to/from YAML files | `config.save('config.yaml')` |
| Access Tracking | Track which keys have been accessed | Check `config.untouched` for unused keys |
| Default Values | Provide fallback values for missing keys | Set via `_defaults` parameter |

Sources: [planet/tools/attr_dict.py:27-150]()

### Utility Function Categories

The tools module organizes utilities into several functional categories:

```mermaid
graph TB
    subgraph "Data Processing"
        A[nested] --> A1["Nested data structures"]
        B[numpy_episodes] --> B1["Episode data handling"]
        C[preprocess] --> C1["Data preprocessing"]
    end
    
    subgraph "Mathematical Operations"
        D[mask] --> D1["Tensor masking"]
        E[reshape_as] --> E1["Shape matching"]
        F[shape] --> F1["Shape utilities"]
        G[overshooting] --> G1["Overshooting computation"]
    end
    
    subgraph "Training Support"
        H[CustomOptimizer] --> H1["Custom optimization"]
        I[soft_copy_weights] --> I1["Weight copying"]
        J[filter_variables] --> J1["Variable filtering"]
        K[StreamingMean] --> K1["Running averages"]
    end
    
    subgraph "Control Utilities"
        L[bound_action] --> L1["Action bounds"]
        M[bind] --> M1["Function binding"]
        N[schedule] --> N1["Parameter scheduling"]
    end
    
    subgraph "Summary Generation"
        O[gif_summary] --> O1["GIF creation"]
        P[image_strip_summary] --> P1["Image strips"]
        Q[summary] --> Q1["General summaries"]
        R[unroll] --> R1["Sequence unrolling"]
    end
```

Sources: [planet/tools/__init__.py:19-40]()

## Mathematical and Tensor Utilities

These utilities provide common tensor operations and mathematical computations used throughout PlaNet:

### Shape and Reshaping Operations

| Function | Purpose | Typical Usage |
|----------|---------|---------------|
| `shape` | Get tensor shape with static/dynamic handling | Shape inspection in model code |
| `reshape_as` | Reshape one tensor to match another's shape | Ensuring tensor compatibility |
| `mask` | Apply masking to tensors | Handling variable-length sequences |

### Statistical Computations

| Class/Function | Purpose | Key Features |
|----------------|---------|--------------|
| `StreamingMean` | Compute running averages | Online mean calculation, useful for training metrics |
| `overshooting` | Compute overshooting loss | Model-based RL objective computation |

Sources: [planet/tools/__init__.py:35-39]()

## Training and Optimization Utilities

PlaNet provides several utilities specifically designed to support the training process:

```mermaid
graph LR
    subgraph "Weight Management"
        A[soft_copy_weights] --> A1["Soft parameter copying"]
        B[count_weights] --> B1["Parameter counting"]  
        C[target_network] --> C1["Target network updates"]
    end
    
    subgraph "Variable Control"
        D[filter_variables] --> D1["Select specific variables"]
        E[CustomOptimizer] --> E1["Custom optimization logic"]
    end
    
    subgraph "Data Management"
        F[count_dataset] --> F1["Dataset size computation"]
        G[schedule] --> G1["Learning rate scheduling"]
    end
```

### Weight and Parameter Management

The training utilities handle parameter copying and management:

- **`soft_copy_weights`**: Implements soft updates for target networks using exponential moving averages
- **`count_weights`**: Counts the total number of trainable parameters in a model
- **`track_network`**: Manages target network updates for stable training

### Custom Optimization

The `CustomOptimizer` class extends TensorFlow's optimizer interface to provide additional functionality specific to PlaNet's training requirements.

Sources: [planet/tools/__init__.py:27-32](), [planet/tools/__init__.py:40]()

## Data Processing Utilities

The data processing utilities handle episode management, preprocessing, and data structure operations:

### Episode and Data Handling

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `numpy_episodes` | Handle episode data in NumPy format | Episode storage and retrieval |
| `nested` | Operations on nested data structures | Recursive operations on complex data |
| `preprocess` | Data preprocessing pipelines | Observation and action preprocessing |

### Scheduling and Control

| Utility | Purpose | Application |
|---------|---------|-------------|
| `schedule` | Parameter scheduling over training | Learning rate decay, exploration scheduling |
| `bound_action` | Ensure actions stay within valid bounds | Action space constraints |
| `bind` | Function binding and partial application | Configuration and callback management |

Sources: [planet/tools/__init__.py:19-26]()

## Integration with PlaNet System

These utilities integrate throughout the PlaNet system architecture:

```mermaid
graph TD
    subgraph "Configuration Layer"
        A[AttrDict] --> B["Configuration Management"]
        B --> C["Model Parameters"]
        B --> D["Training Settings"]
        B --> E["Environment Config"]
    end
    
    subgraph "Training Loop"
        F[CustomOptimizer] --> G["Parameter Updates"]
        H[StreamingMean] --> I["Metric Tracking"]
        J[soft_copy_weights] --> K["Target Networks"]
    end
    
    subgraph "Model Operations"
        L[shape] --> M["Tensor Shape Handling"]
        N[reshape_as] --> O["Tensor Reshaping"]
        P[mask] --> Q["Sequence Masking"]
    end
    
    subgraph "Data Pipeline"
        R[numpy_episodes] --> S["Episode Storage"]
        T[preprocess] --> U["Data Preprocessing"]
        V[nested] --> W["Nested Data Ops"]
    end
    
    A --> F
    A --> L
    A --> R
    G --> M
    I --> S
```

### Usage Patterns

The utilities follow common usage patterns throughout PlaNet:

1. **Configuration**: `AttrDict` instances store and manage all configuration parameters
2. **Training**: Mathematical utilities support loss computation and optimization
3. **Data Flow**: Processing utilities handle data transformation and episode management
4. **Monitoring**: Summary utilities generate training visualizations and metrics

Sources: [planet/tools/__init__.py:1-41](), [planet/tools/attr_dict.py:1-150]()

## Key Implementation Details

### AttrDict Locking Mechanism

The `AttrDict` class implements a locking mechanism to prevent accidental modification of configuration after initialization:

- **Locked State**: Default state where assignment raises `RuntimeError`
- **Unlocked State**: Temporary state allowing modifications via `unlocked` context manager
- **Recursive Locking**: Nested `AttrDict` instances are locked/unlocked together

### Access Tracking

The `AttrDict` tracks which keys have been accessed, enabling detection of unused configuration parameters through the `untouched` property. This helps identify configuration drift and unused parameters.

### YAML Integration

Configuration can be persisted to and loaded from YAML files, supporting reproducible experiments and configuration sharing.

Sources: [planet/tools/attr_dict.py:62-106](), [planet/tools/attr_dict.py:123-134]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [planet/scripts/test_planet.py](planet/scripts/test_planet.py)
- [planet/tools/test_overshooting.py](planet/tools/test_overshooting.py)

</details>



This document covers the testing infrastructure and development tools for the PlaNet system. It provides guidance on running tests, understanding the test structure, and using development utilities. For configuration details that affect testing, see [Configuration System](#2). For monitoring and debugging during development, see [Monitoring and Summaries](#4.2).

## Test Infrastructure Overview

PlaNet includes a comprehensive testing framework that validates both core functionality and integration across different environment configurations. The test suite is designed to catch regressions in model training, environment handling, and the overall system pipeline.

## Test Architecture

```mermaid
graph TD
    A["PlanetTest"] --> B["test_dummy_isolate_none"]
    A --> C["test_dummy_isolate_thread"] 
    A --> D["test_dummy_isolate_process"]
    A --> E["test_dm_control_isolate_none"]
    A --> F["test_dm_control_isolate_thread"]
    A --> G["test_dm_control_isolate_process"]
    
    H["OvershootingTest"] --> I["test_example"]
    H --> J["test_nested"]
    
    K["_MockCell"] --> L["_transition"]
    K --> M["_posterior"]
    K --> N["state_size"]
    
    B --> O["train.main"]
    C --> O
    D --> O
    E --> O
    F --> O
    G --> O
    
    I --> P["overshooting"]
    J --> P
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style K fill:#e8f4f8
```

**Sources:** [planet/scripts/test_planet.py:31-131](), [planet/tools/test_overshooting.py:54-121]()

## Test Categories

### Integration Tests

The main integration tests are located in `PlanetTest` class and validate end-to-end functionality:

| Test Method | Environment | Isolation Mode | Purpose |
|-------------|-------------|----------------|---------|
| `test_dummy_isolate_none` | dummy | none | Basic functionality without isolation |
| `test_dummy_isolate_thread` | dummy | thread | Thread-based environment isolation |
| `test_dummy_isolate_process` | dummy | process | Process-based environment isolation |
| `test_dm_control_isolate_none` | cup_catch | none | DeepMind Control Suite integration |
| `test_dm_control_isolate_thread` | cup_catch | thread | DM Control with thread isolation |
| `test_dm_control_isolate_process` | cup_catch | process | DM Control with process isolation |

Each test follows the same pattern:
- Creates an `args` object using `tools.AttrDict`
- Sets up minimal configuration with `config='debug'`
- Limits training to 30 steps with `max_steps=30`
- Executes via `train.main(args)`

**Sources:** [planet/scripts/test_planet.py:33-127]()

### Unit Tests

Unit tests focus on specific algorithmic components:

#### Overshooting Tests
The `OvershootingTest` class validates the overshooting functionality used in model training:

```mermaid
graph TD
    A["OvershootingTest"] --> B["test_example"]
    A --> C["test_nested"]
    
    B --> D["_MockCell"]
    C --> D
    
    D --> E["_transition: prev_state + prev_action"]
    D --> F["_posterior: return ground truth obs"]
    D --> G["state_size: obs dimensions"]
    
    B --> H["overshooting function"]
    C --> H
    
    H --> I["prior states"]
    H --> J["posterior states"] 
    H --> K["mask tensor"]
    
    style D fill:#e8f4f8
    style H fill:#f0f8ff
```

The `_MockCell` provides a simplified state-space model for testing where:
- Transition function adds action to observation
- Posterior function returns ground truth observation
- Supports both scalar and collection inputs

**Sources:** [planet/tools/test_overshooting.py:25-52](), [planet/tools/test_overshooting.py:56-118]()

## Test Configuration

All tests use standardized configuration patterns:

```python
args = tools.AttrDict(
    logdir=self.get_temp_dir(),    # Temporary directory for outputs
    num_runs=1,                    # Single run for testing
    config='debug',                # Debug configuration
    params=tools.AttrDict(
        task='dummy',              # Environment task
        isolate_envs='none',       # Isolation strategy
        max_steps=30),             # Minimal training steps
    ping_every=0,                  # Disable periodic pinging
    resume_runs=False)             # Always start fresh
```

The `debug` configuration is specifically designed for testing with:
- Reduced model complexity
- Faster training iterations
- Minimal resource requirements

**Sources:** [planet/scripts/test_planet.py:34-43]()

## Development Environment

The codebase includes standard Python development files:

### Version Control
The `.gitignore` file excludes common Python artifacts:
- `__pycache__/` directories
- Compiled Python files (`*.py[cod]`)
- Package build artifacts (`*.egg-info`, `/dist`)
- MuJoCo log files (`MUJOCO_LOG.TXT`)

**Sources:** [.gitignore:1-6]()

### Path Management
Tests handle Python path configuration for proper module imports:

```python
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
```

This ensures the `planet` package is available during test execution regardless of the current working directory.

**Sources:** [planet/scripts/test_planet.py:22-23]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant T as "Test Runner"
    participant PT as "PlanetTest"
    participant TM as "train.main"
    participant C as "Configuration"
    participant E as "Environment"
    
    T->>PT: Execute test method
    PT->>PT: Create args with AttrDict
    PT->>TM: Call train.main(args)
    TM->>C: Load debug configuration
    TM->>E: Initialize environment
    E->>TM: Return environment instance
    TM->>TM: Run training for max_steps
    TM->>PT: Complete/SystemExit
    PT->>T: Test passes/fails
```

Each test catches `SystemExit` exceptions since the training script calls `sys.exit()` upon completion. This allows tests to validate that training runs successfully without terminating the test process.

**Sources:** [planet/scripts/test_planet.py:44-47]()

The testing infrastructure provides confidence in system reliability while maintaining fast execution times suitable for continuous integration workflows.

---

# Page: Running Tests

# Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/scripts/test_planet.py](planet/scripts/test_planet.py)

</details>



This document covers PlaNet's testing infrastructure and how to execute the test suite to validate the system's functionality. The tests primarily focus on integration testing of the complete training pipeline across different environment configurations and tasks.

For information about development tools and debugging, see [Development Tools](#8.2). For details about the training system being tested, see [Training System](#4).

## Test Overview

PlaNet includes a comprehensive integration test suite that validates the entire training pipeline from environment setup through model training. The tests are designed to ensure that all major system components work together correctly across different configurations.

The test suite is implemented in the `PlanetTest` class and focuses on testing different combinations of:

- **Environment isolation modes**: `none`, `thread`, `process`
- **Task types**: `dummy` environment and DeepMind Control Suite tasks
- **Configuration profiles**: Uses the `debug` configuration for fast execution

### Test Architecture

```mermaid
graph TD
    A["PlanetTest Class"] --> B["Integration Test Methods"]
    
    B --> C["Dummy Environment Tests"]
    B --> D["DeepMind Control Tests"]
    
    C --> E["test_dummy_isolate_none"]
    C --> F["test_dummy_isolate_thread"]
    C --> G["test_dummy_isolate_process"]
    
    D --> H["test_dm_control_isolate_none"]
    D --> I["test_dm_control_isolate_thread"]
    D --> J["test_dm_control_isolate_process"]
    
    E --> K["train.main()"]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Full Training Pipeline"]
    L --> M["Environment Setup"]
    L --> N["Model Training"]
    L --> O["Episode Collection"]
```

**Sources**: [planet/scripts/test_planet.py:31-131]()

## Running the Test Suite

### Basic Test Execution

To run all tests using TensorFlow's test runner:

```bash
python -m tensorflow.test planet/scripts/test_planet.py
```

Alternatively, you can run the test file directly:

```bash
python planet/scripts/test_planet.py
```

### Individual Test Execution

To run specific test methods, you can use standard Python unittest syntax:

```bash
python -m unittest planet.scripts.test_planet.PlanetTest.test_dummy_isolate_none
```

## Test Categories and Structure

### Test Configuration Pattern

All tests follow a consistent configuration pattern using the `tools.AttrDict` structure:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `logdir` | `self.get_temp_dir()` | Temporary directory for test outputs |
| `num_runs` | `1` | Single run to minimize test time |
| `config` | `'debug'` | Fast debug configuration |
| `max_steps` | `30` | Very short training for quick validation |
| `ping_every` | `0` | Disable progress pinging |
| `resume_runs` | `False` | Start fresh runs |

### Environment Isolation Tests

The test suite validates three different environment isolation modes:

```mermaid
graph LR
    A["Environment Isolation Modes"] --> B["none"]
    A --> C["thread"]
    A --> D["process"]
    
    B --> E["No isolation - same process/thread"]
    C --> F["Thread-based isolation"]
    D --> G["Process-based isolation"]
    
    E --> H["Fastest execution"]
    F --> I["Medium overhead"]
    G --> J["Highest isolation"]
```

**Sources**: [planet/scripts/test_planet.py:40-41, 56-57, 72-73]()

### Task-Specific Test Coverage

| Test Category | Task | Environment | Purpose |
|---------------|------|-------------|---------|
| Dummy Tests | `dummy` | Synthetic environment | Basic functionality validation |
| Control Tests | `cup_catch` | DeepMind Control Suite | Real environment validation |

### Test Method Structure

Each test method follows the same execution pattern:

```mermaid
graph TD
    A["Test Method Start"] --> B["Create args AttrDict"]
    B --> C["Set Configuration Parameters"]
    C --> D["Execute tf.app.run(train.main)"]
    D --> E["Handle SystemExit Exception"]
    E --> F["Test Completion"]
    
    C --> G["logdir: temp directory"]
    C --> H["config: 'debug'"]
    C --> I["task: specific task"]
    C --> J["isolate_envs: isolation mode"]
    C --> K["max_steps: 30"]
```

**Sources**: [planet/scripts/test_planet.py:44-47, 60-63, 76-79]()

## Test Execution Flow

### Integration Test Process

The tests execute the complete PlaNet training pipeline in a controlled manner:

```mermaid
graph TB
    A["Test Initialization"] --> B["Argument Configuration"]
    B --> C["tf.app.run() Wrapper"]
    C --> D["train.main() Execution"]
    
    D --> E["Configuration Loading"]
    D --> F["Environment Setup"]
    D --> G["Model Initialization"]
    D --> H["Training Loop"]
    
    H --> I["Episode Collection"]
    H --> J["Model Updates"]
    H --> K["Summary Generation"]
    
    I --> L["Environment Interaction"]
    J --> M["Objective Computation"]
    K --> N["Logging to temp directory"]
    
    L --> O["SystemExit Handling"]
    M --> O
    N --> O
    O --> P["Test Completion"]
```

**Sources**: [planet/scripts/test_planet.py:44-47]()

## Test Configuration Details

### Debug Configuration Usage

All tests utilize the `debug` configuration profile, which provides:

- Reduced model complexity for faster execution
- Minimal training steps (30 steps per test)
- Simplified network architectures
- Reduced batch sizes

### Temporary Directory Management

Tests use TensorFlow's `self.get_temp_dir()` method to create isolated temporary directories for:

- Model checkpoints
- Training logs
- Summary files
- Episode data

### Exception Handling

Each test method includes exception handling for `SystemExit`, which is the normal completion mechanism for the training script:

```python
try:
    tf.app.run(lambda _: train.main(args), [sys.argv[0]])
except SystemExit:
    pass
```

**Sources**: [planet/scripts/test_planet.py:44-47]()

## Test Validation Strategy

### Integration Testing Focus

The test suite emphasizes integration testing over unit testing, validating:

1. **Configuration System**: Proper parameter parsing and application
2. **Environment Integration**: Successful environment initialization and interaction
3. **Model Pipeline**: Complete model creation and training loop execution
4. **Isolation Mechanisms**: Different environment isolation modes work correctly
5. **Task Compatibility**: Multiple task types execute without errors

### Coverage Areas

| System Component | Validation Method |
|------------------|-------------------|
| Configuration Assembly | Parameter passing and parsing |
| Environment Wrappers | Successful environment creation |
| Model Architecture | Model initialization and forward passes |
| Training Loop | Complete training iterations |
| Episode Collection | Environment interaction and data collection |
| Batch Processing | Different isolation modes |

## Test Execution Requirements

### Dependencies

The test suite requires:

- TensorFlow installation
- All PlaNet dependencies
- DeepMind Control Suite (for control task tests)
- Sufficient system resources for parallel execution

### Expected Behavior

Successful test execution should:

- Complete without Python exceptions
- Generate temporary files in test directories
- Execute all training pipeline components
- Handle different environment isolation modes
- Process both dummy and real environments

**Sources**: [planet/scripts/test_planet.py:1-131]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [planet/scripts/fetch_events.py](planet/scripts/fetch_events.py)
- [planet/tools/test_overshooting.py](planet/tools/test_overshooting.py)

</details>



This document covers the development tools and utilities available for PlaNet developers. These tools support testing, debugging, data analysis, and general development workflows. For information about running the test suite, see [Running Tests](#8.1).

## Testing Infrastructure

PlaNet includes specialized testing tools for validating complex model behaviors, particularly the overshooting mechanism used in model-based learning.

### Overshooting Test Framework

The overshooting test framework provides comprehensive testing for the temporal dynamics of state-space models through the `OvershootingTest` class.

**Test Architecture:**

```mermaid
graph TB
    subgraph "Test Framework"
        A[OvershootingTest] --> B["test_example()"]
        A --> C["test_nested()"]
        
        B --> D[_MockCell]
        C --> D
        
        D --> E["_transition()"]
        D --> F["_posterior()"]
    end
    
    subgraph "Test Data Flow"
        G["Mock Observations"] --> H["overshooting()"]
        I["Mock Actions"] --> H
        J["Sequence Lengths"] --> H
        
        H --> K["Prior States"]
        H --> L["Posterior States"] 
        H --> M["Validation Masks"]
    end
    
    subgraph "Validation"
        K --> N["State Transition Validation"]
        L --> O["Observation Integration Validation"]
        M --> P["Sequence Masking Validation"]
    end
```

The `_MockCell` class at [planet/tools/test_overshooting.py:25-52]() implements a simplified state-space model for testing:

- **Transition Function**: Adds action values to previous observations
- **Posterior Function**: Returns ground truth observations
- **State Size**: Configurable observation dimensions

**Key Test Cases:**

| Test Method | Purpose | Validation Focus |
|-------------|---------|------------------|
| `test_example()` | Basic overshooting functionality | State transitions, masking, sequence handling |
| `test_nested()` | Complex data structures | Tuple/list observation and action handling |

Sources: [planet/tools/test_overshooting.py:1-122]()

## Data Analysis Tools

### TensorBoard Event Extraction

The `fetch_events.py` script provides automated extraction and conversion of TensorBoard training data for offline analysis.

**Event Processing Pipeline:**

```mermaid
graph LR
    subgraph "Input Processing"
        A["TensorBoard Logs"] --> B["EventMultiplexer"]
        B --> C["Event Reader"]
    end
    
    subgraph "Data Extraction"
        C --> D["extract_values()"]
        D --> E["Scalar Values"]
        D --> F["Image Data"]
        D --> G["Tensor Data"]
    end
    
    subgraph "Export Functions"
        E --> H["export_scalar()"]
        F --> I["export_image()"]
        
        H --> J["CSV Files"]
        I --> K["PNG Images"]
        I --> L["NumPy Arrays"]
    end
    
    subgraph "Parallel Processing"
        M["process_logdir()"] --> N["Worker Pool"]
        N --> O["Concurrent Extraction"]
    end
```

**Core Functionality:**

The script processes TensorBoard logs through several key functions:

- `create_reader()` at [planet/scripts/fetch_events.py:45-49](): Initializes EventMultiplexer for log reading
- `extract_values()` at [planet/scripts/fetch_events.py:52-57](): Extracts timesteps, wall times, and tensor values
- `export_scalar()` at [planet/scripts/fetch_events.py:60-67](): Converts scalar data to CSV format
- `export_image()` at [planet/scripts/fetch_events.py:70-84](): Saves image tensors as PNG and NumPy files

**Command Line Interface:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--logdirs` | Required | Glob pattern for TensorBoard log directories |
| `--tags` | `trainer*score` | Glob pattern for specific tags to extract |
| `--outdir` | Required | Output directory for extracted data |
| `--force` | `False` | Overwrite existing output files |
| `--workers` | `10` | Number of parallel worker threads |

**Usage Example:**
```bash
python planet/scripts/fetch_events.py \
  --logdirs="/path/to/logs/*" \
  --tags="trainer*score" \
  --outdir="/path/to/output" \
  --workers=8
```

Sources: [planet/scripts/fetch_events.py:1-147]()

## Development Environment

### Version Control Configuration

The `.gitignore` file at [.gitignore:1-6]() configures Git to exclude common development artifacts:

- Python bytecode files (`__pycache__/`, `*.py[cod]`)
- Package metadata (`*.egg-info`)
- Distribution files (`/dist`)
- MuJoCo log files (`MUJOCO_LOG.TXT`)

**Development Workflow Integration:**

```mermaid
graph TB
    subgraph "Code Development"
        A["Source Code Changes"] --> B["Git Staging"]
        B --> C["Commit Process"]
    end
    
    subgraph "Artifact Management"
        D["Python Bytecode"] --> E[".gitignore"]
        F["Package Builds"] --> E
        G["MuJoCo Logs"] --> E
        H["Distribution Files"] --> E
        
        E --> I["Excluded from VCS"]
    end
    
    subgraph "Testing Workflow"
        J["Unit Tests"] --> K["Test Artifacts"]
        K --> E
        L["Integration Tests"] --> K
    end
```

Sources: [.gitignore:1-6]()

### Development Best Practices

**Testing Strategy:**
1. Use mock objects like `_MockCell` for isolated component testing
2. Validate complex temporal dynamics through overshooting tests
3. Test both simple and nested data structures

**Data Analysis Workflow:**
1. Extract TensorBoard events using `fetch_events.py`
2. Convert to standard formats (CSV, PNG, NumPy)
3. Perform offline analysis using external tools

**Code Organization:**
- Development tools located in `planet/tools/` and `planet/scripts/`
- Test utilities provide mock implementations for complex components
- Parallel processing support for large-scale data extraction

Sources: [planet/tools/test_overshooting.py:1-122](), [planet/scripts/fetch_events.py:1-147](), [.gitignore:1-6]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/control/__init__.py](planet/control/__init__.py)
- [planet/control/dummy_env.py](planet/control/dummy_env.py)
- [planet/control/temporal_difference.py](planet/control/temporal_difference.py)
- [planet/models/__init__.py](planet/models/__init__.py)

</details>



This document provides detailed API documentation for the key classes, functions, and interfaces exposed by the PlaNet codebase. This reference covers the core model architectures, control system components, environment abstractions, and utility functions that form the public API of the system.

For conceptual information about how these APIs work together, see [Models](#3) and [Control and Environment System](#5). For configuration examples that use these APIs, see [Configuration System](#2).

## Core Model APIs

The model APIs provide the foundational state-space model architectures used in PlaNet. All models inherit from a common `Base` class and implement consistent interfaces for state prediction and observation decoding.

### Model Architecture Overview

```mermaid
graph TD
    Base["Base (Abstract)"] --> DRNN["DRNN"]
    Base --> RSSM["RSSM"]
    Base --> SSM["SSM"]
    
    Base --> |"implements"| prior["prior()"]
    Base --> |"implements"| posterior["posterior()"]
    Base --> |"implements"| observe["observe()"]
    
    DRNN --> |"state type"| DrnnState["Deterministic Hidden State"]
    RSSM --> |"state type"| RssmState["Stochastic + Deterministic State"]
    SSM --> |"state type"| SsmState["Stochastic State Only"]
```

**Sources:** [planet/models/__init__.py:19-22]()

### Base Model Class

The `Base` class defines the abstract interface that all PlaNet models must implement:

| Method | Purpose | Returns |
|--------|---------|---------|
| `prior(prev_state, prev_action)` | Predict next state without observation | Prior state distribution |
| `posterior(prev_state, prev_action, obs)` | Update state with observation | Posterior state distribution |
| `observe(state, prev_action)` | Generate observation from state | Observation distribution |

**Sources:** [planet/models/__init__.py:19]()

### DRNN Model

The `DRNN` (Doubly Recurrent Neural Network) model implements a deterministic recurrent architecture with separate encoding and transition dynamics.

```mermaid
graph LR
    PrevState["prev_state"] --> Transition["DRNN Transition"]
    PrevAction["prev_action"] --> Transition
    Transition --> PriorState["prior_state"]
    
    Observation["observation"] --> Encoder["Encoder Network"]
    Encoder --> Feature["encoded_feature"]
    Feature --> Update["State Update"]
    PriorState --> Update
    Update --> PosteriorState["posterior_state"]
```

**Sources:** [planet/models/__init__.py:20]()

### RSSM Model

The `RSSM` (Recurrent State-Space Model) combines stochastic and deterministic state components for robust state representation.

**Sources:** [planet/models/__init__.py:21]()

### SSM Model

The `SSM` (State-Space Model) provides a purely stochastic state representation without deterministic components.

**Sources:** [planet/models/__init__.py:22]()

## Control System APIs

The control system provides environment interaction, planning, and simulation capabilities through a set of coordinated components.

### Control System Architecture

```mermaid
graph TD
    BatchEnvironment["BatchEnv"] --> InGraph["InGraphBatchEnv"]
    DummyEnvironment["DummyEnv"] --> BatchEnvironment
    
    BatchEnvironment --> Agent["MPCAgent"]
    Agent --> Planning["planning module"]
    Planning --> CEM["Cross-Entropy Method"]
    
    Agent --> Simulation["simulate()"]
    Simulation --> Episodes["random_episodes()"]
    
    Agent --> Returns["Temporal Difference"]
    Returns --> Discounted["discounted_return()"]
    Returns --> Lambda["lambda_return()"]
    Returns --> FixedStep["fixed_step_return()"]
```

**Sources:** [planet/control/__init__.py:19-28]()

### Environment APIs

#### BatchEnv

The `BatchEnv` class provides batch processing capabilities for multiple environment instances:

**Sources:** [planet/control/__init__.py:20]()

#### DummyEnv

The `DummyEnv` class implements a simple test environment for development and debugging:

| Property/Method | Type | Description |
|----------------|------|-------------|
| `observation_space` | `gym.spaces.Dict` | 64x64x3 image observations |
| `action_space` | `gym.spaces.Box` | 5-dimensional continuous actions |
| `reset()` | Method | Initialize episode and return observation |
| `step(action)` | Method | Execute action and return (obs, reward, done, info) |

```mermaid
graph LR
    Reset["reset()"] --> SampleObs["Sample Observation"]
    SampleObs --> InitStep["_step = 0"]
    
    Step["step(action)"] --> NewObs["Sample New Observation"]
    NewObs --> RandomReward["Random Reward [0,1]"]
    RandomReward --> CheckDone["_step >= 1000?"]
    CheckDone --> IncrStep["_step += 1"]
```

**Sources:** [planet/control/__init__.py:21](), [planet/control/dummy_env.py:23-53]()

#### InGraphBatchEnv

The `InGraphBatchEnv` class enables TensorFlow graph-based environment execution for improved performance.

**Sources:** [planet/control/__init__.py:22]()

### Agent APIs

#### MPCAgent

The `MPCAgent` class implements Model Predictive Control using learned world models for action selection.

**Sources:** [planet/control/__init__.py:23]()

### Simulation APIs

#### simulate Function

The `simulate` function orchestrates episode collection using agents and environments:

**Sources:** [planet/control/__init__.py:25]()

#### random_episodes Function

The `random_episodes` function generates episodes using random action selection for data collection:

**Sources:** [planet/control/__init__.py:24]()

### Planning APIs

The `planning` module provides action optimization algorithms for model predictive control:

**Sources:** [planet/control/__init__.py:19]()

## Utility Functions

### Temporal Difference Functions

PlaNet provides several functions for computing returns and value estimates used in planning and training:

#### discounted_return

Computes discounted Monte Carlo returns for reward sequences:

```python
discounted_return(reward, discount, bootstrap, axis, stop_gradient=True)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `reward` | `tf.Tensor` | Reward sequence tensor |
| `discount` | `float` | Discount factor |
| `bootstrap` | `tf.Tensor` | Bootstrap value for incomplete sequences |
| `axis` | `int` | Time dimension axis |
| `stop_gradient` | `bool` | Whether to stop gradients |

**Sources:** [planet/control/__init__.py:26](), [planet/control/temporal_difference.py:23-44]()

#### lambda_return

Computes λ-returns that blend multi-step returns of different lengths:

```python
lambda_return(reward, value, bootstrap, discount, lambda_, axis, stop_gradient=True)
```

**Sources:** [planet/control/__init__.py:28](), [planet/control/temporal_difference.py:47-73]()

#### fixed_step_return

Computes discounted N-step returns for fixed-length sequences:

```python
fixed_step_return(reward, value, discount, steps, axis, stop_gradient=True)
```

**Sources:** [planet/control/__init__.py:27](), [planet/control/temporal_difference.py:76-94]()

### Return Computation Flow

```mermaid
graph TD
    Rewards["reward sequence"] --> Choice{Return Type}
    
    Choice --> Monte["discounted_return()"]
    Choice --> Lambda["lambda_return()"]
    Choice --> FixedN["fixed_step_return()"]
    
    Monte --> |"λ=1"| MonteCarlo["Pure Monte Carlo"]
    Lambda --> |"λ=0"| OneStep["1-step TD"]
    Lambda --> |"0<λ<1"| Blended["Blended Returns"]
    FixedN --> |"steps=N"| NStep["N-step Returns"]
    
    MonteCarlo --> Values["Return Values"]
    OneStep --> Values
    Blended --> Values
    NStep --> Values
```

**Sources:** [planet/control/temporal_difference.py:23-94]()

## API Integration Patterns

### Model-Environment Integration

```mermaid
graph LR
    Environment["BatchEnv/DummyEnv"] --> |"observations"| Model["DRNN/RSSM/SSM"]
    Model --> |"state predictions"| Agent["MPCAgent"]
    Agent --> |"planned actions"| Environment
    
    Model --> |"rollouts"| Planning["planning module"]
    Planning --> |"optimized actions"| Agent
    
    Returns["temporal_difference.*"] --> |"value estimates"| Planning
```

**Sources:** [planet/control/__init__.py:19-28](), [planet/models/__init__.py:19-22]()

This API reference provides the foundation for understanding how to interact with PlaNet's core components. Each API is designed to work together as part of the complete model-based reinforcement learning system.