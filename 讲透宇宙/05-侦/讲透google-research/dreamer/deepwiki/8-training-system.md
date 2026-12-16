<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 8 Training System · fetched 2026-11-24 -->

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

