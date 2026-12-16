<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robomimic · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/overview.md](docs/introduction/overview.md)

</details>



## Purpose and Scope

This page provides a high-level introduction to the **robomimic** framework, explaining its purpose, core capabilities, and system architecture. It serves as the entry point for understanding how the framework's components work together to enable robot learning from demonstration.

For detailed information about specific subsystems:
- Installation instructions: see [Installation](#1.1)
- Detailed architecture diagrams: see [Architecture Overview](#1.2)
- Getting started with training: see [Quick Start](#1.3)
- Observation processing system: see [Observation Processing](#2)
- Dataset management: see [Datasets](#3)
- Environment integration: see [Environments](#4)
- Algorithm implementations: see [Algorithms](#5)
- Training pipeline: see [Training](#6)

## What is robomimic?

**robomimic** is a framework for **robot learning from demonstration** (also known as imitation learning). It provides a complete pipeline for training robot policies from offline demonstration datasets, ranging from standardized benchmark tasks to custom robot manipulation scenarios.

The framework is designed around three core principles:

1. **Accessibility**: Standardized datasets and high-quality algorithm implementations lower the barrier to entry for robot learning research
2. **Reproducibility**: Configuration-driven experiments ensure results can be replicated and compared fairly
3. **Extensibility**: Modular architecture allows researchers to add new algorithms, observation encoders, and environments

Sources: [README.md:36-38](), [docs/introduction/overview.md:14-16]()

## Core Capabilities

The framework provides four major capability areas:

| Capability | Description | Key Components |
|------------|-------------|----------------|
| **Standardized Datasets** | HDF5 datasets with demonstrations from simulation and real robots, including proficient human (PH), multi-human (MH), machine-generated (MG), and paired datasets | `DATASET_REGISTRY`, download scripts, dataset tools |
| **Algorithm Suite** | Implementations of imitation learning and offline RL algorithms including BC, BC-RNN, HBC, IRIS, BCQ, CQL, TD3-BC, IQL, Diffusion Policy | `robomimic.algo` module, algorithm factory |
| **Modular Observation Processing** | Support for multi-modal observations (RGB, depth, proprioception, language) with configurable encoders and augmentation | `robomimic.utils.obs_utils`, encoder cores, randomizers |
| **Flexible Training Workflow** | Configuration system, hyperparameter sweeps, visualization tools, checkpoint management | `train.py`, config system, utilities |

Sources: [README.md:40-63](), [docs/introduction/overview.md:18-56]()

## System Architecture

The following diagram shows the major systems in robomimic and their relationships:

```mermaid
graph TB
    subgraph DataLayer["Data Layer"]
        DATASET_REGISTRY["DATASET_REGISTRY<br/>(dataset_registry.py)"]
        HDF5["HDF5 Datasets<br/>(demonstrations.hdf5)"]
        SequenceDataset["SequenceDataset<br/>(dataset.py)"]
    end
    
    subgraph ConfigSystem["Configuration System"]
        config_factory["config_factory()<br/>(config.py)"]
        BaseConfig["BaseConfig<br/>(base_config.py)"]
        Templates["JSON Templates<br/>(exps/templates/)"]
    end
    
    subgraph ObsProcessing["Observation Processing"]
        obs_utils["ObsUtils Module<br/>(obs_utils.py)"]
        OBS_MODALITIES["OBS_KEYS_TO_MODALITIES<br/>global registry"]
        ObservationEncoder["ObservationEncoder<br/>(obs_nets.py)"]
        ENCODER_CORES["OBS_ENCODER_CORES<br/>VisualCore, ScanCore"]
    end
    
    subgraph EnvLayer["Environment Layer"]
        EnvBase["EnvBase<br/>(env_base.py)"]
        EnvRobosuite["EnvRobosuite<br/>(env_robosuite.py)"]
        create_env["EnvUtils.create_env_<br/>from_metadata()"]
    end
    
    subgraph AlgoFramework["Algorithm Framework"]
        algo_factory["algo_factory()<br/>(algo.py)"]
        Algo["Algo base class"]
        BC["BC, HBC, IRIS, etc.<br/>(bc.py, hbc.py, iris.py)"]
    end
    
    subgraph Training["Training & Deployment"]
        train_py["train.py<br/>main training script"]
        run_epoch["run_epoch()"]
        RolloutPolicy["RolloutPolicy<br/>(file_utils.py)"]
    end
    
    DATASET_REGISTRY --> HDF5
    HDF5 --> SequenceDataset
    
    Templates --> config_factory
    config_factory --> BaseConfig
    
    obs_utils --> OBS_MODALITIES
    OBS_MODALITIES --> ENCODER_CORES
    ENCODER_CORES --> ObservationEncoder
    
    HDF5 -.->|"env_args metadata"| create_env
    create_env --> EnvRobosuite
    EnvRobosuite --> EnvBase
    
    BaseConfig --> train_py
    SequenceDataset --> train_py
    EnvBase --> train_py
    
    algo_factory --> Algo
    Algo --> BC
    BC --> train_py
    
    train_py --> run_epoch
    train_py --> RolloutPolicy
    ObservationEncoder --> BC
    obs_utils --> train_py
```

**Key System Interactions:**

- **Data Layer** manages dataset downloads via `DATASET_REGISTRY` and provides PyTorch data loading through `SequenceDataset`
- **Configuration System** uses `config_factory()` to instantiate `BaseConfig` objects from JSON templates or programmatic specifications
- **Observation Processing** maintains global registries (`OBS_KEYS_TO_MODALITIES`, `OBS_ENCODER_CORES`) and provides `ObservationEncoder` for multi-modal feature extraction
- **Environment Layer** wraps simulators through `EnvBase` interface, with `EnvRobosuite` handling robosuite integration
- **Algorithm Framework** uses `algo_factory()` to instantiate algorithm classes (`BC`, `HBC`, `IRIS`, etc.) that inherit from base class hierarchies
- **Training & Deployment** orchestrates everything through `train.py`, which calls `run_epoch()` for training and uses `RolloutPolicy` for evaluation

Sources: [robomimic/algo/__init__.py](), [robomimic/config/config.py](), [robomimic/utils/obs_utils.py](), [robomimic/envs/env_base.py](), [robomimic/scripts/train.py]()

## End-to-End Workflow

The following diagram illustrates the complete workflow from downloading datasets to deploying trained policies:

```mermaid
flowchart LR
    subgraph Stage1["1. Dataset Preparation"]
        download["download_datasets.py<br/>--tasks lift can square"]
        hdf5_file["task_dataset.hdf5<br/>demos_0, demos_1, ..."]
        extract["dataset_states_to_obs.py<br/>extract image observations"]
    end
    
    subgraph Stage2["2. Configuration"]
        select_algo["Select algorithm:<br/>bc, bc_rnn, hbc, iris"]
        create_config["config_factory(algo_name)<br/>returns BaseConfig"]
        json_template["OR: exps/templates/<br/>bc.json template"]
        set_params["config.observation.modalities<br/>config.train.data<br/>config.algo.*"]
    end
    
    subgraph Stage3["3. Initialization (train.py)"]
        init_obs["initialize_obs_utils_<br/>with_config()"]
        load_data["SequenceDataset()<br/>from HDF5"]
        create_env_train["create_env_from_metadata()<br/>using dataset attrs"]
        create_model["algo_factory()<br/>instantiate Algo"]
    end
    
    subgraph Stage4["4. Training Loop"]
        fetch_batch["DataLoader yields<br/>(obs, actions, ...)"]
        process_obs["process_obs_dict()<br/>normalize, augment"]
        forward["algo.train_on_batch()<br/>compute loss"]
        backward["optimizer.step()<br/>update weights"]
        eval_rollout["rollout_with_stats()<br/>in environment"]
        checkpoint["save_model()<br/>best_model.pth"]
    end
    
    subgraph Stage5["5. Deployment"]
        load_ckpt["policy, ckpt_dict =<br/>FileUtils.policy_from_checkpoint()"]
        wrap_policy["RolloutPolicy(policy)<br/>with obs normalization"]
        get_action["policy.get_action(obs)<br/>→ action"]
        eval_env["Environment rollout<br/>compute success rate"]
    end
    
    download --> hdf5_file
    hdf5_file --> extract
    
    select_algo --> create_config
    json_template --> create_config
    create_config --> set_params
    
    set_params --> init_obs
    extract --> load_data
    hdf5_file --> create_env_train
    init_obs --> create_model
    
    load_data --> fetch_batch
    create_env_train --> eval_rollout
    create_model --> forward
    
    fetch_batch --> process_obs
    process_obs --> forward
    forward --> backward
    backward --> eval_rollout
    eval_rollout --> checkpoint
    checkpoint --> fetch_batch
    
    checkpoint --> load_ckpt
    load_ckpt --> wrap_policy
    wrap_policy --> get_action
    get_action --> eval_env
```

**Workflow Stages:**

1. **Dataset Preparation**: Download datasets using registry-based scripts, optionally extract observations from simulation states
2. **Configuration**: Select algorithm and create configuration via factory or JSON template, set observation modalities and hyperparameters
3. **Initialization**: `train.py` initializes observation utilities (populating global registries), loads datasets, creates environments from metadata, instantiates algorithm
4. **Training Loop**: Batch fetching, observation processing (normalization + augmentation), forward/backward passes, periodic evaluation rollouts, checkpoint saving
5. **Deployment**: Load checkpoint with `FileUtils.policy_from_checkpoint()`, wrap in `RolloutPolicy` with normalization, evaluate in environment

Sources: [robomimic/scripts/train.py](), [robomimic/scripts/download_datasets.py](), [robomimic/utils/file_utils.py](), [robomimic/scripts/dataset_states_to_obs.py]()

## Key Components

### Observation Processing System

The observation processing system is the most critical component in robomimic, handling multi-modal sensor data through a registry-based architecture.

**Key Code Entities:**
- `robomimic.utils.obs_utils` - Global state module with registries
- `OBS_KEYS_TO_MODALITIES` - Maps observation keys to modality types
- `OBS_ENCODER_CORES` - Registry of encoder core classes (`VisualCore`, `ScanCore`)
- `ImageModality`, `DepthModality`, `ScanModality`, `LowDimModality` - Modality processing classes
- `ObservationEncoder` - Composes encoders for observation dictionaries
- `ObservationGroupEncoder` - Handles multiple observation groups (obs, goal, subgoal)

The system uses `__init_subclass__` hooks for automatic registration when modality and encoder classes are defined. During initialization, `initialize_obs_utils_with_config()` populates the global registries based on configuration.

For detailed information, see [Observation Processing](#2).

Sources: [robomimic/utils/obs_utils.py](), [robomimic/models/obs_core.py](), [robomimic/models/obs_nets.py]()

### Dataset System

The dataset system provides standardized access to demonstration data through HDF5 files and PyTorch-compatible data loaders.

**Key Code Entities:**
- `DATASET_REGISTRY` in `robomimic/utils/dataset_registry.py` - Maps tasks to download URLs
- `SequenceDataset` in `robomimic/utils/dataset.py` - Main dataset class with HDF5 reading, frame stacking, sequence sampling
- `MetaDataset` - Combines multiple `SequenceDataset` instances with weighted sampling
- `download_datasets.py` - Script for downloading from HuggingFace and Stanford servers
- Dataset tools: `playback_dataset.py`, `dataset_states_to_obs.py`, `filter_dataset_size.py`

Datasets store demonstrations in HDF5 format with groups for each demo containing observations, actions, states, rewards, and metadata.

For detailed information, see [Datasets](#3).

Sources: [robomimic/utils/dataset.py](), [robomimic/utils/dataset_registry.py](), [robomimic/scripts/download_datasets.py]()

### Environment Layer

The environment layer provides a unified interface to multiple simulation platforms through the `EnvBase` abstract class.

**Key Code Entities:**
- `EnvBase` in `robomimic/envs/env_base.py` - Abstract interface with `step()`, `reset()`, `render()`, `get_observation()`
- `EnvRobosuite` in `robomimic/envs/env_robosuite.py` - Wrapper for robosuite v0.3 through v1.5
- `EnvUtils.create_env_from_metadata()` - Factory method to reconstruct environments from dataset metadata
- `serialize()` and `deserialize()` methods for environment state management

Environments are automatically instantiated during training from metadata stored in HDF5 datasets (`env_name`, `env_type`, `env_version`, `env_kwargs`).

For detailed information, see [Environments](#4).

Sources: [robomimic/envs/env_base.py](), [robomimic/envs/env_robosuite.py](), [robomimic/envs/env_utils.py]()

### Algorithm Framework

The algorithm framework provides a hierarchical base class system with automatic registration for extensibility.

**Key Code Entities:**
- `Algo` in `robomimic/algo/algo.py` - Base class with training loop, networks, optimizers
- `PolicyAlgo`, `ValueAlgo`, `PlannerAlgo`, `HierarchicalAlgo` - Specialized base classes
- Concrete implementations: `BC`, `BC_RNN`, `HBC`, `IRIS`, `BCQ`, `CQL`, `TD3_BC`, `IQL`
- `algo_factory()` - Factory function for instantiating algorithms by string name
- `@register_algo_factory_func` - Decorator for automatic registration
- `REGISTERED_ALGO_FACTORY_FUNCS` - Global registry dictionary

Algorithms implement `train_on_batch()` for training, `get_action()` for inference, and `log_info()` for metrics logging.

For detailed information, see [Algorithms](#5).

Sources: [robomimic/algo/algo.py](), [robomimic/algo/bc.py](), [robomimic/algo/hbc.py](), [robomimic/algo/iris.py]()

### Configuration System

The configuration system provides hierarchical, type-safe configuration management with backward compatibility.

**Key Code Entities:**
- `BaseConfig` in `robomimic/config/base_config.py` - Root configuration class
- `config_factory()` in `robomimic/config/config.py` - Factory for creating configs by algorithm name
- Configuration sections: `experiment`, `train`, `observation`, `algo`, `meta`
- `lock()` and `unlock()` methods for immutability during training
- Template JSONs in `robomimic/exps/templates/`

Configurations are fully serializable to JSON and can be restored to ensure reproducibility. The system supports algorithm-specific config subclasses (e.g., `BCConfig`, `HBCConfig`).

For detailed information, see [Configuration System](#6.1).

Sources: [robomimic/config/base_config.py](), [robomimic/config/config.py](), [robomimic/config/bc_config.py]()

### Training Infrastructure

The training infrastructure orchestrates the complete training pipeline from initialization to checkpointing.

**Key Code Entities:**
- `train.py` in `robomimic/scripts/train.py` - Main training script
- `run_epoch()` - Function executing one training epoch with batched updates
- `rollout_with_stats()` - Evaluation function performing environment rollouts
- `save_model()` - Checkpoint saving with best model tracking
- `TrainUtils.run_rollout()` - Single trajectory rollout function
- TensorBoard and WandB integration for experiment logging

The training script follows this lifecycle: parse arguments → create config → initialize obs_utils → load datasets → create environment → instantiate model → training loop → evaluation → checkpointing.

For detailed information, see [Training Pipeline](#6.2).

Sources: [robomimic/scripts/train.py](), [robomimic/utils/train_utils.py]()

### Deployment Utilities

The deployment utilities enable loading trained policies and running evaluations.

**Key Code Entities:**
- `FileUtils.policy_from_checkpoint()` in `robomimic/utils/file_utils.py` - Loads policy and config from checkpoint
- `RolloutPolicy` - Wrapper class adding observation normalization for deployment
- `run_trained_agent.py` - Script for evaluating saved checkpoints
- `get_action()` interface - Standardized method for policy inference

The `RolloutPolicy` wrapper handles observation normalization using statistics computed during training, ensuring consistent preprocessing between training and deployment.

For detailed information, see [File Utilities and Checkpoints](#7.1).

Sources: [robomimic/utils/file_utils.py](), [robomimic/scripts/run_trained_agent.py]()

## Design Philosophy

The robomimic framework embodies several key design principles:

### Configuration-Driven Experiments

All experiments are fully specified by configuration objects (or JSON files), eliminating hardcoded paths and parameters. This enables:
- **Reproducibility**: Experiments can be exactly replicated from config files
- **Hyperparameter Sweeps**: Systematic exploration via `ConfigGenerator` tools
- **Version Control**: Configurations can be tracked in git alongside code

Sources: [robomimic/config/base_config.py](), [robomimic/scripts/config_gen/]()

### Registry-Based Extensibility

Components self-register via metaclass hooks (`__init_subclass__`), allowing new functionality without modifying core code:
- Observation modalities register to `OBS_KEYS_TO_MODALITIES`
- Encoder cores register to `OBS_ENCODER_CORES`
- Algorithms register to `REGISTERED_ALGO_FACTORY_FUNCS`

Sources: [robomimic/utils/obs_utils.py:87-95](), [robomimic/algo/algo.py:72-86]()

### Separation of Concerns

The framework maintains clear boundaries between:
- **Data**: HDF5 datasets with standardized format
- **Observation Processing**: Modality-specific transformations and encoding
- **Algorithms**: Policy/value function learning with minimal assumptions
- **Environments**: Simulator-agnostic interface
- **Training**: Orchestration without algorithm-specific logic

This modularity allows each component to evolve independently.

### Multi-Modal by Design

The observation processing system is architected for heterogeneous sensor data from the ground up:
- Modality classes handle type-specific processing (RGB, depth, lidar, proprioception, language)
- Encoder cores compose backbone networks with pooling strategies
- Observation networks aggregate multiple encoder outputs
- Configuration specifies which modalities to use without code changes

Sources: [robomimic/utils/obs_utils.py](), [robomimic/models/obs_nets.py]()

## Getting Started

To begin using robomimic:

1. **Installation**: Follow the setup instructions in [Installation](#1.1) to install robomimic and its dependencies
2. **Quick Start**: Complete the [Quick Start](#1.3) guide to download a dataset, train a BC policy, and evaluate it
3. **Architecture**: Review the [Architecture Overview](#1.2) for detailed system diagrams and component relationships
4. **Datasets**: Explore available datasets and download options in [Datasets](#3)
5. **Training**: Learn about the configuration system and training workflow in [Training](#6)

For implementation details of specific subsystems, refer to the dedicated pages for [Observation Processing](#2), [Environments](#4), [Algorithms](#5), and [Utilities](#7).

## Project Context

**robomimic** is part of the [ARISE Initiative](https://github.com/ARISE-Initiative) (Advancing Robot Intelligence through Simulated Environments), developed by researchers at the Stanford Vision and Learning Lab and collaborating institutions. The framework supports both research and educational use cases in robot learning.

The project is actively maintained with regular updates including new algorithms (Diffusion Policy, BC-Transformer, IQL), datasets (MimicGen, real-world manipulation), and features (multi-dataset training, language conditioning, pretrained visual representations).

For research using this framework, please cite:
```bibtex
@inproceedings{robomimic2021,
  title={What Matters in Learning from Offline Human Demonstrations for Robot Manipulation},
  author={Ajay Mandlekar and Danfei Xu and Josiah Wong and Soroush Nasiriany and Chen Wang and Rohun Kulkarni and Li Fei-Fei and Silvio Savarese and Yuke Zhu and Roberto Mart\'{i}n-Mart\'{i}n},
  booktitle={Conference on Robot Learning (CoRL)},
  year={2021}
}
```

Sources: [README.md:88-105](), [docs/introduction/overview.md:135-152]()

---

