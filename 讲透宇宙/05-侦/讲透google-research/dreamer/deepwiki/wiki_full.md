# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Dreamer reinforcement learning system, a model-based agent that learns behaviors through latent imagination rather than direct environment interaction. Dreamer achieves substantial sample efficiency improvements over model-free approaches by learning and planning in the compact latent space of a learned world model.

For detailed implementation of specific components, see [Core Architecture](#3) for the three-component model design, [Control System](#4) for agent execution and planning, and [Getting Started](#2) for training instructions.

## Purpose and Core Innovation

Dreamer implements a fundamentally different approach to reinforcement learning by separating learning from environment interaction. Instead of learning directly from real environment steps, Dreamer learns a world model that can simulate future states, then trains action and value models entirely within imagined trajectories in latent space.

The system consists of three main components that operate in a learned latent representation:

| Component | Purpose | Training Method |
|-----------|---------|----------------|
| World Model | Predicts future latent states | Reconstruction loss on real experience |
| Value Model | Estimates state values | Bellman consistency on imagined trajectories |
| Action Model | Selects optimal actions | Gradient ascent through imagined value estimates |

This architecture enables the agent to learn long-horizon behaviors while requiring significantly fewer environment interactions than traditional model-free approaches.

**Sources:** [README.md:12-39]()

## System Architecture

The following diagram shows the high-level architecture mapping natural language concepts to specific code entities:

```mermaid
graph TB
    subgraph "Environment Interface"
        ENV["Environment<br/>(dm_control, gym)"]
        BATCHENV["TFBatchEnv<br/>PyBatchEnv"]
    end
    
    subgraph "Agent Control - dreamer.control"
        MPCAGENT["MPCAgent"]
        PLANNER["CEM/Policy Planner"]
        SIMULATION["simulation.run()"]
    end
    
    subgraph "Core Models - dreamer.models"
        RSSM["RSSM<br/>(Recurrent State-Space Model)"]
        BASECELL["Base RNN Cell"]
    end
    
    subgraph "Neural Networks - dreamer.networks"
        CONV["Convolutional<br/>(encoder/decoder)"]
        FEEDFORWARD["Feed-Forward<br/>(action/value heads)"]
    end
    
    subgraph "Training Infrastructure"
        TRAINSCRIPT["dreamer.scripts.train"]
        CONFIGS["dreamer.scripts.configs"]
        OBJECTIVES["dreamer.scripts.objectives"]
    end
    
    ENV --> BATCHENV
    BATCHENV --> SIMULATION
    SIMULATION --> MPCAGENT
    MPCAGENT --> PLANNER
    MPCAGENT --> RSSM
    
    RSSM --> BASECELL
    RSSM --> CONV
    RSSM --> FEEDFORWARD
    
    TRAINSCRIPT --> CONFIGS
    TRAINSCRIPT --> OBJECTIVES
    CONFIGS --> MPCAGENT
    CONFIGS --> RSSM
```

**Sources:** [README.md:30-39]()

## Latent Imagination Process

Dreamer's key innovation is learning through "latent imagination" - a process where the agent trains its action and value models by simulating trajectories in the learned latent space rather than requiring real environment steps.

```mermaid
flowchart LR
    subgraph "Real Experience Collection"
        REALENV["Real Environment"]
        ENCODER["World Model Encoder"]
        EXPERIENCE["Experience Buffer"]
    end
    
    subgraph "World Model Training"
        WORLDMODEL["RSSM World Model"]
        DECODER["Reconstruction Decoder"]
        LATENTSPACE["Compact Latent Space"]
    end
    
    subgraph "Imagination Training"
        IMAGINATION["Imagined Trajectories"]
        VALUEMODEL["Value Model Training"]
        ACTIONMODEL["Action Model Training"]
    end
    
    subgraph "Execution"
        POLICY["Trained Policy"]
        ACTIONS["Selected Actions"]
    end
    
    REALENV --> ENCODER
    ENCODER --> EXPERIENCE
    EXPERIENCE --> WORLDMODEL
    WORLDMODEL --> DECODER
    WORLDMODEL --> LATENTSPACE
    
    LATENTSPACE --> IMAGINATION
    IMAGINATION --> VALUEMODEL
    IMAGINATION --> ACTIONMODEL
    
    VALUEMODEL --> POLICY
    ACTIONMODEL --> POLICY
    POLICY --> ACTIONS
    ACTIONS --> REALENV
```

This process allows Dreamer to learn complex behaviors with substantially fewer environment interactions, as most learning happens through simulated experience in the efficient latent representation.

**Sources:** [README.md:34-39]()

## Package Structure

Dreamer is organized into six core submodules, each handling a specific aspect of the system:

```mermaid
graph TD
    DREAMER["dreamer/__init__.py"]
    
    subgraph "Core Components"
        CONTROL["dreamer.control<br/>MPCAgent, Planning, Simulation"]
        MODELS["dreamer.models<br/>Base, RSSM"]
        NETWORKS["dreamer.networks<br/>Convolutional, Feed-Forward"]
    end
    
    subgraph "Utilities"
        DISTRIBUTIONS["dreamer.distributions<br/>OneHot, TanhNormal"]
        TRAINING["dreamer.training<br/>Training Logic"]
        TOOLS["dreamer.tools<br/>Development Utilities"]
    end
    
    subgraph "Scripts"
        SCRIPTS["dreamer.scripts<br/>train, configs, tasks, objectives"]
    end
    
    DREAMER --> CONTROL
    DREAMER --> MODELS
    DREAMER --> NETWORKS
    DREAMER --> DISTRIBUTIONS
    DREAMER --> TRAINING
    DREAMER --> TOOLS
    DREAMER --> SCRIPTS
    
    CONTROL -.-> MODELS
    CONTROL -.-> NETWORKS
    MODELS -.-> NETWORKS
    SCRIPTS -.-> CONTROL
    SCRIPTS -.-> MODELS
```

For detailed information about package organization and module relationships, see [Package Structure](#1.1).

**Sources:** Based on system analysis and README.md structure

## Key Characteristics

Dreamer provides several important capabilities that distinguish it from other reinforcement learning approaches:

- **Sample Efficiency**: Learns behaviors using substantially fewer environment episodes than model-free agents
- **Long-Horizon Planning**: Can learn complex, multi-step behaviors through latent imagination
- **Modular Architecture**: Clean separation between world modeling, value estimation, and action selection
- **Multi-Domain Support**: Works across visual control tasks, Atari games, and 3D environments
- **Planning Integration**: Supports both learned policies and explicit planning algorithms like Cross-Entropy Method (CEM)

The system can be configured for different domains through the parameter system in `dreamer.scripts.configs` and supports various planning strategies through the `dreamer.control` module.

**Sources:** [README.md:12-17](), [README.md:77-87]()

## Training Entry Points

Dreamer provides a unified training interface through the `dreamer.scripts.train` module, which accepts JSON parameters to configure different experimental setups:

```bash
python3 -m dreamer.scripts.train --logdir ./logdir/control \
  --params '{defaults: [dreamer], tasks: [walker_run]}'
```

The training system supports multiple domains including continuous control, discrete action spaces (Atari), and 3D environments, with hyperparameters defined in `dreamer.scripts.configs` and task definitions in `dreamer.scripts.tasks`.

For complete training instructions and configuration options, see [Getting Started](#2).

**Sources:** [README.md:51-75]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/__init__.py](dreamer/__init__.py)

</details>



This page provides an overview of the main `dreamer` package organization and its six core submodules. The package structure follows a clear separation of concerns, organizing functionality into distinct modules for control, modeling, neural networks, training, scripting, and utilities.

For detailed information about specific components, see [Control System](#4) for agent control and environment interaction, [Models](#5) for the core RSSM implementation, [Neural Networks](#6) for network architectures, and [Training System](#8) for training scripts and configuration management.

## Main Package Organization

The `dreamer` package is organized into six primary submodules, each serving a distinct role in the overall system architecture.

**Main Package Import Structure**
```mermaid
graph TD
    MAIN["dreamer/__init__.py"]
    MAIN --> CONTROL["dreamer.control"]
    MAIN --> MODELS["dreamer.models"] 
    MAIN --> NETWORKS["dreamer.networks"]
    MAIN --> SCRIPTS["dreamer.scripts"]
    MAIN --> TOOLS["dreamer.tools"]
    MAIN --> TRAINING["dreamer.training"]
    
    CONTROL --> |"Agent Control"| MPC["MPCAgent, Planning"]
    MODELS --> |"World Models"| RSSM["Base, RSSM"]
    NETWORKS --> |"Neural Architectures"| ARCH["Conv, Feed-Forward, Proprio"]
    SCRIPTS --> |"Training Entry"| ENTRY["train, configs, tasks"]
    TOOLS --> |"Development Utils"| UTILS["sync, file management"]
    TRAINING --> |"Learning Logic"| LEARN["core training algorithms"]
```

Sources: [dreamer/__init__.py:19-24]()

## Package Import Dependencies

The main package file establishes the core module imports that define the public API of the Dreamer system.

| Module | Import Statement | Primary Purpose |
|--------|------------------|-----------------|
| `control` | `from . import control` | Agent control, planning, and environment interaction |
| `models` | `from . import models` | Base model interfaces and RSSM implementation |
| `networks` | `from . import networks` | Neural network architectures for different data types |
| `scripts` | `from . import scripts` | Training entry points and configuration management |
| `tools` | `from . import tools` | Development utilities and file synchronization |
| `training` | `from . import training` | Core training algorithms and learning logic |

Sources: [dreamer/__init__.py:19-24]()

## Module Dependency Flow

This diagram shows how the different modules interact and depend on each other within the Dreamer system:

**Inter-Module Dependencies**
```mermaid
graph LR
    subgraph "Entry Point"
        SCRIPTS["dreamer.scripts"]
    end
    
    subgraph "Core Learning"
        TRAINING["dreamer.training"]
        CONTROL["dreamer.control"]
    end
    
    subgraph "Model Layer"
        MODELS["dreamer.models"]
        NETWORKS["dreamer.networks"]
    end
    
    subgraph "Infrastructure"
        TOOLS["dreamer.tools"]
    end
    
    SCRIPTS --> |"configures"| TRAINING
    SCRIPTS --> |"configures"| CONTROL
    SCRIPTS --> |"configures"| MODELS
    
    TRAINING --> |"uses"| CONTROL
    TRAINING --> |"uses"| MODELS
    
    CONTROL --> |"uses"| MODELS
    CONTROL --> |"uses"| NETWORKS
    
    MODELS --> |"uses"| NETWORKS
    
    TOOLS --> |"supports"| SCRIPTS
    TOOLS --> |"supports"| TRAINING
```

Sources: [dreamer/__init__.py:19-24]()

## Submodule Overview

### dreamer.control
The `control` module provides agent control and environment interaction capabilities. This includes the `MPCAgent` implementation, planning algorithms like Cross-Entropy Method (CEM), and environment management utilities for batched execution.

Key components:
- Model Predictive Control agent
- Planning algorithms and strategies  
- Environment wrappers and batch processing
- Simulation loops and data collection

For complete details, see [Control System](#4).

### dreamer.models  
The `models` module contains the core model abstractions and implementations, centered around the Recurrent State-Space Model (RSSM) that forms the foundation of Dreamer's world model.

Key components:
- Base RNN cell interface
- RSSM implementation for state-space modeling
- Model interfaces for belief state management

For complete details, see [Models](#5).

### dreamer.networks
The `networks` module provides neural network architectures optimized for different data modalities and prediction tasks within the Dreamer system.

Key components:
- Convolutional networks for image processing
- Feed-forward networks for distribution outputs
- Proprioceptive networks for non-visual state data

For complete details, see [Neural Networks](#6).

### dreamer.scripts
The `scripts` module serves as the primary entry point for training and configuration, providing command-line interfaces and parameter management.

Key components:
- Training script entry points
- Configuration and hyperparameter management
- Task and environment definitions
- Objective function specifications

For complete details, see [Training System](#8).

### dreamer.tools
The `tools` module provides development utilities and infrastructure support for the Dreamer codebase.

Key components:
- File synchronization utilities
- Development workflow tools
- General-purpose helper functions

For complete details, see [Utilities](#8.3).

### dreamer.training
The `training` module implements the core learning algorithms and training logic that drive the Dreamer learning process.

Key components:
- Core training loop implementations
- Learning algorithm orchestration
- Model update and optimization logic

For complete details, see [Training System](#8).

Sources: [dreamer/__init__.py:19-24]()

---

# Page: Getting Started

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers Dreamer's three-component architecture: the World Model, Action Model, and Value Model that operate together in a compact latent space to enable learning through "latent imagination." For implementation details of individual components, see [Models](#5) and [Neural Networks](#6). For the control system that executes these components, see [Control System](#4).

## Overview

Dreamer implements a model-based reinforcement learning architecture that learns behaviors by imagining trajectories in a learned latent space rather than requiring extensive real environment interaction. The core innovation is the separation of learning (which happens through imagination) from execution (which uses the learned models directly).

```mermaid
graph TB
    subgraph "Environment Interface"
        ENV["Environment<br/>Observations & Rewards"]
    end
    
    subgraph "Core Architecture"
        WM["World Model<br/>Learns latent dynamics"]
        LS["Compact Latent Space<br/>Abstract representations"]
        VM["Value Model<br/>Bellman consistency"]
        AM["Action Model<br/>Policy optimization"]
    end
    
    subgraph "Learning Process"
        IMG["Imagined Trajectories<br/>Latent rollouts"]
        GRAD["Gradient Backpropagation<br/>Through imagination"]
    end
    
    ENV -->|"Real experience"| WM
    WM --> LS
    LS --> IMG
    IMG --> VM
    IMG --> AM
    VM --> GRAD
    AM --> GRAD
    GRAD -->|"Updates"| VM
    GRAD -->|"Updates"| AM
    AM -->|"Actions"| ENV
```

**Dreamer Three-Component Architecture**

Sources: [README.md:30-48]()

## World Model Component

The World Model learns a compressed representation of environment dynamics from past experience and provides the foundation for imagination-based learning. It creates a compact latent space where planning and learning can occur efficiently.

```mermaid
graph LR
    subgraph "World Model Pipeline"
        OBS["Observations<br/>(Images, States)"]
        ENC["Encoder<br/>Compression"]
        LATENT["Latent States<br/>Compact representation"]
        PRED["Predictor<br/>Future dynamics"]
        DEC["Decoder<br/>Reconstruction"]
    end
    
    OBS --> ENC
    ENC --> LATENT
    LATENT --> PRED
    LATENT --> DEC
    PRED -->|"Next states"| LATENT
    DEC -->|"Reconstructed obs"| OBS
```

**World Model Information Flow**

The World Model enables the system to:
- Compress high-dimensional observations into compact latent representations
- Predict future latent states given current states and actions  
- Reconstruct observations from latent states for verification
- Provide a learned environment simulator for imagination

Sources: [README.md:34-39]()

## Action Model Component

The Action Model learns a policy that maximizes value estimates by propagating analytic gradients through imagined trajectories. It operates entirely in latent space during training but produces real actions during environment interaction.

```mermaid
graph TB
    subgraph "Action Model Training"
        LATENT_S["Latent States<br/>From imagination"]
        POLICY["Policy Network<br/>Action distributions"]
        ACTIONS["Sampled Actions<br/>In latent space"]
        VALUE_EST["Value Estimates<br/>From Value Model"]
        GRAD_FLOW["Gradient Flow<br/>Analytic backprop"]
    end
    
    LATENT_S --> POLICY
    POLICY --> ACTIONS
    ACTIONS -->|"Through imagined trajectory"| VALUE_EST
    VALUE_EST --> GRAD_FLOW
    GRAD_FLOW -->|"Policy updates"| POLICY
```

**Action Model Learning Process**

The Action Model:
- Takes latent states as input during both training and execution
- Outputs action distributions appropriate for the environment
- Learns by maximizing value estimates through imagined rollouts
- Uses analytic gradient computation for efficient learning

Sources: [README.md:36-38]()

## Value Model Component

The Value Model optimizes Bellman consistency of imagined trajectories to provide accurate value estimates for policy learning. It learns to predict long-term returns without requiring extensive real environment interaction.

```mermaid
graph TB
    subgraph "Value Model Training"
        IMG_TRAJ["Imagined Trajectories<br/>Latent rollouts"]
        REWARDS["Predicted Rewards<br/>From World Model"]
        VALUE_PRED["Value Predictions<br/>State value function"]
        BELLMAN["Bellman Targets<br/>Consistency optimization"]
        UPDATE["Value Updates<br/>Minimize prediction error"]
    end
    
    IMG_TRAJ --> REWARDS
    IMG_TRAJ --> VALUE_PRED
    REWARDS --> BELLMAN
    VALUE_PRED --> BELLMAN
    BELLMAN --> UPDATE
    UPDATE -->|"Improved estimates"| VALUE_PRED
```

**Value Model Learning Process**

The Value Model:
- Operates on imagined trajectories in latent space
- Maintains Bellman consistency across predicted future states  
- Provides value estimates for action model optimization
- Learns long-horizon value predictions through imagination

Sources: [README.md:35-36]()

## Latent Space Integration

The compact latent space serves as the shared representation where all three components interact. This design enables efficient learning by avoiding the computational overhead of high-dimensional observation spaces.

| Component | Input | Output | Latent Space Role |
|-----------|-------|--------|-------------------|
| World Model | Observations | Latent states | Creates and maintains representation |
| Action Model | Latent states | Action distributions | Consumes for policy decisions |
| Value Model | Latent states | Value estimates | Consumes for value prediction |

```mermaid
graph TB
    subgraph "Latent Space Operations"
        ENCODE["encode()"]
        PREDICT["predict()"] 
        IMAGINE["imagine()"]
        DECODE["decode()"]
    end
    
    subgraph "Components Using Latent Space"
        WM_COMP["World Model"]
        AM_COMP["Action Model"] 
        VM_COMP["Value Model"]
    end
    
    WM_COMP --> ENCODE
    WM_COMP --> PREDICT
    WM_COMP --> DECODE
    
    AM_COMP --> IMAGINE
    VM_COMP --> IMAGINE
    
    ENCODE -->|"Observations → Latents"| PREDICT
    PREDICT -->|"State transitions"| IMAGINE
    IMAGINE -->|"Rollout trajectories"| VM_COMP
    IMAGINE -->|"Rollout trajectories"| AM_COMP
```

**Latent Space Component Interactions**

Sources: [README.md:15-16](), [README.md:34-38]()

## Learning Process Flow

The complete learning process demonstrates how the three components work together to enable learning through latent imagination rather than extensive environment interaction.

```mermaid
flowchart TD
    subgraph "Phase 1: World Model Learning"
        A["Collect Experience<br/>Real environment"]
        B["Train World Model<br/>Encode, predict, decode"]
        C["Latent Space<br/>Compact representation"]
    end
    
    subgraph "Phase 2: Imagination Learning"
        D["Generate Trajectories<br/>Imagine in latent space"]
        E["Compute Values<br/>Bellman consistency"]
        F["Optimize Policy<br/>Gradient through imagination"]
    end
    
    subgraph "Phase 3: Execution"
        G["Execute Actions<br/>Action model output"]
        H["Environment Response<br/>New observations"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> F
    F --> G
    G --> H
    H --> A
    
    E -->|"Update Value Model"| E
    F -->|"Update Action Model"| F
```

**Complete Learning Cycle**

The learning process flow shows:

1. **World Model Learning**: Learn environment dynamics from real experience
2. **Imagination Learning**: Train action and value models using imagined trajectories
3. **Execution**: Apply learned policy to generate new real experience
4. **Iteration**: Continuous improvement through this cycle

This architecture enables Dreamer to "solve visual control tasks using substantially fewer episodes than strong model-free agents" by learning primarily through imagination rather than real environment interaction.

Sources: [README.md:14-17](), [README.md:34-39]()

---

# Page: Control System

# Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/control/__init__.py](dreamer/control/__init__.py)

</details>



## Purpose and Scope

The Control System provides the core infrastructure for agent-environment interaction, planning, and data collection in the Dreamer reinforcement learning framework. This system implements model predictive control (MPC) agents, environment management utilities, planning algorithms, and simulation loops that enable efficient training and deployment of Dreamer agents.

The control system encompasses agent control logic, environment batching and wrapping, planning strategies, and temporal difference calculations. For information about the underlying neural network models, see [Core Architecture](#3). For training configuration and objectives, see [Training System](#8).

## Control System Architecture

The control system is organized into five main functional areas that work together to provide comprehensive agent-environment interaction capabilities.

```mermaid
graph TB
    subgraph "dreamer.control"
        MPC["MPCAgent"]
        PLANNING["planning"]
        BATCHENV["PyBatchEnv<br/>TFBatchEnv"]
        DUMMY["DummyEnv"]
        SIMULATE["simulate<br/>create_batch_env<br/>create_env"]
        RANDOM["random_episodes"]
        TD["temporal_difference<br/>discounted_return<br/>lambda_return<br/>fixed_step_return"]
    end
    
    subgraph "Environment Interface"
        ENV["External Environments"]
        WRAPPED["Wrapped Environments"]
    end
    
    subgraph "Planning & Control"
        PLANNER["Planning Algorithms"]
        CONTROLLER["Control Logic"]
    end
    
    MPC --> PLANNING
    MPC --> SIMULATE
    SIMULATE --> BATCHENV
    SIMULATE --> DUMMY
    BATCHENV --> WRAPPED
    WRAPPED --> ENV
    PLANNING --> PLANNER
    MPC --> CONTROLLER
    SIMULATE --> RANDOM
    MPC --> TD
    PLANNING --> TD
```

**Control System Component Architecture**

Sources: [dreamer/control/__init__.py:19-30]()

## Core Components

### Agent Control and MPC

The `MPCAgent` class serves as the primary interface for model predictive control in Dreamer. This agent integrates planning algorithms with the learned world model to make decisions in both real and simulated environments.

```mermaid
graph LR
    subgraph "Agent Control Flow"
        MPCAGENT["MPCAgent"]
        PLAN_MODULE["planning"]
        WORLD_MODEL["World Model"]
        ACTION_OUTPUT["Action Selection"]
    end
    
    subgraph "Planning Integration"
        CEM["Cross-Entropy Method"]
        POLICY["Policy Planning"]
        IMAGINATION["Latent Imagination"]
    end
    
    MPCAGENT --> PLAN_MODULE
    PLAN_MODULE --> CEM
    PLAN_MODULE --> POLICY
    WORLD_MODEL --> IMAGINATION
    IMAGINATION --> CEM
    IMAGINATION --> POLICY
    CEM --> ACTION_OUTPUT
    POLICY --> ACTION_OUTPUT
    MPCAGENT --> WORLD_MODEL
```

**MPC Agent and Planning Integration**

Sources: [dreamer/control/__init__.py:23](), [dreamer/control/__init__.py:19]()

### Environment Management

The control system provides sophisticated environment management through batched execution and wrapper utilities. The `TFBatchEnv` and `PyBatchEnv` classes enable parallel environment execution for efficient data collection.

```mermaid
graph TB
    subgraph "Environment Management"
        CREATE_ENV["create_env"]
        CREATE_BATCH["create_batch_env"]
        TFBATCH["TFBatchEnv"]
        PYBATCH["PyBatchEnv"]
        DUMMY["DummyEnv"]
    end
    
    subgraph "Environment Types"
        REAL["Real Environments"]
        TEST["Test Environments"]
        PARALLEL["Parallel Execution"]
    end
    
    CREATE_ENV --> REAL
    CREATE_BATCH --> TFBATCH
    CREATE_BATCH --> PYBATCH
    TFBATCH --> PARALLEL
    PYBATCH --> PARALLEL
    DUMMY --> TEST
    CREATE_ENV --> DUMMY
```

**Environment Management Components**

The `create_batch_env` and `create_env` functions provide factory methods for environment creation, while the batch environment classes handle parallel execution of multiple environment instances.

Sources: [dreamer/control/__init__.py:20-22](), [dreamer/control/__init__.py:25-27]()

### Simulation and Data Collection

The simulation subsystem coordinates agent-environment interactions through the `simulate` function and supports random episode collection via `random_episodes`. This enables both structured training data collection and exploratory data gathering.

```mermaid
graph LR
    subgraph "Simulation Components"
        SIMULATE["simulate"]
        RANDOM_EP["random_episodes"]
        BATCH_ENVS["Batch Environments"]
        AGENTS["MPC Agents"]
    end
    
    subgraph "Data Collection"
        STRUCTURED["Structured Episodes"]
        EXPLORATION["Random Exploration"]
        EXPERIENCE["Experience Buffer"]
    end
    
    SIMULATE --> BATCH_ENVS
    SIMULATE --> AGENTS
    AGENTS --> STRUCTURED
    RANDOM_EP --> EXPLORATION
    STRUCTURED --> EXPERIENCE
    EXPLORATION --> EXPERIENCE
```

**Simulation and Data Collection Flow**

Sources: [dreamer/control/__init__.py:24](), [dreamer/control/__init__.py:27]()

### Temporal Difference Calculations

The control system includes comprehensive temporal difference utilities for computing returns with different strategies. These functions support various return calculation methods essential for value estimation and planning.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `discounted_return` | Standard discounted cumulative return | Geometric discounting |
| `lambda_return` | TD(λ) return with eligibility traces | λ-weighted combination |
| `fixed_step_return` | Fixed n-step return calculation | Fixed horizon bootstrap |

```mermaid
graph TB
    subgraph "Temporal Difference Module"
        TD_MODULE["temporal_difference"]
        DISC_RET["discounted_return"]
        LAMBDA_RET["lambda_return"]
        FIXED_RET["fixed_step_return"]
    end
    
    subgraph "Return Calculation"
        REWARDS["Reward Sequences"]
        VALUES["Value Estimates"]
        RETURNS["Computed Returns"]
    end
    
    TD_MODULE --> DISC_RET
    TD_MODULE --> LAMBDA_RET
    TD_MODULE --> FIXED_RET
    REWARDS --> DISC_RET
    REWARDS --> LAMBDA_RET
    REWARDS --> FIXED_RET
    VALUES --> LAMBDA_RET
    VALUES --> FIXED_RET
    DISC_RET --> RETURNS
    LAMBDA_RET --> RETURNS
    FIXED_RET --> RETURNS
```

**Temporal Difference Return Calculations**

Sources: [dreamer/control/__init__.py:28-30]()

## Integration and Data Flow

The control system components work together to provide a complete agent-environment interaction framework. The `MPCAgent` uses planning algorithms to select actions, which are executed in batch environments managed by the simulation utilities, with returns calculated using temporal difference methods.

```mermaid
flowchart TD
    subgraph "Control System Data Flow"
        ENV_CREATION["create_batch_env<br/>create_env"]
        BATCH_EXECUTION["TFBatchEnv<br/>PyBatchEnv"]
        AGENT_CONTROL["MPCAgent"]
        PLANNING_LOGIC["planning"]
        SIMULATION_LOOP["simulate"]
        DATA_COLLECTION["random_episodes"]
        RETURN_CALC["temporal_difference"]
    end
    
    ENV_CREATION --> BATCH_EXECUTION
    BATCH_EXECUTION --> SIMULATION_LOOP
    AGENT_CONTROL --> PLANNING_LOGIC
    AGENT_CONTROL --> SIMULATION_LOOP
    SIMULATION_LOOP --> DATA_COLLECTION
    SIMULATION_LOOP --> RETURN_CALC
    PLANNING_LOGIC --> RETURN_CALC
```

**Complete Control System Integration**

This architecture enables efficient model-based reinforcement learning where agents can interact with environments, collect experience, and learn through both real experience and simulated rollouts in the learned world model's latent space.

Sources: [dreamer/control/__init__.py:15-31]()

---

# Page: MPC Agent

# MPC Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/control/mpc_agent.py](dreamer/control/mpc_agent.py)

</details>



## Purpose and Scope

The MPC Agent implements Model Predictive Control for the Dreamer reinforcement learning system. It serves as the primary agent interface that combines world model predictions with planning algorithms to select actions in environments. The agent maintains internal state, performs latent space planning, and supports various exploration strategies.

For information about the specific planning algorithms used by this agent, see [Planning Algorithms](#4.2). For details on environment interaction and batching, see [Environment Management](#4.3).

## Architecture Overview

The `MPCAgent` class in [dreamer/control/mpc_agent.py]() implements a model predictive control loop that operates entirely in the learned latent space. The agent maintains belief states through a recurrent cell (typically the RSSM world model) and uses planning to select actions.

### MPC Agent System Architecture

```mermaid
graph TB
    subgraph "MPCAgent Class"
        INIT["__init__()"]
        STEP["step()"]
        RESET["reset()"]
    end
    
    subgraph "State Management"
        STATE["_state (nested variables)"]
        PREV_ACTION["_prev_action"]
        CELL["_cell (world model)"]
    end
    
    subgraph "Planning System"
        PLANNER["config.planner"]
        OBJECTIVE["config.objective"]
        EMBEDDED["embedded observations"]
    end
    
    subgraph "Exploration"
        EXPL_CONFIG["config.exploration"]
        ADDITIVE["additive_normal"]
        EPSILON["epsilon_greedy"]
    end
    
    INIT --> STATE
    INIT --> PREV_ACTION
    INIT --> CELL
    
    STEP --> EMBEDDED
    EMBEDDED --> CELL
    CELL --> STATE
    STATE --> PLANNER
    PLANNER --> OBJECTIVE
    PLANNER --> ADDITIVE
    PLANNER --> EPSILON
    
    RESET --> STATE
    RESET --> PREV_ACTION
```

**Sources:** [dreamer/control/mpc_agent.py:26-99]()

## Component Details

### Initialization and State Management

The agent initializes with several key components that maintain state across environment steps:

| Component | Type | Purpose |
|-----------|------|---------|
| `_state` | Nested variables | Maintains recurrent cell state for each environment |
| `_prev_action` | Local variable | Stores previous action for state transitions |
| `_cell` | Config object | World model (typically RSSM) for belief state updates |
| `_num_envs` | Integer | Number of parallel environments |

The initialization process in [dreamer/control/mpc_agent.py:28-45]() creates TensorFlow local variables to maintain state across graph executions, using `nested.map` to handle the hierarchical structure of cell states.

### Action Selection Flow

The core action selection happens in the `step` method, which follows this sequence:

```mermaid
flowchart TD
    OBS["observ (raw observations)"]
    PREPROCESS["config.preprocess_fn()"]
    ENCODER["config.encoder()"]
    EMBED["embedded observations"]
    
    GATHER_STATE["tf.gather(_state, agent_indices)"]
    CELL_CALL["_cell((embedded, prev_action, use_obs), state)"]
    NEW_STATE["updated state"]
    
    PLANNER_CALL["config.planner(cell, objective, state, ...)"]
    BASE_ACTION["planned action"]
    
    EXPLORATION["exploration logic"]
    FINAL_ACTION["final action (clipped)"]
    
    UPDATE_STATE["tf.scatter_update(_state, ...)"]
    UPDATE_PREV["_prev_action.assign(action)"]
    
    OBS --> PREPROCESS
    PREPROCESS --> ENCODER
    ENCODER --> EMBED
    
    EMBED --> CELL_CALL
    GATHER_STATE --> CELL_CALL
    CELL_CALL --> NEW_STATE
    
    NEW_STATE --> PLANNER_CALL
    PLANNER_CALL --> BASE_ACTION
    
    BASE_ACTION --> EXPLORATION
    EXPLORATION --> FINAL_ACTION
    
    FINAL_ACTION --> UPDATE_STATE
    FINAL_ACTION --> UPDATE_PREV
```

**Sources:** [dreamer/control/mpc_agent.py:58-99]()

### Exploration Strategies

The agent supports two exploration strategies configured through `config.exploration`:

#### Additive Normal Exploration
- Adds Gaussian noise to planned actions
- Scale controlled by `expl.scale` and optional `expl.schedule`
- Implementation: `tfd.Normal(action, scale[:, None]).sample()`

#### Epsilon-Greedy Exploration  
- Switches between planned action and random action
- Random actions generated via `tf.one_hot(tfd.Categorical(0 * action).sample(), action.shape[-1])`
- Switch probability controlled by `expl.scale`

The exploration logic in [dreamer/control/mpc_agent.py:75-93]() supports dynamic scaling through schedules and per-dimension factors.

### State Reset Mechanism

The `reset` method handles environment resets for specific agent indices:

```mermaid
graph LR
    INDICES["agent_indices"]
    GATHER["tf.gather(_state, indices)"]
    ZERO_STATE["0 * gathered_state"]
    SCATTER["tf.scatter_update(_state, indices, zero_state)"]
    RESET_ACTION["_prev_action.assign(zeros)"]
    GROUP["tf.group(reset_ops)"]
    
    INDICES --> GATHER
    GATHER --> ZERO_STATE
    ZERO_STATE --> SCATTER
    SCATTER --> GROUP
    RESET_ACTION --> GROUP
```

This selective reset allows individual environments in a batch to reset independently while maintaining state for others.

**Sources:** [dreamer/control/mpc_agent.py:47-56]()

## Integration with Dreamer Components

The `MPCAgent` serves as the integration point between several Dreamer subsystems:

| Config Parameter | Component | Purpose |
|------------------|-----------|---------|
| `config.cell` | World model (RSSM) | Maintains belief states and predictions |
| `config.planner` | Planning algorithm | Selects actions via CEM or policy planning |
| `config.objective` | Objective function | Evaluates planned trajectories |
| `config.encoder` | Observation encoder | Converts observations to embeddings |
| `config.preprocess_fn` | Preprocessing | Normalizes/transforms observations |
| `config.exploration` | Exploration strategy | Adds exploration noise to actions |

The agent operates entirely in latent space after the initial observation encoding, enabling efficient planning without environment interaction.

**Sources:** [dreamer/control/mpc_agent.py:28-34](), [dreamer/control/mpc_agent.py:59-73]()

---

# Page: Planning Algorithms

# Planning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/control/planning.py](dreamer/control/planning.py)

</details>



This document covers the planning algorithms implemented in Dreamer's Model Predictive Control (MPC) system. These algorithms are responsible for selecting optimal action sequences using the learned world model to maximize expected returns. For information about the MPC Agent that uses these planning algorithms, see [MPC Agent](#4.1). For details about the temporal difference learning used in objective evaluation, see [Temporal Difference Learning](#4.5).

## Overview

Dreamer implements two distinct planning strategies for action selection within the MPC framework:

| Algorithm | Type | Computational Cost | Use Case |
|-----------|------|-------------------|----------|
| Cross-Entropy Method (CEM) | Population-based optimization | High | Exploration and complex tasks |
| Action Head Policy | Direct policy inference | Low | Exploitation and real-time control |

Both algorithms operate by unrolling imagined trajectories in the learned latent state space and evaluating them using objective functions.

## Planning Algorithm Architecture

```mermaid
flowchart TD
    state["Initial State"] --> cem["cross_entropy_method()"]
    state --> policy["action_head_policy()"]
    
    cem --> sample["Sample Action Sequences"]
    sample --> eval["Evaluate with objective()"]
    eval --> select["Select Top-K Sequences"]
    select --> refit["Refit Distribution"]
    refit --> iterate{{"Iterate"}}
    iterate -->|"Continue"| sample
    iterate -->|"Converged"| output1["Optimized Action Sequence"]
    
    policy --> features["cell.features_from_state()"]
    features --> head["graph.heads.action()"]
    head --> strategy{{"Strategy"}}
    strategy -->|"sample"| sample_action["policy.sample()"]
    strategy -->|"mode"| mode_action["policy.mode()"]
    sample_action --> output2["Single Action"]
    mode_action --> output2
```

**Planning Algorithm Flow**: CEM performs iterative optimization while Action Head Policy uses direct inference

Sources: [dreamer/control/planning.py:24-75]()

## Cross-Entropy Method Implementation

The `cross_entropy_method` function implements a population-based optimization algorithm that iteratively refines action sequences by sampling, evaluating, and refitting distributions.

### Algorithm Parameters

```mermaid
graph LR
    subgraph inputs["CEM Inputs"]
        cell["cell<br/>(RSSM Model)"]
        objective["objective<br/>(Return Function)"]
        state["state<br/>(Initial Latent State)"]
        horizon["horizon<br/>(Planning Steps)"]
    end
    
    subgraph params["Optimization Parameters"]
        beams["beams=1000<br/>(Population Size)"]
        topk["topk=100<br/>(Elite Set Size)"]
        iterations["iterations=10<br/>(Refinement Steps)"]
        bounds["min_action=-1<br/>max_action=1"]
    end
    
    inputs --> cem_func["cross_entropy_method()"]
    params --> cem_func
    cem_func --> output["Action Sequence<br/>(batch, horizon, action_dims)"]
```

**CEM Parameter Configuration**: Population-based optimization with configurable search parameters

### CEM Iteration Process

The core optimization loop performs the following steps:

1. **Action Sampling**: Generate `beams` action sequences from current distribution [dreamer/control/planning.py:37-39]()
2. **Trajectory Evaluation**: Execute sequences through the world model using `tf.nn.dynamic_rnn` [dreamer/control/planning.py:43-44]()
3. **Objective Calculation**: Compute returns using the provided objective function [dreamer/control/planning.py:45]()
4. **Elite Selection**: Select top-k best sequences using `tf.nn.top_k` [dreamer/control/planning.py:48]()
5. **Distribution Update**: Refit Gaussian distribution to elite set [dreamer/control/planning.py:51-52]()

The algorithm maintains action bounds through `tf.clip_by_value` and uses a Gaussian sampling distribution that adapts based on the elite set statistics.

Sources: [dreamer/control/planning.py:35-53]()

## Action Head Policy Implementation

The `action_head_policy` function provides a direct policy-based planning approach using learned action networks.

### Policy-Based Planning Flow

```mermaid
flowchart TD
    state_input["state<br/>(Latent State)"] --> extract["cell.features_from_state()"]
    extract --> features["State Features"]
    features --> action_head["graph.heads.action()"]
    action_head --> policy_dist["Policy Distribution"]
    
    policy_dist --> strategy_switch{{"strategy"}}
    strategy_switch -->|"sample"| sample_method["policy.sample()"]
    strategy_switch -->|"mode"| mode_method["policy.mode()"]
    
    sample_method --> action_out["Action"]
    mode_method --> action_out
    action_out --> expand["Expand to plan[:, None, :]"]
    expand --> plan["Single-Step Plan"]
```

**Policy Planning Pipeline**: Direct action inference from learned policy networks

### Strategy Selection

The function supports two action selection strategies:

| Strategy | Method | Description |
|----------|--------|-------------|
| `'sample'` | `policy.sample()` | Stochastic sampling for exploration |
| `'mode'` | `policy.mode()` | Deterministic mode for exploitation |

The output is formatted as a single-step plan with shape `(batch, 1, action_dims)` by expanding the action dimension [dreamer/control/planning.py:73]().

Sources: [dreamer/control/planning.py:63-74]()

## Integration with MPC System

Both planning algorithms integrate with the MPC Agent through a common interface that expects:

- **World Model Cell**: RSSM implementation for trajectory simulation
- **Objective Function**: Return calculation for action sequence evaluation  
- **Initial State**: Current latent state from world model
- **Action/Observation Shapes**: Environment-specific dimensionality

```mermaid
graph TB
    subgraph mpc["MPC Agent Context"]
        agent_state["Agent State"]
        world_model["World Model (RSSM)"]
        objective_func["Objective Function"]
    end
    
    subgraph planning["Planning Module"]
        planner_choice{{"Planning Algorithm"}}
        cem_path["CEM Planning"]
        policy_path["Policy Planning"]
    end
    
    subgraph execution["Action Execution"]
        action_seq["Action Sequence"]
        first_action["Extract First Action"]
        env_action["Execute in Environment"]
    end
    
    agent_state --> planner_choice
    world_model --> planner_choice
    objective_func --> planner_choice
    
    planner_choice -->|"Exploration/Complex"| cem_path
    planner_choice -->|"Exploitation/Fast"| policy_path
    
    cem_path --> action_seq
    policy_path --> action_seq
    action_seq --> first_action
    first_action --> env_action
```

**MPC Integration Architecture**: Planning algorithms operate within the MPC control loop

The planning algorithms operate in the learned latent space, enabling efficient trajectory optimization without requiring actual environment interactions during planning.

Sources: [dreamer/control/planning.py:24-75]()

---

# Page: Environment Management

# Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/control/batch_env.py](dreamer/control/batch_env.py)
- [dreamer/control/dummy_env.py](dreamer/control/dummy_env.py)
- [dreamer/control/wrappers.py](dreamer/control/wrappers.py)

</details>



This document covers the environment management subsystem within Dreamer's control system, which provides efficient data collection through batched environment execution, preprocessing wrappers, and testing utilities. This includes parallel environment coordination, observation/action space transformations, and environment adapters for different domains.

For information about agent control and planning algorithms that use these environments, see [MPC Agent](#4.1) and [Planning Algorithms](#4.2). For details about the simulation loops that orchestrate environment interaction, see [Simulation and Data Collection](#4.4).

## Batched Environment System

The core of Dreamer's environment management is the batched environment system that enables parallel execution of multiple environment instances for efficient data collection.

### Architecture Overview

```mermaid
graph TB
    subgraph "TensorFlow Integration Layer"
        TFBatchEnv["TFBatchEnv"]
    end
    
    subgraph "Python Batch Layer"
        PyBatchEnv["PyBatchEnv"]
    end
    
    subgraph "Individual Environments"
        Env1["env[0]"]
        Env2["env[1]"]
        EnvN["env[n-1]"]
    end
    
    subgraph "Execution Strategies"
        Blocking["blocking=True<br/>Sequential"]
        NonBlocking["blocking=False<br/>Async"]
    end
    
    TFBatchEnv --> PyBatchEnv
    PyBatchEnv --> Env1
    PyBatchEnv --> Env2
    PyBatchEnv --> EnvN
    
    PyBatchEnv --> Blocking
    PyBatchEnv --> NonBlocking
    
    TFBatchEnv -.->|"tf.py_func"| PyBatchEnv
```

**Batched Environment Architecture**: The system provides TensorFlow integration over a Python batch layer that coordinates multiple environment instances with configurable execution strategies.

Sources: [dreamer/control/batch_env.py:24-149]()

### TensorFlow Batch Environment

The `TFBatchEnv` class provides TensorFlow integration for batched environments through `tf.py_func` operations.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `TFBatchEnv` | TensorFlow wrapper for batch execution | `step()`, `reset()` |
| Shape/Type Parsing | Converts gym spaces to TensorFlow types | `_parse_dtype()`, `_parse_shape()` |
| Output Processing | Sets tensor shapes for TensorFlow | `_process_output()` |

The class handles data type conversion between gym spaces and TensorFlow tensors:
- `gym.spaces.Discrete` → `tf.int32`
- `gym.spaces.Box` with `uint8` → `tf.uint8`  
- `gym.spaces.Box` with other types → `tf.float32`

Sources: [dreamer/control/batch_env.py:24-76]()

### Python Batch Environment

The `PyBatchEnv` class manages the actual batched execution of multiple environment instances.

```mermaid
graph LR
    subgraph "Validation"
        CheckSpaces["Check observation_space<br/>and action_space consistency"]
    end
    
    subgraph "Execution Modes"
        Sequential["Blocking Mode<br/>env.step(action)"]
        Async["Non-blocking Mode<br/>env.step(action, blocking=False)"]
    end
    
    subgraph "Output Processing"
        Collect["Collect transitions<br/>from all environments"]
        Stack["Stack outputs<br/>np.stack(value)"]
        Format["Format as dict or tuple<br/>based on flatten flag"]
    end
    
    CheckSpaces --> Sequential
    CheckSpaces --> Async
    Sequential --> Collect
    Async --> Collect
    Collect --> Stack
    Stack --> Format
```

**PyBatchEnv Execution Flow**: The system validates environment consistency, executes steps in batch (either sequentially or asynchronously), and processes outputs into standardized formats.

Key features:
- **Consistency Validation**: Ensures all environments have identical observation and action spaces
- **Flexible Output**: Returns either dictionaries or tuples based on `flatten` parameter
- **Action Validation**: Checks that actions are valid for each environment's action space

Sources: [dreamer/control/batch_env.py:78-149]()

## Environment Wrappers

The environment wrapper system provides extensive preprocessing and adaptation capabilities for different types of environments and domains.

### Wrapper Hierarchy

```mermaid
graph TB
    subgraph "Observation Processing"
        ObservationDict["ObservationDict<br/>Wraps single obs in dict"]
        ConcatObservation["ConcatObservation<br/>Concatenates dict keys"]
        SelectObservations["SelectObservations<br/>Filters observation keys"]
        PixelObservations["PixelObservations<br/>Adds rendered images"]
        ProcessObservation["ProcessObservation<br/>Applies custom function"]
    end
    
    subgraph "Action Processing"
        ActionRepeat["ActionRepeat<br/>Repeats actions N times"]
        NormalizeActions["NormalizeActions<br/>Maps to [-1,1] range"]
        OneHotAction["OneHotAction<br/>Converts discrete to one-hot"]
        PadActions["PadActions<br/>Pads action vectors"]
    end
    
    subgraph "Episode Control"
        MaximumDuration["MaximumDuration<br/>Enforces episode limits"]
        MinimumDuration["MinimumDuration<br/>Prevents early termination"]
    end
    
    subgraph "Data Collection"
        CollectDataset["CollectDataset<br/>Records episodes to disk"]
        ConvertTo32Bit["ConvertTo32Bit<br/>Ensures 32-bit precision"]
    end
    
    subgraph "Async Execution"
        Async["Async<br/>Process/thread isolation"]
    end
```

**Environment Wrapper Categories**: Wrappers are organized into functional categories for observation processing, action transformation, episode control, data collection, and asynchronous execution.

Sources: [dreamer/control/wrappers.py:37-957]()

### Key Wrapper Classes

| Wrapper | Purpose | Key Parameters |
|---------|---------|---------------|
| `ObservationDict` | Wraps scalar observations in dictionary | `key='observ'` |
| `PixelObservations` | Adds rendered pixel observations | `size=(64,64)`, `key='image'` |
| `ActionRepeat` | Repeats actions for temporal consistency | `amount` |
| `NormalizeActions` | Normalizes continuous actions to [-1,1] | None |
| `CollectDataset` | Records episodes with metadata | `outdir` |
| `Async` | Enables non-blocking environment execution | `strategy='thread'/'process'` |

### Domain-Specific Adapters

The system includes specialized adapters for different RL environments:

```mermaid
graph TB
    subgraph "DeepMind Suite"
        DMControl["DeepMindControl<br/>dm_control.suite adapter"]
        DMConfig["Config: render_size, camera_id"]
        DMSpaces["Converts dm_control specs<br/>to gym.spaces"]
    end
    
    subgraph "DeepMind Lab"
        DMLabyrinth["DeepMindLabyrinth<br/>deepmind_lab adapter"]
        ActionSets["ACTION_SET_DEFAULT<br/>ACTION_SET_MEDIUM<br/>ACTION_SET_SMALL"]
        LabConfig["Config: level, render_size<br/>action_repeat, seed"]
    end
    
    subgraph "Atari"
        AtariWrapper["Atari<br/>Atari 2600 games"]
        AtariPreprocess["Preprocessing: frame stacking<br/>grayscale, resizing"]
        AtariConfig["Config: action_repeat, size<br/>life_done, sticky_actions"]
    end
    
    DMControl --> DMConfig
    DMControl --> DMSpaces
    DMLabyrinth --> ActionSets
    DMLabyrinth --> LabConfig
    AtariWrapper --> AtariPreprocess
    AtariWrapper --> AtariConfig
```

**Domain Adapters**: Specialized wrappers handle the unique requirements of different RL domains, converting their native interfaces to standardized gym-compatible APIs.

Sources: [dreamer/control/wrappers.py:271-528]()

## Testing Environment

The `DummyEnv` class provides a lightweight testing environment for development and debugging.

### DummyEnv Specification

```mermaid
graph LR
    subgraph "Observation Space"
        ImageSpace["gym.spaces.Box<br/>shape: (64, 64, 3)<br/>dtype: float32<br/>range: [0, 1]"]
    end
    
    subgraph "Action Space"
        ActionSpace["gym.spaces.Box<br/>shape: (5,)<br/>dtype: float32<br/>range: [-1, 1]"]
    end
    
    subgraph "Episode Dynamics"
        RandomObs["Random observations<br/>observation_space.sample()"]
        RandomReward["Random rewards<br/>uniform(0, 1)"]
        FixedLength["Episode length: 1000 steps"]
    end
    
    ImageSpace --> RandomObs
    ActionSpace --> RandomReward
    RandomObs --> FixedLength
    RandomReward --> FixedLength
```

**DummyEnv Structure**: A simple environment that generates random observations and rewards with fixed episode length, useful for testing system components without complex environment dependencies.

Key characteristics:
- **Deterministic Seeding**: Uses `np.random.RandomState(seed=0)` for reproducible behavior
- **Standard Image Format**: 64x64 RGB images matching common vision tasks
- **Continuous Actions**: 5-dimensional continuous action space
- **Fixed Episodes**: Exactly 1000 steps per episode

Sources: [dreamer/control/dummy_env.py:23-54]()

## Asynchronous Environment Support

The `Async` wrapper enables non-blocking environment execution through process or thread isolation.

### Async Communication Protocol

```mermaid
graph TB
    subgraph "Main Process"
        MainConn["Main Connection<br/>mp.Pipe()"]
        MainSend["Send Commands"]
        MainReceive["Receive Results"]
    end
    
    subgraph "Worker Process/Thread"
        WorkerConn["Worker Connection"]
        WorkerEnv["Environment Instance"]
        WorkerLoop["Message Loop"]
    end
    
    subgraph "Message Types"
        ACCESS["_ACCESS: 1<br/>Get attribute"]
        CALL["_CALL: 2<br/>Call method"]
        RESULT["_RESULT: 3<br/>Return value"]
        EXCEPTION["_EXCEPTION: 4<br/>Error occurred"]
        CLOSE["_CLOSE: 5<br/>Shutdown worker"]
    end
    
    MainConn --> WorkerConn
    MainSend --> ACCESS
    MainSend --> CALL
    MainSend --> CLOSE
    
    WorkerConn --> WorkerEnv
    WorkerLoop --> RESULT
    WorkerLoop --> EXCEPTION
    
    MainReceive --> RESULT
    MainReceive --> EXCEPTION
```

**Async Message Protocol**: The async wrapper uses a pipe-based communication protocol with defined message types for method calls, attribute access, and error handling between main and worker processes.

The async wrapper supports both blocking and non-blocking operations:
- **Blocking**: `env.step(action, blocking=True)` waits for completion
- **Non-blocking**: `env.step(action, blocking=False)` returns a promise function

Sources: [dreamer/control/wrappers.py:840-957]()

### Usage Patterns

| Pattern | Implementation | Use Case |
|---------|---------------|----------|
| Parallel Data Collection | Multiple `Async` environments in batch | High-throughput training |
| Non-blocking Steps | `promise = env.step(action, blocking=False)` | Overlapped computation |
| Process Isolation | `strategy='process'` | Environment safety |
| Thread Isolation | `strategy='thread'` | Lightweight parallelism |

The async system automatically handles cleanup through `atexit.register(self.close)` and provides robust error propagation from worker to main process.

Sources: [dreamer/control/wrappers.py:849-957]()

---

# Page: Simulation and Data Collection

# Simulation and Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/control/random_episodes.py](dreamer/control/random_episodes.py)
- [dreamer/control/simulate.py](dreamer/control/simulate.py)

</details>



This document covers the simulation and data collection components of the Dreamer control system. These components handle the fundamental agent-environment interaction loop, including random data collection for bootstrapping and structured simulation for training and evaluation.

For information about the MPC agent implementation that uses these simulation components, see [MPC Agent](#4.1). For details about environment management and batching infrastructure, see [Environment Management](#4.3).

## Overview

The simulation and data collection system provides two primary functions:

1. **Random Episode Collection**: Generating initial training data using random policies
2. **Agent Simulation**: Running trained agents in environments for data collection and evaluation

These components form the foundation for all agent-environment interactions in Dreamer, from initial data gathering to policy evaluation.

```mermaid
graph TB
    subgraph "Data Collection Pipeline"
        RandomPolicy[random_episodes] --> CollectDataset["wrappers.CollectDataset"]
        Agent[MPCAgent] --> Simulate[simulate]
        Simulate --> BatchEnv["batch_env.TFBatchEnv"]
    end
    
    subgraph "Environment Management"
        EnvCtor["env_ctor"] --> CreateEnv[create_env]
        CreateEnv --> IsolateEnvs["isolate_envs strategy"]
        IsolateEnvs --> EnvWrapper["Async wrapper"]
    end
    
    subgraph "Simulation Loop"
        SimLoop[TensorFlow while_loop] --> ResetMask["reset logic"]
        ResetMask --> AgentStep["agent.step()"]
        AgentStep --> EnvStep["env.step()"]
        EnvStep --> TensorArrays["data collection"]
    end
    
    RandomPolicy --> EnvCtor
    Agent --> EnvCtor
    CreateEnv --> BatchEnv
    BatchEnv --> SimLoop
    CollectDataset --> TensorArrays
```

**Simulation and Data Collection Architecture**

Sources: [dreamer/control/random_episodes.py:22-46](), [dreamer/control/simulate.py:48-136]()

## Random Episode Collection

The `random_episodes` function provides a simple mechanism for collecting initial training data using random actions. This is essential for bootstrapping the world model before meaningful policy learning can occur.

### Function Interface

The random episode collection is implemented in a single function that handles environment creation, data collection, and episode management:

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_ctor` | Callable | Environment constructor function |
| `num_episodes` | int | Number of episodes to collect |
| `num_steps` | int | Number of steps to collect |
| `outdir` | str | Output directory for data storage |
| `isolate_envs` | str | Environment isolation strategy |

### Collection Process

```mermaid
flowchart TD
    Start[random_episodes] --> CreateEnv["control.create_env()"]
    CreateEnv --> WrapEnv["wrappers.CollectDataset"]
    WrapEnv --> CheckCondition{"num_episodes > 0 or\nnum_steps > 0"}
    
    CheckCondition -->|Yes| ResetEnv["env.reset()"]
    ResetEnv --> RandomAction["env.action_space.sample()"]
    RandomAction --> StepEnv["env.step(action)"]
    StepEnv --> CheckDone{"done?"}
    
    CheckDone -->|No| RandomAction
    CheckDone -->|Yes| GetEpisode["env._get_episode()"]
    GetEpisode --> UpdateCounters["num_episodes -= 1\nnum_steps -= len(episode)"]
    UpdateCounters --> CheckCondition
    
    CheckCondition -->|No| CloseEnv["env.close()"]
    CloseEnv --> ReturnEpisodes["return episodes"]
```

**Random Episode Collection Flow**

Sources: [dreamer/control/random_episodes.py:22-46]()

The random policy implementation is straightforward, using the environment's action space sampling:

```python
policy = lambda env, obs: env.action_space.sample()
```

This approach ensures uniform exploration across the action space, providing diverse initial experiences for world model learning.

Sources: [dreamer/control/random_episodes.py:32]()

## Main Simulation Loop

The `simulate` function implements the core agent-environment interaction loop used for training and evaluation. It supports batched environments and complex episode management with TensorFlow operations.

### Simulation Parameters

The simulation function accepts flexible termination conditions:

- **Episode-based**: Terminate after a specified number of episodes
- **Step-based**: Terminate after a specified number of steps  
- **Combined**: Terminate when either condition is met

```mermaid
graph LR
    SimulateCall[simulate] --> PredFunction["pred(step, episode)"]
    PredFunction --> EpisodeCheck["tf.less(episode, episodes)"]
    PredFunction --> StepCheck["tf.less(step, steps)"]
    EpisodeCheck --> LogicalOr["tf.logical_or"]
    StepCheck --> LogicalOr
    LogicalOr --> ContinueCondition["continue simulation"]
```

**Simulation Termination Logic**

Sources: [dreamer/control/simulate.py:50-55]()

### Episode Reset Management

The simulation loop includes sophisticated reset logic to handle multiple environments simultaneously:

```mermaid
graph TB
    ResetCheck{"reset needed?"} --> ResetMask["tf.where(mask)"]
    ResetMask --> AgentReset["agent.reset(indices)"]
    ResetMask --> EnvReset["env.reset(indices)"]
    
    AgentReset --> ScatterUpdate["tf.scatter_nd update"]
    EnvReset --> ScatterUpdate
    ScatterUpdate --> ZeroScores["reset scores/lengths"]
    ZeroScores --> ControlDependency["tf.control_dependencies"]
```

**Episode Reset Management**

The reset mechanism handles partial resets where only some environments in the batch need to be reset, using TensorFlow's scatter operations to update the appropriate indices.

Sources: [dreamer/control/simulate.py:57-76]()

### Data Collection and Storage

The simulation loop uses TensorFlow `TensorArray` objects to efficiently collect trajectory data:

| Array | Purpose | Content |
|-------|---------|---------|
| `ta_out` | Transition data | Observations, actions, rewards, done flags |
| `ta_sco` | Episode scores | Final episode returns |
| `ta_len` | Episode lengths | Number of steps per episode |

The collected data is restructured for downstream processing, with transitions organized by environment and time step.

Sources: [dreamer/control/simulate.py:115-135]()

## Environment Creation and Management

The simulation system provides flexible environment creation with different isolation strategies to handle various computational requirements.

### Environment Isolation Strategies

```mermaid
graph TD
    CreateEnv[create_env] --> IsolationCheck{"isolate_envs"}
    
    IsolationCheck -->|"none"| DirectCreate["env_ctor()"]
    IsolationCheck -->|"thread"| ThreadWrap["wrappers.Async('thread')"]
    IsolationCheck -->|"process"| ProcessWrap["wrappers.Async('process')"]
    
    DirectCreate --> Blocking["blocking = True"]
    ThreadWrap --> NonBlocking["blocking = False"]
    ProcessWrap --> NonBlocking
    
    Blocking --> Return["return env, blocking"]
    NonBlocking --> Return
```

**Environment Isolation Strategies**

Sources: [dreamer/control/simulate.py:33-45]()

### Batch Environment Creation

The `create_batch_env` function coordinates multiple environment instances for parallel data collection:

```python
envs, blockings = zip(*[
    create_env(env_ctor, isolate_envs)
    for _ in range(num_envs)])
```

All environments in a batch must use the same blocking strategy, which is enforced through assertion checks.

Sources: [dreamer/control/simulate.py:25-30]()

## Integration with Control System

The simulation and data collection components integrate with the broader control system through well-defined interfaces:

```mermaid
graph TB
    subgraph "Data Collection Layer"
        RandomEpisodes[random_episodes] 
        Simulate[simulate]
    end
    
    subgraph "Agent Layer"
        MPCAgent[MPCAgent] --> Simulate
        RandomPolicy["random policy"] --> RandomEpisodes
    end
    
    subgraph "Environment Layer"
        BatchEnv[TFBatchEnv] --> Simulate
        CollectDataset[CollectDataset] --> RandomEpisodes
    end
    
    subgraph "Training Pipeline"
        DataCollection["data collection"] --> WorldModel["world model training"]
        Simulate --> DataCollection
        RandomEpisodes --> DataCollection
    end
```

**Integration with Control System Components**

The random episode collection provides initial data for world model training, while the main simulation loop enables ongoing data collection and policy evaluation throughout the training process.

Sources: [dreamer/control/random_episodes.py:22-46](), [dreamer/control/simulate.py:48-136]()

---

# Page: Temporal Difference Learning

# Temporal Difference Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/control/temporal_difference.py](dreamer/control/temporal_difference.py)

</details>



## Purpose and Scope

This document covers the temporal difference (TD) learning utilities implemented in the Dreamer system. These functions provide different methods for calculating returns from reward sequences, which are fundamental components used by value estimation and planning algorithms throughout the system.

The temporal difference module specifically implements return calculation methods that bridge immediate rewards with long-term value estimates. For information about how these returns are used in planning, see [Planning Algorithms](#4.2). For details on the value models that consume these returns, see [Core Architecture](#3).

## Overview

The temporal difference learning module provides three core return calculation methods, each serving different purposes in the Dreamer architecture:

```mermaid
graph TB
    subgraph "Return Calculation Methods"
        DR["discounted_return()"]
        LR["lambda_return()"]
        FSR["fixed_step_return()"]
    end
    
    subgraph "Input Components"
        REW["Reward Sequences"]
        VAL["Value Estimates"]
        PCONT["Continuation Probabilities"]
        BOOT["Bootstrap Values"]
    end
    
    subgraph "Usage Context"
        PLAN["Planning Algorithms"]
        VALUE["Value Learning"]
        CRITIC["Critic Updates"]
    end
    
    REW --> DR
    REW --> LR
    REW --> FSR
    
    VAL --> LR
    VAL --> FSR
    
    PCONT --> DR
    PCONT --> LR
    
    BOOT --> DR
    BOOT --> LR
    
    DR --> PLAN
    LR --> VALUE
    FSR --> CRITIC
```

**Sources:** [dreamer/control/temporal_difference.py:1-95]()

## Discounted Return Calculation

The `discounted_return` function implements the fundamental discounted return calculation used in reinforcement learning. This method computes the cumulative discounted reward starting from each time step.

### Implementation Details

| Parameter | Type | Purpose |
|-----------|------|---------|
| `reward` | Tensor | Reward sequence over time |
| `pcont` | Tensor/float | Continuation probabilities (discount factors) |
| `bootstrap` | Tensor | Terminal value estimate |
| `axis` | int | Time dimension for aggregation |
| `stop_gradient` | bool | Whether to stop gradients |

The function uses `tf.scan` with reverse iteration to efficiently compute returns backward through time:

```mermaid
graph LR
    subgraph "Discounted Return Computation"
        T3["Time t+3<br/>r₃ + γ·0"]
        T2["Time t+2<br/>r₂ + γ·R₃"]
        T1["Time t+1<br/>r₁ + γ·R₂"]
        T0["Time t<br/>r₀ + γ·R₁"]
    end
    
    T3 --> T2
    T2 --> T1
    T1 --> T0
    
    T3 -.->|"Bootstrap: 0"| T3
```

The core computation at [dreamer/control/temporal_difference.py:36-41]() uses a lambda function that accumulates rewards with discounting: `lambda agg, cur: cur[0] + cur[1] * agg`.

**Sources:** [dreamer/control/temporal_difference.py:22-45]()

## Lambda Return Calculation

The `lambda_return` function implements TD(λ) returns, which interpolate between one-step TD updates and Monte Carlo returns. This provides a balance between bias and variance in value estimation.

### Mathematical Foundation

Lambda returns combine immediate rewards with bootstrapped value estimates:

```mermaid
graph TB
    subgraph "Lambda Return Components"
        IMM["Immediate Reward<br/>r_t"]
        BOOT_VAL["Bootstrap Value<br/>γ·V(s_{t+1})"]
        LAMBDA["Lambda Parameter<br/>λ ∈ [0,1]"]
    end
    
    subgraph "Return Types"
        MC["λ=1: Monte Carlo<br/>(High Variance, Low Bias)"]
        TD["λ=0: TD(0)<br/>(Low Variance, High Bias)"]
        MIXED["0<λ<1: Mixed<br/>(Balanced)"]
    end
    
    IMM --> MC
    IMM --> TD
    IMM --> MIXED
    
    BOOT_VAL --> TD
    BOOT_VAL --> MIXED
    
    LAMBDA --> MIXED
```

The implementation at [dreamer/control/temporal_difference.py:64-66]() computes inputs as `reward + pcont * next_values * (1 - lambda_)`, then applies exponential weighting with lambda.

**Sources:** [dreamer/control/temporal_difference.py:48-74]()

## Fixed Step Return Calculation

The `fixed_step_return` function implements n-step returns, which look ahead a fixed number of steps before bootstrapping with value estimates. This method is commonly used in planning algorithms.

### Implementation Strategy

The function uses `tf.while_loop` to accumulate rewards over exactly `steps` time steps:

```mermaid
graph LR
    subgraph "Fixed N-Step Return"
        ST["Current State<br/>s_t"]
        R1["r_t"]
        R2["r_{t+1}"]
        RN["r_{t+n-1}"]
        VN["γⁿ·V(s_{t+n})"]
    end
    
    ST --> R1
    R1 --> R2
    R2 --> RN
    RN --> VN
    
    VN -.->|"Bootstrap"| ST
```

The while loop at [dreamer/control/temporal_difference.py:84-88]() iteratively builds the return by adding discounted rewards: `reward[steps - i: length - i] + discount * p`.

**Sources:** [dreamer/control/temporal_difference.py:77-94]()

## Gradient Control and Optimization

All three functions include sophisticated gradient control mechanisms:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| `stop_gradient` | Controls backpropagation | `tf.stop_gradient()` wrapper |
| `back_prop` parameter | Selective gradient flow | `tf.scan` configuration |
| Dimension handling | Efficient computation | Transpose operations |

The dimension manipulation pattern at [dreamer/control/temporal_difference.py:29-31]() brings the time axis to the front for efficient scan operations, then transposes back to original format.

```mermaid
graph TB
    subgraph "Gradient Flow Control"
        INPUT["Input Tensors<br/>[batch, time, ...]"]
        TRANSPOSE1["Transpose<br/>[time, batch, ...]"]
        SCAN["tf.scan Operation<br/>Reverse Iteration"]
        TRANSPOSE2["Transpose Back<br/>[batch, time, ...]"]
        GRADIENT["Optional Gradient Stop"]
    end
    
    INPUT --> TRANSPOSE1
    TRANSPOSE1 --> SCAN
    SCAN --> TRANSPOSE2
    TRANSPOSE2 --> GRADIENT
```

**Sources:** [dreamer/control/temporal_difference.py:29-45]()

## Integration with Dreamer System

These temporal difference utilities serve as building blocks for higher-level components in the Dreamer architecture:

- **Planning algorithms** use returns for trajectory evaluation
- **Value learning** uses lambda returns for critic updates  
- **Model predictive control** uses fixed-step returns for finite horizon planning

The functions are designed to work with batched environments and variable-length sequences, supporting the efficient parallel computation required by the Dreamer system.

**Sources:** [dreamer/control/temporal_difference.py:1-95]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/models/__init__.py](dreamer/models/__init__.py)

</details>



This page documents the core model components in the Dreamer system, specifically the base RNN cell interface and RSSM (Recurrent State-Space Model) implementation. These models form the foundation of Dreamer's world model, which learns compact latent representations of environment dynamics.

For neural network architectures that build upon these models, see [Neural Networks](#6). For the control algorithms that use these models, see [Control System](#4).

## Purpose and Architecture

The `dreamer.models` package provides the fundamental building blocks for Dreamer's world model. The world model is responsible for learning a compressed representation of environment dynamics in latent space, enabling efficient planning and imagination-based learning.

The models package consists of two primary components:

| Component | Purpose | Key Functionality |
|-----------|---------|------------------|
| `Base` | Abstract interface for RNN cells | Prior/posterior state management, standardized cell interface |
| `RSSM` | Core world model implementation | Stochastic state transitions, belief state tracking, latent dynamics |

## Package Structure

The models package follows a simple two-component architecture:

```mermaid
graph TB
    subgraph "dreamer.models"
        INIT["__init__.py<br/>Package Entry Point"]
        BASE["base.py<br/>Base RNN Cell Interface"]
        RSSM_FILE["rssm.py<br/>RSSM Implementation"]
    end
    
    subgraph "Exported Classes"
        BASE_CLASS["Base"]
        RSSM_CLASS["RSSM"]
    end
    
    INIT --> BASE_CLASS
    INIT --> RSSM_CLASS
    BASE --> BASE_CLASS
    RSSM_FILE --> RSSM_CLASS
    BASE_CLASS --> RSSM_CLASS
```

**Sources:** [dreamer/models/__init__.py:19-20]()

## Base RNN Cell Interface

The `Base` class provides an abstract interface for recurrent neural network cells used throughout the Dreamer system. This interface standardizes how models handle temporal sequences and state management.

### Key Responsibilities

The `Base` interface defines the contract for:

- **State Management**: Handling both prior and posterior state representations
- **Temporal Processing**: Processing sequences of observations and actions
- **Interface Standardization**: Providing consistent API across different model implementations

### Integration with Dreamer Architecture

```mermaid
graph LR
    subgraph "Base Interface Responsibilities"
        STATE["State Management<br/>Prior/Posterior States"]
        TEMPORAL["Temporal Processing<br/>Sequence Handling"]
        API["Standardized API<br/>Consistent Interface"]
    end
    
    subgraph "Concrete Implementations"
        RSSM_IMPL["RSSM Implementation"]
        OTHER["Other RNN Cells"]
    end
    
    STATE --> RSSM_IMPL
    TEMPORAL --> RSSM_IMPL
    API --> RSSM_IMPL
    API --> OTHER
```

**Sources:** [dreamer/models/__init__.py:19](), [dreamer/models/base.py]()

## RSSM (Recurrent State-Space Model)

The `RSSM` class implements the core world model that learns environment dynamics in latent space. This is the central component that enables Dreamer's imagination-based learning approach.

### Architecture and Functionality

The RSSM maintains both deterministic and stochastic representations of environment state:

```mermaid
graph TB
    subgraph "RSSM Components"
        BELIEF["Belief State<br/>Deterministic RNN Hidden State"]
        POSTERIOR["Posterior State<br/>Stochastic Latent State"]
        PRIOR["Prior State<br/>Predicted Latent State"]
    end
    
    subgraph "Input Processing"
        OBS["Observations<br/>Encoded Images/States"]
        ACTIONS["Actions<br/>Agent Actions"]
        REWARDS["Rewards<br/>Environment Rewards"]
    end
    
    subgraph "State Transitions"
        TRANSITION["State Transition Function"]
        OBSERVATION_MODEL["Observation Model"]
        REWARD_MODEL["Reward Model"]
    end
    
    OBS --> POSTERIOR
    ACTIONS --> BELIEF
    BELIEF --> PRIOR
    BELIEF --> TRANSITION
    POSTERIOR --> OBSERVATION_MODEL
    POSTERIOR --> REWARD_MODEL
    PRIOR --> OBSERVATION_MODEL
    PRIOR --> REWARD_MODEL
```

### State Representation

The RSSM maintains a dual representation of environment state:

| State Type | Description | Usage |
|------------|-------------|-------|
| **Belief State** | Deterministic RNN hidden state | Maintains temporal context and history |
| **Posterior State** | Stochastic latent state (conditioned on observations) | Represents current environment state |
| **Prior State** | Stochastic latent state (predicted without observations) | Used for imagination and planning |

### Integration with Learning Process

```mermaid
graph TB
    subgraph "Training Phase"
        REAL_OBS["Real Observations"]
        ENCODED["Encoded States"]
        POSTERIOR_TRAIN["Posterior States<br/>Conditioned on Real Data"]
        PRIOR_TRAIN["Prior States<br/>Predicted from Belief"]
    end
    
    subgraph "Imagination Phase"
        IMAGINED["Imagined Trajectories"]
        PRIOR_IMAGINE["Prior States<br/>Rollout in Latent Space"]
        VALUE_LEARNING["Value Model Learning"]
        ACTION_LEARNING["Action Model Learning"]
    end
    
    REAL_OBS --> ENCODED
    ENCODED --> POSTERIOR_TRAIN
    POSTERIOR_TRAIN --> PRIOR_TRAIN
    PRIOR_TRAIN --> IMAGINED
    IMAGINED --> PRIOR_IMAGINE
    PRIOR_IMAGINE --> VALUE_LEARNING
    PRIOR_IMAGINE --> ACTION_LEARNING
```

**Sources:** [dreamer/models/__init__.py:20](), [dreamer/models/rssm.py]()

## Model Integration in Dreamer System

The models package integrates with the broader Dreamer architecture through several key interfaces:

### Connection to Neural Networks

```mermaid
graph LR
    subgraph "dreamer.models"
        BASE_M["Base"]
        RSSM_M["RSSM"]
    end
    
    subgraph "dreamer.networks"
        ENCODER["Convolutional Encoder"]
        DECODER["Convolutional Decoder"]
        FEEDFORWARD["Feed-Forward Networks"]
    end
    
    subgraph "Learned Components"
        WORLD_MODEL["World Model"]
        VALUE_MODEL["Value Model"]
        ACTION_MODEL["Action Model"]
    end
    
    ENCODER --> RSSM_M
    RSSM_M --> DECODER
    RSSM_M --> FEEDFORWARD
    RSSM_M --> WORLD_MODEL
    WORLD_MODEL --> VALUE_MODEL
    WORLD_MODEL --> ACTION_MODEL
```

### Usage in Control System

The models are utilized by the control system for planning and decision-making:

| Control Component | Model Usage | Purpose |
|-------------------|-------------|---------|
| **MPCAgent** | RSSM state predictions | Model predictive control planning |
| **Planner** | RSSM imagination rollouts | Trajectory optimization |
| **Simulation** | RSSM world model | Environment dynamics simulation |

**Sources:** [dreamer/models/__init__.py:19-20]()

## Code Entity Mapping

The following table maps natural language concepts to specific code entities:

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Base RNN Interface | `Base` class | `dreamer.models.Base` |
| World Model Implementation | `RSSM` class | `dreamer.models.RSSM` |
| Package Entry Point | `__init__.py` imports | `dreamer.models.__init__` |
| State Management | `Base` methods | Abstract methods in `Base` |
| Latent Dynamics | `RSSM` methods | Implementation in `RSSM` |

**Sources:** [dreamer/models/__init__.py:19-20]()

---

# Page: Base Model

# Base Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/models/base.py](dreamer/models/base.py)

</details>



This document covers the abstract base class for RNN cells in the Dreamer system, which provides the foundation for implementing recurrent state-space models. The `Base` class defines the interface and common functionality for models that maintain both prior and posterior state distributions, enabling variational inference in sequential models.

For the concrete implementation of this base class, see [RSSM (Recurrent State-Space Model)](#5.2). For neural network architectures that work with these models, see [Neural Networks](#6).

## Overview

The `Base` class in [dreamer/models/base.py]() serves as an abstract base class that extends TensorFlow's `tf.nn.rnn_cell.RNNCell`. It establishes the interface for recurrent models that maintain separate prior and posterior state distributions, which is fundamental to the Dreamer architecture's ability to perform variational inference over latent states.

**Class Hierarchy and Core Design**

```mermaid
graph TB
    RNNCell["tf.nn.rnn_cell.RNNCell<br/>TensorFlow Base Class"]
    Base["Base<br/>dreamer.models.base.Base"]
    RSSM["RSSM<br/>Concrete Implementation"]
    
    RNNCell --> Base
    Base --> RSSM
    
    Base --> TransitionTemplate["_transition_tpl<br/>Prior State Distribution"]
    Base --> PosteriorTemplate["_posterior_tpl<br/>Posterior State Distribution"]
```

Sources: [dreamer/models/base.py:25-32]()

## Constructor and Templates

The `Base` class is initialized with two template functions that define how to compute state distributions:

| Parameter | Purpose | Usage |
|-----------|---------|-------|
| `transition_tpl` | Computes prior state distribution based only on previous state and action | Used for imagination and planning |
| `posterior_tpl` | Computes posterior state distribution incorporating observations | Used during training with real data |
| `reuse` | TensorFlow variable reuse scope | Standard TF parameter handling |

The constructor stores these templates and initializes debugging flags: [dreamer/models/base.py:27-31]()

## Abstract Interface

The `Base` class defines several abstract methods that must be implemented by subclasses:

**Required Abstract Methods**

```mermaid
graph LR
    Base["Base Class"]
    
    Base --> StateSize["state_size<br/>Property<br/>Returns: state dimensions"]
    Base --> Features["features_from_state<br/>Method<br/>Extract features from state"]
    Base --> Dist["dist_from_state<br/>Method<br/>Convert state to distribution"]
    
    StateSize --> NotImpl1["NotImplementedError"]
    Features --> NotImpl2["NotImplementedError"] 
    Dist --> NotImpl3["NotImplementedError"]
```

Sources: [dreamer/models/base.py:34-58]()

## State Management

The `Base` class provides standard state management functionality:

**Zero State Initialization**
The `zero_state` method creates appropriately-sized zero tensors for the initial state: [dreamer/models/base.py:49-52](). It uses nested mapping to handle complex state structures.

**Output Size Definition**
The `output_size` property returns a tuple containing two copies of the state size, representing the prior and posterior states returned by the cell: [dreamer/models/base.py:46-47]().

**Properties for Training Integration**
```python
# Empty lists that can be extended by subclasses
updates  # Additional update operations
losses   # Loss terms to be added to training
```

Sources: [dreamer/models/base.py:38-43]()

## Core Computation: Prior vs Posterior

The central functionality of the `Base` class is implemented in the `call` method, which computes both prior and posterior state distributions:

**Input Processing and State Computation**

```mermaid
graph TD
    Input["call(inputs, prev_state)"]
    Parse["Parse inputs:<br/>obs, prev_action, use_obs"]
    
    Input --> Parse
    
    Parse --> ZeroObs["Create zero_obs<br/>tf.zeros_like(obs)"]
    Parse --> CheckObs["Check use_obs flag"]
    
    ZeroObs --> Prior["Compute Prior:<br/>transition_tpl(prev_state, prev_action, zero_obs)"]
    
    CheckObs --> ConditionalComp["tf.cond based on use_obs"]
    ConditionalComp --> PosteriorTrue["use_obs=True:<br/>posterior_tpl(prev_state, prev_action, obs)"]
    ConditionalComp --> PosteriorFalse["use_obs=False:<br/>Use prior as posterior"]
    
    Prior --> Return["Return: ((prior, posterior), posterior)"]
    PosteriorTrue --> Return
    PosteriorFalse --> Return
```

Sources: [dreamer/models/base.py:68-80]()

The key insight is the conditional computation: when `use_obs` is `True`, the model incorporates observations to compute a more informed posterior. When `False`, it relies purely on the transition model (prior), enabling imagination-based planning.

## Divergence Computation

The `Base` class provides a method for computing KL divergence between state distributions:

**KL Divergence Between States**
The `divergence_from_states` method: [dreamer/models/base.py:60-66]()
1. Converts both states to distributions using `dist_from_state`
2. Computes KL divergence using TensorFlow Probability
3. Applies optional masking for variable-length sequences

This is crucial for variational training where the model minimizes divergence between prior and posterior distributions.

## Integration Points

The `Base` class integrates with the broader Dreamer system through several key interfaces:

**TensorFlow RNN Cell Interface**
- Inherits from `tf.nn.rnn_cell.RNNCell` for seamless integration with TF's RNN infrastructure
- Implements required methods: `call`, `state_size`, `output_size`, `zero_state`

**Template Function Pattern**
- Accepts template functions for transition and posterior computation
- Enables flexible model architectures while maintaining consistent interface

**Debugging Support**
- Includes debugging assertions for the `use_obs` flag: [dreamer/models/base.py:70-73]()
- Helps ensure consistent usage across batch dimensions

Sources: [dreamer/models/base.py:1-81]()

---

# Page: RSSM (Recurrent State-Space Model)

# RSSM (Recurrent State-Space Model)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/models/rssm.py](dreamer/models/rssm.py)

</details>



## Purpose and Scope

The RSSM (Recurrent State-Space Model) is the core world model component in the Dreamer reinforcement learning system. It learns a compact latent representation of environment dynamics by combining deterministic recurrent states (beliefs) with stochastic latent states. This enables efficient planning and imagination in latent space rather than requiring direct environment interaction.

For information about the abstract base model interface, see [Base Model](#5.1). For details about the neural network architectures used within RSSM, see [Neural Networks](#6).

## Architecture Overview

The RSSM implements a hybrid model that combines the strengths of deterministic RNNs with stochastic latent variable models. It maintains both a deterministic belief state (via GRU) and a stochastic latent state (via multivariate normal distributions).

### RSSM Components

```mermaid
graph TB
    subgraph "RSSM State Representation"
        belief["belief: GRU hidden state<br/>(deterministic)"]
        rnn_state["rnn_state: GRU cell state<br/>(deterministic)"]
        mean["mean: stochastic state mean<br/>(stochastic component)"]
        stddev["stddev: stochastic state stddev<br/>(stochastic component)"]
        sample["sample: sampled stochastic state<br/>(stochastic component)"]
    end
    
    subgraph "Core Methods"
        transition["_transition()<br/>Prior prediction"]
        posterior["_posterior()<br/>Observation incorporation"]
    end
    
    subgraph "Neural Components"
        gru["tf.contrib.rnn.GRUBlockCell<br/>Belief state update"]
        dense_layers["tf.layers.dense<br/>State prediction networks"]
    end
    
    transition --> belief
    transition --> mean
    transition --> stddev
    transition --> sample
    
    posterior --> mean
    posterior --> stddev
    posterior --> sample
    
    gru --> belief
    gru --> rnn_state
    dense_layers --> mean
    dense_layers --> stddev
```

**Sources: [dreamer/models/rssm.py:26-121]()**

### State Space Design

The RSSM uses a factored state representation that separates deterministic and stochastic components:

| Component | Size | Purpose | Type |
|-----------|------|---------|------|
| `belief` | `belief_size` | Deterministic recurrent state | GRU hidden state |
| `rnn_state` | `belief_size` | RNN cell state | GRU cell state |
| `mean` | `state_size` | Stochastic state mean | Continuous |
| `stddev` | `state_size` | Stochastic state standard deviation | Continuous (positive) |
| `sample` | `state_size` | Sampled stochastic state | Continuous |

**Sources: [dreamer/models/rssm.py:45-53]()**

## Core State Operations

### Feature Extraction

The RSSM combines belief and stochastic sample into a unified feature representation:

```mermaid
graph LR
    belief["belief<br/>(belief_size)"] --> concat["tf.concat"]
    sample["sample<br/>(state_size)"] --> concat
    concat --> features["features<br/>(belief_size + state_size)"]
```

The `features_from_state` method concatenates the belief and sampled stochastic state to create a unified representation for downstream models.

**Sources: [dreamer/models/rssm.py:67-68]()**

### Distribution Management

The RSSM creates multivariate normal distributions from state components and supports KL divergence computation between states:

```mermaid
graph TB
    state_mean["state['mean']"] --> mvn["tfd.MultivariateNormalDiag"]
    state_stddev["state['stddev']"] --> mvn
    mvn --> dist["Distribution object"]
    
    lhs_dist["Left state distribution"] --> kl["tfd.kl_divergence"]
    rhs_dist["Right state distribution"] --> kl
    kl --> divergence["KL divergence"]
```

**Sources: [dreamer/models/rssm.py:59-76]()**

## Transition Model

The transition model predicts the next state given the previous state and action, representing the system's prior belief about dynamics:

```mermaid
graph TB
    prev_sample["prev_state['sample']"] --> concat1["tf.concat"]
    prev_action["prev_action"] --> concat1
    concat1 --> dense1["Dense layers<br/>(num_layers)"]
    
    dense1 --> gru["GRUBlockCell"]
    prev_rnn["prev_state['rnn_state']"] --> gru
    
    gru --> belief_out["belief"]
    gru --> rnn_state_out["rnn_state"]
    
    belief_out --> dense2["Dense layers<br/>(if future_rnn)"]
    dense1 --> dense2_alt["Dense layers<br/>(if not future_rnn)"]
    
    dense2 --> mean_layer["Dense → mean"]
    dense2 --> stddev_layer["Dense → stddev<br/>(softplus + min_stddev)"]
    
    mean_layer --> mean_out["mean"]
    stddev_layer --> stddev_out["stddev"]
    
    mean_out --> sample_out["MultivariateNormalDiag.sample()"]
    stddev_out --> sample_out
```

The transition process involves:
1. Concatenating previous stochastic state with action
2. Processing through dense layers
3. Updating belief state via GRU
4. Predicting new stochastic state parameters
5. Sampling from the predicted distribution

**Sources: [dreamer/models/rssm.py:78-100]()**

## Posterior Model

The posterior model incorporates observations to correct the prior prediction, representing the system's belief after seeing evidence:

```mermaid
graph TB
    prev_state["prev_state"] --> transition["_transition_tpl<br/>(prior prediction)"]
    prev_action["prev_action"] --> transition
    zero_obs["tf.zeros_like(obs)"] --> transition
    
    transition --> prior_belief["prior['belief']"]
    obs["observations"] --> concat["tf.concat"]
    prior_belief --> concat
    
    concat --> dense["Dense layers<br/>(num_layers)"]
    dense --> mean_layer["Dense → mean"]
    dense --> stddev_layer["Dense → stddev<br/>(softplus + min_stddev)"]
    
    mean_layer --> posterior_mean["posterior mean"]
    stddev_layer --> posterior_stddev["posterior stddev"]
    
    posterior_mean --> sample["MultivariateNormalDiag.sample()"]
    posterior_stddev --> sample
    
    sample --> output["Posterior state<br/>(mean, stddev, sample)"]
    prior_belief --> output
    transition --> prior_rnn["prior['rnn_state']"]
    prior_rnn --> output
```

The posterior computation:
1. First computes the prior prediction using transition model
2. Concatenates prior belief with actual observations
3. Processes through dense layers to predict corrected state parameters
4. Samples from the corrected distribution
5. Retains belief and RNN state from the prior

**Sources: [dreamer/models/rssm.py:102-120]()**

## Configuration Parameters

The RSSM supports several configuration options that affect its behavior:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `state_size` | int | Dimensionality of stochastic state | Required |
| `belief_size` | int | Dimensionality of deterministic belief | Required |
| `embed_size` | int | Hidden layer size in dense networks | Required |
| `future_rnn` | bool | Whether to use belief state for prediction | `True` |
| `mean_only` | bool | Whether to use deterministic (mean) predictions | `False` |
| `min_stddev` | float | Minimum standard deviation for numerical stability | `0.1` |
| `num_layers` | int | Number of dense layers in networks | `1` |

**Sources: [dreamer/models/rssm.py:28-40]()**

## Integration with Dreamer Architecture

The RSSM serves as the core world model component in the larger Dreamer system:

```mermaid
graph TB
    env_obs["Environment Observations"] --> encoder["Image Encoder<br/>(networks.conv)"]
    encoder --> embed["Embedded Observations"]
    
    embed --> rssm_posterior["RSSM._posterior()"]
    prev_action["Previous Actions"] --> rssm_posterior
    prev_state["Previous RSSM State"] --> rssm_posterior
    
    rssm_posterior --> curr_state["Current RSSM State"]
    curr_state --> features["features_from_state()"]
    
    features --> value_model["Value Model"]
    features --> action_model["Action Model"]
    features --> decoder["Image Decoder"]
    
    curr_state --> rssm_transition["RSSM._transition()<br/>(for imagination)"]
    predicted_action["Predicted Actions"] --> rssm_transition
    rssm_transition --> imagined_state["Imagined Future States"]
```

The RSSM enables Dreamer's key innovation of learning in latent space by providing:
- Compact state representation for efficient computation
- Stochastic dynamics for uncertainty modeling  
- Recurrent structure for temporal consistency
- Separate prior/posterior for model learning

**Sources: [dreamer/models/rssm.py:26-121]()**

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/networks/__init__.py](dreamer/networks/__init__.py)

</details>



This document covers the neural network architectures used throughout the Dreamer system. The `dreamer.networks` module provides three specialized network types for different data modalities and prediction tasks: feed-forward networks for basic multi-layer perceptron functionality, convolutional networks for visual observations, and proprioceptive networks for non-visual state information. These networks serve as the interface between Dreamer's core models and probability distributions.

For information about the underlying model components that use these networks, see [Models](#5). For details about the probability distributions that these networks output, see [Probability Distributions](#7).

## Network Architecture Overview

The Dreamer system employs specialized neural network architectures to handle different types of input data and generate appropriate output distributions. Each network type is designed for specific modalities within the reinforcement learning pipeline.

### Network Module Structure

```mermaid
graph TB
    subgraph "dreamer.networks"
        INIT["__init__.py<br/>Module Entry Point"]
        BASIC["basic.py<br/>feed_forward function"]
        CONV["conv.py<br/>Convolutional Networks"]
        PROPRIO["proprio.py<br/>Proprioceptive Networks"]
    end
    
    INIT --> BASIC
    INIT --> CONV
    INIT --> PROPRIO
    
    subgraph "Network Types"
        FF["Feed-Forward Networks<br/>Basic MLP Components"]
        CN["Convolutional Networks<br/>Image Encoder/Decoder"]
        PN["Proprioceptive Networks<br/>Non-visual State Processing"]
    end
    
    BASIC --> FF
    CONV --> CN
    PROPRIO --> PN
```

**Network Module Organization**

The networks module is organized into three specialized components, each handling different data types and architectural requirements within the Dreamer system.

Sources: [dreamer/networks/__init__.py:19-21]()

### Integration with Dreamer Components

```mermaid
graph LR
    subgraph "Input Sources"
        IMAGES["Visual Observations<br/>Environment Images"]
        STATE["State Information<br/>Non-visual Data"]
        LATENT["Latent Features<br/>From RSSM"]
    end
    
    subgraph "Network Layer"
        CONV_NET["conv<br/>Convolutional Networks"]
        PROPRIO_NET["proprio<br/>Proprioceptive Networks"] 
        FEED_NET["feed_forward<br/>Basic Networks"]
    end
    
    subgraph "Output Distributions"
        ONEHOT["OneHot Distribution<br/>Discrete Actions"]
        TANHNORMAL["TanhNormal Distribution<br/>Continuous Actions"]
        GAUSSIAN["Gaussian Distribution<br/>Predictions"]
    end
    
    IMAGES --> CONV_NET
    STATE --> PROPRIO_NET
    LATENT --> FEED_NET
    
    CONV_NET --> TANHNORMAL
    CONV_NET --> GAUSSIAN
    PROPRIO_NET --> ONEHOT
    PROPRIO_NET --> TANHNORMAL
    FEED_NET --> ONEHOT
    FEED_NET --> TANHNORMAL
    FEED_NET --> GAUSSIAN
```

**Network Integration in Dreamer Pipeline**

Neural networks serve as the transformation layer between raw inputs and probability distributions, with each network type optimized for specific data modalities and output requirements.

Sources: [dreamer/networks/__init__.py:19-21]()

## Network Types and Responsibilities

The three network types in the Dreamer system each serve distinct roles in processing different kinds of data and generating appropriate outputs for the reinforcement learning pipeline.

### Network Functionality Matrix

| Network Type | Input Modality | Primary Use Cases | Output Types |
|--------------|----------------|-------------------|--------------|
| `feed_forward` | Latent features, scalars | Basic transformations, policy/value heads | All distribution types |
| `conv` | Visual observations, images | Image encoding/decoding, visual processing | Continuous distributions, reconstructions |
| `proprio` | Non-visual state, vectors | State processing, sensor data | Discrete and continuous actions |

### Data Flow Through Network Types

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        INPUT["Raw Inputs<br/>Images, States, Features"]
        
        subgraph "Network Selection"
            ROUTE{"Data Type<br/>Routing"}
        end
        
        subgraph "Processing Layers"
            CONV_PROC["conv Networks<br/>Convolutional Processing"]
            PROPRIO_PROC["proprio Networks<br/>Vector Processing"]
            BASIC_PROC["feed_forward Networks<br/>MLP Processing"]
        end
        
        subgraph "Output Generation"
            DISTRIBUTIONS["Probability Distributions<br/>Actions, Values, Predictions"]
        end
    end
    
    INPUT --> ROUTE
    ROUTE -->|"Visual Data"| CONV_PROC
    ROUTE -->|"State Vectors"| PROPRIO_PROC
    ROUTE -->|"Latent Features"| BASIC_PROC
    
    CONV_PROC --> DISTRIBUTIONS
    PROPRIO_PROC --> DISTRIBUTIONS
    BASIC_PROC --> DISTRIBUTIONS
```

**Network Data Processing Flow**

Each network type processes its assigned data modality through specialized architectures optimized for that data type, ultimately producing probability distributions used by the Dreamer agent.

Sources: [dreamer/networks/__init__.py:19-21]()

## Network Implementation Architecture

The networks module follows a consistent interface pattern where each network type implements specific architectural patterns optimized for its target data modality while maintaining compatibility with the broader Dreamer system.

### Code Entity Mapping

```mermaid
graph TB
    subgraph "dreamer.networks Module"
        MAIN_INIT["__init__.py<br/>from . import conv<br/>from . import proprio<br/>from .basic import feed_forward"]
        
        subgraph "Implementation Files"
            BASIC_FILE["basic.py<br/>feed_forward()"]
            CONV_FILE["conv.py<br/>Convolutional Classes"]
            PROPRIO_FILE["proprio.py<br/>Proprioceptive Classes"]
        end
        
        subgraph "Function/Class Exports"
            FF_FUNC["feed_forward<br/>Function"]
            CONV_CLASSES["conv Module<br/>Classes & Functions"]
            PROPRIO_CLASSES["proprio Module<br/>Classes & Functions"]
        end
    end
    
    MAIN_INIT --> BASIC_FILE
    MAIN_INIT --> CONV_FILE
    MAIN_INIT --> PROPRIO_FILE
    
    BASIC_FILE --> FF_FUNC
    CONV_FILE --> CONV_CLASSES
    PROPRIO_FILE --> PROPRIO_CLASSES
```

**Code Organization and Exports**

The networks module exposes three main components through its `__init__.py` file, providing access to specialized network architectures for different data processing requirements.

Sources: [dreamer/networks/__init__.py:19-21]()

The neural networks module represents a critical component in the Dreamer architecture, providing the computational backbone for transforming various input modalities into appropriate probability distributions. Each network type is specifically designed to handle its target data efficiently while maintaining consistency with the overall system design. For detailed information about each network type, see the respective subsections [Feed-Forward Networks](#6.1), [Convolutional Networks](#6.2), and [Proprioceptive Networks](#6.3).

---

# Page: Feed-Forward Networks

# Feed-Forward Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/networks/basic.py](dreamer/networks/basic.py)

</details>



Feed-forward networks in Dreamer provide the basic multi-layer perceptron (MLP) architectures that output probability distributions. These networks serve as fundamental building blocks for the Value Model, Action Model, and other components that need to predict distributions over continuous or discrete spaces. For convolutional networks handling visual observations, see [Convolutional Networks](#6.2). For specialized networks processing non-visual state information, see [Proprioceptive Networks](#6.3).

## Architecture Overview

The feed-forward network implementation in Dreamer follows a consistent pattern: input features are processed through multiple dense layers with configurable activation functions, then output as probability distributions rather than raw predictions. This probabilistic output enables the uncertainty quantification essential for model-based reinforcement learning.

## Network Function Signature

```mermaid
flowchart TD
    Input["features<br/>(input tensor)"] --> FF["feed_forward()"]
    DS["data_shape<br/>(output dimensions)"] --> FF
    Params["Configuration Parameters<br/>num_layers, activation, units<br/>std, dist, trainable"] --> FF
    FF --> Output["Probability Distribution<br/>TensorFlow Probability Distribution"]
    
    style FF fill:#f9f9f9
    style Input fill:#e8f5e9
    style Output fill:#fff3e0
```

**Network Function Architecture**

Sources: [dreamer/networks/basic.py:27-30]()

The `feed_forward` function accepts features and configuration parameters, returning a TensorFlow Probability distribution object that can be sampled from or used to compute log probabilities.

## Function Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `features` | Tensor | Required | Input feature tensor |
| `data_shape` | Tuple | Required | Shape of output distribution |
| `num_layers` | Int | 2 | Number of hidden layers |
| `activation` | Function | `tf.nn.relu` | Activation function for hidden layers |
| `mean_activation` | Function | None | Activation for mean output |
| `stop_gradient` | Bool | False | Whether to stop gradients at input |
| `trainable` | Bool | True | Whether layers are trainable |
| `units` | Int | 100 | Number of units per hidden layer |
| `std` | Float/String | 1.0 | Standard deviation (fixed or 'learned') |
| `dist` | String | 'normal' | Distribution type |

Sources: [dreamer/networks/basic.py:27-30]()

## Network Processing Pipeline

```mermaid
flowchart TD
    features["features"] --> sg{stop_gradient?}
    sg -->|true| stop["tf.stop_gradient()"]
    sg -->|false| hidden1["hidden"]
    stop --> hidden1
    
    hidden1 --> layers["Dense Layers Loop<br/>num_layers iterations"]
    layers --> dense["tf.layers.dense()<br/>units, activation, trainable"]
    dense --> mean_layer["Mean Output Layer<br/>tf.layers.dense()"]
    mean_layer --> reshape["tf.reshape()<br/>to data_shape"]
    
    reshape --> std_check{std == 'learned'?}
    std_check -->|true| std_layer["Standard Deviation Layer<br/>tf.layers.dense() + softplus"]
    std_check -->|false| fixed_std["Fixed Standard Deviation"]
    
    std_layer --> dist_create["Distribution Creation"]
    fixed_std --> dist_create
    dist_create --> output["TensorFlow Probability Distribution"]
    
    style layers fill:#f9f9f9
    style dist_create fill:#fff3e0
```

**Feed-Forward Processing Pipeline**

Sources: [dreamer/networks/basic.py:31-47]()

The network processes inputs through configurable dense layers, computes mean and optionally learned standard deviation, then creates the appropriate probability distribution.

## Supported Distribution Types

The network supports multiple output distribution types, each suited for different prediction tasks:

### Continuous Distributions

- **`normal`**: Standard Gaussian distribution using `tfd.Normal`
- **`trunc_normal`**: Truncated normal with configurable bounds using `tfd.TruncatedNormal`
- **`tanh_normal`**: Bounded continuous distribution using custom `distributions.TanhNormal`
- **`tanh_normal_tanh`**: Tanh-scaled version with mean bounded by `5.0 * tanh(mean / 5.0)`

### Discrete Distributions

- **`onehot_score`**: One-hot categorical with score function gradients using `distributions.OneHot`
- **`onehot_straight`**: One-hot categorical with straight-through gradients
- **`binary`**: Bernoulli distribution using `tfd.Bernoulli`

### Special Cases

- **`deterministic`**: Deterministic output using `tfd.Deterministic`

Sources: [dreamer/networks/basic.py:45-70]()

## Distribution Creation Logic

```mermaid
flowchart TD
    mean_std["Mean + Standard Deviation"] --> dist_switch{dist parameter}
    
    dist_switch -->|"normal"| normal["tfd.Normal(mean, std)<br/>+ tfd.Independent"]
    dist_switch -->|"deterministic"| det["tfd.Deterministic(mean)<br/>+ tfd.Independent"]
    dist_switch -->|"binary"| binary["tfd.Bernoulli(mean)<br/>+ tfd.Independent"]
    dist_switch -->|"trunc_normal"| trunc["tfd.TruncatedNormal(mean, std, low, high)<br/>+ tfd.Independent"]
    dist_switch -->|"tanh_normal"| tanh["distributions.TanhNormal(mean, std)"]
    dist_switch -->|"tanh_normal_tanh"| tanh_tanh["5.0 * tf.tanh(mean / 5.0)<br/>distributions.TanhNormal"]
    dist_switch -->|"onehot_score"| onehot_score["distributions.OneHot(mean, gradient='score')"]
    dist_switch -->|"onehot_straight"| onehot_straight["distributions.OneHot(mean, gradient='straight')"]
    
    normal --> output["Distribution Object"]
    det --> output
    binary --> output
    trunc --> output
    tanh --> output
    tanh_tanh --> output
    onehot_score --> output
    onehot_straight --> output
    
    style dist_switch fill:#f9f9f9
    style output fill:#fff3e0
```

**Distribution Creation Based on Type Parameter**

Sources: [dreamer/networks/basic.py:45-71]()

## Learned Standard Deviation

When `std='learned'`, the network includes an additional output layer to predict standard deviations:

```mermaid
flowchart TD
    hidden["Hidden Layer Output"] --> std_dense["tf.layers.dense()<br/>output_size = prod(data_shape)"]
    init_std["init_std parameter"] --> log_transform["np.log(np.exp(init_std) - 1)"]
    std_dense --> add_init["std + init_std_transformed"]
    log_transform --> add_init
    add_init --> softplus["tf.nn.softplus()"]
    min_std["min_std parameter"] --> add_min["+ min_std"]
    softplus --> add_min
    add_min --> reshape_std["tf.reshape() to data_shape"]
    reshape_std --> std_output["Learned Standard Deviation"]
    
    style softplus fill:#f9f9f9
    style std_output fill:#fff3e0
```

**Learned Standard Deviation Computation**

Sources: [dreamer/networks/basic.py:39-44]()

The learned standard deviation uses softplus activation with careful initialization to ensure positive values and numerical stability.

## Integration with Dreamer Components

Feed-forward networks serve as the output layers for several key Dreamer components:

- **Value Model**: Predicts value distributions for states in latent space
- **Action Model**: Outputs action distributions for policy execution
- **Reward Model**: Predicts reward distributions from latent states
- **Continuation Model**: Predicts episode termination probabilities

The probabilistic outputs enable uncertainty quantification crucial for robust planning and learning in the latent imagination framework.

Sources: [dreamer/networks/basic.py:1-72]()

---

# Page: Convolutional Networks

# Convolutional Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/networks/conv.py](dreamer/networks/conv.py)

</details>



This document covers the convolutional neural network architectures used in Dreamer for processing visual observations. These networks serve as the encoder and decoder components within the World Model, transforming raw image observations into compact latent representations and reconstructing images from features.

For information about the broader World Model architecture that uses these networks, see [RSSM (Recurrent State-Space Model)](#5.2). For other network architectures handling non-visual data, see [Feed-Forward Networks](#6.1) and [Proprioceptive Networks](#6.3).

## Architecture Overview

The convolutional networks in Dreamer implement a symmetric encoder-decoder architecture for image processing. The encoder compresses visual observations into fixed-size feature vectors, while the decoder reconstructs images from these features using transposed convolutions.

**Convolutional Network Data Flow**
```mermaid
graph TD
    obs["obs['image']<br/>(batch, time, height, width, channels)"] --> encoder_func["encoder(obs)<br/>dreamer.networks.conv.encoder"]
    encoder_func --> features["features<br/>(batch, time, 1024)"]
    features --> decoder_func["decoder(features, data_shape)<br/>dreamer.networks.conv.decoder"]
    decoder_func --> reconstructed["tfd.Independent(tfd.Normal)<br/>Reconstructed Image Distribution"]
    
    subgraph "Encoder Layers"
        conv1["conv2d(32, 4x4, stride=2)"]
        conv2["conv2d(64, 4x4, stride=2)"]
        conv3["conv2d(128, 4x4, stride=2)"]
        conv4["conv2d(256, 4x4, stride=2)"]
        flatten["flatten → 1024 features"]
    end
    
    subgraph "Decoder Layers"
        dense["dense(1024)"]
        deconv1["conv2d_transpose(128, 5x5, stride=2)"]
        deconv2["conv2d_transpose(64, 5x5, stride=2)"]
        deconv3["conv2d_transpose(32, 6x6, stride=2)"]
        deconv4["conv2d_transpose(channels, 6x6, stride=2)"]
    end
    
    encoder_func --> conv1
    conv1 --> conv2
    conv2 --> conv3
    conv3 --> conv4
    conv4 --> flatten
    
    decoder_func --> dense
    dense --> deconv1
    deconv1 --> deconv2
    deconv2 --> deconv3
    deconv3 --> deconv4
```

Sources: [dreamer/networks/conv.py:26-51]()

## Encoder Implementation

The `encoder` function transforms visual observations into compact feature representations suitable for the RSSM state processing.

### Input Processing

The encoder expects observations as a dictionary containing an 'image' key. The input tensor is reshaped to combine batch and time dimensions for efficient processing:

| Layer | Configuration | Output Shape |
|-------|---------------|--------------|
| Input Reshape | `[-1] + shape[2:]` | `(batch*time, height, width, channels)` |
| Conv2D Layer 1 | 32 filters, 4x4 kernel, stride=2 | Feature maps reduced by 2x |
| Conv2D Layer 2 | 64 filters, 4x4 kernel, stride=2 | Feature maps reduced by 4x |
| Conv2D Layer 3 | 128 filters, 4x4 kernel, stride=2 | Feature maps reduced by 8x |
| Conv2D Layer 4 | 256 filters, 4x4 kernel, stride=2 | Feature maps reduced by 16x |
| Flatten | Convert to 1D | 1024 features |

The encoder uses ReLU activation throughout and produces exactly 1024 features as output, which is verified by an assertion at [dreamer/networks/conv.py:34]().

### Temporal Dimension Handling

After flattening, the features are reshaped to restore the original batch and time dimensions:

```
output_shape = (batch, time, 1024)
```

This ensures compatibility with the temporal processing requirements of the RSSM.

Sources: [dreamer/networks/conv.py:26-37]()

## Decoder Implementation

The `decoder` function reconstructs images from feature vectors using transposed convolutions, producing a probability distribution over pixel values.

### Architecture Details

| Layer | Configuration | Purpose |
|-------|---------------|---------|
| Dense | 1024 units, no activation | Project features to spatial dimensions |
| Reshape | `[-1, 1, 1, 1024]` | Prepare for transposed convolutions |
| Conv2D Transpose 1 | 128 filters, 5x5 kernel, stride=2 | Upsample by 2x |
| Conv2D Transpose 2 | 64 filters, 5x5 kernel, stride=2 | Upsample by 4x |
| Conv2D Transpose 3 | 32 filters, 6x6 kernel, stride=2 | Upsample by 8x |
| Conv2D Transpose 4 | `data_shape[-1]` filters, 6x6 kernel, stride=2 | Final reconstruction |

### Probabilistic Output

The decoder returns a `tfd.Independent(tfd.Normal)` distribution rather than deterministic pixel values. This probabilistic approach:

- Enables uncertainty quantification in reconstructions
- Provides gradients for training even with reconstruction errors
- Uses a configurable standard deviation (default: 1.0)

The independence assumption treats each pixel as conditionally independent given the features.

**Decoder Architecture Flow**
```mermaid
graph TD
    input_features["features<br/>(batch, time, 1024)"] --> dense_layer["tf.layers.dense(1024)<br/>Project to spatial size"]
    dense_layer --> reshape_op["tf.reshape([-1, 1, 1, 1024])<br/>Prepare for upsampling"]
    reshape_op --> deconv1["tf.layers.conv2d_transpose<br/>128 filters, 5x5, stride=2"]
    deconv1 --> deconv2["tf.layers.conv2d_transpose<br/>64 filters, 5x5, stride=2"]
    deconv2 --> deconv3["tf.layers.conv2d_transpose<br/>32 filters, 6x6, stride=2"]
    deconv3 --> deconv4["tf.layers.conv2d_transpose<br/>channels filters, 6x6, stride=2"]
    deconv4 --> mean_tensor["mean<br/>(batch, time, height, width, channels)"]
    mean_tensor --> distribution["tfd.Independent(tfd.Normal(mean, std))<br/>Probabilistic reconstruction"]
    
    subgraph "Output Validation"
        assertion["assert mean.shape[1:] == data_shape<br/>Verify output dimensions"]
    end
    
    mean_tensor --> assertion
```

Sources: [dreamer/networks/conv.py:40-51]()

## Integration with World Model

The convolutional networks integrate with the broader Dreamer architecture through the World Model component:

### Usage in RSSM

The encoder processes visual observations before they enter the RSSM state updates, while the decoder reconstructs observations from RSSM features for training the observation model.

**System Integration**
```mermaid
graph LR
    env_obs["Environment<br/>Image Observations"] --> conv_encoder["conv.encoder(obs)<br/>Visual Feature Extraction"]
    conv_encoder --> rssm_input["RSSM Input<br/>Encoded Features"]
    
    rssm_output["RSSM Output<br/>Belief States"] --> conv_decoder["conv.decoder(features)<br/>Image Reconstruction"]
    conv_decoder --> reconstruction_loss["Reconstruction Loss<br/>Training Signal"]
    
    subgraph "World Model Training"
        conv_encoder
        rssm_input
        rssm_output
        conv_decoder
    end
    
    reconstruction_loss --> model_gradients["Model Parameter Updates"]
    model_gradients --> conv_encoder
    model_gradients --> conv_decoder
```

### Dimension Compatibility

The fixed 1024-feature output from the encoder ensures consistent dimensionality for downstream processing, regardless of input image resolution. The decoder's `data_shape` parameter allows reconstruction of images matching the original input dimensions.

Sources: [dreamer/networks/conv.py:26-51]()

---

# Page: Proprioceptive Networks

# Proprioceptive Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/networks/proprio.py](dreamer/networks/proprio.py)

</details>



This document covers the neural network architectures for processing proprioceptive (non-visual) state information in the Dreamer system. Proprioceptive networks handle state observations that are not images, such as joint positions, velocities, forces, or other sensor readings that provide information about the agent's internal state.

For visual observation processing, see [Convolutional Networks](#6.2). For basic multi-layer perceptron architectures, see [Feed-Forward Networks](#6.1).

## Purpose and Scope

Proprioceptive networks in Dreamer are responsible for encoding non-visual observation data into a compact representation that can be used by the world model. These networks complement the convolutional encoders by handling structured numerical data that describes the agent's proprioceptive state - information about body position, joint angles, velocities, and other sensory inputs that don't come from cameras.

The implementation provides a configurable multi-layer perceptron encoder that concatenates multiple proprioceptive observation streams and processes them through dense layers to create a unified representation.

## Architecture Overview

The proprioceptive encoder follows a straightforward multi-layer perceptron design that processes concatenated non-visual observation features:

```mermaid
graph TD
    subgraph "Input Processing"
        OBS["obs (dict)"]
        KEYS["keys (list)"]
        FILTER["Filter non-image keys"]
        CONCAT["tf.concat"]
    end
    
    subgraph "MLP Processing"
        RESHAPE1["tf.reshape (flatten batch)"]
        DENSE1["tf.layers.dense (layer 1)"]
        DENSE2["tf.layers.dense (layer 2)"]
        DENSE3["tf.layers.dense (layer 3)"]
        RESHAPE2["tf.reshape (restore batch)"]
    end
    
    subgraph "Output"
        HIDDEN["hidden representation"]
    end
    
    OBS --> FILTER
    KEYS --> FILTER
    FILTER --> CONCAT
    CONCAT --> RESHAPE1
    RESHAPE1 --> DENSE1
    DENSE1 --> DENSE2
    DENSE2 --> DENSE3
    DENSE3 --> RESHAPE2
    RESHAPE2 --> HIDDEN
```

**Proprioceptive Encoder Architecture**

Sources: [dreamer/networks/proprio.py:24-33]()

## Implementation Details

### Encoder Function

The core implementation is the `encoder` function in [dreamer/networks/proprio.py:24-33]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `obs` | dict | Required | Dictionary of observation tensors |
| `keys` | list | None | Specific keys to process (defaults to all non-image keys) |
| `num_layers` | int | 3 | Number of dense layers in the MLP |
| `units` | int | 300 | Hidden units per layer |
| `activation` | function | `tf.nn.relu` | Activation function for hidden layers |

### Key Processing Logic

The encoder implements several important processing steps:

1. **Key Filtering**: By default, it processes all observation keys except 'image' [dreamer/networks/proprio.py:25-26]()
2. **Concatenation**: Multiple proprioceptive streams are concatenated along the feature dimension [dreamer/networks/proprio.py:27]()
3. **Batch Handling**: Temporal structure is preserved through careful reshaping operations [dreamer/networks/proprio.py:28, 31-32]()
4. **Dense Processing**: Multiple fully-connected layers extract meaningful features [dreamer/networks/proprio.py:29-30]()

### Data Flow Through the Encoder

```mermaid
flowchart LR
    subgraph "Input Observations"
        JOINT["obs['joint_pos']"]
        VEL["obs['velocity']"]
        FORCE["obs['force']"]
        OTHER["obs['other_sensors']"]
    end
    
    subgraph "Processing Pipeline"
        CONCAT_OP["tf.concat(..., -1)"]
        FLATTEN["tf.reshape (flatten)"]
        MLP["Multi-layer MLP"]
        UNFLATTEN["tf.reshape (restore)"]
    end
    
    subgraph "Output"
        ENCODED["Encoded features"]
    end
    
    JOINT --> CONCAT_OP
    VEL --> CONCAT_OP
    FORCE --> CONCAT_OP
    OTHER --> CONCAT_OP
    
    CONCAT_OP --> FLATTEN
    FLATTEN --> MLP
    MLP --> UNFLATTEN
    UNFLATTEN --> ENCODED
```

**Proprioceptive Data Processing Flow**

Sources: [dreamer/networks/proprio.py:27-32]()

## Integration with Dreamer Architecture

Proprioceptive networks serve as observation encoders within the broader Dreamer system, working alongside convolutional encoders to provide complete state representations:

```mermaid
graph TB
    subgraph "Observation Processing"
        IMG_OBS["Image observations"]
        PROP_OBS["Proprioceptive observations"] 
        CONV_ENC["Convolutional encoder"]
        PROP_ENC["encoder() function"]
    end
    
    subgraph "World Model Integration"
        STATE_CONCAT["State concatenation"]
        RSSM["RSSM Model"]
        LATENT["Latent state"]
    end
    
    subgraph "Downstream Models"
        VALUE["Value Model"]
        ACTION["Action Model"]
        DECODER["Observation Decoder"]
    end
    
    IMG_OBS --> CONV_ENC
    PROP_OBS --> PROP_ENC
    CONV_ENC --> STATE_CONCAT
    PROP_ENC --> STATE_CONCAT
    STATE_CONCAT --> RSSM
    RSSM --> LATENT
    LATENT --> VALUE
    LATENT --> ACTION
    LATENT --> DECODER
```

**Integration with World Model**

Sources: [dreamer/networks/proprio.py:24-33]()

## Design Characteristics

### Modularity and Flexibility

The proprioceptive encoder design emphasizes configurability:

- **Selective Processing**: The `keys` parameter allows processing specific observation components [dreamer/networks/proprio.py:25-26]()
- **Architectural Flexibility**: Configurable depth (`num_layers`) and width (`units`) [dreamer/networks/proprio.py:24]()
- **Activation Choice**: Customizable activation functions for different data characteristics [dreamer/networks/proprio.py:24]()

### Temporal Structure Preservation

The implementation carefully maintains the temporal dimension of sequential data:

- **Batch Flattening**: Temporary reshape for efficient dense processing [dreamer/networks/proprio.py:28]()
- **Structure Restoration**: Reshape back to preserve temporal relationships [dreamer/networks/proprio.py:31-32]()
- **Shape Utilities**: Uses `tools.shape` for robust tensor manipulation [dreamer/networks/proprio.py:31]()

This design ensures that proprioceptive features maintain their sequential structure while benefiting from efficient batch processing through dense layers.

Sources: [dreamer/networks/proprio.py:24-33]()

---

# Page: Probability Distributions

# Probability Distributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/distributions/__init__.py](dreamer/distributions/__init__.py)

</details>



The `dreamer.distributions` module provides custom probability distributions designed specifically for reinforcement learning applications in the Dreamer system. These distributions handle action sampling and gradient computation for both discrete and continuous action spaces, with specialized implementations that support the unique requirements of model-based learning.

For information about the neural networks that output these distributions, see [Neural Networks](#6). For details about how these distributions are used in the core models, see [Models](#5).

## Overview

The distributions module contains two primary components that handle different types of action spaces:

| Distribution | Purpose | Action Type | Key Features |
|--------------|---------|-------------|--------------|
| `OneHot` | Categorical sampling with gradient control | Discrete | Custom straight-through gradients |
| `TanhNormal` | Bounded continuous sampling | Continuous | Tanh-transformed normal distribution |

These distributions are specifically designed to work within the Dreamer architecture, where actions are sampled from learned policies and gradients must flow back through the sampling process during imagination-based learning.

Sources: [dreamer/distributions/__init__.py:19-20]()

## Distribution Architecture

```mermaid
graph TB
    subgraph "Neural Networks"
        FFN["Feed-Forward Networks<br/>dreamer.networks"]
        CN["Convolutional Networks<br/>dreamer.networks"]
    end
    
    subgraph "Distribution Layer"
        DIST_BASE["Distribution Interface<br/>tf.distributions"]
        ONEHOT["OneHot Distribution<br/>dreamer.distributions.OneHot"]
        TANHNORMAL["TanhNormal Distribution<br/>dreamer.distributions.TanhNormal"]
    end
    
    subgraph "Action Sampling"
        DISCRETE["Discrete Actions<br/>Categorical Sampling"]
        CONTINUOUS["Continuous Actions<br/>Bounded Sampling"]
    end
    
    subgraph "Gradient Flow"
        ST_GRAD["Straight-Through Gradients<br/>OneHot._sample()"]
        TANH_GRAD["Tanh Jacobian<br/>TanhNormal.log_prob()"]
    end
    
    FFN --> ONEHOT
    FFN --> TANHNORMAL
    CN --> TANHNORMAL
    
    DIST_BASE --> ONEHOT
    DIST_BASE --> TANHNORMAL
    
    ONEHOT --> DISCRETE
    TANHNORMAL --> CONTINUOUS
    
    ONEHOT --> ST_GRAD
    TANHNORMAL --> TANH_GRAD
    
    DISCRETE --> ST_GRAD
    CONTINUOUS --> TANH_GRAD
```

Distribution Integration in Dreamer System

Sources: [dreamer/distributions/__init__.py:19-20]()

## System Integration

```mermaid
graph LR
    subgraph "Model Components"
        AM["Action Model<br/>dreamer.models"]
        WM["World Model<br/>dreamer.models.RSSM"]
    end
    
    subgraph "Distribution Selection"
        ONEHOT_DIST["OneHot<br/>dreamer.distributions.OneHot"]
        TANH_DIST["TanhNormal<br/>dreamer.distributions.TanhNormal"]
    end
    
    subgraph "Environment Interface"
        DISCRETE_ENV["Discrete Action Space<br/>gym.spaces.Discrete"]
        CONTINUOUS_ENV["Continuous Action Space<br/>gym.spaces.Box"]
    end
    
    subgraph "Planning System"
        CEM["Cross-Entropy Method<br/>dreamer.control"]
        POLICY["Policy Planning<br/>dreamer.control"]
    end
    
    AM --> ONEHOT_DIST
    AM --> TANH_DIST
    WM --> AM
    
    ONEHOT_DIST --> DISCRETE_ENV
    TANH_DIST --> CONTINUOUS_ENV
    
    ONEHOT_DIST --> CEM
    TANH_DIST --> POLICY
    
    CEM --> DISCRETE_ENV
    POLICY --> CONTINUOUS_ENV
```

Distribution Usage in Dreamer Control Flow

The distributions serve as the interface between learned neural network outputs and environment action spaces. The `OneHot` distribution handles environments with discrete action spaces (like Atari games), while `TanhNormal` handles continuous control tasks (like robotics simulations).

Sources: [dreamer/distributions/__init__.py:19-20]()

## Distribution Features

### Gradient Handling

Both distributions implement specialized gradient computation to support learning through imagination:

- **OneHot**: Uses straight-through estimators to allow gradients to flow through discrete sampling operations
- **TanhNormal**: Properly accounts for the Tanh transformation in log-probability calculations for gradient-based optimization

### Sampling Methods

Each distribution provides multiple sampling modes:

- **Deterministic sampling**: For evaluation and planning
- **Stochastic sampling**: For exploration during training
- **Reparameterized sampling**: For gradient-based learning

### Integration Points

The distributions integrate with several system components:

1. **Action Models**: Neural networks output distribution parameters
2. **Planning Algorithms**: Sample actions during trajectory optimization
3. **Environment Interaction**: Convert samples to environment-compatible actions
4. **Value Learning**: Support gradient flow during imagination-based updates

Sources: [dreamer/distributions/__init__.py:19-20]()

## Module Structure

The distributions module follows a clean organizational pattern:

```mermaid
graph TD
    INIT["dreamer/distributions/__init__.py<br/>Module Entry Point"]
    
    subgraph "Implementation Files"
        ONEHOT_FILE["dreamer/distributions/one_hot.py<br/>OneHot Class Implementation"]
        TANH_FILE["dreamer/distributions/tanh_normal.py<br/>TanhNormal Class Implementation"]
    end
    
    subgraph "Exported Classes"
        ONEHOT_CLASS["OneHot<br/>Discrete Action Distribution"]
        TANH_CLASS["TanhNormal<br/>Continuous Action Distribution"]
    end
    
    INIT --> ONEHOT_CLASS
    INIT --> TANH_CLASS
    
    ONEHOT_FILE --> ONEHOT_CLASS
    TANH_FILE --> TANH_CLASS
```

Module Organization and Exports

The module exposes a clean interface through its `__init__.py` file, importing the two main distribution classes that implement the core functionality for discrete and continuous action spaces respectively.

Sources: [dreamer/distributions/__init__.py:19-20]()

---

# Page: OneHot Distribution

# OneHot Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/distributions/one_hot.py](dreamer/distributions/one_hot.py)

</details>



## Purpose and Scope

The OneHot Distribution provides a categorical probability distribution that outputs one-hot encoded vectors instead of integer indices. This distribution wraps TensorFlow Probability's `Categorical` distribution and implements custom gradient handling strategies for training neural networks with discrete actions. 

For continuous action distributions, see [TanhNormal Distribution](#7.2). For the broader context of probability distributions in Dreamer, see [Probability Distributions](#7).

## Overview

The `OneHot` class serves as a wrapper around TensorFlow Probability's `tfd.Categorical` distribution, converting its integer-based outputs to one-hot encoded vectors. This is essential for discrete action spaces in reinforcement learning, where actions need to be represented as categorical distributions but processed as differentiable one-hot vectors for gradient-based optimization.

The distribution supports two gradient estimation strategies: score function estimation (DiCE) and straight-through estimation, allowing for flexible training approaches depending on the specific requirements of the learning algorithm.

**OneHot Distribution Architecture**
```mermaid
graph TB
    subgraph "OneHot Distribution Interface"
        OH["OneHot"]
        INIT["__init__(logits, probs, gradient)"]
        SAMPLE["sample()"]
        PROB["prob() / log_prob()"]
        STATS["mean() / mode() / stddev()"]
    end
    
    subgraph "Underlying Components"
        CAT["tfd.Categorical"]
        LOGITS["logits/probs parameters"]
        GRAD["gradient strategy"]
    end
    
    subgraph "Gradient Strategies"
        SCORE["'score': DiCE estimation"]
        STRAIGHT["'straight': straight-through"]
    end
    
    OH --> INIT
    INIT --> CAT
    INIT --> GRAD
    SAMPLE --> SCORE
    SAMPLE --> STRAIGHT
    PROB --> CAT
    STATS --> CAT
    CAT --> LOGITS
```

Sources: [dreamer/distributions/one_hot.py:23-68]()

## Class Architecture

The `OneHot` class follows a delegation pattern, where most methods are delegated to the underlying `tfd.Categorical` distribution while specific methods are overridden to provide one-hot functionality.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `_dist` | Underlying categorical distribution | `tfd.Categorical(logits=logits, probs=probs)` |
| `_gradient` | Gradient estimation strategy | `'score'` or `'straight'` |
| `_num_classes` | Number of categorical classes | Extracted from distribution shape |

**Class Structure and Method Delegation**
```mermaid
graph LR
    subgraph "OneHot Class Methods"
        PROB_METHOD["prob(events)"]
        LOG_PROB["log_prob(events)"]
        MEAN["mean()"]
        MODE["mode()"]
        STDDEV["stddev()"]
        SAMPLE_METHOD["sample(amount)"]
    end
    
    subgraph "tfd.Categorical Methods"
        CAT_PROB["_dist.prob(indices)"]
        CAT_LOG_PROB["_dist.log_prob(indices)"]
        CAT_PROBS["_dist.probs_parameter()"]
        CAT_MODE["_dist.mode()"]
        CAT_SAMPLE["_dist.sample()"]
    end
    
    PROB_METHOD --> CAT_PROB
    LOG_PROB --> CAT_LOG_PROB
    MEAN --> CAT_PROBS
    MODE --> CAT_MODE
    SAMPLE_METHOD --> CAT_SAMPLE
    
    subgraph "One-Hot Conversion"
        ARGMAX["tf.argmax(events, axis=-1)"]
        ONE_HOT["tf.one_hot(indices, num_classes)"]
    end
    
    PROB_METHOD --> ARGMAX
    MODE --> ONE_HOT
    SAMPLE_METHOD --> ONE_HOT
```

Sources: [dreamer/distributions/one_hot.py:34-35](), [dreamer/distributions/one_hot.py:37-68]()

## Gradient Handling Strategies

The `OneHot` distribution implements two distinct gradient estimation strategies for handling the non-differentiable sampling operation:

### Score Function Estimation ('score')
This implements the DiCE (Difference of Convex) estimator, which uses the score function to provide unbiased gradient estimates:

```
sample *= tf.exp(logp - tf.stop_gradient(logp))
```

The gradient flows through the log probability while keeping the sample itself fixed, providing an unbiased but potentially high-variance estimator.

### Straight-Through Estimation ('straight')
This approach adds the continuous probability values to the discrete sample, allowing gradients to flow through all classes:

```
sample += probs - tf.stop_gradient(probs)
```

This provides a biased but lower-variance gradient estimator by treating the discrete sampling as if it were continuous during backpropagation.

**Gradient Flow Comparison**
```mermaid
graph TB
    subgraph "Score Function Gradient"
        LOGITS1["logits"]
        SAMPLE1["one_hot_sample"]
        LOGP1["log_prob(sample)"]
        MULT1["sample * exp(logp - stop_grad(logp))"]
        
        LOGITS1 --> LOGP1
        LOGP1 --> MULT1
        SAMPLE1 --> MULT1
    end
    
    subgraph "Straight-Through Gradient"
        LOGITS2["logits"]
        SAMPLE2["one_hot_sample"] 
        PROBS2["softmax(logits)"]
        ADD2["sample + probs - stop_grad(probs)"]
        
        LOGITS2 --> PROBS2
        PROBS2 --> ADD2
        SAMPLE2 --> ADD2
    end
```

Sources: [dreamer/distributions/one_hot.py:59-66]()

## Core Methods

### Probability and Log-Probability Calculation

The `prob` and `log_prob` methods convert one-hot encoded events back to categorical indices using `tf.argmax` before delegating to the underlying categorical distribution:

```python
def prob(self, events):
    indices = tf.argmax(events, axis=-1)
    return self._dist.prob(indices)
```

### Statistical Properties

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `mean()` | Expected value as probability vector | Returns `_dist.probs_parameter()` |
| `mode()` | Most likely outcome as one-hot | `tf.one_hot(_dist.mode(), _num_classes)` |
| `stddev()` | Standard deviation per class | Computed from squared distances to mean |

The `stddev` calculation is particularly noteworthy as it computes the standard deviation for each class by measuring distances from all possible one-hot vectors to the mean probability vector.

Sources: [dreamer/distributions/one_hot.py:37-54]()

## Integration with Dreamer

The `OneHot` distribution is used throughout the Dreamer system for handling discrete action spaces and categorical outputs from neural networks. It provides a differentiable interface for discrete distributions that is essential for gradient-based policy optimization and world model training.

The choice between gradient strategies allows Dreamer to adapt to different training scenarios:
- **Score function**: Used when unbiased gradients are critical
- **Straight-through**: Used when lower variance is preferred over bias

**Usage Pattern in Dreamer**
```mermaid
graph LR
    subgraph "Neural Network Output"
        NN["Feed-Forward Network"]
        LOGITS["categorical logits"]
    end
    
    subgraph "OneHot Distribution"
        OH_DIST["OneHot(logits=logits)"]
        SAMPLE_OUT["one_hot_sample"]
    end
    
    subgraph "Action Selection"
        ACTION["discrete_action"]
        ENV["Environment"]
    end
    
    NN --> LOGITS
    LOGITS --> OH_DIST
    OH_DIST --> SAMPLE_OUT
    SAMPLE_OUT --> ACTION
    ACTION --> ENV
```

Sources: [dreamer/distributions/one_hot.py:1-68]()

---

# Page: TanhNormal Distribution

# TanhNormal Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/distributions/tanh_normal.py](dreamer/distributions/tanh_normal.py)

</details>



## Purpose and Scope

The TanhNormal Distribution provides a bounded continuous probability distribution for action spaces in the Dreamer system. This distribution transforms a normal distribution through a tanh function to ensure all values are bounded between -1 and 1, making it suitable for continuous control tasks where actions need to be constrained.

For information about discrete action distributions, see [OneHot Distribution](#7.1). For the broader neural network architectures that output these distributions, see [Neural Networks](#6).

## Overview

The TanhNormal distribution addresses a key challenge in continuous control: ensuring action values remain within valid bounds. By applying a tanh transformation to a standard normal distribution, it creates a bounded distribution while maintaining differentiability for gradient-based optimization.

```mermaid
graph TB
    subgraph "TanhNormal Architecture"
        INPUT["Normal Distribution<br/>mean, std"]
        BIJECTOR["TanhBijector<br/>tanh transformation"]
        INDEPENDENT["Independent<br/>event dimension=1"]
        OUTPUT["TanhNormal Distribution<br/>bounded [-1, 1]"]
    end
    
    subgraph "Core Methods"
        SAMPLE["sample()"]
        LOGPROB["log_prob()"]
        MEAN["mean()"]
        ENTROPY["entropy()"]
    end
    
    INPUT --> BIJECTOR
    BIJECTOR --> INDEPENDENT
    INDEPENDENT --> OUTPUT
    OUTPUT --> SAMPLE
    OUTPUT --> LOGPROB
    OUTPUT --> MEAN
    OUTPUT --> ENTROPY
```

**TanhNormal Distribution Architecture**

Sources: [dreamer/distributions/tanh_normal.py:24-59]()

## TanhNormal Class Implementation

The `TanhNormal` class wraps TensorFlow Probability's `TransformedDistribution` to create a bounded continuous distribution. The implementation uses Monte Carlo sampling to compute statistics that don't have closed-form solutions.

### Core Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Base Distribution | Normal distribution with mean and std | `tfd.Normal(mean, std)` |
| Transformation | Tanh bijector for bounding | `TanhBijector()` |
| Independence | Treat as multivariate | `tfd.Independent(dist, 1)` |
| Sampling | Monte Carlo estimation | Default 100 samples |

### Key Methods

The class provides several statistical methods implemented through sampling:

- **`mean()`**: Computes expected value via Monte Carlo sampling [dreamer/distributions/tanh_normal.py:40-42]()
- **`stddev()`**: Estimates standard deviation from samples [dreamer/distributions/tanh_normal.py:44-47]()
- **`mode()`**: Finds most likely value using sample with highest log probability [dreamer/distributions/tanh_normal.py:49-53]()
- **`entropy()`**: Estimates entropy through negative log probability expectation [dreamer/distributions/tanh_normal.py:55-58]()

```mermaid
graph LR
    subgraph "TanhNormal Methods"
        CONSTRUCTOR["__init__()<br/>mean, std, samples"]
        DELEGATE["__getattr__()<br/>delegates to _dist"]
        STATISTICS["mean(), stddev()<br/>mode(), entropy()"]
    end
    
    subgraph "Internal State"
        DIST["_dist<br/>TransformedDistribution"]
        SAMPLES["_samples<br/>Monte Carlo count"]
    end
    
    CONSTRUCTOR --> DIST
    CONSTRUCTOR --> SAMPLES
    DELEGATE --> DIST
    STATISTICS --> SAMPLES
    STATISTICS --> DIST
```

**TanhNormal Method Architecture**

Sources: [dreamer/distributions/tanh_normal.py:26-31](), [dreamer/distributions/tanh_normal.py:37-38]()

## TanhBijector Implementation

The `TanhBijector` class implements the mathematical transformation that bounds the distribution. It inherits from TensorFlow Probability's `Bijector` interface and provides the forward and inverse transformations along with the log determinant of the Jacobian.

### Transformation Functions

| Function | Mathematical Operation | Numerical Considerations |
|----------|----------------------|-------------------------|
| `_forward(x)` | `tanh(x)` | Direct tanh application |
| `_inverse(y)` | `atanh(y)` | Clipping to prevent numerical instability |
| `_forward_log_det_jacobian(x)` | `log|d/dx tanh(x)|` | Stable computation using softplus |

### Numerical Stability

The inverse transformation includes careful numerical handling to prevent issues at the boundaries:

```mermaid
graph TB
    subgraph "Inverse Transformation Process"
        INPUT["Input y ∈ [-1, 1]"]
        CHECK["abs(y) <= 1?"]
        CLIP["Clip to [-0.99999997, 0.99999997]"]
        PASSTHROUGH["Pass through unchanged"]
        ATANH["Apply atanh()"]
        OUTPUT["Output x ∈ ℝ"]
    end
    
    INPUT --> CHECK
    CHECK -->|Yes| CLIP
    CHECK -->|No| PASSTHROUGH
    CLIP --> ATANH
    PASSTHROUGH --> ATANH
    ATANH --> OUTPUT
```

**TanhBijector Inverse Transformation**

The precision value `0.99999997` prevents `atanh` from encountering values exactly at ±1, which would result in infinite outputs [dreamer/distributions/tanh_normal.py:73-78]().

Sources: [dreamer/distributions/tanh_normal.py:61-83]()

## Integration with Dreamer System

The TanhNormal distribution serves as the output distribution for continuous action spaces in Dreamer's action model. When neural networks output mean and standard deviation parameters, these are used to construct a TanhNormal distribution for action sampling and gradient computation.

```mermaid
graph TB
    subgraph "Action Model Integration"
        NETWORK["Neural Network<br/>Feed-Forward or Conv"]
        PARAMS["Output Parameters<br/>mean, std"]
        TANHNORMAL["TanhNormal<br/>Distribution"]
        ACTIONS["Bounded Actions<br/>[-1, 1]"]
    end
    
    subgraph "Training Process"
        SAMPLE["Sample Actions"]
        LOGPROB["Compute Log Probability"]
        GRADIENT["Backpropagate Gradients"]
    end
    
    NETWORK --> PARAMS
    PARAMS --> TANHNORMAL
    TANHNORMAL --> ACTIONS
    TANHNORMAL --> SAMPLE
    TANHNORMAL --> LOGPROB
    LOGPROB --> GRADIENT
    GRADIENT --> NETWORK
```

**TanhNormal in Action Model Pipeline**

The bounded nature of the distribution ensures that sampled actions remain within valid ranges for continuous control environments, while the differentiable transformation preserves gradient flow for policy optimization.

Sources: [dreamer/distributions/tanh_normal.py:24-83]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/scripts/__init__.py](dreamer/scripts/__init__.py)

</details>



## Purpose and Scope

The Training System provides the command-line interface, configuration management, and training infrastructure for Dreamer agents. This system orchestrates the training process by managing hyperparameters, task definitions, and objective functions that guide the learning of the World Model, Action Model, and Value Model components.

For information about the core learning algorithms and model architectures, see [Core Architecture](#3). For details about environment interaction during training, see [Control System](#4).

## System Architecture

The training system is implemented in the `dreamer.scripts` package and consists of three main components that work together to provide a complete training infrastructure:

```mermaid
graph TB
    subgraph "dreamer.scripts Package"
        INIT["__init__.py<br/>Package Entry Point"]
        
        subgraph "Core Training Components"
            TRAIN["train<br/>Main Training Script"]
            CONFIGS["configs<br/>Parameter Management"]
            TASKS["tasks<br/>Environment Definitions"]
        end
    end
    
    subgraph "External Integration"
        CLI["Command Line Interface<br/>--params JSON"]
        MODELS["Core Models<br/>World/Action/Value Models"]
        ENVS["Environments<br/>Batch Environment System"]
    end
    
    INIT --> TRAIN
    INIT --> CONFIGS  
    INIT --> TASKS
    
    CLI --> TRAIN
    CONFIGS --> MODELS
    TASKS --> ENVS
    TRAIN --> MODELS
    TRAIN --> ENVS
```

**Training System Component Overview**

Sources: [dreamer/scripts/__init__.py:19-21]()

## Core Training Components

The training system exposes three essential modules through its package interface:

| Module | Purpose | Responsibilities |
|--------|---------|------------------|
| `train` | Main training orchestration | Coordinates data collection, model training, and evaluation |
| `configs` | Configuration management | Manages hyperparameters, model settings, and training parameters |
| `tasks` | Task definitions | Defines environment configurations and task-specific settings |

### Training Module Integration

The `train` module serves as the primary entry point for training Dreamer agents. It coordinates between the configuration system and the core Dreamer components:

```mermaid
graph LR
    subgraph "Training Orchestration"
        TRAIN_SCRIPT["train module<br/>Training Coordinator"]
        CONFIG_LOAD["Configuration Loading<br/>Parameter Management"]
        TASK_SETUP["Task Setup<br/>Environment Configuration"]
    end
    
    subgraph "Core Components"
        WORLD_MODEL["World Model<br/>RSSM Training"]
        ACTION_MODEL["Action Model<br/>Policy Learning"]
        VALUE_MODEL["Value Model<br/>Value Function Learning"]
    end
    
    subgraph "Data Pipeline"
        ENV_BATCH["Batch Environments<br/>Parallel Data Collection"]
        REPLAY_BUFFER["Experience Buffer<br/>Training Data Storage"]
    end
    
    TRAIN_SCRIPT --> CONFIG_LOAD
    TRAIN_SCRIPT --> TASK_SETUP
    CONFIG_LOAD --> WORLD_MODEL
    CONFIG_LOAD --> ACTION_MODEL
    CONFIG_LOAD --> VALUE_MODEL
    TASK_SETUP --> ENV_BATCH
    ENV_BATCH --> REPLAY_BUFFER
    REPLAY_BUFFER --> WORLD_MODEL
    WORLD_MODEL --> ACTION_MODEL
    WORLD_MODEL --> VALUE_MODEL
```

**Training Workflow and Component Integration**

Sources: [dreamer/scripts/__init__.py:19-21]()

## Configuration Management Architecture

The `configs` module provides a systematic approach to managing the complex parameter space required for Dreamer training. This includes hyperparameters for neural networks, training schedules, and environment-specific settings:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE_CONFIG["Base Configuration<br/>Default Parameters"]
        MODEL_CONFIG["Model Configuration<br/>Network Architectures"]
        TRAINING_CONFIG["Training Configuration<br/>Learning Parameters"]
        ENV_CONFIG["Environment Configuration<br/>Task-Specific Settings"]
    end
    
    subgraph "Parameter Categories"
        HYPERPARAMS["Hyperparameters<br/>Learning Rates, Batch Sizes"]
        ARCHITECTURE["Architecture Parameters<br/>Network Dimensions"]
        OBJECTIVES["Objective Parameters<br/>Loss Weights, Discounts"]
    end
    
    BASE_CONFIG --> MODEL_CONFIG
    BASE_CONFIG --> TRAINING_CONFIG
    BASE_CONFIG --> ENV_CONFIG
    
    MODEL_CONFIG --> ARCHITECTURE
    TRAINING_CONFIG --> HYPERPARAMS
    ENV_CONFIG --> OBJECTIVES
```

**Configuration System Structure**

The configuration system enables flexible experimentation by allowing parameter overrides through JSON specifications and supporting different parameter sets for various experimental conditions.

Sources: [dreamer/scripts/__init__.py:19-21]()

## Task Definition System

The `tasks` module defines environment configurations and task-specific parameters that guide how Dreamer agents interact with different domains:

```mermaid
graph LR
    subgraph "Task Definition Components"
        TASK_REGISTRY["Task Registry<br/>Available Environments"]
        ENV_SPECS["Environment Specifications<br/>Observation/Action Spaces"]
        REWARD_CONFIGS["Reward Configurations<br/>Task-Specific Objectives"]
    end
    
    subgraph "Environment Integration"
        BATCH_ENV["TFBatchEnv/PyBatchEnv<br/>Parallel Execution"]
        WRAPPERS["Environment Wrappers<br/>Preprocessing Pipeline"]
        DUMMY_ENV["DummyEnv<br/>Testing Environment"]
    end
    
    TASK_REGISTRY --> ENV_SPECS
    ENV_SPECS --> REWARD_CONFIGS
    REWARD_CONFIGS --> BATCH_ENV
    BATCH_ENV --> WRAPPERS
    WRAPPERS --> DUMMY_ENV
```

**Task Definition and Environment Integration**

The task system bridges between abstract task definitions and the concrete environment implementations used during training and evaluation.

Sources: [dreamer/scripts/__init__.py:19-21]()

## Training Pipeline Integration

The training system integrates with the broader Dreamer architecture through well-defined interfaces that separate concerns between configuration, execution, and learning:

```mermaid
flowchart TD
    subgraph "Entry Point"
        CMD["Command Line<br/>dreamer.scripts.train"]
        PARAMS["--params JSON<br/>Configuration Override"]
    end
    
    subgraph "Training System"
        CONFIG_SYS["configs module<br/>Parameter Management"]
        TASK_SYS["tasks module<br/>Environment Setup"] 
        TRAIN_SYS["train module<br/>Training Loop"]
    end
    
    subgraph "Core Learning"
        DATA_COLLECT["Data Collection<br/>Environment Interaction"]
        MODEL_TRAIN["Model Training<br/>World Model Learning"]
        IMAGINATION["Imagination Training<br/>Action/Value Learning"]
    end
    
    CMD --> PARAMS
    PARAMS --> CONFIG_SYS
    CONFIG_SYS --> TASK_SYS
    TASK_SYS --> TRAIN_SYS
    
    TRAIN_SYS --> DATA_COLLECT
    DATA_COLLECT --> MODEL_TRAIN
    MODEL_TRAIN --> IMAGINATION
    
    IMAGINATION -.-> MODEL_TRAIN
    MODEL_TRAIN -.-> DATA_COLLECT
```

**Complete Training Pipeline Flow**

This pipeline demonstrates how the training system coordinates the three-phase learning process: data collection from environments, world model training on collected experience, and imagination-based training of action and value models in latent space.

Sources: [dreamer/scripts/__init__.py:19-21]()

## Package Structure and Exports

The `dreamer.scripts` package follows a clean modular design that exposes its three core components through the package's `__init__.py` file:

```python
# Package exports from dreamer/scripts/__init__.py
from . import configs
from . import tasks  
from . import train
```

This structure enables users to access training functionality through well-defined entry points:

- **`dreamer.scripts.train`**: Main training execution
- **`dreamer.scripts.configs`**: Configuration management utilities
- **`dreamer.scripts.tasks`**: Task and environment definitions

The modular organization supports extensibility and testing by isolating configuration management from training execution and environment setup.

Sources: [dreamer/scripts/__init__.py:19-21]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/scripts/configs.py](dreamer/scripts/configs.py)

</details>



## Purpose and Scope

The Configuration System provides comprehensive parameter management for the Dreamer reinforcement learning framework. It centralizes all hyperparameters, model architectures, training schedules, and environment settings into a unified configuration object that drives the entire training pipeline.

This system handles configuration for model components (see [5](#5) for model details), network architectures (see [6](#6) for network details), training objectives (see [8.2](#8.2) for objective functions), and environment tasks (see [4](#4) for control system details).

## Configuration Architecture Overview

The configuration system follows a hierarchical structure where a base configuration object is progressively built through specialized configuration functions.

```mermaid
graph TD
    A["make_config(params)"] --> B["_data_processing()"]
    A --> C["_model_components()"]
    A --> D["_tasks()"]
    A --> E["_loss_functions()"]
    A --> F["_training_schedule()"]
    
    B --> G["config.batch_shape"]
    B --> H["config.preprocess_fn"]
    B --> I["config.data_loader"]
    
    C --> J["config.encoder"]
    C --> K["config.heads"]
    C --> L["config.cell (RSSM)"]
    
    D --> M["config.train_tasks"]
    D --> N["config.test_tasks"]
    D --> O["config.gradient_heads"]
    
    E --> P["config.optimizers"]
    E --> Q["config.loss_scales"]
    E --> R["config.imagination_horizon"]
    
    F --> S["config.train_collects"]
    F --> T["config.test_collects"]
    F --> U["config.random_collects"]
```

**Configuration Building Flow**
The `make_config` function orchestrates the entire configuration process by calling specialized configuration builders in sequence.

Sources: [dreamer/scripts/configs.py:112-137]()

## Configuration Defaults and Presets

The system provides predefined configuration presets for different training scenarios and algorithms.

| Preset | Description | Key Parameters |
|--------|-------------|----------------|
| `dreamer` | Standard Dreamer algorithm | Policy sampling/mode planners, value + action heads |
| `actor` | Actor-only variant | Policy planners, action head only |
| `planet` | PlaNet baseline | CEM planner, no learned policy |
| `debug` | Development/testing | Reduced model sizes, fast training |
| `pcont` | Probabilistic continuation | Enhanced episode termination handling |
| `discrete` | Discrete action spaces | OneHot distributions, epsilon-greedy exploration |
| `atari` | Atari game environments | Extended episode lengths, life handling |

```mermaid
graph LR
    A["DEFAULTS"] --> B["dreamer"]
    A --> C["actor"] 
    A --> D["planet"]
    A --> E["debug"]
    A --> F["pcont"]
    A --> G["discrete"]
    A --> H["atari"]
    
    B --> I["Policy Sampling<br/>Value + Action Heads<br/>train_action_noise: 0.3"]
    C --> J["Policy Mode<br/>Action Head Only<br/>No Value Learning"]
    D --> K["CEM Planning<br/>No Policy Heads<br/>Pure Model-Based"]
    E --> L["Small Models<br/>Fast Training<br/>Debug Parameters"]
```

**Preset Selection and Merging**
Default presets are applied before user parameters, allowing selective override of specific settings while maintaining preset foundations.

Sources: [dreamer/scripts/configs.py:41-109](), [dreamer/scripts/configs.py:115-119]()

## Configuration Building Process

The configuration building process transforms user parameters into a comprehensive configuration object through a series of specialized builders.

```mermaid
flowchart TD
    A["User Parameters"] --> B["tools.AttrDict()"]
    B --> C["Apply Defaults"]
    C --> D["_data_processing()"]
    D --> E["_model_components()"] 
    E --> F["_tasks()"]
    F --> G["_loss_functions()"]
    G --> H["_training_schedule()"]
    H --> I["Validate Parameters"]
    I --> J["Final Config Object"]
    
    subgraph "Validation"
        I --> K["Check Untouched Params"]
        K --> L["Mark Runtime Keys"]
        L --> M["Raise KeyError if Unused"]
    end
```

**Parameter Validation and Error Handling**
The system tracks parameter usage and raises errors for unused configuration overrides, ensuring all provided parameters are valid and consumed.

Sources: [dreamer/scripts/configs.py:127-136]()

## Model Component Configuration

Model components are configured through the `_model_components` function, which sets up neural network architectures, encoders, and prediction heads.

```mermaid
graph TB
    subgraph "Network Architecture"
        A["config.activation"] --> B["ACTIVATIONS mapping"]
        C["config.num_layers"] --> D["Network Depth"]
        E["config.num_units"] --> F["Layer Width"]
    end
    
    subgraph "Encoders"
        G["encoder param"] --> H{"Encoder Type?"}
        H -->|"conv"| I["networks.conv.encoder"]
        H -->|"proprio"| J["networks.proprio.encoder"]
    end
    
    subgraph "Prediction Heads"
        K["config.heads"] --> L["value head"]
        K --> M["action head"] 
        K --> N["image head"]
        K --> O["task-specific heads"]
    end
    
    subgraph "Core Model"
        P["model param"] --> Q{"Model Type?"}
        Q -->|"rssm"| R["models.RSSM"]
        R --> S["config.cell"]
    end
    
    I --> K
    J --> K
    B --> R
```

**Head Network Configuration**
Each prediction head is configured with specific parameters for its output distribution, layer count, and activation functions.

| Head Type | Purpose | Distribution Options |
|-----------|---------|---------------------|
| `value` | State value estimation | `normal` (default) |
| `action` | Policy distribution | `tanh_normal_tanh`, `onehot_score` |
| `image` | Visual reconstruction | Fixed standard deviation |
| Task-specific | Environment observations | Varies by component |

Sources: [dreamer/scripts/configs.py:171-256]()

## Task and Environment Configuration

Task configuration manages environment setup, observation processing, and action space coordination across multiple environments.

```mermaid
graph TD
    A["params.tasks"] --> B["tasks_lib functions"]
    B --> C["train_tasks"]
    B --> D["test_tasks"]
    
    E["Multi-task Setup"] --> F["Common Action Spaces"]
    F --> G["PadActions Wrapper"]
    F --> H["SelectObservations Wrapper"]
    
    C --> I["Environment Constructors"]
    D --> I
    I --> J["control.wrappers"]
    
    K["State Components"] --> L["Automatic Head Creation"]
    L --> M["config.heads"]
    L --> N["config.loss_scales"]
    
    G --> O["Unified Task Interface"]
    H --> O
```

**Multi-Task Environment Coordination**
When multiple tasks are configured, the system automatically creates unified action spaces and applies consistent observation wrappers to ensure compatibility.

Sources: [dreamer/scripts/configs.py:259-300]()

## Training Schedule Configuration

Training schedule configuration defines data collection patterns, optimization schedules, and checkpointing behavior.

```mermaid
graph TB
    subgraph "Collection Schedules"
        A["train_collects"] --> B["Active Collection"]
        C["test_collects"] --> B
        D["random_collects"] --> E["Initial Collection"]
    end
    
    subgraph "Planner Configuration"
        F["planner type"] --> G{"Planner?"}
        G -->|"cem"| H["cross_entropy_method"]
        G -->|"policy_sample"| I["action_head_policy"]
        G -->|"policy_mode"| J["action_head_policy"]
    end
    
    subgraph "Exploration Configuration"
        K["action_noise_scale"] --> L["Exploration Schedule"]
        M["action_noise_type"] --> N["Noise Distribution"]
        O["action_noise_ramp"] --> P["Decay Schedule"]
    end
    
    B --> Q["Data Collection Tasks"]
    H --> Q
    I --> Q
    J --> Q
    L --> Q
```

**Data Collection Configuration**
The system supports flexible data collection schedules with different planners, exploration strategies, and collection frequencies for training and testing phases.

| Collection Type | Purpose | Configuration |
|----------------|---------|---------------|
| `random_collects` | Initial seed data | Fixed episodes/steps per task |
| `train_collects` | Active learning data | Configurable collection frequency |
| `test_collects` | Evaluation data | Policy evaluation without exploration |

Sources: [dreamer/scripts/configs.py:376-436](), [dreamer/scripts/configs.py:439-459](), [dreamer/scripts/configs.py:497-517]()

## Integration with Other Systems

The configuration system integrates deeply with all other Dreamer components, providing centralized parameter management across the entire framework.

```mermaid
graph LR
    A["Configuration System"] --> B["dreamer.models"]
    A --> C["dreamer.networks"] 
    A --> D["dreamer.control"]
    A --> E["dreamer.tools"]
    A --> F["dreamer.scripts.tasks"]
    A --> G["dreamer.scripts.objectives"]
    
    B --> H["RSSM Parameters"]
    C --> I["Network Architecture"]
    D --> J["Agent Configuration"]
    E --> K["Utility Functions"]
    F --> L["Environment Setup"]
    G --> M["Objective Functions"]
    
    subgraph "Runtime Integration"
        N["make_config()"] --> O["Training Script"]
        O --> P["Model Construction"]
        O --> Q["Environment Creation"]
        O --> R["Training Loop"]
    end
```

**Configuration Binding and Tools Integration**
The system extensively uses `tools.bind` to create partially applied functions with configuration parameters, enabling flexible component instantiation throughout the framework.

Sources: [dreamer/scripts/configs.py:23-28](), [dreamer/scripts/configs.py:144-166]()

---

# Page: Objective Functions

# Objective Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/scripts/objectives.py](dreamer/scripts/objectives.py)

</details>



This document covers the objective function implementations in Dreamer, which define how reward and value calculations are performed during planning and training phases. These functions serve as the optimization targets for the planning algorithms and provide the reward signals that guide agent behavior.

For information about planning algorithms that use these objectives, see [Planning Algorithms](#4.2). For details about temporal difference learning components, see [Temporal Difference Learning](#4.5).

## Purpose and Scope

Objective functions in Dreamer transform latent state representations into scalar values that can be optimized by planning algorithms. They bridge the gap between the world model's internal state representations and the reward/value signals needed for decision making. The system provides two main objective functions:

- **Simple reward objectives** that extract predicted rewards from the world model
- **Composite reward-value objectives** that combine reward predictions with value estimates using temporal difference methods

## Architecture Overview

The objective functions operate within Dreamer's latent imagination framework, where planning and evaluation occur in the compressed latent space rather than raw observations.

**Objective Function Flow in Dreamer**
```mermaid
graph TD
    State["`state`<br/>Latent State Representation"] --> Features["`graph.cell.features_from_state()`<br/>Feature Extraction"]
    Features --> RewardHead["`graph.heads.reward()`<br/>Reward Prediction"]
    Features --> ValueHead["`graph.heads.value()`<br/>Value Prediction"]
    
    RewardHead --> RewardMean["`reward.mean()`<br/>Expected Reward"]
    ValueHead --> ValueMean["`value.mean()`<br/>Expected Value"]
    
    RewardMean --> SimpleObj["`reward()`<br/>Simple Objective"]
    
    RewardMean --> TDCalc["`td.lambda_return()`<br/>Temporal Difference Return"]
    ValueMean --> TDCalc
    ValueMean --> ValueRamp["`tools.schedule.linear()`<br/>Value Ramp Scheduling"]
    ValueRamp --> TDCalc
    
    TDCalc --> CompositeObj["`reward_value()`<br/>Composite Objective"]
    
    SimpleObj --> Planning["`Planning Algorithms`"]
    CompositeObj --> Planning
```

**Sources:** [dreamer/scripts/objectives.py:25-43]()

## Core Objective Functions

### Simple Reward Objective

The `reward` function provides the most basic objective calculation, extracting predicted rewards directly from the world model's reward head.

**Implementation Flow**
```mermaid
graph LR
    Input["`state`"] --> Extract["`graph.cell.features_from_state(state)`"]
    Extract --> Predict["`graph.heads.reward(features)`"]
    Predict --> Mean["`reward.mean()`"]
    Mean --> Sum["`tf.reduce_sum(reward, 1)`"]
    Sum --> Output["`Scalar Reward`"]
```

The function performs these operations:
1. Extracts feature representations from the latent state using the world model cell
2. Passes features through the reward prediction head to get reward distributions
3. Takes the mean of the reward distribution to get expected values
4. Sums rewards across the time dimension to produce scalar objectives

**Sources:** [dreamer/scripts/objectives.py:25-28]()

### Composite Reward-Value Objective

The `reward_value` function implements a more sophisticated objective that combines immediate rewards with future value estimates using temporal difference learning.

**Components and Data Flow**
```mermaid
graph TD
    State["`state`"] --> Features["`features_from_state()`"]
    
    Features --> RewardHead["`heads.reward(features)`"]
    Features --> ValueHead["`heads.value(features)`"]
    
    RewardHead --> RewardMean["`reward.mean()`"]
    ValueHead --> ValueMean["`value.mean()`"]
    
    ValueMean --> Ramp["`tools.schedule.linear(graph.step, value_ramp)`"]
    Ramp --> RampedValue["`Ramped Value`"]
    
    RewardMean --> TDReturn["`td.lambda_return()`"]
    RampedValue --> TDReturn
    
    subgraph "TD Parameters"
        Discount["`planner_discount: 0.99`"]
        Lambda["`planner_lambda: 0.95`"]
    end
    
    Discount --> TDReturn
    Lambda --> TDReturn
    
    TDReturn --> FirstStep["`return_[:, 0]`"]
```

Key components include:

| Component | Purpose | Default Value |
|-----------|---------|---------------|
| `reward.mean()` | Expected immediate rewards | N/A |
| `value.mean()` | Expected future value | N/A |
| `tools.schedule.linear()` | Value ramp scheduling | Based on `objective_value_ramp` |
| `td.lambda_return()` | Temporal difference calculation | Uses `planner_discount` and `planner_lambda` |

The function implements these steps:
1. Extracts features from the latent state
2. Computes both reward and value predictions from the respective heads
3. Applies linear scheduling to gradually ramp up value contribution during training
4. Combines rewards and values using lambda-return temporal difference learning
5. Returns the first-step return as the objective value

**Sources:** [dreamer/scripts/objectives.py:31-42]()

## Parameter Configuration

The objective functions accept configurable parameters that control their behavior:

| Parameter | Function | Default | Purpose |
|-----------|----------|---------|---------|
| `objective_value_ramp` | `reward_value` | 0 | Controls value contribution ramping |
| `planner_discount` | `reward_value` | 0.99 | Discount factor for future rewards |
| `planner_lambda` | `reward_value` | 0.95 | Lambda parameter for TD(λ) returns |

These parameters are typically provided through the configuration system and can be tuned for different environments and tasks.

**Sources:** [dreamer/scripts/objectives.py:35-40]()

## Integration with Planning System

**Objective Function Usage in Planning Context**
```mermaid
graph TD
    subgraph "Planning Phase"
        States["`Imagined States`<br/>From World Model"] --> ObjFunc["`Objective Functions`<br/>reward() or reward_value()"]
        ObjFunc --> ObjValues["`Objective Values`<br/>Scalar Targets"]
    end
    
    subgraph "Planning Algorithms"
        ObjValues --> CEM["`Cross-Entropy Method`"]
        ObjValues --> Policy["`Policy Planning`"]
    end
    
    subgraph "Action Selection"
        CEM --> Actions["`Optimized Actions`"]
        Policy --> Actions
    end
    
    Actions --> Environment["`Environment Execution`"]
```

The objective functions serve as the optimization targets for planning algorithms, transforming abstract latent states into concrete values that can guide action selection. They enable the planning system to evaluate different action sequences in the imagination space without requiring actual environment interaction.

**Sources:** [dreamer/scripts/objectives.py:25-43]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/scripts/fileutil_fetch.py](dreamer/scripts/fileutil_fetch.py)
- [dreamer/scripts/sync.py](dreamer/scripts/sync.py)

</details>



This section covers the file management and synchronization utilities provided in the Dreamer training system. These utilities support development workflows, experimental data management, and code synchronization tasks. The utilities are located in the `dreamer.scripts` module and provide command-line tools for common file operations during training and development.

For information about the broader training system configuration, see [Configuration System](#8.1). For training objective functions, see [Objective Functions](#8.2).

## File Management Architecture

The Dreamer utilities consist of two primary tools that handle different aspects of file management during training and development workflows.

### Utility Components

```mermaid
graph TB
    subgraph "File Management Utilities"
        FFU["fileutil_fetch.py<br/>Parallel File Copying"]
        SYNC["sync.py<br/>Directory Synchronization"]
    end
    
    subgraph "Core Operations"
        PATTERN["Pattern Matching<br/>Regex File Selection"]
        PARALLEL["Parallel Execution<br/>Threading Semaphore"]
        HEADERS["Header Management<br/>Copyright/License"]
        TREE["Source Tree Copy<br/>Recursive Directory Sync"]
    end
    
    subgraph "Use Cases"
        EXP["Experimental Data<br/>Records Collection"]
        DEV["Development Workflow<br/>Code Synchronization"]
        ARCHIVE["Data Archival<br/>Selective File Copy"]
    end
    
    FFU --> PATTERN
    FFU --> PARALLEL
    SYNC --> HEADERS
    SYNC --> TREE
    
    PATTERN --> EXP
    PATTERN --> ARCHIVE
    PARALLEL --> EXP
    HEADERS --> DEV
    TREE --> DEV
```

Sources: [dreamer/scripts/fileutil_fetch.py:1-84](), [dreamer/scripts/sync.py:1-102]()

## Parallel File Fetching

The `fileutil_fetch.py` utility provides high-performance file copying with pattern matching and parallel execution capabilities.

### File Fetching Workflow

```mermaid
flowchart TD
    START["Command Line Args<br/>--indir, --outdir, --pattern"]
    
    subgraph "Pattern Matching"
        SCAN["sh.fileutil.ls('-R', indir)<br/>Recursive File Listing"]
        FILTER["re.compile(pattern).search()<br/>Regex Pattern Filtering"]
    end
    
    subgraph "Command Preparation"
        RELATIVE["pathlib.Path().relative_to()<br/>Calculate Relative Paths"]
        MKDIR["destination.parent.mkdir()<br/>Create Directory Structure"]
        BAKE["sh.fileutil.cp.bake()<br/>Prepare Copy Commands"]
    end
    
    subgraph "Parallel Execution"
        SEM["threading.Semaphore(parallel)<br/>Control Concurrency"]
        EXEC["execute_commands()<br/>Background Thread Execution"]
        WAIT["command.wait()<br/>Collect Results"]
    end
    
    START --> SCAN
    SCAN --> FILTER
    FILTER --> RELATIVE
    RELATIVE --> MKDIR
    MKDIR --> BAKE
    BAKE --> SEM
    SEM --> EXEC
    EXEC --> WAIT
```

Sources: [dreamer/scripts/fileutil_fetch.py:46-66]()

### Key Parameters and Patterns

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `--parallel` | `100` | Number of concurrent file operations |
| `--pattern` | `.*/(return\|length)/records.jsonl$` | Regex for experimental data files |
| `--overwrite` | `False` | Whether to overwrite existing files |
| `--subdir` | `True` | Create subdirectory based on input directory name |

The default pattern `.*/(return|length)/records.jsonl$` specifically targets experimental result files from training runs, indicating this tool is designed for collecting training metrics and performance data.

Sources: [dreamer/scripts/fileutil_fetch.py:74-83]()

## Directory Synchronization

The `sync.py` utility provides comprehensive directory synchronization with automatic header management for Python source code.

### Synchronization Operations

```mermaid
graph TB
    subgraph "Source Analysis"
        FIND_SRC["find_source_files(source_dir)<br/>Glob *.py Files"]
        INFER_SRC["infer_headers(source_dir)<br/>Extract Copyright Headers"]
    end
    
    subgraph "Target Analysis"
        FIND_TGT["find_source_files(target_dir)<br/>Discover Existing Files"]
        INFER_TGT["infer_headers(target_dir)<br/>Detect Header Format"]
    end
    
    subgraph "Synchronization Logic"
        COPY["copy_source_tree()<br/>Add/Override/Remove Files"]
        ADD_HDR["add_headers()<br/>Apply Headers if Missing"]
        REM_HDR["remove_headers()<br/>Strip Headers if Unneeded"]
    end
    
    FIND_SRC --> COPY
    INFER_SRC --> ADD_HDR
    FIND_TGT --> COPY
    INFER_TGT --> REM_HDR
    
    COPY --> ADD_HDR
    COPY --> REM_HDR
```

Sources: [dreamer/scripts/sync.py:29-94]()

### Header Management System

The synchronization tool automatically detects and manages copyright headers in Python files. The header detection algorithm processes files to identify comment blocks at the beginning of files:

```mermaid
flowchart LR
    FILE["Python Source File"]
    
    subgraph "Header Detection"
        LINE1["Check Line 0<br/>line.startswith('#')"]
        CONTINUE["Continue Until<br/>Non-Comment Line"]
        EXTRACT["Extract Header Lines<br/>Store as List"]
    end
    
    subgraph "Header Operations"
        ADD["add_headers()<br/>Prepend to Files"]
        REMOVE["remove_headers()<br/>Strip from Files"]
        MATCH["Compare Headers<br/>text[:len(header)] == header"]
    end
    
    FILE --> LINE1
    LINE1 --> CONTINUE
    CONTINUE --> EXTRACT
    EXTRACT --> ADD
    EXTRACT --> REMOVE
    EXTRACT --> MATCH
```

Sources: [dreamer/scripts/sync.py:45-76]()

## Command-Line Interface

Both utilities provide comprehensive command-line interfaces for integration into development and training workflows.

### fileutil_fetch.py Usage

```bash
python dreamer/scripts/fileutil_fetch.py \
  --indir /path/to/experiments \
  --outdir /path/to/archive \
  --pattern ".*/(return|length)/records.jsonl$" \
  --parallel 50 \
  --overwrite False
```

### sync.py Usage

```bash
python dreamer/scripts/sync.py \
  --source /path/to/source/dreamer \
  --target /path/to/target/dreamer
```

The utilities support boolean parameters through a custom parsing function that accepts `'True'` and `'False'` string values.

Sources: [dreamer/scripts/fileutil_fetch.py:69-84](), [dreamer/scripts/sync.py:98-102]()

## Integration with Training Workflow

These utilities serve specific roles in the broader Dreamer training and development ecosystem:

### Experimental Data Management

The `fileutil_fetch.py` tool is specifically designed to collect experimental results from distributed training runs. The default pattern targets:
- `return/records.jsonl` - Training episode returns
- `length/records.jsonl` - Episode length statistics

This enables researchers to aggregate results from multiple experimental runs for analysis and comparison.

### Development Code Management

The `sync.py` tool facilitates code synchronization between development environments while maintaining consistent licensing headers. This is particularly useful for:
- Synchronizing experimental code modifications
- Maintaining code consistency across research environments
- Ensuring proper licensing headers are applied uniformly

Sources: [dreamer/scripts/fileutil_fetch.py:76-78](), [dreamer/scripts/sync.py:79-95]()

---

# Page: Repository Information

# Repository Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides essential information for developers working with the Dreamer repository, including contribution guidelines, development workflows, and community standards. This covers repository-level processes and requirements rather than code implementation details.

For specific licensing terms and author information, see [License and Authors](#9.1).

## Contributing Guidelines

The Dreamer project follows standard Google open source contribution practices. All contributions require a Contributor License Agreement (CLA) and code review through GitHub pull requests.

### Contributor License Agreement

All contributions must be accompanied by a signed CLA. Contributors retain copyright to their contributions while granting permission for use and redistribution as part of the project. The CLA process is managed through Google's CLA system and typically only needs to be completed once across all Google open source projects.

### Code Review Process

All code submissions, including those from project members, require review before merging. The project uses GitHub's pull request system for code reviews, following standard GitHub workflows for proposing, discussing, and incorporating changes.

**Development Workflow Diagram**

```mermaid
flowchart TD
    DEV["Developer"] --> FORK["Fork Repository"]
    FORK --> CLONE["Clone Fork Locally"]
    CLONE --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Implement Changes"]
    CODE --> TEST["Run Tests Locally"]
    TEST --> COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    PR --> CLA["Sign CLA if needed"]
    CLA --> REVIEW["Code Review Process"]
    REVIEW --> APPROVE["Approval by Maintainers"]
    APPROVE --> MERGE["Merge to Main"]
    
    REVIEW --> CHANGES["Request Changes"]
    CHANGES --> CODE
```

Sources: [CONTRIBUTING.md:1-29]()

## Community Standards

The project adheres to Google's Open Source Community Guidelines, which establish standards for respectful collaboration and inclusive participation in the development community.

### Repository Structure for Contributors

Understanding the repository organization helps contributors identify where to make changes and how different components interact during development.

**Repository Organization for Development**

```mermaid
graph TB
    subgraph "Repository Root"
        CONTRIB["CONTRIBUTING.md"]
        README["README.md"]
        LICENSE["LICENSE"]
        SETUP["setup.py"]
    end
    
    subgraph "Source Code"
        DREAMER["dreamer/"]
        INIT["dreamer/__init__.py"]
        CONTROL["dreamer/control/"]
        MODELS["dreamer/models/"]
        NETWORKS["dreamer/networks/"]
        SCRIPTS["dreamer/scripts/"]
        TOOLS["dreamer/tools/"]
        TRAINING["dreamer/training/"]
        DIST["dreamer/distributions/"]
    end
    
    subgraph "Development Files"
        TESTS["tests/"]
        DOCS["docs/"]
        EXAMPLES["examples/"]
    end
    
    CONTRIB --> |"guides"| DREAMER
    README --> |"documents"| DREAMER
    SETUP --> |"installs"| DREAMER
    
    INIT --> CONTROL
    INIT --> MODELS
    INIT --> NETWORKS
    INIT --> SCRIPTS
    INIT --> TOOLS
    INIT --> TRAINING
    INIT --> DIST
```

Sources: [CONTRIBUTING.md:1-29]()

## Development Workflow

### Pull Request Requirements

| Requirement | Description |
|-------------|-------------|
| CLA | Contributor License Agreement must be signed |
| Review | All changes require review by project maintainers |
| Testing | Code should include appropriate tests |
| Documentation | Changes should be documented as needed |
| Guidelines | Must follow Google's Open Source Community Guidelines |

### Code Review Criteria

The code review process evaluates contributions based on:

- **Correctness**: Code functions as intended and handles edge cases appropriately
- **Style**: Follows established coding conventions and formatting standards
- **Architecture**: Changes fit well within the existing system design
- **Testing**: Adequate test coverage for new functionality
- **Documentation**: Clear documentation for complex changes or new features

### Contribution Types

The repository accepts various types of contributions:

- **Bug Fixes**: Corrections to existing functionality
- **Feature Additions**: New capabilities that enhance the system
- **Documentation**: Improvements to code documentation and guides
- **Performance**: Optimizations and efficiency improvements
- **Refactoring**: Code structure improvements without functional changes

**Contribution Process Flow**

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant F as "Fork Repository"
    participant PR as "Pull Request"
    participant R as "Reviewer"
    participant M as "Main Repository"
    
    C->>F: Fork and clone
    C->>F: Create feature branch
    C->>F: Implement changes
    C->>F: Run local tests
    C->>PR: Create pull request
    PR->>R: Notify reviewers
    R->>PR: Review code
    
    alt Changes needed
        R->>C: Request modifications
        C->>F: Make changes
        C->>PR: Update pull request
        PR->>R: Re-review
    else Approved
        R->>M: Approve for merge
        M->>M: Merge changes
    end
```

Sources: [CONTRIBUTING.md:18-23]()

## Repository Maintenance

### Issue Management

The project uses GitHub Issues for tracking bugs, feature requests, and other development tasks. Contributors can participate by:

- Reporting bugs with detailed reproduction steps
- Suggesting new features with clear use cases
- Participating in discussions on existing issues
- Contributing fixes or implementations for open issues

### Release Process

While specific release procedures are not detailed in the available documentation, the project follows standard practices for open source releases with proper versioning and change documentation.

### Community Engagement

The project encourages community participation through:

- **Code Contributions**: Direct improvements to the codebase
- **Issue Reporting**: Identifying and documenting problems
- **Documentation**: Enhancing project documentation
- **Discussion**: Participating in technical discussions and planning

Sources: [CONTRIBUTING.md:27-28]()

---

# Page: License and Authors

# License and Authors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)

</details>



This document provides licensing terms and copyright information for the Dreamer reinforcement learning codebase. It covers the Apache 2.0 license under which the code is distributed, identifies the copyright holders, and explains the permissions and obligations for using and redistributing the software.

## Licensing Terms

The Dreamer codebase is distributed under the Apache License, Version 2.0. This is a permissive open source license that allows for both commercial and non-commercial use, modification, and distribution of the software.

### Apache 2.0 License Overview

The Apache 2.0 license grants users the following permissions:
- **Use**: Run the software for any purpose
- **Modify**: Create derivative works based on the original code
- **Distribute**: Share copies of the original or modified software
- **Private Use**: Use the software privately without sharing modifications
- **Commercial Use**: Use the software for commercial purposes

### Key Obligations

Users must comply with the following requirements:
- **Include License**: Provide a copy of the Apache 2.0 license with any distribution
- **State Changes**: Clearly indicate any modifications made to the original files
- **Preserve Notices**: Retain all copyright, patent, trademark, and attribution notices
- **Include Notice File**: If present, include the NOTICE file in distributions

### License Application to Codebase Components

```mermaid
graph TD
    subgraph "Apache 2.0 Licensed Components"
        DREAMER["dreamer Package<br/>Main codebase"]
        CONTROL["dreamer.control<br/>Agent control & simulation"]
        MODELS["dreamer.models<br/>RSSM & base models"]
        NETWORKS["dreamer.networks<br/>Neural architectures"]
        SCRIPTS["dreamer.scripts<br/>Training & configuration"]
        TOOLS["dreamer.tools<br/>Utilities"]
        TRAINING["dreamer.training<br/>Training logic"]
        DISTRIBUTIONS["dreamer.distributions<br/>OneHot & TanhNormal"]
    end
    
    LICENSE["Apache License 2.0<br/>Full text in LICENSE file"]
    
    LICENSE --> DREAMER
    LICENSE --> CONTROL
    LICENSE --> MODELS
    LICENSE --> NETWORKS
    LICENSE --> SCRIPTS
    LICENSE --> TOOLS
    LICENSE --> TRAINING
    LICENSE --> DISTRIBUTIONS
```

**Sources:** [LICENSE:1-202]()

## Copyright Holders and Authors

The copyright and authorship information for the Dreamer codebase is documented in the AUTHORS file. The project has two primary copyright entities.

### Copyright Structure

```mermaid
graph TB
    subgraph "Copyright Holders"
        GOOGLE["Google LLC<br/>Primary copyright holder"]
        DANIJAR["Danijar Hafner<br/>Individual author"]
    end
    
    subgraph "Codebase"
        DREAMER_CODE["Dreamer Codebase<br/>github.com/google-research/dreamer"]
    end
    
    GOOGLE --> DREAMER_CODE
    DANIJAR --> DREAMER_CODE
    
    NOTE["Note: Full contributor list<br/>available in source control<br/>revision history"]
    
    DREAMER_CODE -.-> NOTE
```

### Primary Authors

| Entity | Role | Notes |
|--------|------|-------|
| Google LLC | Primary copyright holder | Corporate copyright holder |
| Danijar Hafner | Individual author | Listed for copyright purposes |

**Important Note**: The AUTHORS file explicitly states that it "does not necessarily list everyone who has contributed code, since in some cases, their employer may be the copyright holder." The complete list of contributors can be found in the source control revision history.

**Sources:** [AUTHORS:1-8]()

## License Compliance Guidelines

### For Users

When using the Dreamer codebase, you must:

1. **Retain License Information**: Keep the LICENSE file with any distribution
2. **Preserve Copyright Notices**: Maintain all existing copyright and attribution notices
3. **Document Changes**: If you modify the code, clearly indicate what files were changed

### For Redistributors

When redistributing the software (original or modified):

1. **Include Full License**: Provide the complete Apache 2.0 license text
2. **Maintain Attribution**: Keep all copyright notices from the original work
3. **State Modifications**: Prominently note any changes made to original files
4. **Include NOTICE**: If a NOTICE file exists, include it in distributions

### Patent Grant

The Apache 2.0 license includes an explicit patent grant from contributors to users. This grant:
- Covers patents necessarily infringed by the contribution
- Is irrevocable under normal circumstances
- Terminates if you initiate patent litigation against the work

**Sources:** [LICENSE:67-88]()

## File References

The licensing and authorship information is contained in two primary files:

- **License Text**: [LICENSE:1-202]() - Contains the complete Apache License 2.0 text
- **Author Information**: [AUTHORS:1-8]() - Lists copyright holders for legal purposes

Both files are located in the root directory of the repository and should be preserved in any distribution or derivative work.