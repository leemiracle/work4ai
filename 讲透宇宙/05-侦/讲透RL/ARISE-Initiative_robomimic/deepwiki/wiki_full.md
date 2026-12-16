# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/datasets/robomimic_v0.1.md](docs/datasets/robomimic_v0.1.md)
- [docs/index.rst](docs/index.rst)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/hyperparam_scan.md](docs/tutorials/hyperparam_scan.md)
- [setup.py](setup.py)

</details>



This page explains how to install robomimic, a modular framework for robot learning from demonstration. We'll cover the basic installation process, required dependencies, optional simulator installations, and methods to verify your setup is working correctly. For information on getting started with robomimic after installation, see [Quick Start](#1.2).

## Requirements

Before installing robomimic, ensure you have the following:

- Mac OS X or Linux operating system
- Python >= 3.6 (Python 3.8.0 is recommended)
- Either conda or virtualenv for environment management (conda is used in examples)

## Installation Process

### Step 1: Create and Activate a Conda Environment

```bash
conda create -n robomimic_venv python=3.8.0
conda activate robomimic_venv
```

Sources: [docs/introduction/installation.md:14-19]()

### Step 2: Install PyTorch

PyTorch is a core dependency for robomimic. Installation commands vary by operating system:

**For Mac OS X**:
```bash
conda install pytorch==2.0.0 torchvision==0.15.1 -c pytorch
```

**For Linux**:
```bash
conda install pytorch==2.0.0 torchvision==0.15.1 -c pytorch
```

Sources: [docs/introduction/installation.md:22-52]()

### Step 3: Install Robomimic

You can install robomimic either from source (recommended) or via pip:

**Option 1: Install from source (recommended)**:
```bash
cd <PATH_TO_YOUR_INSTALL_DIRECTORY>
git clone https://github.com/ARISE-Initiative/robomimic.git
cd robomimic
pip install -e .
```

**Option 2: Install via pip**:
```bash
pip install robomimic
```

Sources: [docs/introduction/installation.md:55-83]()

## Installation Workflow

**Robomimic Installation Diagram**

```mermaid
flowchart TB
    subgraph "Prerequisites"
        A["Python >= 3.6"]
        B["Conda or Virtualenv"]
        C["Operating System (Mac OS X or Linux)"]
    end
    
    subgraph "Environment Setup"
        D["Create conda environment"]
        E["Activate environment"]
    end
    
    subgraph "Core Dependencies"
        F["Install PyTorch"]
        G["Install robomimic package"]
    end
    
    subgraph "Optional Components"
        H["Install robosuite"]
        I["Install D4RL"]
        J["Install documentation tools"]
    end
    
    subgraph "Verification"
        K["Run simple test"]
        L["Run thorough tests"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
    G --> K
    K --> L
```

Sources: [docs/introduction/installation.md](), [setup.py:13-44]()

## Dependencies

Robomimic has several dependencies that are automatically installed when you install the package. These are defined in the `setup.py` file:

| Category | Dependencies |
|----------|-------------|
| Core | numpy, h5py, psutil, tqdm, termcolor |
| Visualization | tensorboard, tensorboardX, imageio, imageio-ffmpeg, matplotlib |
| GPU Support | egl_probe, torch, torchvision |
| Data Management | huggingface_hub |

Sources: [setup.py:18-33]()

## Optional Simulator Installations

While the core robomimic package is sufficient for using the algorithms and utilities, you'll need additional simulator installations to run examples and work with the provided datasets.

### Robosuite Installation

Robosuite is required for running most robomimic examples and working with the released datasets:

```bash
# From source (recommended)
cd <PATH_TO_INSTALL_DIR>
git clone https://github.com/ARISE-Initiative/robosuite.git
cd robosuite
pip install -r requirements.txt

# OR via pip
pip install robosuite
```

For working with released datasets, it's recommended to use the `v1.5.1` branch:

```bash
git checkout v1.5.1
```

Sources: [docs/introduction/installation.md:102-134]()

### D4RL Installation

D4RL is useful for running some algorithms on D4RL datasets:

```bash
# Follow installation instructions at:
# https://github.com/rail-berkeley/d4rl
```

Sources: [docs/introduction/installation.md:137-146]()

## System Architecture

**Robomimic System Components & Dependencies**

```mermaid
graph TD
    subgraph "External Dependencies"
        PyTorch["PyTorch Core"]
        TorchVision["TorchVision"]
        Robosuite["Robosuite (Optional)"]
        D4RL["D4RL (Optional)"]
    end
    
    subgraph "Robomimic Core Framework"
        RMCORE["Robomimic Package"]
        Algorithms["Algorithms Module"]
        Datasets["Datasets Module"]
        Environments["Environments Module"]
        Models["Models Module"]
        Config["Configuration System"]
        Utils["Utilities"]
    end
    
    subgraph "Dataset Management"
        DATASET_REGISTRY["DATASET_REGISTRY"]
        MOMART_REGISTRY["MOMART_DATASET_REGISTRY"]
        DatasetLinks["Dataset Download Links"]
    end
    
    PyTorch --> RMCORE
    TorchVision --> RMCORE
    Robosuite --> Environments
    D4RL --> Environments
    
    RMCORE --> Algorithms
    RMCORE --> Datasets
    RMCORE --> Environments
    RMCORE --> Models
    RMCORE --> Config
    RMCORE --> Utils
    
    RMCORE --> DATASET_REGISTRY
    RMCORE --> MOMART_REGISTRY
    DATASET_REGISTRY --> DatasetLinks
    MOMART_REGISTRY --> DatasetLinks
```

Sources: [robomimic/__init__.py:1-169](), [setup.py:13-44]()

## Verifying Your Installation

After installing robomimic, you should verify that everything is working correctly:

### Basic Test

Run a quick debugging (dummy) training loop:

```bash
cd <PATH_TO_ROBOMIMIC_INSTALL_DIR>
python examples/train_bc_rnn.py --debug
```

### Thorough Test

For a more comprehensive test of algorithms and scripts (note this may take several minutes):

```bash
cd <PATH_TO_ROBOMIMIC_INSTALL_DIR>/tests
bash test.sh
```

The test script uses the test utilities in `robomimic/utils/test_utils.py` to verify the installation by:
1. Loading example datasets
2. Testing model creation and training
3. Verifying checkpointing and evaluation functionality

Sources: [docs/introduction/installation.md:149-164](), [robomimic/utils/test_utils.py:1-289]()

## Additional Installation for Development

If you plan to contribute to robomimic, you'll need to install additional dependencies for building documentation:

```bash
pip install -r requirements-docs.txt
```

To test documentation generation:

```bash
cd <PATH_TO_ROBOMIMIC_INSTALL_DIR>/docs
make clean
make apidoc
make html
cp -r images _build/html/
```

Sources: [docs/introduction/installation.md:166-183]()

## Working with Datasets

After installation, you may want to work with robomimic's datasets. These datasets are managed through a registry system defined in `robomimic/__init__.py`.

**Dataset Registry System**

```mermaid
graph LR
    subgraph "Dataset Registry System"
        Registry["DATASET_REGISTRY"]
        MomartRegistry["MOMART_DATASET_REGISTRY"]
        RegisterFunc["register_dataset_link()"]
        Links["HF_REPO_ID (Hugging Face)"]
    end
    
    subgraph "Dataset Types"
        RobotTask["Tasks (lift, can, etc.)"]
        DatasetType["Dataset Types (ph, mh, mg)"]
        HDF5Type["HDF5 Types (raw, low_dim, image)"]
    end
    
    subgraph "Dataset Processing"
        ProcessingScript["extract_obs_from_raw_datasets.sh"]
        StatesConverter["dataset_states_to_obs.py"]
    end
    
    Registry --> RobotTask
    RobotTask --> DatasetType
    DatasetType --> HDF5Type
    RegisterFunc --> Registry
    MomartRegistry --> RobotTask
    Links --> Registry
    
    ProcessingScript --> StatesConverter
    StatesConverter --> HDF5Type
```

Sources: [robomimic/__init__.py:3-169](), [robomimic/scripts/extract_obs_from_raw_datasets.sh:1-141]()

The script `extract_obs_from_raw_datasets.sh` demonstrates how to process raw robosuite datasets into low-dimensional state and image datasets. This may be useful if you need to create custom datasets for your research.

For more information on working with datasets, see the [Datasets](#3) section of the documentation.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/models/base_nets.py](robomimic/models/base_nets.py)
- [robomimic/models/obs_core.py](robomimic/models/obs_core.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/scripts/train.py](robomimic/scripts/train.py)
- [robomimic/utils/dataset.py](robomimic/utils/dataset.py)
- [robomimic/utils/obs_utils.py](robomimic/utils/obs_utils.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)
- [robomimic/utils/train_utils.py](robomimic/utils/train_utils.py)

</details>



## Purpose and Scope

This document provides a high-level overview of robomimic's system architecture, explaining how the major components fit together to enable robot learning from demonstration. We cover the architectural layers, key abstractions, global registry system, and data flow from datasets to trained policies.

For details on specific subsystems, see:
- Observation processing internals: [Observation Processing](#2)
- Dataset structure and loading: [Datasets](#3)
- Environment integration: [Environments](#4)
- Algorithm implementations: [Algorithms](#5)
- Training orchestration: [Training](#6)

## Architectural Layers

robomimic is organized into six main functional layers that work together to provide an end-to-end learning pipeline:

```mermaid
graph TB
    subgraph "1. Data Layer"
        HDF5["HDF5 Datasets<br/>SequenceDataset<br/>MetaDataset"]
        Registry["DATASET_REGISTRY<br/>download utilities"]
    end
    
    subgraph "2. Configuration Layer"
        ConfigFactory["config_factory()<br/>BaseConfig, GLConfig"]
        Templates["JSON templates<br/>exps/templates/"]
    end
    
    subgraph "3. Observation Processing Layer"
        ObsUtils["ObsUtils module<br/>Global registries:<br/>OBS_KEYS_TO_MODALITIES<br/>OBS_ENCODER_CORES<br/>OBS_RANDOMIZERS"]
        Modalities["Modality classes:<br/>ImageModality<br/>DepthModality<br/>LowDimModality"]
        Cores["EncoderCore:<br/>VisualCore<br/>ScanCore"]
    end
    
    subgraph "4. Environment Layer"
        EnvBase["EnvBase<br/>abstract interface"]
        EnvRobosuite["EnvRobosuite<br/>robosuite wrapper"]
        EnvUtils["EnvUtils.create_env_from_metadata()"]
    end
    
    subgraph "5. Algorithm Layer"
        AlgoFactory["algo_factory()<br/>REGISTERED_ALGO_FACTORY_FUNCS"]
        AlgoBase["Algo base classes:<br/>PolicyAlgo<br/>ValueAlgo<br/>HierarchicalAlgo"]
        Algorithms["BC, BCQ, CQL<br/>HBC, IRIS, TD3-BC, IQL"]
    end
    
    subgraph "6. Training & Deployment"
        TrainScript["train.py<br/>run_epoch()<br/>rollout_with_stats()"]
        RolloutPolicy["RolloutPolicy<br/>inference wrapper"]
        FileUtils["FileUtils<br/>checkpoint I/O"]
    end
    
    Registry --> HDF5
    Templates --> ConfigFactory
    ConfigFactory --> ObsUtils
    ConfigFactory --> TrainScript
    HDF5 --> TrainScript
    ObsUtils --> Modalities
    ObsUtils --> Cores
    Modalities --> Cores
    EnvBase --> EnvRobosuite
    EnvUtils --> EnvRobosuite
    AlgoFactory --> AlgoBase
    AlgoBase --> Algorithms
    TrainScript --> AlgoFactory
    TrainScript --> EnvUtils
    TrainScript --> ObsUtils
    Algorithms --> Cores
    TrainScript --> FileUtils
    FileUtils --> RolloutPolicy
    RolloutPolicy --> Algorithms
```

**Sources:** [robomimic/__init__.py:1-170](), [robomimic/scripts/train.py:1-434](), [robomimic/utils/obs_utils.py:1-50]()

### Layer Responsibilities

| Layer | Key Components | Primary Responsibility |
|-------|---------------|----------------------|
| **Data** | `SequenceDataset`, `MetaDataset`, `DATASET_REGISTRY` | HDF5 data loading, caching, normalization |
| **Configuration** | `config_factory()`, `BaseConfig` | Experiment specification, hyperparameter management |
| **Observation Processing** | `ObsUtils`, `EncoderCore`, `Modality` | Multi-modal sensor data processing via global registries |
| **Environment** | `EnvBase`, `EnvRobosuite`, `EnvUtils` | Simulation interface, state management |
| **Algorithm** | `algo_factory()`, `Algo`, `PolicyAlgo` | Policy/value learning implementations |
| **Training** | `train.py`, `run_epoch()`, `RolloutPolicy` | Training loop, evaluation, checkpointing |

**Sources:** [robomimic/utils/dataset.py:22-184](), [robomimic/config/__init__.py](), [robomimic/envs/env_base.py]()

## Core Architectural Patterns

### Global Registry System

The most critical architectural pattern in robomimic is the **global registry system** for observation processing. This enables automatic discovery and instantiation of modalities, encoders, and randomizers without manual registration.

```mermaid
graph LR
    subgraph "Global State (obs_utils.py)"
        KEYS["OBS_KEYS_TO_MODALITIES<br/>ObservationKeyToModalityDict"]
        MODS["OBS_MODALITIES_TO_KEYS<br/>dict"]
        CORES["OBS_ENCODER_CORES<br/>dict[str, class]"]
        RANDS["OBS_RANDOMIZERS<br/>dict[str, class]"]
        BACKBONES["OBS_ENCODER_BACKBONES<br/>dict[str, class]"]
    end
    
    subgraph "Registration via __init_subclass__"
        Modality["Modality.__init_subclass__()<br/>→ register_obs_key()"]
        EncoderCore["EncoderCore.__init_subclass__()<br/>→ register_encoder_core()"]
        Randomizer["Randomizer.__init_subclass__()<br/>→ register_randomizer()"]
        ConvBase["ConvBase.__init_subclass__()<br/>→ register_encoder_backbone()"]
    end
    
    subgraph "Initialization"
        InitConfig["initialize_obs_utils_with_config()"]
        InitSpecs["initialize_obs_utils_with_obs_specs()"]
        InitEncoder["initialize_default_obs_encoder()"]
    end
    
    Modality --> KEYS
    Modality --> MODS
    EncoderCore --> CORES
    Randomizer --> RANDS
    ConvBase --> BACKBONES
    InitConfig --> InitSpecs
    InitConfig --> InitEncoder
    InitSpecs --> KEYS
    InitSpecs --> MODS
    InitEncoder --> CORES
```

**Sources:** [robomimic/utils/obs_utils.py:18-66](), [robomimic/utils/obs_utils.py:224-250](), [robomimic/models/obs_core.py:41-53]()

The registries are populated through Python's `__init_subclass__` hook, which automatically calls registration functions when classes are defined:

- **`OBS_KEYS_TO_MODALITIES`**: Maps observation keys (e.g., `"agentview_image"`) to modality types (e.g., `"rgb"`)
- **`OBS_MODALITIES_TO_KEYS`**: Inverse mapping from modalities to observation keys
- **`OBS_ENCODER_CORES`**: Maps encoder names (`"VisualCore"`, `"ScanCore"`) to classes
- **`OBS_RANDOMIZERS`**: Maps randomizer names (`"CropRandomizer"`) to classes  
- **`OBS_ENCODER_BACKBONES`**: Maps backbone names (`"ResNet18Conv"`) to classes

**Sources:** [robomimic/utils/obs_utils.py:34-46](), [robomimic/models/base_nets.py:468-480](), [robomimic/models/obs_core.py:379-391]()

### Factory Pattern for Extensibility

robomimic uses factory functions extensively to enable string-based instantiation from configuration files:

```mermaid
graph TB
    subgraph "Configuration"
        ConfigJSON["config.json<br/>{algo_name: 'bc'}"]
    end
    
    subgraph "Factory Functions"
        ConfigFac["config_factory(algo_name)<br/>→ BaseConfig | GLConfig"]
        AlgoFac["algo_factory(algo_name, config)<br/>→ BC | HBC | IRIS | ..."]
        EnvCreate["EnvUtils.create_env_from_metadata()<br/>→ EnvRobosuite | EnvGibson"]
    end
    
    subgraph "Registration Decorators"
        RegAlgo["@register_algo_factory_func<br/>populates REGISTERED_ALGO_FACTORY_FUNCS"]
        RegConfig["@register_config<br/>populates CONFIG_FACTORY"]
    end
    
    subgraph "Concrete Implementations"
        BC["BC class"]
        HBC["HBC class"]
        EnvRobosuite["EnvRobosuite class"]
    end
    
    ConfigJSON --> ConfigFac
    ConfigJSON --> AlgoFac
    RegAlgo --> AlgoFac
    RegConfig --> ConfigFac
    ConfigFac --> AlgoFac
    AlgoFac --> BC
    AlgoFac --> HBC
    EnvCreate --> EnvRobosuite
```

**Sources:** [robomimic/config/__init__.py](), [robomimic/algo/__init__.py](), [robomimic/utils/env_utils.py]()

This design allows users to specify algorithms, configurations, and environments by name in JSON files, with automatic instantiation at runtime. New algorithms can be added by subclassing and decorating with `@register_algo_factory_func`.

**Sources:** [robomimic/algo/bc.py](), [robomimic/scripts/train.py:233-239]()

## Data Flow Through the System

The following diagram shows how data flows from HDF5 datasets through observation processing to trained policies:

```mermaid
graph TB
    subgraph "1. Dataset Storage"
        HDF5File["HDF5 File<br/>data/demo_0/obs/<br/>data/demo_0/actions/"]
    end
    
    subgraph "2. Data Loading"
        SeqDataset["SequenceDataset.__getitem__()<br/>- loads raw obs/actions<br/>- applies frame stacking<br/>- creates sequences"]
        DataLoader["PyTorch DataLoader<br/>- batching<br/>- multi-process workers"]
    end
    
    subgraph "3. Observation Processing"
        ProcessDict["ObsUtils.process_obs_dict()<br/>- uint8→float/255<br/>- HWC→CHW"]
        Normalize["ObsUtils.normalize_dict()<br/>- mean/std normalization"]
        Randomize["Randomizer.forward_in()<br/>- CropRandomizer<br/>- ColorRandomizer"]
    end
    
    subgraph "4. Encoding"
        ObsEncoder["ObservationEncoder<br/>- per-modality encoding"]
        VisualCore["VisualCore<br/>- backbone (ResNet, R3M)<br/>- pooling (SpatialSoftmax)"]
        MIMO["MIMO_MLP | RNN_MIMO_MLP<br/>- multi-input multi-output"]
    end
    
    subgraph "5. Policy"
        PolicyNet["Policy Network<br/>- actor (GMM, deterministic)<br/>- value (optional)"]
        Loss["Loss Computation<br/>- BC: NLL loss<br/>- RL: Q-learning variants"]
    end
    
    subgraph "6. Training"
        Optimizer["Optimizer.step()<br/>- update weights"]
        Checkpoint["save_model()<br/>- store to .pth"]
    end
    
    HDF5File --> SeqDataset
    SeqDataset --> DataLoader
    DataLoader --> ProcessDict
    ProcessDict --> Normalize
    Normalize --> Randomize
    Randomize --> ObsEncoder
    ObsEncoder --> VisualCore
    VisualCore --> MIMO
    MIMO --> PolicyNet
    PolicyNet --> Loss
    Loss --> Optimizer
    Optimizer --> Checkpoint
```

**Sources:** [robomimic/utils/dataset.py:297-333](), [robomimic/utils/obs_utils.py:347-359](), [robomimic/models/obs_nets.py](), [robomimic/utils/train_utils.py:507-640]()

### Data Pipeline Stages

1. **HDF5 Loading** ([robomimic/utils/dataset.py:242-249]()): `SequenceDataset` lazily opens HDF5 files and manages caching strategies (`"all"`, `"low_dim"`, or `None`)

2. **Sequence Creation** ([robomimic/utils/dataset.py:615-670]()): Extracts sequences with frame stacking and padding, applies temporal augmentation

3. **Observation Processing** ([robomimic/utils/obs_utils.py:324-359]()): Type-specific processing via `Modality` classes (e.g., `ImageModality.process_obs()` converts uint8 to float and swaps channels)

4. **Normalization** ([robomimic/utils/obs_utils.py:461-504]()): Applies dataset statistics to normalize observations

5. **Randomization** ([robomimic/models/obs_core.py:433-487]()): Applies augmentation (crops, color jitter) during training only

6. **Encoding** ([robomimic/models/obs_nets.py]()): Modality-specific encoders (visual, scan, low-dim) extract features

7. **Policy Forward Pass** ([robomimic/algo/bc.py]()): MIMO networks combine encoded observations to predict actions

**Sources:** [robomimic/utils/dataset.py:22-184](), [robomimic/utils/obs_utils.py:324-444]()

## Configuration-Driven Initialization

All major components are initialized from a hierarchical configuration object. The initialization sequence at training start is critical:

```mermaid
sequenceDiagram
    participant train.py
    participant ObsUtils
    participant FileUtils
    participant EnvUtils
    participant algo_factory
    participant Dataset
    
    train.py->>ObsUtils: initialize_obs_utils_with_config(config)
    ObsUtils->>ObsUtils: initialize_obs_utils_with_obs_specs()
    ObsUtils->>ObsUtils: initialize_default_obs_encoder()
    Note over ObsUtils: Populates OBS_KEYS_TO_MODALITIES<br/>OBS_MODALITIES_TO_KEYS<br/>DEFAULT_ENCODER_KWARGS
    
    train.py->>FileUtils: get_env_metadata_from_dataset()
    FileUtils-->>train.py: env_meta (env_name, env_kwargs)
    
    train.py->>FileUtils: get_shape_metadata_from_dataset()
    FileUtils-->>train.py: shape_meta (all_shapes, ac_dim)
    
    train.py->>Dataset: SequenceDataset(hdf5_path, obs_keys, ...)
    Dataset->>Dataset: load_demo_info()
    Dataset->>Dataset: normalize_obs()
    Dataset-->>train.py: trainset, validset
    
    train.py->>EnvUtils: create_env_from_metadata(env_meta)
    EnvUtils-->>train.py: env (EnvRobosuite instance)
    
    train.py->>algo_factory: algo_factory(algo_name, config, obs_key_shapes, ac_dim)
    algo_factory-->>train.py: model (BC | HBC | ... instance)
```

**Sources:** [robomimic/scripts/train.py:45-240](), [robomimic/utils/obs_utils.py:224-250](), [robomimic/utils/file_utils.py]()

### Key Initialization Steps

1. **ObsUtils Setup** ([robomimic/scripts/train.py:72]()): Parses config to populate global registries with observation modalities and encoder settings

2. **Metadata Extraction** ([robomimic/scripts/train.py:75-104]()): Reads environment configuration and observation shapes from HDF5 dataset attributes

3. **Dataset Creation** ([robomimic/scripts/train.py:157-158]()): Instantiates `SequenceDataset` or `MetaDataset` with caching and normalization

4. **Environment Creation** ([robomimic/scripts/train.py:116-152]()): Deserializes environment from metadata stored in dataset

5. **Model Instantiation** ([robomimic/scripts/train.py:233-239]()): Creates algorithm instance with observation encoders configured from global state

**Sources:** [robomimic/scripts/train.py:45-270]()

## Training Loop Architecture

The core training logic is encapsulated in the `run_epoch()` function, which is called for both training and validation:

```mermaid
graph TB
    subgraph "Main Training Loop (train.py)"
        Epoch["for epoch in range(num_epochs)"]
        RunTrain["TrainUtils.run_epoch(model, train_loader)"]
        RunValid["TrainUtils.run_epoch(model, valid_loader, validate=True)"]
        Rollout["TrainUtils.rollout_with_stats(policy, envs)"]
        SaveCkpt["FileUtils.save_model()"]
    end
    
    subgraph "run_epoch() Logic"
        FetchBatch["data_loader.__iter__()"]
        ProcessObs["ObsUtils.process_obs_dict()"]
        NormObs["ObsUtils.normalize_dict()"]
        ForwardPass["model.train_on_batch(batch)<br/>or model.log_info(batch)"]
        BackwardPass["loss.backward()<br/>optimizer.step()"]
    end
    
    subgraph "Rollout Logic"
        ResetEnv["env.reset()"]
        PolicyStart["policy.start_episode()"]
        GetAction["policy(ob=ob_dict)"]
        EnvStep["env.step(action)"]
        CheckSuccess["env.is_success()"]
    end
    
    Epoch --> RunTrain
    Epoch --> RunValid
    Epoch --> Rollout
    Epoch --> SaveCkpt
    
    RunTrain --> FetchBatch
    FetchBatch --> ProcessObs
    ProcessObs --> NormObs
    NormObs --> ForwardPass
    ForwardPass --> BackwardPass
    
    Rollout --> ResetEnv
    ResetEnv --> PolicyStart
    PolicyStart --> GetAction
    GetAction --> EnvStep
    EnvStep --> CheckSuccess
    CheckSuccess --> GetAction
```

**Sources:** [robomimic/scripts/train.py:297-431](), [robomimic/utils/train_utils.py:507-640](), [robomimic/utils/train_utils.py:275-387]()

The training loop orchestrates:
- **Training epochs** ([robomimic/utils/train_utils.py:507-566]()): Gradient updates on training data
- **Validation epochs** ([robomimic/scripts/train.py:333-350]()): Loss computation on held-out data
- **Rollout evaluation** ([robomimic/utils/train_utils.py:275-387]()): Policy execution in simulation for success rate metrics
- **Checkpointing** ([robomimic/utils/train_utils.py:697-750]()): Model saving based on validation loss or rollout performance

**Sources:** [robomimic/scripts/train.py:297-434](), [robomimic/utils/train_utils.py:507-750]()

## Deployment and Inference

Trained policies are wrapped for deployment using the `RolloutPolicy` class, which handles observation normalization and action denormalization:

```mermaid
graph LR
    subgraph "Checkpoint Loading"
        LoadCkpt["FileUtils.policy_from_checkpoint()<br/>- loads model weights<br/>- restores obs_normalization_stats"]
        CreateEnv["FileUtils.env_from_checkpoint()<br/>- deserializes environment"]
    end
    
    subgraph "RolloutPolicy Wrapper"
        RolloutPol["RolloutPolicy(model, obs_normalization_stats)"]
        StartEp["start_episode()<br/>- resets internal state"]
        GetAction["__call__(ob, goal)<br/>- process obs<br/>- normalize<br/>- forward pass<br/>- denormalize action"]
    end
    
    subgraph "Environment Interaction"
        EnvReset["env.reset()"]
        EnvStep["env.step(action)"]
        EnvObs["env.get_observation()"]
    end
    
    LoadCkpt --> RolloutPol
    CreateEnv --> EnvReset
    RolloutPol --> StartEp
    StartEp --> EnvReset
    EnvReset --> EnvObs
    EnvObs --> GetAction
    GetAction --> EnvStep
    EnvStep --> EnvObs
```

**Sources:** [robomimic/algo/__init__.py](), [robomimic/utils/file_utils.py](), [robomimic/utils/train_utils.py:275-387]()

The `RolloutPolicy` class ([robomimic/algo/__init__.py]()) provides a clean inference API:
- **Observation Processing**: Applies the same processing pipeline used during training
- **Normalization**: Uses stored statistics from training dataset
- **Action Space Handling**: Denormalizes actions and handles rotation representation conversions
- **State Management**: Maintains internal state for RNN-based policies

**Sources:** [robomimic/algo/__init__.py](), [robomimic/utils/file_utils.py]()

## Key Abstractions and Base Classes

### Module Hierarchy

robomimic defines several base classes that establish architectural contracts:

| Base Class | Location | Purpose | Key Methods |
|-----------|----------|---------|-------------|
| `Module` | [robomimic/models/base_nets.py:68-86]() | All neural networks | `output_shape(input_shape)` |
| `Algo` | [robomimic/algo/algo.py]() | All algorithms | `train_on_batch()`, `log_info()`, `get_action()` |
| `PolicyAlgo` | [robomimic/algo/algo.py]() | Policy learning | `get_action(obs)` |
| `ValueAlgo` | [robomimic/algo/algo.py]() | Value learning | `get_state_value()`, `get_state_action_value()` |
| `EnvBase` | [robomimic/envs/env_base.py]() | Environment interface | `step()`, `reset()`, `get_observation()` |
| `EncoderCore` | [robomimic/models/obs_core.py:33-54]() | Observation encoders | `forward()`, `output_shape()` |
| `Modality` | [robomimic/utils/obs_utils.py:744-900]() | Observation types | `process_obs()`, `unprocess_obs()` |

**Sources:** [robomimic/models/base_nets.py:68-86](), [robomimic/algo/algo.py](), [robomimic/envs/env_base.py](), [robomimic/models/obs_core.py:33-54](), [robomimic/utils/obs_utils.py:744-900]()

### Composition Patterns

robomimic uses composition heavily to build complex networks from simple components:

```mermaid
graph TB
    subgraph "Algorithm Level"
        BC["BC Algorithm<br/>(PolicyAlgo)"]
        HBC["HBC Algorithm<br/>(HierarchicalAlgo)"]
    end
    
    subgraph "Network Level"
        MIMO["MIMO_MLP<br/>multi-input multi-output"]
        RNN["RNN_MIMO_MLP<br/>recurrent variant"]
        ObsGroupEnc["ObservationGroupEncoder<br/>handles obs/goal/subgoal"]
    end
    
    subgraph "Encoder Level"
        ObsEnc["ObservationEncoder<br/>per-modality processing"]
        VisCore["VisualCore<br/>images"]
        ScanCore["ScanCore<br/>lidar scans"]
    end
    
    subgraph "Component Level"
        Backbone["ResNet18Conv | R3MConv<br/>feature extraction"]
        Pool["SpatialSoftmax | SpatialMeanPool<br/>spatial pooling"]
        Rand["CropRandomizer | ColorRandomizer<br/>augmentation"]
    end
    
    BC --> MIMO
    HBC --> MIMO
    MIMO --> ObsGroupEnc
    RNN --> ObsGroupEnc
    ObsGroupEnc --> ObsEnc
    ObsEnc --> VisCore
    ObsEnc --> ScanCore
    VisCore --> Backbone
    VisCore --> Pool
    ObsEnc --> Rand
```

**Sources:** [robomimic/models/obs_nets.py](), [robomimic/models/obs_core.py:61-187](), [robomimic/algo/bc.py]()

This compositional design allows:
- **Mix-and-match**: Different backbones, pooling strategies, and augmentation techniques
- **Multi-modal**: Different encoder types for RGB, depth, lidar, proprioception
- **Extensibility**: New components integrate seamlessly through base class contracts

**Sources:** [robomimic/models/obs_nets.py](), [robomimic/models/obs_core.py]()

## Summary

robomimic's architecture achieves modularity and extensibility through:

1. **Global Registry System**: Automatic component discovery via `__init_subclass__` hooks
2. **Factory Pattern**: String-based instantiation enabling configuration-driven experiments
3. **Layered Design**: Clear separation between data, observation processing, algorithms, and training
4. **Base Class Contracts**: Well-defined abstractions (`Module`, `Algo`, `EnvBase`) for extensibility
5. **Compositional Networks**: Building complex models from simple, reusable components

The central innovation is the observation processing system, which uses global state to coordinate multi-modal sensor processing across the entire codebase, enabling flexible experiment configuration without code changes.

**Sources:** [robomimic/utils/obs_utils.py:1-1387](), [robomimic/scripts/train.py:1-434](), [robomimic/config/__init__.py](), [robomimic/algo/__init__.py]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [robomimic/scripts/download_momart_datasets.py](robomimic/scripts/download_momart_datasets.py)

</details>



This guide provides a quick introduction to using the robomimic framework for training robot learning models from demonstration data. You'll learn how to download datasets, configure training parameters, train a simple model, and evaluate its performance. For more detailed information about specific components, refer to their dedicated pages in this documentation.

## Overview of Robomimic Workflow

The typical workflow in robomimic consists of loading demonstration data, configuring and training a learning algorithm, and then evaluating the trained model in an environment. Below is a high-level representation of this process:

```mermaid
flowchart LR
    A["Download/Prepare\nDataset"] --> B["Configure\nTraining"]
    B --> C["Train\nModel"]
    C --> D["Evaluate\nModel"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Sources: [examples/train_bc_rnn.py:405-462](), [examples/simple_train_loop.py:116-171]()

## Downloading Datasets

Robomimic provides pre-collected datasets for various tasks and environments. You can download these datasets using the provided scripts:

```bash
# Download the default expert table_setup_from_dishwasher dataset
python robomimic/scripts/download_momart_datasets.py

# Download expert datasets for all tasks
python robomimic/scripts/download_momart_datasets.py --tasks all --dataset_types expert

# Download sample datasets for all tasks (smaller files)
python robomimic/scripts/download_momart_datasets.py --tasks all --dataset_types sample
```

Sources: [robomimic/scripts/download_momart_datasets.py:1-47]()

## Basic Training Example

Let's walk through a basic example of training a BC-RNN (Behavior Cloning with Recurrent Neural Network) model:

```mermaid
flowchart TB
    A["Create Config"] --> B["Load Dataset"]
    B --> C["Initialize Model"]
    C --> D["Train Model"]
    D --> E["Save Model"]
    
    subgraph "Configuration"
    A --> A1["Specify Algorithm\n(BC, BC-RNN, HBC, etc.)"]
    A --> A2["Set Observation\nModalities"]
    A --> A3["Configure Network\nArchitecture"]
    A --> A4["Set Training\nParameters"]
    end
    
    subgraph "Training Loop"
    D --> D1["Process Batch"]
    D1 --> D2["Forward Pass"]
    D2 --> D3["Compute Loss"]
    D3 --> D4["Backward Pass"]
    D4 --> D5["Update Model"]
    D5 --> D1
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [examples/train_bc_rnn.py:28-402](), [examples/simple_train_loop.py:25-69](), [examples/simple_train_loop.py:72-102]()

### Running a Training Script

The simplest way to get started is using the provided example scripts:

```bash
# Run a quick training run for debugging
python examples/train_bc_rnn.py --debug

# Train on your own dataset
python examples/train_bc_rnn.py --dataset /path/to/dataset.hdf5 --output /path/to/output_dir
```

The training script will:
1. Create a configuration for BC-RNN algorithm
2. Load your dataset
3. Train a model
4. Evaluate the model periodically
5. Save model checkpoints and logs

Sources: [examples/train_bc_rnn.py:1-18]()

## Understanding the Key Components

### Dataset Structure

Robomimic uses HDF5 datasets containing demonstrations. The dataset contains:

- **Observations**: Robot states, images, etc.
- **Actions**: Control commands
- **Rewards**: Task rewards
- **Dones**: Episode termination flags

The dataset is loaded using the `SequenceDataset` class, which handles features like:
- Temporal sequence creation
- Frame stacking
- Observation normalization
- Filtering demonstrations

```mermaid
classDiagram
    class "SequenceDataset" {
        +hdf5_path: str
        +obs_keys: list
        +dataset_keys: list
        +seq_length: int
        +load_next_obs: bool
        +__getitem__(index): dict
    }
    
    class "DataLoader" {
        +dataset: SequenceDataset
        +batch_size: int
        +shuffle: bool
        +__iter__(): Iterator
    }
    
    "DataLoader" --> "SequenceDataset" : contains
```

Sources: [examples/simple_train_loop.py:25-69]()

### Configuration System

The configuration system lets you customize all aspects of the training process:

```python
# Create a default BC config
config = config_factory(algo_name="bc")

# Customize configuration parameters
config.experiment.name = "my_experiment"
config.train.data = "/path/to/dataset.hdf5" 
config.train.batch_size = 100
config.train.num_epochs = 2000
```

Key configuration categories include:
- **experiment**: Experiment name, validation settings, logging options
- **train**: Dataset path, batch size, learning rates
- **observation**: Input modalities (low_dim, rgb, depth, etc.)
- **algo**: Algorithm-specific parameters (network architecture, loss functions)

Sources: [examples/train_bc_rnn.py:342-403]()

### Algorithms

Robomimic supports multiple learning algorithms:

| Algorithm | Description |
|-----------|-------------|
| BC        | Standard Behavior Cloning |
| BC-RNN    | Behavior Cloning with RNN for temporal modeling |
| HBC       | Hierarchical Behavior Cloning with separate planner and actor |
| IRIS      | Vision-based hierarchical imitation learning |
| BCQ       | Batch-Constrained Q-learning for offline RL |
| CQL       | Conservative Q-Learning for offline RL |
| TD3-BC    | TD3 with behavior cloning regularization |

```mermaid
graph TD
    A["Algorithm Base"] --> B["BC/BC-RNN"]
    A --> C["Hierarchical Algorithms"]
    A --> D["Offline RL Algorithms"]
    
    C --> C1["HBC"]
    C --> C2["IRIS"]
    
    D --> D1["BCQ"]
    D --> D2["CQL"]
    D --> D3["TD3-BC"]
    
    subgraph "HBC Architecture"
        C1 --> E["Planner"]
        C1 --> F["Actor"]
        E --> |"Generates Subgoals"| F
    end
    
    subgraph "IRIS Architecture"
        C2 --> G["Value Planner"]
        C2 --> H["Actor"]
        G --> G1["Planner"]
        G --> G2["Value Function"]
        G --> |"Subgoals + Values"| H
    end
```

Sources: [robomimic/algo/hbc.py:1-345](), [robomimic/algo/iris.py:1-184]()

## Step-by-Step Example

Let's look at the detailed steps to train a model:

### 1. Create a Configuration

```python
from robomimic.config import config_factory

# Create a default BC-RNN config
config = config_factory(algo_name="bc")

# Set experiment parameters
config.experiment.name = "bc_rnn_example"
config.experiment.validate = True
config.experiment.logging.log_tb = True

# Set training data and output
config.train.data = "/path/to/dataset.hdf5"
config.train.output_dir = "/path/to/output"

# Set observation modalities
config.observation.modalities.obs.low_dim = [
    "robot0_eef_pos",
    "robot0_eef_quat",
    "robot0_gripper_qpos",
    "object",
]

# Configure RNN policy
config.algo.rnn.enabled = True
config.algo.rnn.horizon = 10
config.algo.rnn.hidden_dim = 400
```

Sources: [examples/train_bc_rnn.py:342-387]()

### 2. Initialize Training

```python
import robomimic.utils.torch_utils as TorchUtils
from robomimic.scripts.train import train

# Set torch device
device = TorchUtils.get_torch_device(try_to_use_cuda=config.train.cuda)

# Run training
train(config, device=device)
```

Sources: [examples/train_bc_rnn.py:458-462]()

### 3. Understanding the Training Process

During training, the following occurs:

1. **Data loading**: Batches are loaded from the dataset
2. **Batch processing**: Observations and actions are processed
3. **Model update**: Forward pass, loss computation, backward pass
4. **Evaluation**: Periodic model evaluation in the environment
5. **Checkpointing**: Saving model checkpoints

```mermaid
sequenceDiagram
    participant D as DataLoader
    participant M as Model
    participant E as Environment
    
    loop For each epoch
        loop For n gradient steps
            D->>M: Provide batch
            M->>M: process_batch_for_training()
            M->>M: train_on_batch()
            Note over M: Update model parameters
        end
        
        alt If evaluation time
            M->>E: Run rollouts
            E->>M: Return metrics
            Note over M: Log success rate, returns
        end
        
        alt If checkpoint time
            M->>M: Save model checkpoint
        end
    end
```

Sources: [examples/simple_train_loop.py:116-171]()

## Using Trained Models

After training, you can load a saved model for evaluation or deployment:

```python
from robomimic.algo import algo_factory
from robomimic.utils.file_utils import maybe_dict_from_checkpoint

# Load model checkpoint
ckpt_dict = maybe_dict_from_checkpoint("/path/to/model.pth")

# Create algorithm instance
algo = algo_factory(
    algo_name=ckpt_dict["algo_name"],
    config=ckpt_dict["config"],
    obs_key_shapes=ckpt_dict["obs_key_shapes"],
    ac_dim=ckpt_dict["ac_dim"],
    device="cuda",
)

# Load model parameters
algo.deserialize(ckpt_dict["model"])

# Use for inference
obs_dict = env.reset()
while True:
    action = algo.get_action(obs_dict)
    obs_dict, reward, done, info = env.step(action)
    if done:
        break
```

## Next Steps

Now that you have a basic understanding of robomimic, you can:

- Experiment with different algorithms (see [Algorithms](#5))
- Try different observation modalities (see [Observation Processing](#2))
- Use different datasets (see [Datasets](#3))
- Configure custom network architectures
- Implement your own algorithms

For more information about specific components of robomimic, refer to their dedicated sections in this documentation.

---

# Page: Observation Processing

# Observation Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/models/base_nets.py](robomimic/models/base_nets.py)
- [robomimic/models/obs_core.py](robomimic/models/obs_core.py)
- [robomimic/utils/obs_utils.py](robomimic/utils/obs_utils.py)

</details>



The observation processing system is the core component in robomimic for handling multi-modal sensor data. It transforms raw observations (images, depth maps, proprioceptive data, scans) into neural network inputs through a registry-based architecture that automatically routes different observation types through appropriate processing pipelines.

## Overview

The system uses a global registry architecture where observation modalities, encoder cores, randomizers, and backbone networks self-register via Python metaclass hooks. This enables configuration-driven observation processing without manual class registration.

**Core Processing Pipeline**

```mermaid
flowchart LR
    A["Raw Observations<br/>(HDF5/Environment)"] --> B["process_obs_dict()"]
    B --> C["Modality Processing<br/>ImageModality, DepthModality, etc."]
    C --> D["Randomizer<br/>CropRandomizer, ColorRandomizer"]
    D --> E["EncoderCore<br/>VisualCore, ScanCore"]
    E --> F["Feature Vector"]
    F --> G["Policy/Value Networks"]
```

**Key Components**

| Component | Purpose | Examples |
|-----------|---------|----------|
| Global Registries | Track available components via `__init_subclass__` hooks | `OBS_MODALITY_CLASSES`, `OBS_ENCODER_CORES`, `OBS_RANDOMIZERS`, `OBS_ENCODER_BACKBONES` |
| Modality Classes | Define type-specific preprocessing | `ImageModality`, `DepthModality`, `ScanModality`, `LowDimModality` |
| Encoder Cores | Combine backbone + pooling for feature extraction | `VisualCore`, `ScanCore` |
| Randomizers | Apply data augmentation during training | `CropRandomizer`, `ColorRandomizer`, `GaussianNoiseRandomizer` |
| Backbone Networks | CNN/Conv1D architectures for encoding | `ResNet18Conv`, `R3MConv`, `MVPConv`, `Conv1dBase` |

Sources: [robomimic/utils/obs_utils.py:1-66](), [robomimic/models/obs_core.py:1-53](), [robomimic/models/base_nets.py:461-480]()

## Global Registry System

The observation system uses global dictionaries populated via `__init_subclass__` metaclass hooks. When a class inheriting from `Modality`, `EncoderCore`, `ConvBase`, or `Randomizer` is defined, it automatically registers itself.

**Global Registry Variables**

```mermaid
graph TB
    subgraph "Global State in obs_utils.py"
        A["OBS_MODALITY_CLASSES<br/>{name: class}"]
        B["OBS_ENCODER_CORES<br/>{name: class}"]
        C["OBS_RANDOMIZERS<br/>{name: class}"]
        D["OBS_ENCODER_BACKBONES<br/>{name: class}"]
        E["OBS_KEYS_TO_MODALITIES<br/>{key: modality}"]
        F["OBS_MODALITIES_TO_KEYS<br/>{modality: [keys]}"]
    end
    
    G["Modality.__init_subclass__"] -.->|registers| A
    H["EncoderCore.__init_subclass__"] -.->|registers| B
    I["Randomizer.__init_subclass__"] -.->|registers| C
    J["ConvBase.__init_subclass__"] -.->|registers| D
    K["initialize_obs_utils_with_obs_specs"] -->|populates| E
    K -->|populates| F
```

**Registration Functions**

| Function | Purpose | Called By |
|----------|---------|-----------|
| `register_obs_key(cls)` | Register modality class | `Modality.__init_subclass__` |
| `register_encoder_core(cls)` | Register encoder core | `EncoderCore.__init_subclass__` |
| `register_randomizer(cls)` | Register randomizer | `Randomizer.__init_subclass__` |
| `register_encoder_backbone(cls)` | Register backbone network | `ConvBase.__init_subclass__` |

Sources: [robomimic/utils/obs_utils.py:34-66](), [robomimic/models/obs_core.py:41-53](), [robomimic/models/obs_core.py:379-391](), [robomimic/models/base_nets.py:468-480]()

## Observation Modality System

Modalities define how raw observations are processed. Each modality class implements `_default_obs_processor` and `_default_obs_unprocessor` methods.

**Modality Class Hierarchy**

```mermaid
classDiagram
    class Modality {
        +name: str
        +_custom_obs_processor
        +_custom_obs_unprocessor
        +__init_subclass__()
        +process_obs(obs)
        +unprocess_obs(obs)
        +_default_obs_processor(obs)*
        +_default_obs_unprocessor(obs)*
    }
    
    Modality <|-- ImageModality
    Modality <|-- DepthModality
    Modality <|-- ScanModality
    Modality <|-- LowDimModality
    
    ImageModality : +name = "rgb"
    ImageModality : +_default_obs_processor()
    DepthModality : +name = "depth"
    ScanModality : +name = "scan"
    LowDimModality : +name = "low_dim"
```

Sources: [robomimic/utils/obs_utils.py:744-878]()

### Initialization Flow

The system must be initialized before training via `initialize_obs_utils_with_config()`, which populates the global registry mappings.

**Initialization Process**

```mermaid
flowchart TD
    A["config = BaseConfig"] --> B["initialize_obs_utils_with_config(config)"]
    
    B --> C["Extract obs_modality_specs<br/>from config.observation.modalities"]
    
    C --> D["initialize_obs_utils_with_obs_specs(specs)"]
    
    D --> E["Build OBS_KEYS_TO_MODALITIES<br/>ObservationKeyToModalityDict"]
    D --> F["Build OBS_MODALITIES_TO_KEYS<br/>dict"]
    
    E -.->|Example| G["'agentview_image' → 'rgb'"]
    E -.->|Example| H["'robot0_eef_pos' → 'low_dim'"]
    F -.->|Example| I["'rgb' → ['agentview_image', ...]"]
    F -.->|Example| J["'low_dim' → ['robot0_eef_pos', ...]"]
    
    B --> K["initialize_default_obs_encoder<br/>(config.observation.encoder)"]
    K --> L["Set DEFAULT_ENCODER_KWARGS"]
```

**Key Functions**

- `initialize_obs_utils_with_config(config)`: Main entry point called by training scripts
- `initialize_obs_utils_with_obs_specs(obs_modality_specs)`: Builds key-to-modality mappings
- `initialize_default_obs_encoder(obs_encoder_config)`: Sets default encoder parameters

Sources: [robomimic/utils/obs_utils.py:224-250](), [robomimic/utils/obs_utils.py:133-209](), [robomimic/utils/obs_utils.py:211-221]()

### Built-in Modality Processors

Each modality implements specific preprocessing via `_default_obs_processor`.

| Modality Class | `name` | Input Shape | Processing | Output Shape |
|----------------|--------|-------------|------------|--------------|
| `ImageModality` | `"rgb"` | `(H, W, 3)` uint8 | Normalize [0,255]→[0,1], swap HWC→CHW via `batch_image_hwc_to_chw()` | `(3, H, W)` float |
| `DepthModality` | `"depth"` | `(H, W, 1)` | Normalize [0,1]→[0,1], swap HWC→CHW | `(1, H, W)` float |
| `ScanModality` | `"scan"` | `(L, C)` | Swap LC→CL via modified `batch_image_hwc_to_chw()` | `(C, L)` |
| `LowDimModality` | `"low_dim"` | `(D,)` | Identity (no-op) | `(D,)` |

**Processing Functions**

- `process_obs(obs, obs_modality=None, obs_key=None)`: Process single observation
- `process_obs_dict(obs_dict)`: Process dictionary of observations
- `unprocess_obs(obs, obs_modality=None, obs_key=None)`: Reverse processing
- `unprocess_obs_dict(obs_dict)`: Reverse processing for dictionary

Sources: [robomimic/utils/obs_utils.py:902-937](), [robomimic/utils/obs_utils.py:939-973](), [robomimic/utils/obs_utils.py:976-1012](), [robomimic/utils/obs_utils.py:1015-1027](), [robomimic/utils/obs_utils.py:324-359](), [robomimic/utils/obs_utils.py:347-359]()

## Encoder Cores

Encoder cores combine backbone networks with optional pooling to extract features from observations. They are registered in `OBS_ENCODER_CORES` via `__init_subclass__`.

### VisualCore

`VisualCore` processes visual observations (RGB, depth) by chaining backbone→pooling→flatten→projection.

**VisualCore Architecture**

```mermaid
flowchart LR
    A["Input<br/>(C, H, W)"] --> B["Backbone<br/>ResNet18Conv, R3MConv, etc."]
    B --> C["Output<br/>(C', H', W')"]
    C --> D["Pool<br/>SpatialSoftmax, SpatialMeanPool"]
    D --> E["Pooled<br/>(C'', H'', W'')"]
    E --> F["Flatten<br/>(optional)"]
    F --> G["Linear<br/>(optional)"]
    G --> H["Feature Vector<br/>(feature_dimension,)"]
```

**Constructor Parameters**

- `input_shape`: Tuple `(C, H, W)` 
- `backbone_class`: String name like `"ResNet18Conv"`, looked up in `OBS_ENCODER_BACKBONES`
- `pool_class`: String name like `"SpatialSoftmax"`, evaluated via `eval()`
- `backbone_kwargs`: Dict passed to backbone constructor
- `pool_kwargs`: Dict passed to pooling constructor
- `flatten`: Boolean, whether to flatten output
- `feature_dimension`: Int, if specified adds linear projection

Sources: [robomimic/models/obs_core.py:61-187]()

### ScanCore

`ScanCore` processes 1D scan data (e.g., lidar) using `Conv1dBase` backbone.

**ScanCore Architecture**

```mermaid
flowchart LR
    A["Input<br/>(C, L)"] --> B["Conv1dBase<br/>Sequential Conv1D layers"]
    B --> C["Output<br/>(C', L')"]
    C --> D["Unsqueeze<br/>→ (C', L', 1)"]
    D --> E["Pool<br/>(optional)"]
    E --> F["Flatten<br/>(optional)"]
    F --> G["Linear<br/>(optional)"]
    G --> H["Feature Vector"]
```

**Constructor Parameters**

- `input_shape`: Tuple `(C, L)` where C=channels, L=length
- `conv_kwargs`: Dict with lists for `out_channels`, `kernel_size`, `stride`
- `conv_activation`: String like `"relu"` or `None`
- `pool_class`: String name of pooling layer
- `pool_kwargs`: Dict for pooling constructor
- `flatten`: Boolean
- `feature_dimension`: Int, optional linear projection size

Sources: [robomimic/models/obs_core.py:240-361]()

## Backbone Networks

Backbone networks are registered in `OBS_ENCODER_BACKBONES` and implement the `ConvBase` interface. They inherit from `Module` and must implement `output_shape()`.

**Available Backbone Classes**

| Class | Type | Input | Output | Notes |
|-------|------|-------|--------|-------|
| `ResNet18Conv` | CNN | `(C, H, W)` | `(512, H/32, W/32)` | Standard ResNet18, optionally pretrained |
| `ResNet50Conv` | CNN | `(C, H, W)` | `(2048, H/32, W/32)` | Deeper ResNet variant |
| `R3MConv` | CNN | `(3, H, W)` | `(512, 1, 1)` or `(2048, 1, 1)` | Pretrained on robotics data, includes preprocessing |
| `MVPConv` | ViT | `(3, H, W)` | `(384)`, `(768)`, or `(1024)` | Vision transformer, returns flat features |
| `ShallowConv` | CNN | `(C, H, W)` | `(32, H/2, W/2)` | Lightweight 4-layer CNN |
| `Conv1dBase` | Conv1D | `(C, L)` | `(C', L')` | Configurable sequential Conv1D layers |

**Registration Mechanism**

All `ConvBase` subclasses automatically register via:

```python
def __init_subclass__(cls, **kwargs):
    ObsUtils.register_encoder_backbone(cls)
```

Sources: [robomimic/models/base_nets.py:461-480](), [robomimic/models/base_nets.py:506-559](), [robomimic/models/base_nets.py:561-616](), [robomimic/models/base_nets.py:749-826](), [robomimic/models/base_nets.py:828-907](), [robomimic/models/base_nets.py:993-1028](), [robomimic/models/base_nets.py:1030-1106]()

## Pooling Networks

Pooling layers reduce spatial dimensions from backbone outputs.

**Pooling Options**

| Class | Input | Output | Behavior |
|-------|-------|--------|----------|
| `SpatialSoftmax` | `(C, H, W)` | `(num_kp, 2)` | Computes spatial softmax, outputs keypoint coordinates |
| `SpatialMeanPool` | `(C, H, W)` | `(C,)` | Average pools across spatial dimensions |

**SpatialSoftmax Details**

Implements the spatial softmax from "Deep Spatial Autoencoders for Visuomotor Learning" (Finn et al.). 

- Creates `num_kp` keypoints via learned Conv2d
- Applies softmax over spatial dimensions
- Computes expected (x, y) coordinates as keypoint locations
- Optionally outputs covariance matrices if `output_variance=True`
- Can add noise during training via `noise_std` parameter

Sources: [robomimic/models/base_nets.py:1113-1246](), [robomimic/models/base_nets.py:1248-1275]()

## Data Randomizers

Randomizers inherit from the `Randomizer` base class and register via `__init_subclass__`. They implement `forward_in()` (applied to raw inputs) and `forward_out()` (applied to encoded features).

**Randomizer Interface**

```mermaid
flowchart TD
    A["Raw Observation"] --> B["forward_in()"]
    B -->|training=True| C["_forward_in()<br/>Apply Augmentation"]
    B -->|training=False| D["_forward_in_eval()<br/>Deterministic Crop"]
    
    C --> E["Encoder Network"]
    D --> E
    E --> F["Encoded Features"]
    
    F --> G["forward_out()"]
    G -->|training=True| H["_forward_out()<br/>Average Across Augmentations"]
    G -->|training=False| I["_forward_out_eval()<br/>Pass-through"]
    
    H --> J["Output Features"]
    I --> J
```

### CropRandomizer

Samples multiple random crops during training, expands batch dimension `[B] → [B*N]`, then averages across crops in `forward_out()`.

**Parameters**
- `input_shape`: Tuple `(C, H, W)`
- `crop_height`, `crop_width`: Crop dimensions
- `num_crops`: Number of random crops per image
- `pos_enc`: If `True`, adds 2 channels encoding crop location

**Training Behavior**
- Calls `sample_random_image_crops()` to generate `num_crops` random crops
- Reshapes from `[B, N, C, CH, CW]` to `[B*N, C, CH, CW]`

**Eval Behavior**  
- Performs center crop via `center_crop()` function

Sources: [robomimic/models/obs_core.py:489-627](), [robomimic/utils/obs_utils.py:674-742]()

### ColorRandomizer

Applies random color jitter transformations using torchvision's functional API.

**Parameters**
- `brightness`, `contrast`, `saturation`, `hue`: Jitter ranges
- `num_samples`: Number of different jitters per image

**Training Behavior**
- Generates random transforms via `get_transform()` which shuffles brightness/contrast/saturation/hue adjustments
- Applies same jitter to entire batch via `get_batch_transform()`
- Expands batch: `[B] → [B*N]`

**Implementation**
- Uses `torchvision.transforms.functional` for adjustments
- Randomizes order of transformations per sample

Sources: [robomimic/models/obs_core.py:629-784]()

### GaussianNoiseRandomizer

Adds Gaussian noise to observations during training.

**Parameters**
- `noise_mean`: Mean of Gaussian distribution
- `noise_std`: Standard deviation
- `limits`: Optional `(min, max)` tuple to clamp output
- `num_samples`: Number of noisy versions per input

**Training Behavior**
- Samples noise: `noise ~ N(noise_mean, noise_std)`
- Adds to input: `out = input + noise`
- Optionally clamps to `limits`

Sources: [robomimic/models/obs_core.py:786-878]()

## Utility Functions

The `obs_utils.py` module provides utility functions for observation processing.

**Key Utility Functions**

| Function | Purpose | Returns |
|----------|---------|---------|
| `process_obs_dict(obs_dict)` | Process all observations in dictionary | Dict with processed observations |
| `normalize_dict(dict, normalization_stats)` | Normalize using mean/std statistics | Modified dict (in-place) |
| `unnormalize_dict(dict, normalization_stats)` | Reverse normalization | Modified dict (in-place) |
| `has_modality(modality, obs_keys)` | Check if modality present in key list | Boolean |
| `get_processed_shape(obs_modality, input_shape)` | Compute output shape after processing | List of int |
| `repeat_and_stack_observation(obs_dict, n)` | Repeat observations n times | Dict with stacked observations |
| `crop_image_from_indices(images, crop_indices, ...)` | Crop images at specified locations | Cropped images |
| `sample_random_image_crops(images, crop_height, ...)` | Sample random crops | Crops and indices |

**Normalization Functions**

Normalization statistics are computed by datasets and stored as `{"offset": array, "scale": array}` per observation key.

- `normalize_dict()`: Applies `(obs - offset) / scale`
- `unnormalize_dict()`: Applies `obs * scale + offset`

Both functions handle arbitrary leading batch dimensions via broadcasting.

Sources: [robomimic/utils/obs_utils.py:347-359](), [robomimic/utils/obs_utils.py:461-544](), [robomimic/utils/obs_utils.py:547-559](), [robomimic/utils/obs_utils.py:446-459](), [robomimic/utils/obs_utils.py:561-582](), [robomimic/utils/obs_utils.py:584-672](), [robomimic/utils/obs_utils.py:674-742]()

## Extending the System

The registry system enables adding custom components without modifying core code.

### Custom Modality

Subclass `Modality` and implement processing methods. Registration is automatic via `__init_subclass__`.

```python
class MyModality(Modality):
    name = "my_modality"  # Must be unique
    
    @classmethod
    def _default_obs_processor(cls, obs):
        # Process raw observation
        return processed_obs
    
    @classmethod  
    def _default_obs_unprocessor(cls, obs):
        # Reverse processing
        return original_obs
```

The modality automatically registers in `OBS_MODALITY_CLASSES` when the class is defined.

Sources: [robomimic/utils/obs_utils.py:744-878]()

### Custom Encoder Core

Subclass `EncoderCore` and implement required methods.

```python
class MyEncoderCore(EncoderCore):
    def __init__(self, input_shape, **kwargs):
        super().__init__(input_shape)
        # Build network
        
    def output_shape(self, input_shape):
        # Compute output shape
        return [output_dim]
        
    def forward(self, inputs):
        # Forward pass
        return features
```

Automatically registers in `OBS_ENCODER_CORES` when defined.

Sources: [robomimic/models/obs_core.py:33-54]()

### Custom Randomizer

Subclass `Randomizer` and implement augmentation logic.

```python
class MyRandomizer(Randomizer):
    def output_shape_in(self, input_shape):
        return input_shape  # or modified shape
        
    def output_shape_out(self, input_shape):
        return input_shape
        
    def _forward_in(self, inputs):
        # Augment inputs (training only)
        return augmented_inputs
        
    def _forward_out(self, inputs):
        # Process encoded features (training only)
        return processed_features
```

Automatically registers in `OBS_RANDOMIZERS` when defined.

Sources: [robomimic/models/obs_core.py:368-487]()

### Custom Backbone

Subclass `ConvBase` from `base_nets.py`.

```python
class MyBackbone(ConvBase):
    def __init__(self, input_channel=3, **kwargs):
        super().__init__()
        # Build CNN
        self.nets = nn.Sequential(...)
        
    def output_shape(self, input_shape):
        # Compute output shape
        return [channels, height, width]
```

Automatically registers in `OBS_ENCODER_BACKBONES` via `ConvBase.__init_subclass__`.

Sources: [robomimic/models/base_nets.py:461-504]()

## Configuration and Initialization

Observation processing can be configured through the robomimic configuration system:

```mermaid
flowchart TD
    A["Config File"] --> B["Config Object"]
    B --> C["initialize_obs_utils_with_config()"]
    C --> D["Modality Mappings"]
    C --> E["Default Encoder Parameters"]
    B --> F["obs_encoder_factory()"]
    D --> F
    E --> F
    F --> G["ObservationEncoder"]
```

### Configuration Example

A typical encoder configuration includes:
- Modality mappings (which observation keys map to which modalities)
- Encoder network specifications (network types, architectures, parameters)
- Randomizer specifications (augmentation types, parameters)

Sources: [robomimic/utils/obs_utils.py:233-258]()

## Summary

The observation processing system in robomimic is a comprehensive framework that:
- Handles various observation modalities consistently
- Provides built-in and extensible processing for different data types
- Supports data augmentation through randomizers
- Enables flexible network architectures for feature extraction
- Can be easily configured and extended

This system forms the foundation for processing raw observations into network-ready inputs across all learning algorithms in robomimic.

---

# Page: Global Registry System

# Global Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/models/base_nets.py](robomimic/models/base_nets.py)
- [robomimic/models/obs_core.py](robomimic/models/obs_core.py)
- [robomimic/utils/obs_utils.py](robomimic/utils/obs_utils.py)

</details>



## Purpose and Scope

The Global Registry System provides a centralized mechanism for automatically discovering and managing observation processing components in robomimic. This system enables dynamic registration of modalities, encoder cores, randomizers, and backbone networks without requiring manual modifications to core framework code. Users can extend the framework by simply subclassing base classes, and their new components will be automatically available throughout the codebase.

For information about how these registered components are used in observation networks, see [Observation Networks](#2.4). For details about specific modality implementations, see [Observation Modalities](#2.2).

## Registry Architecture

The registry system consists of six global dictionaries that store mappings between string identifiers and component classes or configurations. These dictionaries are populated automatically through Python's `__init_subclass__` mechanism and manually through initialization functions.

### Global Registry Dictionaries

```mermaid
graph TB
    subgraph "Modality Registries"
        OBS_MOD["OBS_MODALITIES_TO_KEYS<br/>{modality: [keys]}"]
        OBS_KEY["OBS_KEYS_TO_MODALITIES<br/>{key: modality}"]
        OBS_CLASSES["OBS_MODALITY_CLASSES<br/>{name: class}"]
    end
    
    subgraph "Component Registries"
        ENC_CORES["OBS_ENCODER_CORES<br/>{name: EncoderCore class}"]
        RANDOMIZERS["OBS_RANDOMIZERS<br/>{name: Randomizer class}"]
        BACKBONES["OBS_ENCODER_BACKBONES<br/>{name: ConvBase class}"]
    end
    
    subgraph "Configuration Registry"
        DEFAULT_KWARGS["DEFAULT_ENCODER_KWARGS<br/>{modality: encoder_kwargs}"]
    end
    
    OBS_MOD -->|"bidirectional mapping"| OBS_KEY
    OBS_CLASSES -->|"modality name lookup"| OBS_MOD
    
    ENC_CORES -->|"instantiated via eval()"| NetworkCreation[Network Creation]
    RANDOMIZERS -->|"instantiated via eval()"| NetworkCreation
    BACKBONES -->|"instantiated via eval()"| NetworkCreation
    DEFAULT_KWARGS -->|"provides default args"| NetworkCreation
    
    style OBS_MOD fill:#f9f9f9
    style OBS_KEY fill:#f9f9f9
    style ENC_CORES fill:#f9f9f9
    style RANDOMIZERS fill:#f9f9f9
    style BACKBONES fill:#f9f9f9
```

**Registry Dictionary Details**

| Dictionary | Type | Purpose | Example Entry |
|------------|------|---------|---------------|
| `OBS_MODALITIES_TO_KEYS` | `dict[str, list[str]]` | Maps modality types to observation keys | `{"rgb": ["agentview_image", "robot0_eye_in_hand"]}` |
| `OBS_KEYS_TO_MODALITIES` | `ObservationKeyToModalityDict` | Maps observation keys to modality types | `{"agentview_image": "rgb"}` |
| `OBS_MODALITY_CLASSES` | `dict[str, Modality]` | Maps modality names to Modality subclasses | `{"rgb": ImageModality}` |
| `OBS_ENCODER_CORES` | `dict[str, EncoderCore]` | Maps core names to EncoderCore subclasses | `{"VisualCore": VisualCore}` |
| `OBS_RANDOMIZERS` | `dict[str, Randomizer]` | Maps randomizer names to Randomizer subclasses | `{"CropRandomizer": CropRandomizer}` |
| `OBS_ENCODER_BACKBONES` | `dict[str, ConvBase]` | Maps backbone names to ConvBase subclasses | `{"ResNet18Conv": ResNet18Conv}` |

**Sources:**
- [robomimic/utils/obs_utils.py:18-46]()

## Automatic Registration Mechanism

The registry system uses Python's `__init_subclass__` hook to automatically register new component classes when they are defined. This metaclass-based approach eliminates the need for explicit registration calls.

### Registration Flow via `__init_subclass__`

```mermaid
graph LR
    subgraph "Class Definition"
        DefineClass["Define Subclass<br/>(e.g., class MyCore(EncoderCore))"]
    end
    
    subgraph "Automatic Hook"
        InitSubclass["__init_subclass__ invoked<br/>automatically by Python"]
    end
    
    subgraph "Registration Functions"
        RegFunc["Call registration function<br/>(e.g., register_encoder_core)"]
    end
    
    subgraph "Global Registry"
        UpdateDict["Update global dict<br/>(e.g., OBS_ENCODER_CORES)"]
    end
    
    DefineClass -->|"triggers"| InitSubclass
    InitSubclass -->|"calls"| RegFunc
    RegFunc -->|"updates"| UpdateDict
```

### Component-Specific Registration Hooks

Each base class implements its own `__init_subclass__` hook to register itself in the appropriate global registry:

**Modality Registration**

[robomimic/utils/obs_utils.py:761-766]() shows how `Modality` subclasses self-register:

```python
def __init_subclass__(cls, **kwargs):
    """
    Hook method to automatically register all valid subclasses so we can keep track of valid modalities
    """
    assert cls.name is not None, f"Name of modality {cls.__name__} must be specified!"
    register_obs_key(cls)
```

When `ImageModality`, `DepthModality`, `ScanModality`, or `LowDimModality` are defined, they automatically call `register_obs_key()`, which populates `OBS_MODALITY_CLASSES[cls.name] = cls`.

**Encoder Core Registration**

[robomimic/models/obs_core.py:41-53]() shows how `EncoderCore` subclasses self-register:

```python
def __init_subclass__(cls, **kwargs):
    """
    Hook method to automatically register all valid subclasses so we can keep track of valid observation encoders
    in a global dict.
    ...
    """
    ObsUtils.register_encoder_core(cls)
```

This registers `VisualCore`, `VisualCoreLanguageConditioned`, `ScanCore`, and any custom cores into `OBS_ENCODER_CORES[cls.__name__] = cls`.

**Randomizer Registration**

[robomimic/models/obs_core.py:379-391]() shows how `Randomizer` subclasses self-register:

```python
def __init_subclass__(cls, **kwargs):
    """
    Hook method to automatically register all valid subclasses so we can keep track of valid observation randomizers
    in a global dict.
    ...
    """
    ObsUtils.register_randomizer(cls)
```

This registers `CropRandomizer`, `ColorRandomizer`, `GaussianNoiseRandomizer`, and custom randomizers into `OBS_RANDOMIZERS[cls.__name__] = cls`.

**Backbone Registration**

[robomimic/models/base_nets.py:468-480]() shows how `ConvBase` subclasses self-register:

```python
def __init_subclass__(cls, **kwargs):
    """
    Hook method to automatically register all valid subclasses so we can keep track of valid observation encoders
    in a global dict.
    ...
    """
    ObsUtils.register_encoder_backbone(cls)
```

This registers `ResNet18Conv`, `ResNet50Conv`, `R3MConv`, `MVPConv`, `ShallowConv`, and custom backbones into `OBS_ENCODER_BACKBONES[cls.__name__] = cls`.

**Sources:**
- [robomimic/utils/obs_utils.py:761-766]()
- [robomimic/models/obs_core.py:41-53]()
- [robomimic/models/obs_core.py:379-391]()
- [robomimic/models/base_nets.py:468-480]()

## Registration Functions

Four registration functions handle the actual dictionary updates. These are called automatically by `__init_subclass__` hooks but can also be called manually if needed.

```mermaid
graph TB
    subgraph "Registration Functions"
        RegObsKey["register_obs_key(target_class)<br/>→ OBS_MODALITY_CLASSES"]
        RegCore["register_encoder_core(target_class)<br/>→ OBS_ENCODER_CORES"]
        RegRand["register_randomizer(target_class)<br/>→ OBS_RANDOMIZERS"]
        RegBackbone["register_encoder_backbone(target_class)<br/>→ OBS_ENCODER_BACKBONES"]
    end
    
    subgraph "Validation"
        CheckDup["Check for duplicate<br/>registrations (assert)"]
    end
    
    subgraph "Storage"
        StoreByName["Store class by name<br/>(cls.name or cls.__name__)"]
    end
    
    RegObsKey -->|"validates"| CheckDup
    RegCore -->|"validates"| CheckDup
    RegRand -->|"validates"| CheckDup
    RegBackbone -->|"validates"| CheckDup
    
    CheckDup -->|"stores"| StoreByName
```

### Function Signatures and Behavior

| Function | Input | Dictionary Updated | Key Type |
|----------|-------|-------------------|----------|
| `register_obs_key(target_class)` | `Modality` subclass | `OBS_MODALITY_CLASSES` | Uses `target_class.name` |
| `register_encoder_core(target_class)` | `EncoderCore` subclass | `OBS_ENCODER_CORES` | Uses `target_class.__name__` |
| `register_randomizer(target_class)` | `Randomizer` subclass | `OBS_RANDOMIZERS` | Uses `target_class.__name__` |
| `register_encoder_backbone(target_class)` | `ConvBase` subclass | `OBS_ENCODER_BACKBONES` | Uses `target_class.__name__` |

Each function performs an assertion check to prevent duplicate registrations, ensuring that each name maps to exactly one class.

**Sources:**
- [robomimic/utils/obs_utils.py:49-65]()

## Initialization Workflow

The modality mappings (`OBS_MODALITIES_TO_KEYS` and `OBS_KEYS_TO_MODALITIES`) are not populated automatically but require explicit initialization during training setup. This two-phase approach (automatic component registration + manual modality mapping) allows the framework to know what components exist while deferring the decision of which observation keys belong to which modalities until runtime configuration.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Config as Config Object
    participant InitFunc as initialize_obs_utils_with_config
    participant InitSpecs as initialize_obs_utils_with_obs_specs
    participant InitEncoder as initialize_default_obs_encoder
    participant Globals as Global Registries
    
    Config->>InitFunc: config.observation.modalities
    InitFunc->>InitFunc: Extract modality specs<br/>based on algo_name
    InitFunc->>InitSpecs: Pass modality_specs list
    InitSpecs->>InitSpecs: Build obs_modality_mapping<br/>from nested dicts
    InitSpecs->>Globals: Set OBS_MODALITIES_TO_KEYS
    InitSpecs->>Globals: Set OBS_KEYS_TO_MODALITIES
    InitFunc->>InitEncoder: config.observation.encoder
    InitEncoder->>Globals: Set DEFAULT_ENCODER_KWARGS
    Globals-->>InitFunc: Initialization complete
```

### Initialization Functions

**`initialize_obs_utils_with_config(config)`**

This is the primary entry point called by training scripts. It parses the config object and delegates to the appropriate initialization functions.

[robomimic/utils/obs_utils.py:224-250]() shows the algorithm-specific logic:

```python
def initialize_obs_utils_with_config(config):
    if config.algo_name == "hbc":
        obs_modality_specs = [
            config.observation.planner.modalities, 
            config.observation.actor.modalities,
        ]
        obs_encoder_config = config.observation.actor.encoder
    elif config.algo_name == "iris":
        obs_modality_specs = [
            config.observation.value_planner.planner.modalities, 
            config.observation.value_planner.value.modalities, 
            config.observation.actor.modalities,
        ]
        obs_encoder_config = config.observation.actor.encoder
    else:
        obs_modality_specs = [config.observation.modalities]
        obs_encoder_config = config.observation.encoder
    initialize_obs_utils_with_obs_specs(obs_modality_specs=obs_modality_specs)
    initialize_default_obs_encoder(obs_encoder_config=obs_encoder_config)
```

This function handles hierarchical algorithms (HBC, IRIS) that have multiple observation specifications by aggregating them into a list.

**`initialize_obs_utils_with_obs_specs(obs_modality_specs)`**

[robomimic/utils/obs_utils.py:133-209]() processes nested observation specifications:

The input format is:
```python
{
    "obs": {
        "low_dim": ["robot0_eef_pos", "robot0_eef_quat"],
        "rgb": ["agentview_image", "robot0_eye_in_hand"],
    },
    "goal": {
        "low_dim": ["robot0_eef_pos"],
        "rgb": ["agentview_image"]
    }
}
```

The function flattens this structure and populates:
- `OBS_MODALITIES_TO_KEYS`: `{"low_dim": [...], "rgb": [...]}`
- `OBS_KEYS_TO_MODALITIES`: `{"robot0_eef_pos": "low_dim", "agentview_image": "rgb", ...}`

**`initialize_default_obs_encoder(obs_encoder_config)`**

[robomimic/utils/obs_utils.py:211-221]() extracts encoder configuration and stores it in `DEFAULT_ENCODER_KWARGS`:

```python
def initialize_default_obs_encoder(obs_encoder_config):
    global DEFAULT_ENCODER_KWARGS
    DEFAULT_ENCODER_KWARGS = obs_encoder_kwargs_from_config(obs_encoder_config)
```

This allows observation networks to access default encoder settings without explicitly passing them.

**Sources:**
- [robomimic/utils/obs_utils.py:133-250]()

## Runtime Usage

Once initialized, the registry system enables dynamic component instantiation and observation processing throughout the training pipeline.

### Component Instantiation Pattern

```mermaid
graph LR
    subgraph "Configuration"
        ConfigStr["Config specifies string<br/>(e.g., 'ResNet18Conv')"]
    end
    
    subgraph "Registry Lookup"
        LookupDict["Look up in registry<br/>OBS_ENCODER_BACKBONES['ResNet18Conv']"]
    end
    
    subgraph "Class Retrieval"
        GetClass["Retrieve class object<br/>ResNet18Conv"]
    end
    
    subgraph "Instantiation"
        EvalCall["Instantiate via eval()<br/>ResNet18Conv(**kwargs)"]
    end
    
    ConfigStr -->|"string key"| LookupDict
    LookupDict -->|"retrieves"| GetClass
    GetClass -->|"instantiates"| EvalCall
```

**Backbone Instantiation Example**

[robomimic/models/obs_core.py:99-106]() shows how `VisualCore` uses the backbone registry:

```python
# extract only relevant kwargs for this specific backbone
backbone_kwargs = extract_class_init_kwargs_from_dict(
        cls = ObsUtils.OBS_ENCODER_BACKBONES[backbone_class],
        dic=backbone_kwargs, copy=True)

# visual backbone
assert isinstance(backbone_class, str)
self.backbone = eval(backbone_class)(**backbone_kwargs)
```

The string `backbone_class` (e.g., `"ResNet18Conv"`) is used to:
1. Look up the class in `OBS_ENCODER_BACKBONES`
2. Filter `backbone_kwargs` to only include valid parameters for that class
3. Instantiate the backbone using `eval()`

**Pool and Randomizer Instantiation**

The same pattern applies for pooling layers and randomizers:

[robomimic/models/obs_core.py:114-122]() for pooling:
```python
if pool_class is not None:
    assert isinstance(pool_class, str)
    # feed output shape of backbone to pool net
    if pool_kwargs is None:
        pool_kwargs = dict()
    pool_kwargs["input_shape"] = feat_shape
    pool_kwargs = extract_class_init_kwargs_from_dict(cls=eval(pool_class), dic=pool_kwargs, copy=True)
    self.pool = eval(pool_class)(**pool_kwargs)
```

### Observation Processing Pattern

```mermaid
graph TB
    subgraph "Raw Observation"
        RawObs["obs_dict<br/>{key: np.array}"]
    end
    
    subgraph "Modality Lookup"
        GetModality["OBS_KEYS_TO_MODALITIES[key]<br/>→ modality string"]
    end
    
    subgraph "Class Lookup"
        GetClass["OBS_MODALITY_CLASSES[modality]<br/>→ Modality class"]
    end
    
    subgraph "Processing"
        ProcessObs["Modality.process_obs(obs)<br/>→ processed observation"]
    end
    
    RawObs -->|"for each key"| GetModality
    GetModality -->|"modality name"| GetClass
    GetClass -->|"class method"| ProcessObs
```

**`process_obs()` Function**

[robomimic/utils/obs_utils.py:324-344]() demonstrates the registry-based processing:

```python
def process_obs(obs, obs_modality=None, obs_key=None):
    assert obs_modality is not None or obs_key is not None, "Either obs_modality or obs_key must be specified!"
    if obs_key is not None:
        obs_modality = OBS_KEYS_TO_MODALITIES[obs_key]
    return OBS_MODALITY_CLASSES[obs_modality].process_obs(obs)
```

**`process_obs_dict()` Function**

[robomimic/utils/obs_utils.py:347-358]() applies this to entire observation dictionaries:

```python
def process_obs_dict(obs_dict):
    return { k : process_obs(obs=obs, obs_key=k) for k, obs in obs_dict.items() }
```

Each observation key is automatically mapped to its modality, and the appropriate `Modality` class processes the observation.

**Sources:**
- [robomimic/models/obs_core.py:99-122]()
- [robomimic/utils/obs_utils.py:324-358]()

## ObservationKeyToModalityDict

A special dictionary subclass handles backward compatibility for observation keys that were never explicitly registered.

```mermaid
graph TB
    subgraph "Dictionary Lookup"
        KeyLookup["Access OBS_KEYS_TO_MODALITIES[key]"]
    end
    
    subgraph "Check Existence"
        KeyExists{Key exists?}
    end
    
    subgraph "Automatic Fallback"
        WarnUser["Print warning message"]
        AssumeLowDim["Register key with<br/>'low_dim' modality"]
    end
    
    subgraph "Return Value"
        ReturnMod["Return modality"]
    end
    
    KeyLookup --> KeyExists
    KeyExists -->|"Yes"| ReturnMod
    KeyExists -->|"No"| WarnUser
    WarnUser --> AssumeLowDim
    AssumeLowDim --> ReturnMod
```

[robomimic/utils/obs_utils.py:68-82]() implements this auto-registration behavior:

```python
class ObservationKeyToModalityDict(dict):
    """
    Custom dictionary class with the sole additional purpose of automatically registering new "keys" at runtime
    without breaking. This is mainly for backwards compatibility, where certain keys such as "latent", "actions", etc.
    are used automatically by certain models (e.g.: VAEs) but were never specified by the user externally in their
    config. Thus, this dictionary will automatically handle those keys by implicitly associating them with the low_dim
    modality.
    """
    def __getitem__(self, item):
        # If a key doesn't already exist, warn the user and add default mapping
        if item not in self.keys():
            print(f"ObservationKeyToModalityDict: {item} not found,"
                  f" adding {item} to mapping with assumed low_dim modality!")
            self.__setitem__(item, "low_dim")
        return super(ObservationKeyToModalityDict, self).__getitem__(item)
```

This enables models like VAEs that generate internal observation keys (e.g., `"latent"`, `"actions"`) to work without requiring users to explicitly configure these keys in their observation specifications.

**Sources:**
- [robomimic/utils/obs_utils.py:68-82]()

## Summary Table: Registry System Components

| Component | File | Purpose | Population Method |
|-----------|------|---------|-------------------|
| `OBS_MODALITY_CLASSES` | obs_utils.py | Map modality names to classes | Automatic via `Modality.__init_subclass__` |
| `OBS_ENCODER_CORES` | obs_utils.py | Map core names to classes | Automatic via `EncoderCore.__init_subclass__` |
| `OBS_RANDOMIZERS` | obs_utils.py | Map randomizer names to classes | Automatic via `Randomizer.__init_subclass__` |
| `OBS_ENCODER_BACKBONES` | obs_utils.py | Map backbone names to classes | Automatic via `ConvBase.__init_subclass__` |
| `OBS_MODALITIES_TO_KEYS` | obs_utils.py | Map modalities to observation keys | Manual via `initialize_obs_utils_with_obs_specs()` |
| `OBS_KEYS_TO_MODALITIES` | obs_utils.py | Map observation keys to modalities | Manual via `initialize_obs_utils_with_obs_specs()` |
| `DEFAULT_ENCODER_KWARGS` | obs_utils.py | Store default encoder configuration | Manual via `initialize_default_obs_encoder()` |

**Sources:**
- [robomimic/utils/obs_utils.py:18-46]()
- [robomimic/utils/obs_utils.py:133-250]()

---

# Page: Observation Modalities

# Observation Modalities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/models/base_nets.py](robomimic/models/base_nets.py)
- [robomimic/models/obs_core.py](robomimic/models/obs_core.py)
- [robomimic/utils/obs_utils.py](robomimic/utils/obs_utils.py)

</details>



This page documents the observation modality system in the robomimic framework, which handles different types of input data for learning from demonstrations. Understanding observation modalities is fundamental to working with the robomimic library, as they determine how different types of sensor inputs (like images, proprioceptive data, etc.) are processed and encoded before being fed into learning algorithms.

For details on networks used to encode these modalities, see [Observation Networks](#2.2).

## Supported Modality Types

Robomimic includes built-in support for several observation modalities, each with specialized processing methods:

| Modality | Class | Description | Processing |
|----------|-------|-------------|------------|
| Low-dimensional | `LowDimModality` | Flat vectors (joints, poses, etc.) | Identity operation or normalization |
| RGB images | `ImageModality` | RGB camera observations | Normalization to [0,1], channel swapping from HWC to CHW |
| Depth images | `DepthModality` | Depth camera observations | Normalization, channel swapping |
| LiDAR/Range Scans | `ScanModality` | 1D range measurements | Normalization |

Each modality has a standard processing pipeline to convert raw observations to formats suitable for neural networks, and vice versa for deployment.

### Modality Class Hierarchy

```mermaid
graph TD
    A["Modality (Base Class)"] --> B["LowDimModality (low_dim)"]
    A --> C["ImageModality (rgb)"]
    A --> D["DepthModality (depth)"]
    A --> E["ScanModality (scan)"]
    
    B -- "process_obs()" --> F["Identity/Normalization"]
    C -- "process_obs()" --> G["RGB Processing (HWC→CHW, [0,255]→[0,1])"]
    D -- "process_obs()" --> H["Depth Processing"]
    E -- "process_obs()" --> I["Scan Processing"]
    
    style A stroke-width:2px
```

Sources: [robomimic/utils/obs_utils.py:713-845](robomimic/utils/obs_utils.py:713-845), [robomimic/utils/obs_utils.py:871-904](robomimic/utils/obs_utils.py:871-904)

## Observation Processing Pipeline

The observation processing pipeline consists of several steps that transform raw observations from the environment or dataset into formats suitable for neural networks:

```mermaid
flowchart LR
    A["Raw Observations"] --> B["process_obs()"]
    B --> C["Processed Observations"]
    C --> D["Network Encoders"]
    D --> E["Network Features"]
    
    F["Deployment Output"] <-- G["unprocess_obs()"] --- H["Network Output"]
    H <-- I["forward()"] --- E
    
    style A stroke-width:2px
    style F stroke-width:2px
```

1. **Initialization**: Modality mappings are initialized using `initialize_obs_utils_with_obs_specs` or `initialize_obs_utils_with_config`
2. **Processing**: Raw observations are processed using `process_obs` or `process_obs_dict`
3. **Encoding**: Processed observations are encoded through neural networks
4. **Unprocessing**: For deployment, outputs can be converted back using `unprocess_obs` or `unprocess_obs_dict`

Sources: [robomimic/utils/obs_utils.py:333-368](robomimic/utils/obs_utils.py:333-368), [robomimic/utils/obs_utils.py:395-431](robomimic/utils/obs_utils.py:395-431)

## Modality Registration System

Robomimic uses a registration system that maps observation keys to their respective modalities. This allows the framework to automatically apply the appropriate processing methods to each observation:

```mermaid
graph TD
    A["OBS_MODALITIES_TO_KEYS"] --> B["Maps Modality to Obs Keys"]
    C["OBS_KEYS_TO_MODALITIES"] --> D["Maps Obs Keys to Modality"]
    
    E["initialize_obs_utils_with_config()"] --> A
    E --> C
    
    F["Config File"] --> E
    F --> G["observation.modalities.obs.rgb = ['camera1', 'camera2']"]
    F --> H["observation.modalities.obs.low_dim = ['robot0_eef_pos']"]
    
    style E stroke-width:2px
    style F stroke-width:2px
```

When a model processes an observation dictionary, it looks up each key in the `OBS_KEYS_TO_MODALITIES` dictionary to determine how to process that observation.

Sources: [robomimic/utils/obs_utils.py:122-140](robomimic/utils/obs_utils.py:122-140), [robomimic/utils/obs_utils.py:142-217](robomimic/utils/obs_utils.py:142-217)

## Encoder Network Architecture

Observation encoders are responsible for converting processed observations into features that can be used by policy and value networks. The architecture varies by modality:

```mermaid
graph TD
    A["ObservationEncoder"] --> B["VisualCore (RGB, Depth)"]
    A --> C["ScanCore (Scans)"]
    A --> D["MLP (Low-Dim)"]
    
    B --> E["Backbone (e.g., ResNet18Conv)"]
    B --> F["Pooling (e.g., SpatialSoftmax)"]
    
    C --> G["Conv1D Backbone"]
    C --> H["Pooling Layer"]
    
    E --> I["Feature Vector"]
    F --> I
    G --> I
    H --> I
    D --> I
    
    style A stroke-width:2px
    style I stroke-width:2px
```

Each modality has a specialized encoder:
- **Visual modalities** (RGB, depth) use `VisualCore` with CNN backbones like ResNet
- **Scan modalities** use `ScanCore` with 1D convolution networks
- **Low-dimensional modalities** use simple MLPs

Sources: [robomimic/models/obs_core.py:32-187](robomimic/models/obs_core.py:32-187), [robomimic/models/obs_core.py:195-315](robomimic/models/obs_core.py:195-315)

## Randomization and Data Augmentation

Robomimic supports observation randomization during training for data augmentation:

```mermaid
graph TD
    A["Randomizer Base Class"] --> B["CropRandomizer"]
    A --> C["ColorRandomizer"]
    
    B --> D["forward_in() - Sample crops"]
    B --> E["forward_out() - Average features"]
    
    C --> F["forward_in() - Color jitter"]
    C --> G["forward_out() - Average features"]
    
    H["TrainingLoop"] --> I["Randomizer.forward_in()"]
    I --> J["EncoderCore.forward()"]
    J --> K["Randomizer.forward_out()"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

Randomizers implement data augmentation techniques during training:
- **CropRandomizer**: Randomly crops images and averages the resulting features
- **ColorRandomizer**: Applies color jittering to images

During evaluation, randomization is typically disabled to ensure deterministic outputs.

Sources: [robomimic/models/obs_core.py:322-442](robomimic/models/obs_core.py:322-442), [robomimic/models/obs_core.py:444-581](robomimic/models/obs_core.py:444-581)

## Working with Multiple Modalities

Robomimic seamlessly handles multi-modal observations through observation dictionaries. Here's an example of the structure:

```
{
    "rgb": {
        "camera1": [H, W, 3],
        "camera2": [H, W, 3]
    },
    "low_dim": {
        "robot0_eef_pos": [3],
        "robot0_eef_quat": [4],
        "object_pos": [3]
    }
}
```

Each key is automatically mapped to its corresponding modality processor and encoder. The encodings from all modalities are concatenated to form a single feature vector for the policy or value network.

Sources: [robomimic/utils/obs_utils.py:356-367](robomimic/utils/obs_utils.py:356-367)

## Extending the System with Custom Modalities

Robomimic provides a flexible system for adding custom modalities, encoders, and randomizers:

### Adding a Custom Modality

```python
class CustomImageModality(Modality):
    # Define the modality name for referencing in configs
    name = "custom_image"
    
    @classmethod
    def _default_obs_processor(cls, obs):
        # Custom processing (e.g., normalize [0, 255] to [-1, 1])
        return (obs / 255.0 - 0.5) * 2
    
    @classmethod
    def _default_obs_unprocessor(cls, obs):
        # Reverse the processing
        return ((obs / 2) + 0.5) * 255.0
```

### Using a Custom Encoder

```python
class CustomEncoderCore(EncoderCore):
    def __init__(self, input_shape, custom_param=None):
        super().__init__(input_shape=input_shape)
        self.custom_param = custom_param
        # Initialize custom network layers
        
    def output_shape(self, input_shape=None):
        # Define the shape of the output features
        return [64]  # Example: 64-dimensional feature vector
        
    def forward(self, inputs):
        # Custom forward pass
        return processed_features
```

Once defined, custom components are automatically registered and can be referenced in the configuration:

```python
config.observation.modalities.obs.custom_image = ["my_custom_camera"]
config.observation.encoder.custom_image.core_class = "CustomEncoderCore"
config.observation.encoder.custom_image.core_kwargs.custom_param = 42
```

Sources: [robomimic/utils/obs_utils.py:49-66](robomimic/utils/obs_utils.py:49-66), [examples/add_new_modality.py:19-34](examples/add_new_modality.py:19-34)

## Configuration Example

Here's a comprehensive example of configuring observation modalities in robomimic:

```python
# Define which observation keys belong to which modality
config.observation.modalities.obs.low_dim = ["robot0_eef_pos", "robot0_eef_quat"]
config.observation.modalities.obs.rgb = ["agentview_image", "robot0_eye_in_hand"]

# Configure RGB encoder
config.observation.encoder.rgb.core_class = "VisualCore"
config.observation.encoder.rgb.core_kwargs.backbone_class = "ResNet18Conv"
config.observation.encoder.rgb.core_kwargs.pool_class = "SpatialSoftmax"
config.observation.encoder.rgb.core_kwargs.pool_kwargs.num_kp = 32
config.observation.encoder.rgb.core_kwargs.feature_dimension = 64

# Configure randomizer for data augmentation
config.observation.encoder.rgb.obs_randomizer_class = "CropRandomizer"
config.observation.encoder.rgb.obs_randomizer_kwargs.crop_height = 76
config.observation.encoder.rgb.obs_randomizer_kwargs.crop_width = 76
config.observation.encoder.rgb.obs_randomizer_kwargs.num_crops = 1

# Configure low-dim encoder
config.observation.encoder.low_dim.core_class = None  # Use default MLP
config.observation.encoder.low_dim.core_kwargs.hidden_dims = [128, 64]
config.observation.encoder.low_dim.core_kwargs.output_dim = 32
```

Sources: [robomimic/utils/obs_utils.py:84-119](robomimic/utils/obs_utils.py:84-119), [robomimic/utils/obs_utils.py:220-258](robomimic/utils/obs_utils.py:220-258)

---

# Page: Encoder Cores and Backbones

# Encoder Cores and Backbones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/models/base_nets.py](robomimic/models/base_nets.py)
- [robomimic/models/obs_core.py](robomimic/models/obs_core.py)
- [robomimic/utils/obs_utils.py](robomimic/utils/obs_utils.py)

</details>



## Purpose and Scope

This page documents the encoder core and backbone network architectures that extract features from raw observations in robomimic. Encoder cores (`VisualCore`, `ScanCore`) are modular components that combine backbone networks with optional pooling layers to produce encoded feature representations. Backbone networks (`ResNet18Conv`, `R3MConv`, `MVPConv`, etc.) are the underlying convolutional or sequential architectures that perform the actual feature extraction.

For information about how observations are preprocessed before reaching encoders, see [Observation Modalities](#2.2). For information about how encoded features are consumed by higher-level networks, see [Observation Networks](#2.4). For information about data augmentation applied to observations, see [Data Randomizers](#2.5).

## Architecture Overview

Encoder cores and backbones form a hierarchical, composable architecture where cores orchestrate the feature extraction pipeline by combining backbones with pooling and projection layers:

```mermaid
graph TB
    subgraph "Encoder Core Layer"
        VisualCore["VisualCore<br/>(obs_core.py)"]
        ScanCore["ScanCore<br/>(obs_core.py)"]
        VisualCoreLang["VisualCoreLanguageConditioned<br/>(obs_core.py)"]
        EncoderCore["EncoderCore<br/>(abstract base)"]
    end
    
    subgraph "Backbone Layer"
        ResNet18["ResNet18Conv<br/>(base_nets.py)"]
        ResNet50["ResNet50Conv<br/>(base_nets.py)"]
        R3M["R3MConv<br/>(base_nets.py)"]
        MVP["MVPConv<br/>(base_nets.py)"]
        ResNet18FiLM["ResNet18ConvFiLM<br/>(base_nets.py)"]
        ShallowConv["ShallowConv<br/>(base_nets.py)"]
        Conv1dBase["Conv1dBase<br/>(base_nets.py)"]
        ConvBase["ConvBase<br/>(abstract base)"]
    end
    
    subgraph "Pooling Layer"
        SpatialSoftmax["SpatialSoftmax<br/>(base_nets.py)"]
        SpatialMeanPool["SpatialMeanPool<br/>(base_nets.py)"]
        FeatureAgg["FeatureAggregator<br/>(base_nets.py)"]
    end
    
    subgraph "Registration System"
        OBS_ENCODER_CORES["OBS_ENCODER_CORES<br/>(obs_utils.py)"]
        OBS_ENCODER_BACKBONES["OBS_ENCODER_BACKBONES<br/>(obs_utils.py)"]
    end
    
    EncoderCore --> VisualCore
    EncoderCore --> ScanCore
    EncoderCore --> VisualCoreLang
    
    ConvBase --> ResNet18
    ConvBase --> ResNet50
    ConvBase --> R3M
    ConvBase --> MVP
    ConvBase --> ResNet18FiLM
    ConvBase --> ShallowConv
    ConvBase --> Conv1dBase
    
    VisualCore -->|uses| ResNet18
    VisualCore -->|uses| ResNet50
    VisualCore -->|uses| R3M
    VisualCore -->|uses| MVP
    VisualCore -->|uses| ShallowConv
    VisualCore -->|uses| SpatialSoftmax
    VisualCore -->|uses| SpatialMeanPool
    
    VisualCoreLang -->|uses| ResNet18FiLM
    
    ScanCore -->|uses| Conv1dBase
    ScanCore -->|uses| SpatialSoftmax
    ScanCore -->|uses| SpatialMeanPool
    
    VisualCore -.->|registers to| OBS_ENCODER_CORES
    ScanCore -.->|registers to| OBS_ENCODER_CORES
    ResNet18 -.->|registers to| OBS_ENCODER_BACKBONES
    R3M -.->|registers to| OBS_ENCODER_BACKBONES
```

**Sources:** [robomimic/models/obs_core.py:33-54](), [robomimic/models/base_nets.py:461-480](), [robomimic/utils/obs_utils.py:44-65]()

## Encoder Core Abstract Class

The `EncoderCore` class is the abstract base class for all observation encoders. It serves as a marker interface for automated registration and provides a common inheritance point for all encoder implementations.

### Class Definition

| Aspect | Details |
|--------|---------|
| Location | [robomimic/models/obs_core.py:33-54]() |
| Purpose | Abstract base class for observation encoders |
| Registration | Automatic via `__init_subclass__` hook |
| Key Method | `output_shape(input_shape)` - computes output dimensions |

### Registration Mechanism

The `EncoderCore` class uses Python's `__init_subclass__` hook to automatically register all subclasses in the global `OBS_ENCODER_CORES` dictionary:

```mermaid
sequenceDiagram
    participant Subclass as "VisualCore or ScanCore"
    participant EncoderCore as "EncoderCore.__init_subclass__"
    participant ObsUtils as "ObsUtils.register_encoder_core"
    participant Registry as "OBS_ENCODER_CORES dict"
    
    Subclass->>EncoderCore: class VisualCore(EncoderCore)
    EncoderCore->>ObsUtils: register_encoder_core(cls)
    ObsUtils->>Registry: OBS_ENCODER_CORES[cls.__name__] = cls
    Note over Registry: "VisualCore" -> VisualCore class
```

**Sources:** [robomimic/models/obs_core.py:41-53](), [robomimic/utils/obs_utils.py:54-56]()

## Visual Core

The `VisualCore` class is the primary encoder for image-based observations. It combines a visual backbone network (e.g., ResNet, R3M, MVP) with optional pooling and linear projection layers to produce compact feature representations.

### Architecture Components

```mermaid
graph LR
    Input["Raw Image<br/>[B, C, H, W]"]
    Backbone["Backbone Network<br/>(ResNet18Conv, R3MConv, etc.)"]
    Pool["Pooling Layer<br/>(SpatialSoftmax, etc.)"]
    Flatten["Flatten Layer"]
    Linear["Linear Projection<br/>(optional)"]
    Output["Encoded Features<br/>[B, D]"]
    
    Input --> Backbone
    Backbone --> Pool
    Pool --> Flatten
    Flatten --> Linear
    Linear --> Output
    
    style Backbone fill:#f9f9f9
    style Pool fill:#f9f9f9
    style Linear fill:#f9f9f9
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_shape` | tuple | required | Shape of input observations (C, H, W) |
| `backbone_class` | str | `"ResNet18Conv"` | Name of backbone network class |
| `pool_class` | str | `"SpatialSoftmax"` | Name of pooling layer class (or `None`) |
| `backbone_kwargs` | dict | `None` | Arguments passed to backbone constructor |
| `pool_kwargs` | dict | `None` | Arguments passed to pooling constructor |
| `flatten` | bool | `True` | Whether to flatten spatial dimensions |
| `feature_dimension` | int | `64` | Final output dimension (or `None` for no projection) |

### Instantiation Pattern

The `VisualCore` dynamically instantiates backbone and pooling networks using string class names and `eval()`:

```mermaid
sequenceDiagram
    participant Config as "Configuration Dict"
    participant VisualCore as "VisualCore.__init__"
    participant Registry as "OBS_ENCODER_BACKBONES"
    participant Backbone as "ResNet18Conv (or other)"
    participant Pool as "SpatialSoftmax (or other)"
    
    Config->>VisualCore: backbone_class="ResNet18Conv"
    VisualCore->>Registry: OBS_ENCODER_BACKBONES["ResNet18Conv"]
    Registry-->>VisualCore: ResNet18Conv class
    VisualCore->>Backbone: eval("ResNet18Conv")(**kwargs)
    Backbone-->>VisualCore: backbone instance
    
    VisualCore->>Pool: eval("SpatialSoftmax")(**pool_kwargs)
    Pool-->>VisualCore: pool instance
    
    Note over VisualCore: Combine into nn.Sequential
```

**Sources:** [robomimic/models/obs_core.py:61-187](), [robomimic/models/obs_core.py:99-106]()

### Language-Conditioned Variant

The `VisualCoreLanguageConditioned` class extends `VisualCore` to support language-conditioned backbones (e.g., `ResNet18ConvFiLM`) that modulate visual features based on language embeddings:

**Sources:** [robomimic/models/obs_core.py:189-233]()

## Scan Core

The `ScanCore` class is designed for 1D scan observations such as LiDAR or touch sensor data. It uses Conv1D layers instead of Conv2D and follows a similar composition pattern to `VisualCore`.

### Architecture

```mermaid
graph LR
    Input["Scan Data<br/>[B, C, L]"]
    Conv1D["Conv1dBase<br/>Sequential Conv1D layers"]
    Unsqueeze["Unsqueeze<br/>Add spatial dim"]
    Pool["Pooling Layer<br/>(optional)"]
    Flatten["Flatten Layer"]
    Linear["Linear Projection<br/>(optional)"]
    Output["Encoded Features<br/>[B, D]"]
    
    Input --> Conv1D
    Conv1D --> Unsqueeze
    Unsqueeze --> Pool
    Pool --> Flatten
    Flatten --> Linear
    Linear --> Output
    
    style Conv1D fill:#f9f9f9
    style Pool fill:#f9f9f9
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_shape` | tuple | required | Shape of input observations (C, L) |
| `conv_kwargs` | dict | `None` | Conv1D layer configurations (out_channels, kernel_size, stride) |
| `conv_activation` | str | `"relu"` | Activation function between conv layers |
| `pool_class` | str | `None` | Name of pooling layer class (optional) |
| `pool_kwargs` | dict | `None` | Arguments passed to pooling constructor |
| `flatten` | bool | `True` | Whether to flatten output |
| `feature_dimension` | int | `None` | Final output dimension (or `None` for no projection) |

**Sources:** [robomimic/models/obs_core.py:240-361]()

## Backbone Networks

Backbone networks perform the core feature extraction from raw observations. All backbones inherit from `ConvBase` and automatically register themselves via `__init_subclass__`.

### Available Backbones

| Backbone Class | Input Type | Pretrained | Output Shape | Location |
|----------------|------------|------------|--------------|----------|
| `ResNet18Conv` | Image (C, H, W) | Optional (ImageNet) | [512, H/32, W/32] | [base_nets.py:506-559]() |
| `ResNet50Conv` | Image (C, H, W) | Optional (ImageNet) | [2048, H/32, W/32] | [base_nets.py:561-616]() |
| `R3MConv` | Image (3, H, W) | Yes (R3M) | [512 or 2048, 1, 1] | [base_nets.py:749-826]() |
| `MVPConv` | Image (3, H, W) | Yes (MVP) | [384, 768, or 1024] | [base_nets.py:828-907]() |
| `ResNet18ConvFiLM` | Image + Language | Optional (ImageNet) | [512, H/32, W/32] | [base_nets.py:657-747]() |
| `ShallowConv` | Image (C, H, W) | No | [32, H/2, W/2] | [base_nets.py:993-1028]() |
| `Conv1dBase` | Scan (C, L) | No | [C_out, L_out] | [base_nets.py:1030-1106]() |

### ResNet Backbones

The ResNet backbones (`ResNet18Conv`, `ResNet50Conv`) wrap PyTorch's pretrained ResNet models and remove the final fully connected layer:

```mermaid
graph TB
    subgraph "ResNet18Conv Structure"
        Input18["Input<br/>[B, C, H, W]"]
        Conv1["Conv1<br/>7x7, stride 2"]
        Layer1["Layer1<br/>ResNet blocks"]
        Layer2["Layer2<br/>ResNet blocks"]
        Layer3["Layer3<br/>ResNet blocks"]
        Layer4["Layer4<br/>ResNet blocks"]
        Output18["Output<br/>[B, 512, H/32, W/32]"]
        
        Input18 --> Conv1
        Conv1 --> Layer1
        Layer1 --> Layer2
        Layer2 --> Layer3
        Layer3 --> Layer4
        Layer4 --> Output18
    end
```

**Key features:**
- Support for custom input channels (modifies first conv layer if not 3 channels)
- Optional coordinate convolution (`CoordConv2d`) for first layer
- Pretrained weights from torchvision

**Sources:** [robomimic/models/base_nets.py:506-559](), [robomimic/models/base_nets.py:561-616]()

### Pretrained Backbones (R3M, MVP)

R3M and MVP backbones load pretrained weights from external libraries and provide frozen or fine-tunable feature extractors:

| Aspect | R3MConv | MVPConv |
|--------|---------|---------|
| Library | `r3m` | `mvp` |
| Model Options | resnet18, resnet34, resnet50 | vits-mae-hoi, vitb-mae-egosoup, etc. |
| Output Type | Spatial features [C, 1, 1] | Global features [D] |
| Preprocessing | Resize(256), CenterCrop(224), Normalize | Resize(224 or 256) |
| Freezable | Yes | Yes |

**Sources:** [robomimic/models/base_nets.py:749-826](), [robomimic/models/base_nets.py:828-907]()

### Conv1D Backbone for Scans

The `Conv1dBase` class implements a sequential stack of 1D convolutional layers for scan data:

```mermaid
graph LR
    Input["Input<br/>[B, C_in, L]"]
    Conv0["Conv1d Layer 0<br/>+ Activation"]
    Conv1["Conv1d Layer 1<br/>+ Activation"]
    ConvN["Conv1d Layer N<br/>+ Activation"]
    Output["Output<br/>[B, C_out, L_out]"]
    
    Input --> Conv0
    Conv0 --> Conv1
    Conv1 --> ConvN
    ConvN --> Output
```

**Configuration via kwargs:**
- `out_channels`: List of output channels per layer
- `kernel_size`: List of kernel sizes per layer
- `stride`: List of strides per layer
- Additional Conv1d parameters (padding, dilation, etc.)

**Sources:** [robomimic/models/base_nets.py:1030-1106]()

## Pooling Layers

Pooling layers reduce spatial dimensions of feature maps produced by backbones. All pooling layers inherit from `Module` and implement the `output_shape()` method.

### Spatial Softmax

The `SpatialSoftmax` layer creates keypoint-like features by computing spatial expectations under a 2D softmax distribution:

```mermaid
graph TB
    Input["Feature Map<br/>[B, C, H, W]"]
    Conv["Optional Conv2d<br/>C -> K keypoints"]
    Flatten["Flatten Spatial<br/>[B*K, H*W]"]
    Softmax["Softmax over spatial<br/>with temperature"]
    ExpectedXY["Compute E[x], E[y]<br/>weighted by attention"]
    Output["Keypoints<br/>[B, K, 2]"]
    
    Input --> Conv
    Conv --> Flatten
    Flatten --> Softmax
    Softmax --> ExpectedXY
    ExpectedXY --> Output
```

**Key parameters:**
- `num_kp`: Number of keypoints to extract (or `None` to use all input channels)
- `temperature`: Softmax temperature (learnable or fixed)
- `output_variance`: If `True`, also return covariance matrices
- `noise_std`: Add spatial noise during training for regularization

**Sources:** [robomimic/models/base_nets.py:1113-1246]()

### Spatial Mean Pool

The `SpatialMeanPool` layer simply averages features across all spatial dimensions:

**Sources:** [robomimic/models/base_nets.py:1248-1275]()

### Feature Aggregator

The `FeatureAggregator` layer aggregates features across a specified dimension, useful for multi-crop or multi-view scenarios:

**Aggregation types:**
- `"avg"`: Mean pooling across dimension
- `"w_avg"`: Weighted mean pooling (requires setting weights via `set_weight()`)

**Sources:** [robomimic/models/base_nets.py:1277-1321]()

## Registration System

The registration system enables dynamic instantiation of encoder cores and backbones from string names in configuration files. This is implemented using Python metaclass hooks.

### Automatic Registration Flow

```mermaid
graph TB
    subgraph "Class Definition Time"
        Define["Define class<br/>class VisualCore(EncoderCore)"]
        InitSubclass["__init_subclass__ hook<br/>called automatically"]
        Register["register_encoder_core(cls)"]
        Store["OBS_ENCODER_CORES['VisualCore'] = cls"]
    end
    
    subgraph "Runtime Instantiation"
        Config["Config specifies:<br/>backbone_class='ResNet18Conv'"]
        Lookup["OBS_ENCODER_BACKBONES['ResNet18Conv']"]
        Extract["extract_class_init_kwargs_from_dict"]
        Eval["eval('ResNet18Conv')(**kwargs)"]
        Instance["Backbone instance created"]
    end
    
    Define --> InitSubclass
    InitSubclass --> Register
    Register --> Store
    
    Config --> Lookup
    Lookup --> Extract
    Extract --> Eval
    Eval --> Instance
```

### Registration Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `register_encoder_core` | Register encoder core class | [obs_utils.py:54-56]() |
| `register_encoder_backbone` | Register backbone class | [obs_utils.py:63-65]() |
| `EncoderCore.__init_subclass__` | Auto-register cores | [obs_core.py:41-53]() |
| `ConvBase.__init_subclass__` | Auto-register backbones | [base_nets.py:468-480]() |

**Sources:** [robomimic/utils/obs_utils.py:44-65](), [robomimic/models/obs_core.py:41-53](), [robomimic/models/base_nets.py:468-480]()

## Usage Pattern

Encoder cores and backbones are typically instantiated through configuration-driven workflows. Here's the complete instantiation pipeline:

### Configuration-to-Instance Pipeline

```mermaid
sequenceDiagram
    participant Config as "Config File (JSON)"
    participant ObsUtils as "ObsUtils.obs_encoder_kwargs_from_config"
    participant ObsNet as "ObservationEncoder"
    participant Core as "VisualCore / ScanCore"
    participant Backbone as "Backbone Instance"
    participant Pool as "Pooling Instance"
    
    Config->>ObsUtils: observation.encoder section
    ObsUtils->>ObsUtils: Extract kwargs per modality
    ObsUtils-->>ObsNet: encoder_kwargs dict
    
    ObsNet->>Core: Create core for each obs key
    Note over ObsNet,Core: Uses modality to determine<br/>VisualCore vs ScanCore
    
    Core->>Backbone: eval(backbone_class)(**kwargs)
    Backbone-->>Core: backbone instance
    
    Core->>Pool: eval(pool_class)(**kwargs)
    Pool-->>Core: pool instance
    
    Core->>Core: nn.Sequential([backbone, pool, ...])
    Core-->>ObsNet: Encoder core ready
```

### Example Configuration

A typical encoder configuration in JSON format:

```json
{
  "observation": {
    "encoder": {
      "rgb": {
        "core_class": "VisualCore",
        "core_kwargs": {
          "backbone_class": "ResNet18Conv",
          "backbone_kwargs": {
            "pretrained": true,
            "input_coord_conv": false
          },
          "pool_class": "SpatialSoftmax",
          "pool_kwargs": {
            "num_kp": 32,
            "temperature": 1.0
          },
          "flatten": true,
          "feature_dimension": 64
        }
      },
      "scan": {
        "core_class": "ScanCore",
        "core_kwargs": {
          "conv_kwargs": {
            "out_channels": [32, 64, 64],
            "kernel_size": [8, 4, 2],
            "stride": [4, 2, 1]
          },
          "pool_class": "SpatialSoftmax",
          "flatten": true,
          "feature_dimension": 32
        }
      }
    }
  }
}
```

### Programmatic Usage

Direct instantiation of encoder cores in code:

```python
# Example from robomimic codebase pattern
from robomimic.models.obs_core import VisualCore
from robomimic.utils.obs_utils import OBS_ENCODER_BACKBONES

# Create visual encoder
visual_encoder = VisualCore(
    input_shape=(3, 84, 84),
    backbone_class="ResNet18Conv",
    pool_class="SpatialSoftmax",
    backbone_kwargs={"pretrained": True},
    pool_kwargs={"num_kp": 32},
    feature_dimension=64
)

# Forward pass
features = visual_encoder(images)  # [B, 64]
```

**Sources:** [robomimic/models/obs_core.py:61-187](), [robomimic/utils/obs_utils.py:85-110]()

## Output Shape Computation

All encoder cores and backbones implement the `output_shape()` method to enable automatic shape inference through network stacks:

### Shape Propagation Example

```mermaid
graph LR
    Input["input_shape<br/>[3, 84, 84]"]
    Backbone["ResNet18Conv.output_shape()<br/>-> [512, 3, 3]"]
    Pool["SpatialSoftmax.output_shape()<br/>-> [32, 2]"]
    Flatten["Flatten<br/>-> [64]"]
    Linear["Linear.output_shape()<br/>-> [64]"]
    Output["final output_shape<br/>[64]"]
    
    Input --> Backbone
    Backbone --> Pool
    Pool --> Flatten
    Flatten --> Linear
    Linear --> Output
```

The `VisualCore.output_shape()` method chains these computations:

**Sources:** [robomimic/models/obs_core.py:143-166](), [robomimic/models/base_nets.py:538-553]()

## Special Features

### Coordinate Convolution

Some backbones support coordinate convolution (`CoordConv2d`) for the first layer, which adds two spatial encoding channels to help networks learn spatial reasoning:

**Sources:** [robomimic/models/base_nets.py:909-991](), [robomimic/models/base_nets.py:528-531]()

### Freezable Networks

Pretrained backbones (R3M, MVP) support freezing for transfer learning:

```python
# Example pattern
backbone = R3MConv(
    input_channel=3,
    r3m_model_class='resnet18',
    freeze=True  # Freeze pretrained weights
)
```

**Sources:** [robomimic/models/base_nets.py:792-802](), [robomimic/models/base_nets.py:855-856]()

### Language Conditioning

The `ResNet18ConvFiLM` backbone and `VisualCoreLanguageConditioned` core support language-conditioned feature extraction using Feature-wise Linear Modulation (FiLM):

**Sources:** [robomimic/models/base_nets.py:618-747](), [robomimic/models/obs_core.py:189-233]()

---

# Page: Observation Networks

# Observation Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/algo/algo.py](robomimic/algo/algo.py)
- [robomimic/models/obs_nets.py](robomimic/models/obs_nets.py)

</details>



## Introduction

Observation Networks in robomimic are responsible for processing different types of input observations (such as proprioception, images, depth maps, etc.) and turning them into feature representations that can be used by policy or value networks. This page documents the network architectures and classes for processing observations in robomimic.

For information about observation modalities and the types of observations supported, see [Observation Modalities](#2.1).

Sources: [robomimic/models/obs_nets.py:1-9]()

## Key Components

Robomimic provides a modular architecture for observation processing with the following key components:

```mermaid
flowchart TD
    A["Raw Observations Dictionary"] --> B["ObservationEncoder"]
    B --> C["Flattened Features"]
    C --> D["Policy/Value Networks"]
    C --> E["ObservationDecoder"]
    E --> F["Reconstructed Observations"]
    
    G["Multiple Observation Groups"] --> H["ObservationGroupEncoder"]
    H --> I["Combined Features"]
    I --> D
    
    J["MIMO_MLP/RNN_MIMO_MLP"] --> K["End-to-End Networks"]
    K --> L["Action Outputs"]
```

Sources: [robomimic/models/obs_nets.py:99-281](), [robomimic/models/obs_nets.py:284-354](), [robomimic/models/obs_nets.py:357-469]()

## ObservationEncoder

The `ObservationEncoder` is a core module that processes inputs by observation key and then concatenates the processed observations together. Each observation key is processed with its own encoder network.

### Architecture

```mermaid
flowchart LR
    A["Input Observation Dict"] --> B["ObservationEncoder"]
    
    subgraph B["ObservationEncoder"]
        C["Observation Key 1"] --> D["Randomizer (optional)"]
        D --> E["Network (e.g., VisualCore)"]
        E --> F["Activation (optional)"]
        F --> G["Flatten"]
        
        H["Observation Key 2"] --> I["..."]
        I --> J["..."]
        
        K["Observation Key n"] --> L["..."]
        L --> M["..."]
        
        G --> N["Concatenate"]
        J --> N
        M --> N
    end
    
    B --> O["Flattened Feature Vector"]
```

Sources: [robomimic/models/obs_nets.py:99-281]()

### Creating an ObservationEncoder

The `obs_encoder_factory` function simplifies creating an `ObservationEncoder`:

```python
encoder = obs_encoder_factory(
    obs_shapes=observation_shapes,
    feature_activation=nn.ReLU,
    encoder_kwargs=config.observation.encoder
)
```

The factory function:
1. Creates a new `ObservationEncoder`
2. Registers each observation key with appropriate networks based on modality
3. Sets up observation randomizers if specified
4. Calls the `make()` method to create the encoder networks

Sources: [robomimic/models/obs_nets.py:30-96]()

### Registration Process

To use an `ObservationEncoder`, you register observation keys with the `register_obs_key` method and then call `make()`:

```python
encoder = ObservationEncoder()
encoder.register_obs_key(
    name="camera1",
    shape=[3, 224, 224],
    net_class="VisualCore",
    net_kwargs={...},
    randomizer=image_randomizer  # optional
)
encoder.register_obs_key(
    name="robot_state",
    shape=[12],
    net_class="MLP",
    net_kwargs={...}
)
encoder.make()
```

Sources: [robomimic/models/obs_nets.py:122-176](), [examples/simple_obs_nets.py:17-92]()

### Forward Pass

During a forward pass, the encoder:
1. Applies randomizers to inputs (if any)
2. Processes each observation key with its network
3. Applies activations (if specified)
4. May apply randomizers again to outputs (if any)
5. Flattens all outputs
6. Concatenates all flattened outputs

Sources: [robomimic/models/obs_nets.py:203-246]()

## ObservationDecoder

The `ObservationDecoder` generates observation outputs by modality. It takes a flat feature vector as input and produces a dictionary of outputs with the specified shapes.

```mermaid
flowchart LR
    A["Feature Vector"] --> B["ObservationDecoder"]
    
    subgraph B["ObservationDecoder"]
        C["Linear Layer for Key 1"] --> D["Reshape"]
        E["Linear Layer for Key 2"] --> F["Reshape"]
        G["Linear Layer for Key n"] --> H["Reshape"]
    end
    
    B --> I["Output Dictionary"]
    I --> J["Key 1: Tensor"]
    I --> K["Key 2: Tensor"]
    I --> L["Key n: Tensor"]
```

The decoder creates a separate linear layer for each output modality, mapping from the input feature dimension to the flattened output dimension.

Sources: [robomimic/models/obs_nets.py:284-354](), [examples/simple_obs_nets.py:119-129]()

## ObservationGroupEncoder

The `ObservationGroupEncoder` allows for encoding multiple observation dictionaries (observation groups) into a single flat, concatenated vector representation. This is useful for architectures that need to process multiple types of inputs, such as observations, goals, and subgoals.

```mermaid
flowchart TD
    A["Input: Multiple Observation Groups"] --> B["ObservationGroupEncoder"]
    
    subgraph B["ObservationGroupEncoder"]
        C["ObservationEncoder for Group 1"] --> G["Concat"]
        D["ObservationEncoder for Group 2"] --> G
        E["ObservationEncoder for Group n"] --> G
    end
    
    B --> F["Combined Feature Vector"]
```

Each group has its own `ObservationEncoder` that processes the observations within that group, and the outputs are concatenated.

Sources: [robomimic/models/obs_nets.py:357-469]()

## Multi-Input, Multi-Output Networks

Robomimic provides higher-level wrappers that utilize the encoders and decoders to create complete multi-input, multi-output network architectures.

### MIMO_MLP

The `MIMO_MLP` class creates a network that takes multiple observation dictionaries as input and outputs dictionaries of tensors:

```mermaid
flowchart LR
    A["Input Observation Groups"] --> B["MIMO_MLP"]
    
    subgraph B["MIMO_MLP"]
        C["ObservationGroupEncoder"] --> D["MLP Layers"]
        D --> E["ObservationDecoder"]
    end
    
    B --> F["Output Dictionary"]
```

This architecture is used as the backbone for most policy and value networks in robomimic.

Sources: [robomimic/models/obs_nets.py:472-605]()

### RNN_MIMO_MLP

The `RNN_MIMO_MLP` extends `MIMO_MLP` to handle sequence data:

```mermaid
flowchart LR
    A["Input Observation Sequences"] --> B["RNN_MIMO_MLP"]
    
    subgraph B["RNN_MIMO_MLP"]
        C["ObservationGroupEncoder (per timestep)"] --> D["RNN"]
        D --> E["MLP (optional)"]
        E --> F["ObservationDecoder"]
    end
    
    B --> G["Output Dictionary"]
```

This class processes sequences of observations using RNN variants like LSTM or GRU, and can either produce outputs at each timestep or just for the final state.

Sources: [robomimic/models/obs_nets.py:608-855]()

### MIMO_Transformer

The `MIMO_Transformer` uses a transformer architecture instead of an RNN for sequence processing:

```mermaid
flowchart LR
    A["Input Observation Sequences"] --> B["MIMO_Transformer"]
    
    subgraph B["MIMO_Transformer"]
        C["ObservationGroupEncoder (per timestep)"] --> D["Positional Encoding"]
        D --> E["Transformer Blocks"]
        E --> F["ObservationDecoder"]
    end
    
    B --> G["Output Dictionary"]
```

This class is useful for learning dependencies between observations across different timesteps without the sequential constraints of RNNs.

Sources: [robomimic/models/obs_nets.py:858-1093]()

## Data Flow

The following diagram illustrates the complete data flow through observation networks in robomimic:

```mermaid
flowchart TD
    A["Raw Observation Dict"] --> B["ObservationEncoder/ObservationGroupEncoder"]
    
    subgraph B["ObservationEncoder Processing"]
        C["Key 1 (e.g., camera)"] --> D["Randomizer (Optional)"]
        D --> E["CNN Network"]
        E --> F["Pooling"]
        F --> G["Flatten"]
        
        H["Key 2 (e.g., robot_state)"] --> I["MLP Network"]
        I --> J["Flatten"]
        
        G --> K["Concatenate"]
        J --> K
    end
    
    B --> L["Feature Vector"]
    L --> M["Policy Network (e.g., MIMO_MLP)"]
    M --> N["ObservationDecoder"]
    N --> O["Action Outputs"]
```

The process can be summarized as:
1. Raw observations are passed to an `ObservationEncoder` or `ObservationGroupEncoder`
2. Each observation key is processed by its own network (e.g., CNN for images, MLP for state)
3. All processed features are flattened and concatenated
4. The combined feature vector is passed to a policy network
5. The policy network outputs actions or other predictions via an `ObservationDecoder`

Sources: [robomimic/models/obs_nets.py:30-96](), [robomimic/models/obs_nets.py:203-246](), [robomimic/models/obs_nets.py:472-605]()

## Configuration System

Observation networks in robomimic are typically configured through the configuration system. Here's a typical configuration structure:

```python
config.observation.encoder.rgb.core_class = "VisualCore"  # Visual encoder for RGB observations
config.observation.encoder.rgb.core_kwargs.feature_dimension = 64
config.observation.encoder.rgb.core_kwargs.backbone_class = "ResNet18Conv"
config.observation.encoder.rgb.core_kwargs.backbone_kwargs.pretrained = False
config.observation.encoder.rgb.core_kwargs.pool_class = "SpatialSoftmax"
config.observation.encoder.rgb.core_kwargs.pool_kwargs.num_kp = 32

config.observation.encoder.low_dim.core_class = "MLP"  # MLP encoder for low-dimensional states
config.observation.encoder.low_dim.core_kwargs.feature_dimension = 32
config.observation.encoder.low_dim.core_kwargs.layer_dims = (128, 64)
```

These configuration parameters are used by the `obs_encoder_factory` function to create the appropriate encoder networks.

Sources: [tests/test_bc.py:53-66](), [tests/test_bcq.py:53-66](), [tests/test_cql.py:53-66]()

## Example Usage

Here's a minimal example of creating and using an `ObservationEncoder`:

```python
# Define observation shapes
obs_shapes = OrderedDict({
    "camera": [3, 224, 224],
    "robot_state": [12]
})

# Create encoder using factory function
encoder = obs_encoder_factory(
    obs_shapes=obs_shapes,
    feature_activation=nn.ReLU
)

# Process observations
obs_dict = {
    "camera": torch.randn(32, 3, 224, 224),  # batch of 32 images
    "robot_state": torch.randn(32, 12)        # batch of 32 state vectors
}
features = encoder(obs_dict)  # Shape: [32, feature_dim]
```

For more complex usage, see the example script in `examples/simple_obs_nets.py`.

Sources: [examples/simple_obs_nets.py:17-129]()

## Conclusion

Observation Networks in robomimic provide a flexible and modular framework for processing different observation modalities. The `ObservationEncoder` and `ObservationDecoder` serve as the basic building blocks, while higher-level wrappers like `MIMO_MLP` and `RNN_MIMO_MLP` provide end-to-end solutions for policy and value networks.

Understanding these components is essential for developing custom network architectures or modifying existing ones to support new observation types or network structures.

Sources: [robomimic/models/obs_nets.py:1-9](), [docs/modules/models.md:95-166]()

---

# Page: Data Randomizers

# Data Randomizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/models/base_nets.py](robomimic/models/base_nets.py)
- [robomimic/models/obs_core.py](robomimic/models/obs_core.py)
- [robomimic/utils/obs_utils.py](robomimic/utils/obs_utils.py)

</details>



## Purpose and Scope

This document describes the data randomization system in robomimic, which provides data augmentation capabilities for observation processing during training. Randomizers apply transformations to raw observations (e.g., random crops, color jitter, noise) and handle the corresponding adjustments to encoded features. For information about observation encoders that process the randomized data, see [Encoder Cores and Backbones](#2.3). For details on the broader observation processing pipeline, see [Observation Processing](#2).

---

## Overview

Data randomizers are PyTorch modules that augment observation data during training to improve policy generalization. They implement a two-stage processing pattern:

1. **`forward_in`**: Applies augmentation to raw observations before encoding (e.g., crop images, add noise)
2. **`forward_out`**: Processes encoded features to account for the augmentation (e.g., average over multiple crops)

Randomizers automatically switch behavior between training and evaluation modes using PyTorch's `self.training` flag. During evaluation, most randomizers apply deterministic transformations (e.g., center crops instead of random crops) to ensure consistent inference.

**Key Features:**
- Automatic registration via metaclass hooks
- Training/eval mode switching
- Compatible with all observation modalities (rgb, depth, scan, etc.)
- Configurable through the observation encoder config
- Support for multiple augmentation samples per input

**Sources:** [robomimic/models/obs_core.py:368-487]()

---

## Architecture and Registration

### Class Hierarchy

```mermaid
graph TB
    Module["BaseNets.Module<br/>(abstract base)"]
    Randomizer["Randomizer<br/>(abstract base)"]
    CropRand["CropRandomizer"]
    ColorRand["ColorRandomizer"]
    NoiseRand["GaussianNoiseRandomizer"]
    
    Module --> Randomizer
    Randomizer --> CropRand
    Randomizer --> ColorRand
    Randomizer --> NoiseRand
    
    Registry["OBS_RANDOMIZERS<br/>global dict"]
    
    CropRand -."registers via<br/>__init_subclass__".-> Registry
    ColorRand -."registers via<br/>__init_subclass__".-> Registry
    NoiseRand -."registers via<br/>__init_subclass__".-> Registry
    
    ObsEncoder["ObservationEncoder<br/>uses randomizers"]
    Registry -."lookup by name".-> ObsEncoder
```

**Sources:** [robomimic/models/obs_core.py:368-391](), [robomimic/utils/obs_utils.py:45-61]()

### Automatic Registration

All randomizer classes automatically register themselves in the global `OBS_RANDOMIZERS` dictionary when defined, using Python's `__init_subclass__` hook:

```python
def __init_subclass__(cls, **kwargs):
    """Auto-register all Randomizer subclasses"""
    ObsUtils.register_randomizer(cls)
```

This allows users to:
1. Define custom randomizer classes by subclassing `Randomizer`
2. Reference them by string name in configuration files
3. Instantiate them automatically via the observation encoder system

**Registry Location:** The global registry is maintained in [robomimic/utils/obs_utils.py:45]() as `OBS_RANDOMIZERS`.

**Sources:** [robomimic/models/obs_core.py:379-391](), [robomimic/utils/obs_utils.py:59-61]()

---

## Base Randomizer Interface

### Abstract Methods

The `Randomizer` base class defines the following abstract methods that all subclasses must implement:

| Method | Purpose | Returns |
|--------|---------|---------|
| `output_shape_in(input_shape)` | Compute output shape after `forward_in` | List[int] |
| `output_shape_out(input_shape)` | Compute output shape after `forward_out` | List[int] |
| `_forward_in(inputs)` | Apply augmentation to raw inputs | torch.Tensor |
| `_forward_out(inputs)` | Process encoded features | torch.Tensor |
| `_visualize(pre, post, n)` | Debug visualization | None |

**Sources:** [robomimic/models/obs_core.py:399-486]()

### Forward Pass Pipeline

```mermaid
graph LR
    subgraph "Training Mode"
        RawInput["Raw Observation<br/>[B, C, H, W]"]
        ForwardIn["forward_in()<br/>calls _forward_in()"]
        Augmented["Augmented Obs<br/>[B*N, C', H', W']"]
        Encoder["Observation Encoder<br/>(VisualCore, etc)"]
        Encoded["Encoded Features<br/>[B*N, D]"]
        ForwardOut["forward_out()<br/>calls _forward_out()"]
        Pooled["Pooled Features<br/>[B, D]"]
        
        RawInput --> ForwardIn
        ForwardIn --> Augmented
        Augmented --> Encoder
        Encoder --> Encoded
        Encoded --> ForwardOut
        ForwardOut --> Pooled
    end
    
    subgraph "Eval Mode"
        RawInputE["Raw Observation<br/>[B, C, H, W]"]
        ForwardInE["forward_in()<br/>calls _forward_in_eval()"]
        AugmentedE["Deterministic Aug<br/>[B, C', H', W']"]
        EncoderE["Observation Encoder<br/>(VisualCore, etc)"]
        EncodedE["Encoded Features<br/>[B, D]"]
        ForwardOutE["forward_out()<br/>calls _forward_out_eval()"]
        PooledE["Features<br/>[B, D]"]
        
        RawInputE --> ForwardInE
        ForwardInE --> AugmentedE
        AugmentedE --> EncoderE
        EncoderE --> EncodedE
        EncodedE --> ForwardOutE
        ForwardOutE --> PooledE
    end
```

**Key Design Pattern:**
- `forward_in` is called on raw observations before encoding
- `forward_out` is called on encoded features after encoding
- Training mode applies randomization; eval mode applies deterministic transforms
- Batch dimension is often expanded (B → B*N) in `forward_in` and reduced back (B*N → B) in `forward_out`

**Sources:** [robomimic/models/obs_core.py:433-479]()

---

## CropRandomizer

The `CropRandomizer` samples random crops from input images during training and takes center crops during evaluation. Multiple crops can be sampled per image, with features averaged across crops after encoding.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_shape` | tuple | Required | Shape of input images (C, H, W) |
| `crop_height` | int | 76 | Height of cropped region |
| `crop_width` | int | 76 | Width of cropped region |
| `num_crops` | int | 1 | Number of random crops per image |
| `pos_enc` | bool | False | Add 2 channels encoding spatial location |

**Sources:** [robomimic/models/obs_core.py:489-520]()

### Processing Flow

```mermaid
graph TB
    subgraph "Training: forward_in"
        Input1["Input Image<br/>[B, C, H, W]"]
        Sample1["sample_random_image_crops()<br/>Sample N crops per image"]
        Crops1["Crops with pos_enc<br/>[B, N, C+2, CH, CW]"]
        Reshape1["join_dimensions(0, 1)<br/>Flatten batch and crop dims"]
        Output1["Output<br/>[B*N, C+2, CH, CW]"]
        
        Input1 --> Sample1
        Sample1 --> Crops1
        Crops1 --> Reshape1
        Reshape1 --> Output1
    end
    
    subgraph "Evaluation: forward_in"
        Input2["Input Image<br/>[B, C, H, W]"]
        Center["center_crop()<br/>Deterministic center crop"]
        Output2["Output<br/>[B, C, CH, CW]"]
        
        Input2 --> Center
        Center --> Output2
    end
    
    subgraph "forward_out (both modes)"
        Input3["Encoded Features<br/>[B*N, D]"]
        Reshape3["reshape_dimensions()<br/>Split batch and crop dims"]
        Split3["Features<br/>[B, N, D]"]
        Mean3["mean(dim=1)<br/>Average over crops"]
        Output3["Output<br/>[B, D]"]
        
        Input3 --> Reshape3
        Reshape3 --> Split3
        Split3 --> Mean3
        Mean3 --> Output3
    end
```

**Key Implementation Details:**
- Uses `ObsUtils.sample_random_image_crops()` for sampling [robomimic/utils/obs_utils.py:674-741]()
- Optional positional encoding adds 2 channels with normalized (x, y) coordinates
- Center crops during eval ensure consistent evaluation across runs
- Feature averaging in `forward_out` maintains output shape consistency

**Sources:** [robomimic/models/obs_core.py:563-598](), [robomimic/utils/obs_utils.py:674-741]()

---

## ColorRandomizer

The `ColorRandomizer` applies random color jitter transformations (brightness, contrast, saturation, hue) to RGB images during training. Multiple jitter samples can be applied per image, with encoded features averaged afterward.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_shape` | tuple | Required | Shape of input images (C, H, W) |
| `brightness` | float/tuple | 0.3 | Brightness jitter range |
| `contrast` | float/tuple | 0.3 | Contrast jitter range |
| `saturation` | float/tuple | 0.3 | Saturation jitter range |
| `hue` | float/tuple | 0.3 | Hue jitter range |
| `num_samples` | int | 1 | Number of jitter samples per image |

**Float values are converted to ranges:** A float value `v` becomes `[max(0, 1-v), 1+v]` for brightness/contrast/saturation and `[-v, v]` for hue.

**Sources:** [robomimic/models/obs_core.py:629-667]()

### Transform Generation

The randomizer generates color jitter transforms using PyTorch's torchvision functional API:

```mermaid
graph LR
    GetTransform["get_transform()"]
    
    Brightness["brightness_factor<br/>random.uniform()"]
    Contrast["contrast_factor<br/>random.uniform()"]
    Saturation["saturation_factor<br/>random.uniform()"]
    Hue["hue_factor<br/>random.uniform()"]
    
    Shuffle["random.shuffle()<br/>Randomize order"]
    
    Compose["Compose()<br/>Chain transforms"]
    
    GetTransform --> Brightness
    GetTransform --> Contrast
    GetTransform --> Saturation
    GetTransform --> Hue
    
    Brightness --> Shuffle
    Contrast --> Shuffle
    Saturation --> Shuffle
    Hue --> Shuffle
    
    Shuffle --> Compose
```

**Implementation:**
- Each jitter parameter is sampled uniformly from its configured range
- Transforms are applied in random order to prevent bias
- Uses `TVF.adjust_brightness`, `TVF.adjust_contrast`, etc. from torchvision
- `get_batch_transform(N)` creates a Lambda that applies N different transforms per batch element

**Sources:** [robomimic/models/obs_core.py:670-718]()

### Forward Pass Behavior

**Training (`_forward_in`):**
1. Generate batch transform with `N = num_samples` unique jitters
2. Apply to input images: [B, C, H, W] → [B*N, C, H, W]
3. Each batch element gets N different color jitters

**Training (`_forward_out`):**
1. Reshape encoded features: [B*N, D] → [B, N, D]
2. Average over samples: mean(dim=1) → [B, D]

**Evaluation:**
- Both `_forward_in_eval` and `_forward_out_eval` return inputs unchanged
- No color jitter applied during evaluation

**Sources:** [robomimic/models/obs_core.py:730-756]()

---

## GaussianNoiseRandomizer

The `GaussianNoiseRandomizer` adds Gaussian noise to observations during training. This is useful for improving robustness to sensor noise and measurement uncertainty.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_shape` | tuple | Required | Shape of input observations |
| `noise_mean` | float | 0.0 | Mean of Gaussian noise |
| `noise_std` | float | 0.3 | Standard deviation of noise |
| `limits` | tuple or None | None | Optional (min, max) clamping bounds |
| `num_samples` | int | 1 | Number of noisy samples per input |

**Sources:** [robomimic/models/obs_core.py:786-812]()

### Processing Flow

```mermaid
graph TB
    Input["Input Observation<br/>[B, ...]"]
    Repeat["repeat_by_expand_at()<br/>Repeat N times"]
    Expanded["Expanded<br/>[B*N, ...]"]
    Noise["torch.rand() * noise_std<br/>+ noise_mean"]
    Add["Add noise to inputs"]
    Clamp["torch.clip()<br/>(optional, if limits set)"]
    Noisy["Noisy Observations<br/>[B*N, ...]"]
    
    Encode["Observation Encoder"]
    Encoded["Encoded Features<br/>[B*N, D]"]
    
    Reshape["reshape_dimensions()<br/>[B*N, D] -> [B, N, D]"]
    Mean["mean(dim=1)<br/>Average over samples"]
    Output["Output<br/>[B, D]"]
    
    Input --> Repeat
    Repeat --> Expanded
    Expanded --> Add
    Noise --> Add
    Add --> Clamp
    Clamp --> Noisy
    Noisy --> Encode
    Encode --> Encoded
    Encoded --> Reshape
    Reshape --> Mean
    Mean --> Output
```

**Key Characteristics:**
- Applies to any observation modality (not just images)
- Samples noise independently for each of the N samples
- Optional clamping ensures noisy observations stay within valid ranges
- No noise added during evaluation (identity transform)

**Sources:** [robomimic/models/obs_core.py:824-849]()

---

## Training vs Evaluation Behavior

All randomizers implement mode-dependent behavior through the `forward_in` and `forward_out` methods:

### Mode Switching Logic

```mermaid
graph TB
    ForwardIn["forward_in(inputs)"]
    CheckTrain{"self.training?"}
    TrainPath["_forward_in(inputs)<br/>Apply randomization"]
    EvalPath["_forward_in_eval(inputs)<br/>Deterministic or identity"]
    Visualize["visualize_image_randomizer()<br/>(if VISUALIZE_RANDOMIZER=True)"]
    
    ForwardOut["forward_out(inputs)"]
    CheckTrain2{"self.training?"}
    TrainPath2["_forward_out(inputs)<br/>Pool over samples"]
    EvalPath2["_forward_out_eval(inputs)<br/>Usually identity"]
    
    ForwardIn --> CheckTrain
    CheckTrain -->|Yes| TrainPath
    CheckTrain -->|No| EvalPath
    TrainPath --> Visualize
    
    ForwardOut --> CheckTrain2
    CheckTrain2 -->|Yes| TrainPath2
    CheckTrain2 -->|No| EvalPath2
```

**Sources:** [robomimic/models/obs_core.py:433-479]()

### Behavior Summary Table

| Randomizer | Training: `forward_in` | Eval: `forward_in` | Training: `forward_out` | Eval: `forward_out` |
|------------|------------------------|--------------------|-----------------------|---------------------|
| **CropRandomizer** | Random crops, expand batch | Center crop, no expansion | Average over crops | Identity |
| **ColorRandomizer** | Random color jitter, expand batch | Identity | Average over samples | Identity |
| **GaussianNoiseRandomizer** | Add Gaussian noise, expand batch | Identity | Average over samples | Identity |

**Design Rationale:**
- Training mode applies stochastic augmentation to improve generalization
- Evaluation mode ensures deterministic, reproducible inference
- `forward_out` averaging cancels out the batch expansion from `forward_in`
- Network output shape is identical with or without randomizers

**Sources:** [robomimic/models/obs_core.py:462-479]()

---

## Integration with Observation Encoders

Randomizers are instantiated and used by observation encoders (particularly `ObservationEncoder` and `ObservationGroupEncoder`) based on configuration settings.

### Configuration Flow

```mermaid
graph TB
    Config["config.observation.encoder"]
    
    ModalityConfig["Per-modality config<br/>e.g., encoder.rgb"]
    
    RandomizerKwargs["obs_randomizer_kwargs<br/>{CropRandomizer: {...}}"]
    
    ObsEncoder["ObservationEncoder.__init__()"]
    
    CreateRand["Create randomizer instance<br/>randomizer_class(**kwargs)"]
    
    Registry["OBS_RANDOMIZERS<br/>string -> class lookup"]
    
    ObsNet["self.nets[modality]['randomizer']<br/>Store in module dict"]
    
    Config --> ModalityConfig
    ModalityConfig --> RandomizerKwargs
    RandomizerKwargs --> ObsEncoder
    ObsEncoder --> Registry
    Registry --> CreateRand
    CreateRand --> ObsNet
```

**Sources:** [robomimic/utils/obs_utils.py:85-110]()

### Usage in Forward Pass

Randomizers are applied at two points in the observation encoding pipeline:

1. **Before Encoding (`forward_in`):**
   - Applied to raw observations (e.g., uint8 images)
   - After `process_obs()` but before encoder core

2. **After Encoding (`forward_out`):**
   - Applied to encoded features (e.g., flattened representations)
   - Before concatenating with other modalities

**Example flow in ObservationEncoder:**
```
Raw Obs → process_obs() → randomizer.forward_in() → 
EncoderCore (VisualCore) → randomizer.forward_out() → 
Concatenate modalities → Output
```

**Sources:** Referenced in observation network documentation [Observation Networks](#2.4)

---

## Visualization and Debugging

Randomizers include built-in visualization support for debugging augmentation behavior. This can be enabled by setting the `VISUALIZE_RANDOMIZER` macro.

### Visualization Flow

When `VISUALIZE_RANDOMIZER = True` in [robomimic/macros.py]():

```mermaid
graph LR
    ForwardIn["forward_in(inputs)"]
    ApplyRand["_forward_in(inputs)"]
    CheckVis{"VISUALIZE_RANDOMIZER?"}
    Visualize["_visualize()<br/>pre/post comparison"]
    VisUtil["visualize_image_randomizer()<br/>Create matplotlib figures"]
    Return["Return randomized_inputs"]
    
    ForwardIn --> ApplyRand
    ApplyRand --> CheckVis
    CheckVis -->|True| Visualize
    CheckVis -->|False| Return
    Visualize --> VisUtil
    VisUtil --> Return
```

**Visualization Output:**
- Side-by-side comparison of original and randomized observations
- Shows multiple samples when `num_crops > 1` or `num_samples > 1`
- Automatically handles channel permutation for image display (CHW → HWC)
- Samples a random subset of the batch for efficiency

**Sources:** [robomimic/models/obs_core.py:439-444](), [robomimic/models/obs_core.py:600-619]()

---

## Creating Custom Randomizers

To create a custom randomizer:

1. **Subclass `Randomizer`:**
```python
from robomimic.models.obs_core import Randomizer

class MyRandomizer(Randomizer):
    def __init__(self, input_shape, my_param=1.0):
        super().__init__()
        self.input_shape = input_shape
        self.my_param = my_param
```

2. **Implement required methods:**
   - `output_shape_in(input_shape)`: Return output shape after `forward_in`
   - `output_shape_out(input_shape)`: Return output shape after `forward_out`
   - `_forward_in(inputs)`: Apply augmentation (training mode)
   - `_forward_out(inputs)`: Process encoded features (training mode)
   - `_visualize(pre, post, n)`: Debug visualization

3. **Optional: Override eval methods:**
   - `_forward_in_eval(inputs)`: Custom eval behavior (default: identity)
   - `_forward_out_eval(inputs)`: Custom eval behavior (default: identity)

4. **Automatic registration:**
   - The `__init_subclass__` hook automatically registers your class
   - Reference by string name `"MyRandomizer"` in config files

5. **Use in configuration:**
```json
{
  "observation": {
    "encoder": {
      "rgb": {
        "obs_randomizer_class": "MyRandomizer",
        "obs_randomizer_kwargs": {
          "my_param": 2.0
        }
      }
    }
  }
}
```

**Sources:** [robomimic/models/obs_core.py:368-391]()

---

## Summary

Data randomizers in robomimic provide a flexible, extensible framework for observation augmentation:

- **Automatic registration** via metaclass hooks enables config-driven instantiation
- **Two-stage processing** (`forward_in`/`forward_out`) cleanly separates raw and encoded augmentation
- **Mode-dependent behavior** ensures proper training augmentation and deterministic evaluation
- **Three built-in randomizers** cover common augmentation needs: crops, color jitter, and noise
- **Seamless integration** with observation encoders through standardized interfaces

This design allows policies to train on augmented data while maintaining consistent evaluation behavior, improving generalization without complicating the core training loop.

**Sources:** [robomimic/models/obs_core.py:368-877](), [robomimic/utils/obs_utils.py:45-61]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/scripts/download_momart_datasets.py](robomimic/scripts/download_momart_datasets.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)

</details>



**Purpose and Scope**: This page provides an overview of robomimic's dataset system, including dataset sources, registry mechanisms, HDF5 format, and integration with the training pipeline. For detailed information on the internal HDF5 structure and data organization, see [Dataset Structure](#3.2). For data loading and processing mechanisms during training, see [SequenceDataset and Loading](#3.3). For tools to manipulate and visualize datasets, see [Dataset Tools](#3.4). For environment configuration and metadata, see [Environment Creation and Metadata](#4.3).

## Overview

Robomimic provides a standardized dataset system for imitation learning and offline reinforcement learning. The framework includes:

- Centralized registry system for dataset discovery (`DATASET_REGISTRY`, `MOMART_DATASET_REGISTRY`)
- Automated download scripts for simulation and real-world datasets
- Standardized HDF5 format storing demonstration trajectories
- Multiple dataset types: proficient-human (ph), multi-human (mh), machine-generated (mg), paired
- Integration with PyTorch data loading infrastructure

All datasets use HDF5 files containing observation sequences, actions, rewards, and environment metadata required to reconstruct the exact simulation configuration.

**Sources**: robomimic/__init__.py:1-170, robomimic/scripts/download_datasets.py:1-174

## Dataset Registry System

Two global dictionaries manage dataset metadata and download URLs:

- `DATASET_REGISTRY`: Maps simulation and real-world datasets
- `MOMART_DATASET_REGISTRY`: Maps mobile manipulation datasets

### Registry Data Structure

```mermaid
graph TB
    subgraph "DATASET_REGISTRY Structure"
        Task["task<br/>'lift', 'can', 'square', etc."]
        DatasetType["dataset_type<br/>'ph', 'mh', 'mg', 'paired'"]
        HDF5Type["hdf5_type<br/>'raw', 'low_dim', 'image', etc."]
        Info["Metadata<br/>{url: str, horizon: int}"]
    end
    
    subgraph "MOMART_DATASET_REGISTRY Structure"
        MTask["task<br/>'table_setup_from_dishwasher', etc."]
        MType["dataset_type<br/>'expert', 'suboptimal', 'generalize', 'sample'"]
        MInfo["Metadata<br/>{url: str, size: float}"]
    end
    
    Task --> DatasetType
    DatasetType --> HDF5Type
    HDF5Type --> Info
    
    MTask --> MType
    MType --> MInfo
```

**Sources**: robomimic/__init__.py:4-29, robomimic/__init__.py:35-54

### Registration Functions

The `register_dataset_link()` and `register_momart_dataset_link()` functions populate the registries:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `register_dataset_link()` | Register robosuite dataset | task, dataset_type, hdf5_type, link, horizon |
| `register_momart_dataset_link()` | Register MoMaRT dataset | task, dataset_type, link, dataset_size |

**Sources**: robomimic/__init__.py:35-54, robomimic/__init__.py:118-135

### Available Dataset Types

#### Robosuite/Real-World Datasets

| Dataset Type | Code | Description | Available Tasks |
|--------------|------|-------------|-----------------|
| Proficient-Human | `ph` | High-quality demonstrations | lift, can, square, transport, tool_hang (sim)<br/>lift_real, can_real, tool_hang_real (real) |
| Multi-Human | `mh` | Varied skill demonstrations | lift, can, square, transport |
| Machine-Generated | `mg` | Automated policy rollouts | lift, can |
| Paired | `paired` | Goal-conditioned pairs | can |

**Sources**: robomimic/__init__.py:62-116, robomimic/scripts/download_datasets.py:53-54

#### MoMaRT Mobile Manipulation Datasets

| Dataset Type | Code | Description | Size Range |
|--------------|------|-------------|------------|
| Expert | `expert` | Expert demonstrations | 14-23 GB |
| Suboptimal | `suboptimal` | Mixed quality demonstrations | 14-36 GB |
| Generalize | `generalize` | Generalization test scenarios | 2.9-5.4 GB |
| Sample | `sample` | Small sample datasets | 0.6-1.1 GB |

Tasks: `table_setup_from_dishwasher`, `table_setup_from_dresser`, `table_cleanup_to_dishwasher`, `table_cleanup_to_sink`, `unload_dishwasher`

**Sources**: robomimic/__init__.py:137-166, robomimic/scripts/download_momart_datasets.py:55-67

### HDF5 Types

| HDF5 Type | Code | Content | Use Case |
|-----------|------|---------|----------|
| Raw | `raw` | Simulation states only | Extract observations later |
| Low-dimensional | `low_dim` | Proprioception + object states | State-based policies |
| Image | `image` | RGB images + low-dim | Vision-based policies |
| Low-dim sparse | `low_dim_sparse` | Low-dim + sparse rewards | Sparse reward learning |
| Low-dim dense | `low_dim_dense` | Low-dim + dense rewards | Dense reward learning |
| Image sparse | `image_sparse` | Images + sparse rewards | Vision + sparse rewards |
| Image dense | `image_dense` | Images + dense rewards | Vision + dense rewards |

**Sources**: robomimic/scripts/download_datasets.py:55

## Dataset Sources and Download Mechanism

```mermaid
graph TB
    subgraph "Dataset Hosting"
        HF["HuggingFace Hub<br/>repo: amandlek/robomimic<br/>HF_REPO_ID"]
        Stanford["Stanford Server<br/>downloads.cs.stanford.edu"]
    end
    
    subgraph "Dataset Categories"
        SimDatasets["Simulation Datasets<br/>DATASET_REGISTRY"]
        RealDatasets["Real Robot Datasets<br/>DATASET_REGISTRY<br/>(tasks ending in '_real')"]
        MomartDatasets["MoMaRT Datasets<br/>MOMART_DATASET_REGISTRY"]
    end
    
    subgraph "Download Scripts"
        DLScript["download_datasets.py<br/>FileUtils.download_file_from_hf()<br/>FileUtils.download_url()"]
        DLMomart["download_momart_datasets.py<br/>FileUtils.download_url()"]
    end
    
    subgraph "Local Storage"
        LocalHDF5["robomimic/datasets/<br/>task/dataset_type/<br/>*.hdf5"]
    end
    
    HF -.->|"sim datasets"| SimDatasets
    Stanford -.->|"real datasets"| RealDatasets
    Stanford -.->|"momart datasets"| MomartDatasets
    
    SimDatasets --> DLScript
    RealDatasets --> DLScript
    MomartDatasets --> DLMomart
    
    DLScript --> LocalHDF5
    DLMomart --> LocalHDF5
```

**Sources**: robomimic/__init__.py:32, robomimic/scripts/download_datasets.py:159-172, robomimic/scripts/download_momart_datasets.py:140-161

### Download Scripts Usage

**`download_datasets.py`** - Download simulation and real-world robosuite datasets:

```bash
# Default: lift task, ph dataset, low_dim observations
python download_datasets.py

# Download specific configurations
python download_datasets.py --tasks can square --dataset_types ph mh --hdf5_types low_dim image

# Download all simulation tasks
python download_datasets.py --tasks sim --dataset_types all --hdf5_types all

# Download all real robot datasets
python download_datasets.py --tasks real

# Dry run to preview downloads
python download_datasets.py --tasks all --dry_run
```

**Sources**: robomimic/scripts/download_datasets.py:1-174

**`download_momart_datasets.py`** - Download MoMaRT mobile manipulation datasets:

```bash
# Default: table_setup_from_dishwasher task, expert dataset
python download_momart_datasets.py

# Download all expert datasets (size warning required)
python download_momart_datasets.py --tasks all --dataset_types expert

# Download sample datasets for testing
python download_momart_datasets.py --tasks all --dataset_types sample

# Dry run to check sizes
python download_momart_datasets.py --tasks all --dataset_types all --dry_run
```

**Sources**: robomimic/scripts/download_momart_datasets.py:1-162

## HDF5 Dataset Format Overview

Robomimic datasets use HDF5 files with a standardized hierarchical structure:

```mermaid
graph TB
    Root["/"]
    
    DataGrp["data/<br/>(demonstration group)"]
    Demo0["demo_0/<br/>(trajectory 0)"]
    Demo1["demo_1/<br/>(trajectory 1)"]
    DemoN["demo_N/<br/>(trajectory N)"]
    
    ObsGrp["obs/<br/>(observation group)"]
    ObsKey1["agentview_image<br/>(RGB camera)"]
    ObsKey2["robot0_eef_pos<br/>(end-effector position)"]
    ObsKeyN["...<br/>(other observations)"]
    
    Actions["actions<br/>(T, action_dim)"]
    States["states<br/>(T, state_dim)"]
    Rewards["rewards<br/>(T,)"]
    Dones["dones<br/>(T,)"]
    
    MaskGrp["mask/<br/>(filter keys)"]
    TrainMask["train<br/>(demo indices array)"]
    ValidMask["valid<br/>(demo indices array)"]
    
    EnvArgs["env_args<br/>(JSON string)<br/>serialized from<br/>EnvRobosuite.serialize()"]
    
    Root --> DataGrp
    Root --> MaskGrp
    Root --> EnvArgs
    
    DataGrp --> Demo0
    DataGrp --> Demo1
    DataGrp --> DemoN
    
    Demo0 --> ObsGrp
    Demo0 --> Actions
    Demo0 --> States
    Demo0 --> Rewards
    Demo0 --> Dones
    
    ObsGrp --> ObsKey1
    ObsGrp --> ObsKey2
    ObsGrp --> ObsKeyN
    
    MaskGrp --> TrainMask
    MaskGrp --> ValidMask
```

**Sources**: Based on system architecture; detailed structure documented in [Dataset Structure](#3.2)

### Environment Metadata Serialization

Each dataset stores environment metadata via `EnvRobosuite.serialize()`:

```python
# Serialized to dataset at "env_args" key
{
    "env_name": "Lift",              # Environment class name
    "env_version": "1.5.0",          # robosuite version
    "type": EnvType.ROBOSUITE_TYPE,  # Environment type enum
    "env_kwargs": {                  # Complete initialization kwargs
        "robots": "Panda",
        "controller_configs": {...},
        "camera_names": ["agentview"],
        "camera_heights": 84,
        "camera_widths": 84,
        # ... all env configuration
    }
}
```

This metadata enables exact environment reconstruction during training and evaluation without manual configuration.

**Sources**: robomimic/envs/env_robosuite.py:451-462

### Dataset Processing Environment Creation

The `EnvRobosuite.create_for_data_processing()` class method creates environments configured for dataset processing tasks:

```python
# Used by dataset processing scripts
env = EnvRobosuite.create_for_data_processing(
    env_name="Lift",
    camera_names=["agentview", "robot0_eye_in_hand"],
    camera_height=84,
    camera_width=84,
    reward_shaping=True,
    use_depth_obs=False,
)
```

This method initializes `ObsUtils` with appropriate modality specifications and configures rendering parameters.

**Sources**: robomimic/envs/env_robosuite.py:464-545

## Integration with Training Pipeline

```mermaid
graph TB
    subgraph "Dataset Storage"
        HDF5Dataset["HDF5 File<br/>.hdf5"]
        EnvMeta["env_args<br/>(environment metadata)"]
    end
    
    subgraph "Data Loading"
        SeqDataset["SequenceDataset<br/>robomimic/utils/dataset.py"]
        MetaDataset["MetaDataset<br/>(multi-dataset aggregation)"]
        DataLoader["torch.utils.data.DataLoader<br/>(batching + workers)"]
    end
    
    subgraph "Observation Processing"
        ObsUtils["ObsUtils<br/>global registry"]
        ProcessObs["process_obs_dict()<br/>normalize, augment"]
        Encoders["ObservationEncoder<br/>feature extraction"]
    end
    
    subgraph "Training"
        TrainScript["train.py<br/>main training loop"]
        Config["config.train<br/>dataset paths, filter keys"]
        Algorithm["Algo<br/>(BC, BCQ, HBC, etc.)"]
    end
    
    HDF5Dataset --> SeqDataset
    EnvMeta -.->|"environment reconstruction"| TrainScript
    
    SeqDataset --> MetaDataset
    MetaDataset --> DataLoader
    
    DataLoader --> ProcessObs
    ProcessObs --> ObsUtils
    ProcessObs --> Encoders
    
    Config --> TrainScript
    TrainScript --> DataLoader
    Encoders --> Algorithm
```

**Sources**: Based on high-level architecture diagrams and training pipeline

### Training Configuration for Datasets

```python
# Configuration parameters from config.train
config.train.data = "/path/to/dataset.hdf5"          # Single dataset path
config.train.data = ["/path1.hdf5", "/path2.hdf5"]   # Multiple datasets

config.train.hdf5_filter_key = "train"               # Filter key for training demos
config.train.hdf5_validation_filter_key = "valid"    # Filter key for validation

config.train.hdf5_cache_mode = "low_dim"             # Cache strategy: all, low_dim, None
config.train.seq_length = 10                         # Sequence length for RNN policies
config.train.frame_stack = 1                         # Number of frames to stack
config.train.pad_seq_length = True                   # Pad sequences to fixed length
config.train.pad_frame_stack = True                  # Pad frame stacks

config.train.dataset_keys = ["actions", "rewards"]   # Dataset keys to load
config.train.goal_mode = None                        # Goal conditioning: None, last, etc.
config.train.num_data_workers = 0                    # PyTorch DataLoader workers
config.train.batch_size = 100                        # Training batch size
```

**Sources**: Based on training configuration system

## Test Datasets

Utility functions provide access to test datasets for development and testing:

```python
from robomimic.utils.test_utils import example_dataset_path, example_momart_dataset_path

# Get appropriate test dataset based on robosuite version
dataset_path = example_dataset_path()
# Returns: tests/assets/test.hdf5 (v0.3)
#          tests/assets/test_v141.hdf5 (v1.4)
#          tests/assets/test_v15.hdf5 (v1.5+)
# Automatically downloads from HuggingFace if missing

# Get test MoMaRT dataset
momart_path = example_momart_dataset_path()
# Returns: tests/assets/test_momart.hdf5
# Downloads sample dataset (0.6GB) if missing with user confirmation
```

**Sources**: robomimic/utils/test_utils.py:42-105

## Summary

The robomimic dataset system provides:

| Component | Description | Key Code Entities |
|-----------|-------------|-------------------|
| **Registry** | Centralized dataset catalog | `DATASET_REGISTRY`, `MOMART_DATASET_REGISTRY`, `HF_REPO_ID` |
| **Download** | Automated dataset retrieval | `download_datasets.py`, `download_momart_datasets.py`, `FileUtils.download_file_from_hf()` |
| **Format** | Standardized HDF5 structure | `data/`, `mask/`, `env_args` groups |
| **Metadata** | Environment serialization | `EnvRobosuite.serialize()`, `env_kwargs` |
| **Integration** | Training pipeline connection | `SequenceDataset`, `MetaDataset`, `DataLoader` |

**Dataset Type Codes**:
- Robosuite: `ph` (proficient-human), `mh` (multi-human), `mg` (machine-generated), `paired`
- MoMaRT: `expert`, `suboptimal`, `generalize`, `sample`

**HDF5 Type Codes**: `raw`, `low_dim`, `image`, `low_dim_sparse`, `low_dim_dense`, `image_sparse`, `image_dense`

For details on internal HDF5 structure including observation format, action storage, and filter keys, see [Dataset Structure](#3.2). For information on data loading mechanisms, caching strategies, and normalization, see [SequenceDataset and Loading](#3.3). For dataset manipulation tools including playback and observation extraction, see [Dataset Tools](#3.4).

**Sources**: robomimic/__init__.py:1-170, robomimic/scripts/download_datasets.py:1-174, robomimic/scripts/download_momart_datasets.py:1-162, robomimic/envs/env_robosuite.py:451-545

---

# Page: Dataset Sources and Registry

# Dataset Sources and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/scripts/download_momart_datasets.py](robomimic/scripts/download_momart_datasets.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)

</details>



This document explains the Dataset Registry system in robomimic, which manages dataset links from multiple sources (HuggingFace and Stanford servers), stores dataset metadata, and facilitates dataset discovery and downloading. The registry serves as a centralized repository of information about available datasets for training and evaluation.

For information about dataset structure, see page 3.2. For details on how to load and interact with datasets once they're downloaded, see page 3.3.

## Overview and Purpose

The Dataset Registry maintains two global dictionaries defined in [robomimic/__init__.py:18-29]() that store organized information about available datasets from multiple sources:

1. `DATASET_REGISTRY` - For standard robosuite simulation and real robot datasets (hosted on HuggingFace and Stanford servers)
2. `MOMART_DATASET_REGISTRY` - For MOMART (mobile manipulation and articulated objects) datasets (hosted on Stanford servers)

These registries enable:
- Dataset discovery for different tasks and dataset types
- Programmatic access to download URLs
- Storage of important metadata (evaluation horizons, dataset sizes)
- Automated downloading via command-line scripts

**Registry Architecture**

```mermaid
graph TB
    subgraph "Dataset Sources"
        HF["HuggingFace Hub<br/>HF_REPO_ID='amandlek/robomimic'"]
        Stanford["Stanford Server<br/>downloads.cs.stanford.edu"]
    end
    
    subgraph "Registry System"
        DREG["DATASET_REGISTRY"]
        MREG["MOMART_DATASET_REGISTRY"]
    end
    
    subgraph "DATASET_REGISTRY Structure"
        Task["task (lift, can, square, etc.)"]
        DType["dataset_type (ph, mh, mg, paired)"]
        HType["hdf5_type (raw, low_dim, image)"]
        Meta1["url + horizon"]
    end
    
    subgraph "MOMART_DATASET_REGISTRY Structure"
        MTask["task (table_setup_from_dishwasher, etc.)"]
        MDType["dataset_type (expert, suboptimal, generalize, sample)"]
        Meta2["url + size (GB)"]
    end
    
    HF --> DREG
    Stanford --> DREG
    Stanford --> MREG
    
    DREG --> Task
    Task --> DType
    DType --> HType
    HType --> Meta1
    
    MREG --> MTask
    MTask --> MDType
    MDType --> Meta2
```

Sources: [robomimic/__init__.py:4-32](), [robomimic/__init__.py:56-169]()

## Registry Structure

### Standard Dataset Registry Structure

The `DATASET_REGISTRY` has a three-level hierarchical structure:

```
{
  task:                   # e.g., "lift", "can", "square"
      dataset_type:       # e.g., "ph" (proficient human), "mh" (multi-human)
          hdf5_type:      # e.g., "raw", "low_dim", "image"
              url: path in Hugging Face repo
              horizon: evaluation horizon value
}
```

### MOMART Dataset Registry Structure

The `MOMART_DATASET_REGISTRY` has a simpler two-level structure:

```
{
  task:                   # e.g., "table_setup_from_dishwasher"
      dataset_type:       # e.g., "expert", "suboptimal"
          url: direct download link
          size: dataset size in GB
}
```

Sources: [robomimic/__init__.py:4-29]()

## Registration Mechanisms

The registry provides two main functions for registering datasets:

### Standard Dataset Registration

```mermaid
flowchart LR
    A["register_dataset_link()"] --> B["Check if task exists"]
    B --> C["Check if dataset_type exists"]
    C --> D["Store URL and horizon"]
    D --> E["DATASET_REGISTRY[task][dataset_type][hdf5_type]"]
```

Sources: [robomimic/__init__.py:35-53]()

### MOMART Dataset Registration

```mermaid
flowchart LR
    A["register_momart_dataset_link()"] --> B["Check if task exists"]
    B --> C["Check if dataset_type exists"]
    C --> D["Store URL and size"]
    D --> E["MOMART_DATASET_REGISTRY[task][dataset_type]"]
```

Sources: [robomimic/__init__.py:118-134]()

## Dataset Types and Sources

The registry comes pre-populated with links to official robomimic datasets through the `register_all_links()` and `register_all_momart_links()` functions called at module initialization.

### Standard Robosuite and Real Robot Datasets

The following dataset types are registered in `DATASET_REGISTRY` via [robomimic/__init__.py:56-115]():

| Dataset Type | Full Name | Description | Source | Tasks | HDF5 Types |
|--------------|-----------|-------------|--------|-------|------------|
| **ph** | Proficient Human | High-quality demonstrations from skilled human operators | HuggingFace / Stanford | lift, can, square, transport, tool_hang (+ _real variants) | raw, low_dim, image |
| **mh** | Multi-Human | Demonstrations from multiple operators with varying skill levels | HuggingFace | lift, can, square, transport | raw, low_dim, image |
| **mg** | Machine Generated | Synthetically generated demonstrations from scripted policies | HuggingFace | lift, can | raw, low_dim_sparse, image_sparse, low_dim_dense, image_dense |
| **paired** | Paired Demonstrations | Specialized paired demonstration datasets | HuggingFace | can | raw, low_dim, image |

**Real-world Dataset Variants**: Tasks with the suffix `_real` (e.g., `lift_real`, `can_real`, `tool_hang_real`) are hosted on Stanford servers at `http://downloads.cs.stanford.edu/downloads/rt_benchmark/`.

**HDF5 Type Meanings**:
- `raw`: Contains raw simulation states that can be used to extract observations
- `low_dim`: Pre-extracted low-dimensional observations (proprioception, object states)
- `image`: Pre-extracted image observations (note: some are generated locally via scripts)
- `low_dim_sparse` / `low_dim_dense`: Machine-generated datasets with sparse/dense rewards
- `image_sparse` / `image_dense`: Image versions with sparse/dense rewards

Sources: [robomimic/__init__.py:56-115]()

### MOMART Datasets

| Task | Dataset Types | Approximate Size |
|------|---------------|------------------|
| table_setup_from_dishwasher | expert, suboptimal, generalize, sample | 14GB, 14GB, 3.3GB, 0.6GB |
| table_setup_from_dresser | expert, suboptimal, generalize, sample | 16GB, 17GB, 3.1GB, 0.7GB |
| table_cleanup_to_dishwasher | expert, suboptimal, generalize, sample | 23GB, 36GB, 5.3GB, 1.1GB |
| table_cleanup_to_sink | expert, suboptimal, generalize, sample | 17GB, 28GB, 2.9GB, 0.8GB |
| unload_dishwasher | expert, suboptimal, generalize, sample | 21GB, 27GB, 5.4GB, 1.0GB |

Sources: [robomimic/__init__.py:137-165]()

## Accessing Dataset Information

To access information about a dataset programmatically:

```python
# Import the module which automatically registers all datasets
import robomimic

# For a standard dataset
url = robomimic.DATASET_REGISTRY["lift"]["ph"]["low_dim"]["url"]
horizon = robomimic.DATASET_REGISTRY["lift"]["ph"]["low_dim"]["horizon"]

# For a MOMART dataset
url = robomimic.MOMART_DATASET_REGISTRY["table_setup_from_dishwasher"]["expert"]["url"]
size = robomimic.MOMART_DATASET_REGISTRY["table_setup_from_dishwasher"]["expert"]["size"]
```

Sources: [robomimic/__init__.py:18-29]()

## Dataset Hosting and Download

### Dataset Sources

Datasets are hosted in two primary locations based on type:

| Source | Datasets | Access Method | URL Format |
|--------|----------|---------------|------------|
| **HuggingFace Hub** | Simulation datasets (ph, mh, mg, paired) | `FileUtils.download_file_from_hf()` | Relative paths in repo `HF_REPO_ID="amandlek/robomimic"` |
| **Stanford Server** | Real robot datasets, MOMART datasets | `FileUtils.download_url()` | Direct HTTP URLs `http://downloads.cs.stanford.edu/...` |

Sources: [robomimic/__init__.py:31-32](), [robomimic/__init__.py:66-82](), [robomimic/__init__.py:163-164]()

### Download Scripts

Two command-line scripts are provided for downloading datasets:

**1. Standard Dataset Download: `download_datasets.py`**

Located at [robomimic/scripts/download_datasets.py:1-174](), this script downloads robosuite and real robot datasets.

Usage examples:
```bash
# Download default (lift ph low_dim)
python download_datasets.py

# Download specific combinations
python download_datasets.py --tasks lift can --dataset_types ph mh --hdf5_types low_dim image

# Download all simulation tasks
python download_datasets.py --tasks sim --dataset_types ph --hdf5_types low_dim

# Download all real robot datasets
python download_datasets.py --tasks real

# Dry run to see what would be downloaded
python download_datasets.py --tasks all --dataset_types all --hdf5_types all --dry_run
```

Arguments:
- `--download_dir`: Override default download location (defaults to `robomimic/datasets/`)
- `--tasks`: List of tasks or special keywords (`all`, `sim`, `real`)
- `--dataset_types`: List of dataset types (`ph`, `mh`, `mg`, `paired`, or `all`)
- `--hdf5_types`: List of HDF5 types (`raw`, `low_dim`, `image`, etc., or `all`)
- `--dry_run`: Preview downloads without actually downloading

Sources: [robomimic/scripts/download_datasets.py:1-174]()

**2. MOMART Dataset Download: `download_momart_datasets.py`**

Located at [robomimic/scripts/download_momart_datasets.py:1-162](), this script downloads MOMART mobile manipulation datasets.

Usage examples:
```bash
# Download default (table_setup_from_dishwasher expert)
python download_momart_datasets.py

# Download specific tasks and types
python download_momart_datasets.py --tasks table_cleanup_to_dishwasher --dataset_types expert suboptimal

# Download all tasks, expert only
python download_momart_datasets.py --tasks all --dataset_types expert

# Download sample datasets (smaller size for testing)
python download_momart_datasets.py --tasks all --dataset_types sample
```

⚠️ **Warning**: MOMART datasets are large (up to 100+ GB). The script requires user confirmation before downloading and displays total size.

Sources: [robomimic/scripts/download_momart_datasets.py:1-162]()

### Download Workflow

**Standard Dataset Download Flow**

```mermaid
flowchart TD
    Start["python download_datasets.py<br/>--tasks --dataset_types --hdf5_types"]
    
    Parse["Parse arguments<br/>Handle 'all', 'sim', 'real' keywords"]
    
    Iterate["Iterate through<br/>DATASET_REGISTRY"]
    
    Check{"Dataset matches<br/>requested filters?"}
    
    GetURL["Get URL from<br/>DATASET_REGISTRY[task][dataset_type][hdf5_type]"]
    
    CheckURL{"URL is None?"}
    
    Skip["Skip<br/>(must generate locally)"]
    
    CheckSource{"Source is<br/>real robot?"}
    
    DownloadStanford["FileUtils.download_url()<br/>Stanford server"]
    
    DownloadHF["FileUtils.download_file_from_hf()<br/>HF_REPO_ID, filename"]
    
    SaveLocal["Save to<br/>download_dir/task/dataset_type/"]
    
    Start --> Parse
    Parse --> Iterate
    Iterate --> Check
    Check -->|Yes| GetURL
    Check -->|No| Iterate
    GetURL --> CheckURL
    CheckURL -->|Yes| Skip
    CheckURL -->|No| CheckSource
    CheckSource -->|Yes| DownloadStanford
    CheckSource -->|No| DownloadHF
    DownloadStanford --> SaveLocal
    DownloadHF --> SaveLocal
    SaveLocal --> Iterate
```

Sources: [robomimic/scripts/download_datasets.py:137-174]()

**MOMART Dataset Download Flow**

```mermaid
flowchart TD
    Start["python download_momart_datasets.py<br/>--tasks --dataset_types"]
    
    Parse["Parse arguments<br/>Handle 'all' keyword"]
    
    CalcSize["Calculate total size from<br/>MOMART_DATASET_REGISTRY[task][dataset_type]['size']"]
    
    Warn["Display warning:<br/>'datasets will take X GB'"]
    
    Confirm{"User confirms?<br/>(y/n)"}
    
    Abort["Abort download"]
    
    Iterate["Iterate through<br/>MOMART_DATASET_REGISTRY"]
    
    Check{"Dataset matches<br/>requested filters?"}
    
    GetURL["Get URL from<br/>MOMART_DATASET_REGISTRY[task][dataset_type]['url']"]
    
    Download["FileUtils.download_url()<br/>Stanford server"]
    
    SaveLocal["Save to<br/>download_dir/task/dataset_type/"]
    
    Start --> Parse
    Parse --> CalcSize
    CalcSize --> Warn
    Warn --> Confirm
    Confirm -->|No| Abort
    Confirm -->|Yes| Iterate
    Iterate --> Check
    Check -->|Yes| GetURL
    Check -->|No| Iterate
    GetURL --> Download
    Download --> SaveLocal
    SaveLocal --> Iterate
```

Sources: [robomimic/scripts/download_momart_datasets.py:127-162]()

### Automatic Download for Testing

The test utilities in [robomimic/utils/test_utils.py:42-105]() provide automatic dataset downloading:

```python
from robomimic.utils.test_utils import example_dataset_path, example_momart_dataset_path

# Automatically downloads if not present
dataset_path = example_dataset_path()  # Downloads test.hdf5, test_v141.hdf5, or test_v15.hdf5
momart_path = example_momart_dataset_path()  # Downloads test_momart.hdf5 (0.6GB, requires confirmation)
```

The `example_dataset_path()` function intelligently selects the appropriate test dataset based on the installed robosuite version.

Sources: [robomimic/utils/test_utils.py:42-105]()

## Adding New Datasets to the Registry

### Registering a Standard Dataset

```python
import robomimic

robomimic.register_dataset_link(
    task="your_task",
    dataset_type="your_dataset_type",
    hdf5_type="your_hdf5_type",
    link="path_to_dataset",
    horizon=evaluation_horizon_value
)
```

### Registering a MOMART Dataset

```python
import robomimic

robomimic.register_momart_dataset_link(
    task="your_task",
    dataset_type="your_dataset_type",
    link="url_to_dataset",
    dataset_size=size_in_gb
)
```

Sources: [robomimic/__init__.py:35-53](), [robomimic/__init__.py:118-134]()

## Integration with Other Systems

The Dataset Registry integrates with multiple robomimic subsystems:

**End-to-End Dataset Usage Flow**

```mermaid
graph TB
    subgraph "Registry and Download"
        Reg["DATASET_REGISTRY<br/>MOMART_DATASET_REGISTRY"]
        DL1["download_datasets.py"]
        DL2["download_momart_datasets.py"]
        FU["FileUtils.download_url()<br/>FileUtils.download_file_from_hf()"]
    end
    
    subgraph "Storage"
        FS["Local File System<br/>robomimic/datasets/task/dataset_type/*.hdf5"]
    end
    
    subgraph "Dataset Loading"
        SD["SequenceDataset<br/>(see page 3.3)"]
        MD["MetaDataset"]
    end
    
    subgraph "Environment"
        EnvMeta["env_meta in HDF5<br/>(env_name, env_kwargs, type)"]
        EnvCreate["EnvUtils.create_env_from_metadata()"]
        EnvRobosuite["EnvRobosuite"]
    end
    
    subgraph "Training"
        Train["train.py"]
        Algo["Algorithm classes<br/>(see page 5)"]
    end
    
    Reg --> DL1
    Reg --> DL2
    DL1 --> FU
    DL2 --> FU
    FU --> FS
    
    FS --> SD
    FS --> EnvMeta
    SD --> MD
    
    EnvMeta --> EnvCreate
    EnvCreate --> EnvRobosuite
    
    MD --> Train
    EnvRobosuite --> Train
    Train --> Algo
```

**Key Integration Points**:

1. **HDF5 File Structure** (page 3.2): All registered datasets follow the standard robomimic HDF5 format with demonstrations, observations, actions, and `env_meta`
2. **SequenceDataset** (page 3.3): Loads downloaded datasets for training, handles caching and normalization
3. **Environment Creation** (page 4.3): Uses `env_meta` stored in datasets to recreate environments via `EnvUtils.create_env_from_metadata()`
4. **EnvRobosuite** (page 4.2): Wrapper that can be serialized and restored from dataset metadata
5. **Training Pipeline** (page 6.2): Uses both datasets and environments during training

Sources: [robomimic/__init__.py:35-53](), [robomimic/envs/env_robosuite.py:451-462](), [robomimic/utils/test_utils.py:42-83]()

## Dataset Versioning

The registry includes support for different versions of datasets:

- Most registered datasets are from robomimic v1.5 (indicated by `v1.5` in paths)
- Test utilities include logic to detect robosuite version and download the appropriate test dataset

Sources: [robomimic/__init__.py:66-73](), [robomimic/utils/test_utils.py:51-72]()

---

# Page: Dataset Structure

# Dataset Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/scripts/conversion/convert_robosuite.py](robomimic/scripts/conversion/convert_robosuite.py)
- [robomimic/scripts/extract_action_dict.py](robomimic/scripts/extract_action_dict.py)
- [robomimic/scripts/filter_dataset_size.py](robomimic/scripts/filter_dataset_size.py)
- [robomimic/scripts/train.py](robomimic/scripts/train.py)
- [robomimic/utils/dataset.py](robomimic/utils/dataset.py)
- [robomimic/utils/train_utils.py](robomimic/utils/train_utils.py)

</details>



## Purpose and Scope

This document describes the standardized dataset structure used by robomimic for storing and accessing robot demonstration data. Robomimic uses HDF5 files with a specific organization to store trajectories (sequences of states, actions, rewards, observations) used for imitation learning and offline reinforcement learning algorithms. Understanding this structure is essential for working with existing datasets and creating your own.

For information about downloading existing datasets, see [Datasets Overview](#3), and for dataset visualization and exploration, see [Dataset Contents and Visualization](#3.4).

## HDF5 File Structure

All robomimic-compatible datasets are stored as HDF5 files with a consistent hierarchical structure. This structure efficiently stores trajectory data along with necessary metadata about the environment.

### Dataset Structure Diagram

```mermaid
graph TD
    H[HDF5 File] --> D["data (group)"]
    H --> M["mask (group)"]
    
    D --> DA["Attributes:
    - total: number of samples
    - env_args: environment metadata"]
    
    D --> D0["demo_0 (group)"]
    D --> D1["demo_1 (group)"]
    D --> DDOTS["..."]
    
    D0 --> D0A["Attributes:
    - num_samples
    - model_file (robosuite only)"]
    
    D0 --> D0S["states (dataset)
    Shape: (N, D)"]
    D0 --> D0AC["actions (dataset)
    Shape: (N, A)"]
    D0 --> D0R["rewards (dataset)
    Shape: (N,)"]
    D0 --> D0DO["dones (dataset)
    Shape: (N,)"]
    
    D0 --> D0O["obs (group)"]
    D0 --> D0NO["next_obs (group)"]
    
    D0O --> D0OK1["<obs_key_1> (dataset)
    e.g., agentview_image
    Shape: (N, H, W, 3)"]
    D0O --> D0OK2["<obs_key_2> (dataset)
    e.g., robot0_eef_pos
    Shape: (N, 3)"]
    
    D0NO --> D0NOK1["<obs_key_1> (dataset)"]
    D0NO --> D0NOK2["<obs_key_2> (dataset)"]
    
    M --> MK1["<filter_key_1> (dataset)
    e.g., 'train' containing 
    ['demo_0', 'demo_1', ...]"]
    M --> MK2["<filter_key_2> (dataset)
    e.g., 'valid' containing
    ['demo_19', 'demo_35', ...]"]
```

Sources: [docs/datasets/overview.md:51-101]()

### Data Group Structure

At the root level of the HDF5 file, there are two main groups:

1. **`data` group**: Contains all demonstration trajectories and environment metadata
   - **`total` attribute**: Integer indicating the total number of state-action samples in the dataset
   - **`env_args` attribute**: A JSON string containing metadata on the environment:
     - `env_name`: Name of the environment or task
     - `env_type`: One of robomimic's supported environment types
     - `env_kwargs`: Dictionary of keyword arguments for the environment

2. **`mask` group** (optional): Contains filter keys for selecting subsets of demonstrations

Inside the `data` group, each trajectory is stored as a separate group named `demo_X` where X is the trajectory index (starting from 0). Each trajectory group contains:

- **`num_samples` attribute**: Number of state-action samples in this trajectory
- **`model_file` attribute**: For robosuite datasets, the XML string for the MuJoCo model
- **`states` dataset**: Raw MuJoCo states, shape (N, D) where N is trajectory length and D is state dimension
- **`actions` dataset**: Environment actions, shape (N, A) where A is the action dimension
- **`rewards` dataset**: Environment rewards, shape (N,)
- **`dones` dataset**: Done signals (1 indicates terminal state), shape (N,)
- **`obs` group**: Group for observation modalities
  - Each observation key (e.g., "agentview_image", "robot0_eef_pos") is stored as a dataset
- **`next_obs` group**: Group for next observations (same structure as `obs`)

Sources: [docs/datasets/overview.md:59-94]()

## Data Conventions

### Image Observations

Image observations should be stored as unsigned 8-bit integers (`np.uint8`) in channel-last format (`(H, W, C)`). This is the format returned by many environments including robosuite and gym.

```python
# Example of correctly formatted image observation
image_obs = np.zeros((84, 84, 3), dtype=np.uint8)  # Height, Width, Channels (RGB)
```

Storing images in this format offers two main advantages:
1. It's a common format used by many environments
2. Using `np.uint8` (vs. floats) saves space in dataset storage

When loaded by robomimic, images are automatically converted to normalized float tensors in channel-first format as required by neural networks.

Sources: [docs/datasets/overview.md:108-122]()

### Actions

Actions should be normalized between -1 and 1. This range enables easier policy learning via the use of `tanh` output layers in neural networks.

```python
# Example of correctly normalized actions
normalized_action = np.clip(action, -1.0, 1.0)
```

The `get_dataset_info.py` script will check for action normalization and throw an exception if this convention is violated.

Sources: [docs/datasets/overview.md:129-137]()

## Filter Keys

Filter keys enable splitting a dataset into arbitrary subsets for training. They are stored in the `mask` group at the root level of the HDF5 file. Each filter key is a dataset that contains a list of trajectory names (e.g., `["demo_0", "demo_19", "demo_35"]`) that belong to that subset.

### Creating Train-Validation Splits

A common use case is to split the dataset into training and validation sets. Robomimic provides a utility script for this purpose:

```bash
python split_train_val.py --dataset /path/to/dataset.hdf5 --ratio 0.1 --filter_key <FILTER_KEY_NAME>
```

This creates two filter keys in the dataset:
- `mask/train`: Contains ~90% of the trajectories
- `mask/valid`: Contains ~10% of the trajectories

If the `--filter_key` argument is provided, the script will split the trajectories corresponding to that filter key into `<FILTER_KEY_NAME>_train` and `<FILTER_KEY_NAME>_valid`.

### Using Filter Keys During Training

To use filter keys during training, set:
- `config.train.hdf5_filter_key = "train"` for training
- `config.train.hdf5_validation_filter_key = "valid"` for validation

You can also check what filter keys are available in a dataset using:

```bash
python get_dataset_info.py --dataset /path/to/dataset.hdf5 --verbose
```

Sources: [docs/datasets/overview.md:142-166]()

## Dataset Integration in Training Pipeline

The following diagram shows how datasets integrate into the overall robomimic training pipeline:

### Dataset in Training Pipeline

```mermaid
flowchart LR
    HDF5["HDF5 Dataset"] --> SD["SequenceDataset"]
    SD --> DL["DataLoader"]
    DL -->|"Batches of experiences"| ALGO["Algorithm (BC, BCQ, etc.)"]
    
    subgraph "Training Loop"
    ALGO -->|"process_batch_for_training"| PB["Processed Batch"]
    PB -->|"train_on_batch"| LOSS["Loss Computation"]
    LOSS -->|"backpropagation"| MODEL["Model Update"]
    MODEL --> ALGO
    end
    
    CONFIG["Configuration"] -->|"Configures"| ALGO
    CONFIG -->|"Configures"| SD
    
    ALGO -->|"get_action"| EVAL["Evaluation"]
    ALGO -->|"Checkpoints"| SAVE["Model Saving"]
    ENV["Environment"] --> EVAL
    EVAL -->|"Metrics"| LOG["Logging"]
```

Sources: [Core Framework Architecture diagrams](), [Data Flow in Training Process diagrams]()

## Accessing Datasets with SequenceDataset

The `SequenceDataset` class is the primary interface for loading and accessing robomimic datasets. It extends PyTorch's `Dataset` class and provides additional functionality specific to robomimic datasets.

### SequenceDataset and HDF5 Interaction

```mermaid
graph TD
    SD["SequenceDataset"] -->|"Reads"| H[HDF5 File]
    SD -->|"Filters with"| FK["Filter Keys (optional)"]
    SD -->|"Provides to"| DL["torch.utils.data.DataLoader"]
    
    SD -->|"Handles"| FEA["Features:
    - Sequence Sampling
    - Frame Stacking
    - Observation Normalization
    - In-memory Caching"]
    
    subgraph "HDF5 Structure"
    H --> D["data (group)"]
    H --> M["mask (group)"]
    D --> DEMOS["demo_0, demo_1, ..."]
    DEMOS --> S["states, actions, rewards, obs, ..."]
    M --> FK
    end
```

Sources: [docs/modules/dataset.md:1-55]()

### Creating a SequenceDataset

Here's an example of creating a `SequenceDataset`:

```python
from robomimic.utils.dataset import SequenceDataset

dataset = SequenceDataset(
    hdf5_path="/path/to/dataset.hdf5",
    obs_keys=("robot0_eef_pos", "robot0_eef_quat", "image"),  # observations to include
    dataset_keys=("actions", "rewards", "dones"),  # additional data to include
    seq_length=10,  # length of subsequences to sample
    frame_stack=1,  # frame stacking for history
    pad_seq_length=True,  # pad sequences at the end of trajectories
    pad_frame_stack=True,  # pad frame stack at the start of trajectories
    hdf5_cache_mode="all",  # cache entire dataset in memory
    hdf5_normalize_obs=False,  # don't normalize observations
    filter_by_attribute="train",  # use the 'train' filter key
)
```

Sources: [docs/modules/dataset.md:9-29]()

### Key Parameters of SequenceDataset

- **`hdf5_path`**: Path to the HDF5 dataset file
- **`obs_keys`**: Observation modalities to load
- **`dataset_keys`**: Additional data keys to load (e.g., actions, rewards)
- **`seq_length`**: Length of subsequences to sample (e.g., for recurrent models)
- **`frame_stack`**: Number of frames to stack (for history)
- **`pad_seq_length`**: Whether to allow sampling subsequences that extend beyond trajectory end
- **`pad_frame_stack`**: Whether to allow sampling history before trajectory start
- **`hdf5_cache_mode`**: Caching mode ("all", "low_dim", or None)
- **`hdf5_normalize_obs`**: Whether to normalize observations
- **`filter_by_attribute`**: Filter key to use for selecting trajectories

Sources: [docs/modules/dataset.md:32-54]()

### Using the Dataset in Training

Once created, the `SequenceDataset` can be used with PyTorch's `DataLoader` for batch sampling during training:

```python
from torch.utils.data import DataLoader

loader = DataLoader(
    dataset=dataset,
    batch_size=100,
    shuffle=True,
    num_workers=2,
    drop_last=True,
)

# In training loop
for batch in loader:
    # batch contains observations, actions, etc.
    observations = batch["obs"]
    actions = batch["actions"]
    # Train model...
```

## Dataset Utilities

Robomimic provides several utilities for working with datasets:

### Inspecting Dataset Contents

The `get_dataset_info.py` script can be used to view dataset information:

```bash
python get_dataset_info.py --dataset /path/to/dataset.hdf5 --verbose
```

### Visualizing Dataset Trajectories

The `playback_dataset.py` script can be used to visualize trajectories:

```bash
python playback_dataset.py --dataset /path/to/dataset.hdf5
```

### Extracting Observations from Raw Datasets

For datasets that only contain raw MuJoCo states, the `extract_obs_from_raw_datasets.sh` script can extract observations:

```bash
bash extract_obs_from_raw_datasets.sh /path/to/raw_dataset.hdf5 /path/to/processed_dataset.hdf5
```

Sources: [docs/datasets/robomimic_v0.1.md:144-148]()

## Using Datasets in Training

To use a dataset for training, you can pass it to the `train.py` script:

```bash
python train.py --dataset /path/to/dataset.hdf5 --config /path/to/config.json
```

Alternatively, you can specify the dataset path in the config file:

```json
{
    "train": {
        "data": "/path/to/dataset.hdf5",
        ...
    },
    ...
}
```

Sources: [docs/tutorials/configs.md:17-26]()

---

# Page: SequenceDataset and Loading

# SequenceDataset and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/scripts/train.py](robomimic/scripts/train.py)
- [robomimic/utils/dataset.py](robomimic/utils/dataset.py)
- [robomimic/utils/train_utils.py](robomimic/utils/train_utils.py)

</details>



This page documents the dataset classes used for loading demonstration data from HDF5 files and serving batches to PyTorch DataLoaders during training. It covers the `SequenceDataset` class for single-dataset loading, the `MetaDataset` class for multi-dataset training with weighted sampling, caching strategies for efficient data loading, and normalization statistics computation for observations and actions. For information about the HDF5 dataset structure and format, see [Dataset Structure](#3.2). For dataset download and preprocessing tools, see [Dataset Tools](#3.4).

**Sources:** [robomimic/utils/dataset.py:1-916]()

## SequenceDataset Class

The `SequenceDataset` class is the core dataset implementation that loads demonstration trajectories from HDF5 files and provides sequence-based batches for training. It inherits from `torch.utils.data.Dataset` and implements sophisticated caching, frame stacking, sequence sampling, and normalization capabilities.

### Class Initialization

The `SequenceDataset` constructor accepts the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `hdf5_path` | str | Path to the HDF5 dataset file |
| `obs_keys` | tuple/list | Observation modality keys to load (e.g., `"robot0_eef_pos"`, `"agentview_image"`) |
| `action_keys` | tuple/list | Action keys to load from dataset |
| `action_config` | dict | Normalization and conversion configuration per action key |
| `dataset_keys` | tuple/list | Additional dataset keys to fetch (e.g., `"rewards"`, `"dones"`) |
| `frame_stack` | int | Number of frames to stack (default: 1) |
| `seq_length` | int | Length of sequences to sample (default: 1) |
| `pad_frame_stack` | bool | Whether to pad at demo start for frame stacking |
| `pad_seq_length` | bool | Whether to pad at demo end for sequence length |
| `goal_mode` | str | Goal conditioning mode (`"last"` or None) |
| `hdf5_cache_mode` | str | Caching strategy: `"all"`, `"low_dim"`, or None |
| `hdf5_normalize_obs` | bool | Whether to compute and apply observation normalization |
| `filter_by_attribute` | str | Filter key to select demo subset (e.g., `"train"`, `"valid"`) |
| `load_next_obs` | bool | Whether to load next observations |
| `lang` | str | Language instruction for this dataset |
| `demo_limit` | int | Maximum number of demos to load |

**Sources:** [robomimic/utils/dataset.py:22-96]()

### SequenceDataset Initialization Flow

```mermaid
flowchart TB
    Init["SequenceDataset.__init__"]
    Path["Set hdf5_path and parameters"]
    LangEmb["Initialize language embedding<br/>if lang is provided"]
    LoadDemo["load_demo_info()<br/>Load demo keys and<br/>build index mappings"]
    ObsNorm{"hdf5_normalize_obs?"}
    ComputeObsStats["normalize_obs()<br/>Compute mean/std<br/>for each obs key"]
    Cache{"hdf5_cache_mode?"}
    CacheAll["'all': Cache entire dataset<br/>+ cache getitem calls"]
    CacheLowDim["'low_dim': Cache only<br/>low-dim observations"]
    NoCache["None: No caching<br/>read from file on demand"]
    CloseHandle["close_and_delete_hdf5_handle()"]
    
    Init --> Path
    Path --> LangEmb
    LangEmb --> LoadDemo
    LoadDemo --> ObsNorm
    ObsNorm -->|Yes| ComputeObsStats
    ObsNorm -->|No| Cache
    ComputeObsStats --> Cache
    Cache -->|"'all'"| CacheAll
    Cache -->|"'low_dim'"| CacheLowDim
    Cache -->|None| NoCache
    CacheAll --> CloseHandle
    CacheLowDim --> CloseHandle
    NoCache --> CloseHandle
```

**Sources:** [robomimic/utils/dataset.py:97-183]()

### Demo Loading and Index Mapping

The `load_demo_info` method constructs internal mappings between dataset indices and demonstration trajectories, accounting for frame stacking and sequence length:

```mermaid
flowchart LR
    Filter["Filter demos by attribute<br/>or use all demos"]
    Sort["Sort demo keys<br/>(demo_0, demo_1, ...)"]
    Limit["Apply demo_limit<br/>if specified"]
    BuildMaps["Build index mappings:<br/>_index_to_demo_id<br/>_demo_id_to_start_indices<br/>_demo_id_to_demo_length"]
    CalcSeqs["For each demo:<br/>Calculate num_sequences<br/>accounting for padding"]
    TotalSeqs["total_num_sequences =<br/>sum across all demos"]
    
    Filter --> Sort
    Sort --> Limit
    Limit --> BuildMaps
    BuildMaps --> CalcSeqs
    CalcSeqs --> TotalSeqs
```

The number of sequences per demo depends on padding configuration:
- Without `pad_frame_stack`: `num_sequences -= (frame_stack - 1)`
- Without `pad_seq_length`: `num_sequences -= (seq_length - 1)`

**Sources:** [robomimic/utils/dataset.py:185-241]()

## HDF5 Caching Strategies

`SequenceDataset` supports three caching modes that trade memory usage for data loading speed:

### Caching Mode Comparison

| Mode | Memory Usage | Speed | When to Use |
|------|-------------|-------|-------------|
| `"all"` | Highest - entire dataset in RAM | Fastest - no file I/O | Small datasets, abundant RAM |
| `"low_dim"` | Medium - images on disk | Fast - only image reads | Large image datasets |
| `None` | Lowest - everything on disk | Slowest - all file I/O | Very large datasets, limited RAM |

### Caching Implementation

```mermaid
flowchart TB
    CheckMode{"hdf5_cache_mode"}
    
    subgraph AllCache["Cache Mode: 'all'"]
        LoadAll["load_dataset_in_memory()<br/>Load all obs_keys + dataset_keys"]
        CacheGetitem["Cache all get_item() calls<br/>in getitem_cache list"]
        DeleteHDF5["Delete hdf5_cache<br/>to free memory"]
    end
    
    subgraph LowDimCache["Cache Mode: 'low_dim'"]
        FilterKeys["Filter obs_keys to only<br/>low_dim modalities"]
        LoadLowDim["load_dataset_in_memory()<br/>Load low_dim obs + dataset_keys"]
        KeepCache["Keep hdf5_cache<br/>for __getitem__ access"]
    end
    
    subgraph NoCache["Cache Mode: None"]
        NoOp["No in-memory caching<br/>Read from file on each access"]
    end
    
    CheckMode -->|"'all'"| AllCache
    CheckMode -->|"'low_dim'"| LowDimCache
    CheckMode -->|None| NoCache
```

The `"all"` mode uses two-level caching:
1. First, `load_dataset_in_memory` loads raw HDF5 data into `hdf5_cache`
2. Then, all `get_item` calls are pre-computed and cached in `getitem_cache`
3. Finally, `hdf5_cache` is deleted to free memory

**Sources:** [robomimic/utils/dataset.py:152-182](), [robomimic/utils/dataset.py:297-333]()

### Lazy HDF5 File Opening

The dataset uses a property-based lazy loading pattern for the HDF5 file handle:

```python
@property
def hdf5_file(self):
    if self._hdf5_file is None:
        self._hdf5_file = h5py.File(self.hdf5_path, 'r', 
                                     swmr=self.hdf5_use_swmr, 
                                     libver='latest')
    return self._hdf5_file
```

The `hdf5_use_swmr` flag enables Single Writer Multiple Reader mode, allowing multiple `SequenceDataset` instances (e.g., in multi-process DataLoader workers) to safely access the same HDF5 file concurrently.

**Sources:** [robomimic/utils/dataset.py:242-268]()

## Sequence Sampling and Padding

### Frame Stacking and Sequence Length

The dataset extracts subsequences of length `(frame_stack - 1 + seq_length)` from demonstrations. Frame stacking prepends historical observations, while sequence length extends into the future:

```mermaid
flowchart LR
    subgraph Timeline["Demo Timeline"]
        S0["s_0"]
        S1["s_1"] 
        S2["s_2"]
        S3["s_3"]
        S4["s_4"]
        S5["s_5"]
    end
    
    subgraph FrameStack["Frame Stack<br/>(frame_stack=3)"]
        FS1["s_1"]
        FS2["s_2"]
        FS3["s_3"]
    end
    
    subgraph SeqLength["Sequence Length<br/>(seq_length=2)"]
        SL3["s_3"]
        SL4["s_4"]
    end
    
    subgraph Output["Output Sequence"]
        O1["s_1"]
        O2["s_2"]
        O3["s_3"]
        O4["s_4"]
    end
    
    S1 -.-> FS1
    S2 -.-> FS2
    S3 -.-> FS3
    
    S3 -.-> SL3
    S4 -.-> SL4
    
    FS1 --> O1
    FS2 --> O2
    FS3 --> O3
    SL4 --> O4
```

**Sources:** [robomimic/utils/dataset.py:44-69]()

### Padding Behavior

The `pad_frame_stack` and `pad_seq_length` flags control whether sequences at demonstration boundaries are padded:

**With Padding Enabled:**
- At demo start: first frame is repeated for frame stacking (e.g., `[s_0, s_0, s_0, s_1]`)
- At demo end: last frame is repeated for sequence length (e.g., `[s_T, s_T, s_T]`)

**Without Padding:**
- Sequences starting before `frame_stack - 1` are not included
- Sequences extending past demo end are not included
- Results in fewer sequences per demo but no artificial padding

The `get_pad_mask` flag can return boolean masks indicating which timesteps are padded, useful for masking loss functions.

**Sources:** [robomimic/utils/dataset.py:62-71](), [robomimic/utils/dataset.py:536-580]()

### Sequence Extraction

The `get_sequence_from_demo` method handles the core sequence extraction logic:

```mermaid
flowchart TB
    Input["Input: demo_id, index_in_demo,<br/>num_frames_to_stack, seq_length"]
    CalcRange["Calculate range:<br/>seq_begin_index = max(0, index - num_frames_to_stack)<br/>seq_end_index = min(demo_length, index + seq_length)"]
    CalcPad["Calculate padding:<br/>seq_begin_pad (for frame stacking)<br/>seq_end_pad (for sequence length)"]
    CheckPad{"Check padding allowed"}
    FetchData["Fetch data[seq_begin_index:seq_end_index]<br/>from HDF5 or cache"]
    PadSeq["TensorUtils.pad_sequence()<br/>Pad with repeated values"]
    CreateMask["Create pad_mask:<br/>[0]*begin_pad + [1]*data + [0]*end_pad"]
    Return["Return: seq dict, pad_mask"]
    
    Input --> CalcRange
    CalcRange --> CalcPad
    CalcPad --> CheckPad
    CheckPad -->|Valid| FetchData
    CheckPad -->|Invalid| Error["Assert Error:<br/>padding not allowed"]
    FetchData --> PadSeq
    PadSeq --> CreateMask
    CreateMask --> Return
```

**Sources:** [robomimic/utils/dataset.py:536-633]()

## Normalization Statistics

### Observation Normalization

When `hdf5_normalize_obs=True`, the dataset computes per-dimension mean and standard deviation for each observation key across all demonstrations:

```mermaid
flowchart TB
    Start["normalize_obs()"]
    FirstTraj["Load first trajectory<br/>Compute initial stats:<br/>mean, sqdiff, n"]
    Iterate["Iterate remaining trajectories"]
    LoadTraj["Load trajectory observations<br/>Apply ObsUtils.process_obs_dict()"]
    ComputeStats["_compute_traj_stats():<br/>Compute mean, sqdiff, min, max"]
    Aggregate["_aggregate_traj_stats():<br/>Merge with previous stats<br/>(parallel variance algorithm)"]
    FinalStats["Compute final normalization:<br/>offset = mean<br/>scale = sqrt(sqdiff/n) + 1e-3"]
    Store["Store in obs_normalization_stats"]
    
    Start --> FirstTraj
    FirstTraj --> Iterate
    Iterate --> LoadTraj
    LoadTraj --> ComputeStats
    ComputeStats --> Aggregate
    Aggregate -->|Next traj| Iterate
    Aggregate -->|Done| FinalStats
    FinalStats --> Store
```

The normalization uses Welford's online algorithm for numerically stable variance computation. A small epsilon (1e-3) is added to standard deviation to prevent division by zero.

**Sources:** [robomimic/utils/dataset.py:335-373](), [robomimic/utils/dataset.py:806-836]()

### Action Normalization

Action normalization is configured per action key via `action_config` and supports three methods:

| Method | Formula | Use Case |
|--------|---------|----------|
| `None` | No normalization | When actions are already in reasonable range |
| `"min_max"` | Scale to [-0.999999, 0.999999] | Bounded action spaces |
| `"gaussian"` | Zero mean, unit variance | Unbounded actions, stable gradients |

```mermaid
flowchart TB
    GetStats["get_action_stats():<br/>Compute min, max, mean, sqdiff"]
    Convert["action_stats_to_normalization_stats()"]
    CheckMethod{"action_config[key]['normalization']"}
    
    subgraph NoNorm["None"]
        SetUnit["scale = 1.0<br/>offset = 0.0"]
    end
    
    subgraph MinMax["'min_max'"]
        CalcRange["scale = (max - min) / (output_max - output_min)<br/>offset = min - scale * output_min"]
        IgnoreDim["Handle dimensions with<br/>range < 1e-4 (ignore_dim)"]
    end
    
    subgraph Gaussian["'gaussian'"]
        CalcStd["scale = sqrt(sqdiff / n)<br/>offset = mean"]
        IgnoreStd["Handle dimensions with<br/>std < 1e-6 (set scale=1.0)"]
    end
    
    GetStats --> Convert
    Convert --> CheckMethod
    CheckMethod -->|None| NoNorm
    CheckMethod -->|"'min_max'"| MinMax
    CheckMethod -->|"'gaussian'"| Gaussian
```

The normalized action is computed as: `normalized_action = (raw_action - offset) / scale`

And inversely: `raw_action = scale * normalized_action + offset`

**Sources:** [robomimic/utils/dataset.py:375-407](), [robomimic/utils/dataset.py:838-915]()

### Setting Normalization Statistics

During training, normalization statistics are computed and shared across datasets:

```mermaid
flowchart LR
    TrainDS["trainset.<br/>get_action_normalization_stats()"]
    MetaDS["MetaDataset aggregates<br/>stats across all datasets"]
    SetStats["MetaDataset.<br/>set_action_normalization_stats()"]
    PropagateDS["Propagate to all<br/>child SequenceDatasets"]
    UseInBatch["Used in get_item()<br/>to normalize actions"]
    
    TrainDS --> MetaDS
    MetaDS --> SetStats
    SetStats --> PropagateDS
    PropagateDS --> UseInBatch
```

**Sources:** [robomimic/utils/dataset.py:392-407](), [robomimic/utils/dataset.py:787-804]()

## Data Batching with __getitem__

The `__getitem__` method is called by PyTorch's DataLoader to fetch individual sequences. It returns a dictionary containing observations, actions, and metadata:

```mermaid
flowchart TB
    GetItem["__getitem__(index)"]
    CheckCache{"hdf5_cache_mode == 'all'?"}
    UseCached["Return getitem_cache[index]"]
    GetItemImpl["get_item(index):<br/>Fetch from HDF5/cache"]
    
    subgraph GetItemDetails["get_item Implementation"]
        MapIndex["Map index to demo_id<br/>and index_in_demo"]
        FetchDataset["get_dataset_sequence_from_demo():<br/>Fetch dataset keys (actions, rewards, etc.)"]
        FetchObs["get_obs_sequence_from_demo():<br/>Fetch observation sequences"]
        FetchNextObs["get_obs_sequence_from_demo():<br/>Fetch next_obs if needed"]
        FetchGoal["Fetch goal_obs<br/>if goal_mode='last'"]
        ProcessAction["Process action_keys:<br/>- Reshape if needed<br/>- Apply normalization<br/>- Concatenate to single vector"]
        AddLang["Add language embedding<br/>if lang is specified"]
    end
    
    GetItem --> CheckCache
    CheckCache -->|Yes| UseCached
    CheckCache -->|No| GetItemImpl
    GetItemImpl --> MapIndex
    MapIndex --> FetchDataset
    FetchDataset --> FetchObs
    FetchObs --> FetchNextObs
    FetchNextObs --> FetchGoal
    FetchGoal --> ProcessAction
    ProcessAction --> AddLang
    AddLang --> ReturnDict["Return meta dict"]
```

The returned dictionary contains:
- `"obs"`: Dictionary of observation modality tensors `{key: [T, ...], ...}`
- `"actions"`: Concatenated normalized action vector `[T, action_dim]`
- `"next_obs"`: Dictionary of next observations (if `load_next_obs=True`)
- `"goal_obs"`: Dictionary of goal observations (if `goal_mode="last"`)
- Additional dataset keys: `"rewards"`, `"dones"`, etc.
- `"index"`: The dataset index for this sample

**Sources:** [robomimic/utils/dataset.py:439-534]()

## MetaDataset for Multi-Dataset Training

The `MetaDataset` class combines multiple `SequenceDataset` instances to enable training on heterogeneous datasets simultaneously. It supports weighted sampling to control the contribution of each dataset.

### MetaDataset Structure

```mermaid
flowchart TB
    Meta["MetaDataset"]
    DS1["SequenceDataset 1<br/>(e.g., PH dataset)"]
    DS2["SequenceDataset 2<br/>(e.g., MH dataset)"]
    DS3["SequenceDataset 3<br/>(e.g., paired dataset)"]
    
    Weights["ds_weights:<br/>[w1, w2, w3]"]
    Normalize{"normalize_weights_by_ds_size?"}
    NormWeights["Normalized weights:<br/>[w1/len(DS1), w2/len(DS2), w3/len(DS3)]"]
    RawWeights["Raw weights:<br/>[w1, w2, w3]"]
    
    Sampler["CustomWeightedRandomSampler"]
    
    Meta --> DS1
    Meta --> DS2
    Meta --> DS3
    Meta --> Weights
    Weights --> Normalize
    Normalize -->|Yes| NormWeights
    Normalize -->|No| RawWeights
    NormWeights --> Sampler
    RawWeights --> Sampler
    
    Meta --> Sampler
```

**Sources:** [robomimic/utils/dataset.py:702-741]()

### Index Mapping and Dataset Selection

`MetaDataset` maintains cumulative index bins to map global indices to individual datasets:

```python
self._ds_ind_bins = np.cumsum([0] + list(ds_lens))
# Example: [0, 100, 250, 400] for datasets of length 100, 150, 150
```

When `__getitem__(idx)` is called:
1. Use `np.digitize` to find which dataset bin the index falls into
2. Compute index within that dataset: `ind_in_ds = idx - _ds_ind_bins[ds_ind]`
3. Call the child dataset's `__getitem__(ind_in_ds)`

**Sources:** [robomimic/utils/dataset.py:743-761]()

### Weighted Sampling

The `get_dataset_sampler` method creates a `CustomWeightedRandomSampler` that assigns sampling weights to each sequence:

```mermaid
flowchart LR
    CreateWeights["Initialize weights array<br/>of length len(MetaDataset)"]
    AssignWeights["For each dataset i:<br/>weights[start:end] = ds_weights[i]"]
    CreateSampler["CustomWeightedRandomSampler(<br/>weights, num_samples=len(self),<br/>replacement=True)"]
    
    CreateWeights --> AssignWeights
    AssignWeights --> CreateSampler
```

All sequences within a dataset share the same weight. The sampler enables controlled sampling - for example, to oversample from a small high-quality dataset or undersample from a large noisy dataset.

**Sources:** [robomimic/utils/dataset.py:767-777]()

### Action Normalization in MetaDataset

`MetaDataset` aggregates action statistics across all child datasets and sets shared normalization parameters:

```mermaid
flowchart TB
    Init["MetaDataset.__init__"]
    GetStats["get_action_stats():<br/>Aggregate stats from all datasets"]
    Convert["action_stats_to_normalization_stats()"]
    SetSelf["self.action_normalization_stats = ..."]
    Propagate["set_action_normalization_stats():<br/>Set on all child datasets"]
    
    Init --> GetStats
    GetStats --> Convert
    Convert --> SetSelf
    SetSelf --> Propagate
```

This ensures consistent action normalization across all datasets, preventing scale mismatches that could bias training.

**Sources:** [robomimic/utils/dataset.py:738-741](), [robomimic/utils/dataset.py:779-804]()

### CustomWeightedRandomSampler

The `CustomWeightedRandomSampler` extends PyTorch's `WeightedRandomSampler` to support more than 2^24 categories by using numpy's `random.choice` instead of torch's categorical sampling:

```python
def __iter__(self):
    rand_tensor = np.random.choice(range(0, len(self.weights)),
                                   size=self.num_samples,
                                   p=self.weights.numpy() / torch.sum(self.weights).numpy(),
                                   replace=self.replacement)
    rand_tensor = torch.from_numpy(rand_tensor)
    return iter(rand_tensor.tolist())
```

This is necessary for multi-dataset training with many sequences, where the total number of samples exceeds PyTorch's default limit.

**Sources:** [robomimic/utils/dataset.py:679-699]()

## PyTorch DataLoader Integration

### Dataset Factory Pattern

The training script uses a factory pattern to create datasets from configuration:

```mermaid
flowchart TB
    Train["train.py::train()"]
    LoadData["TrainUtils.load_data_for_training(<br/>config, obs_keys)"]
    Factory["TrainUtils.dataset_factory(<br/>config, obs_keys, filter_by_attribute)"]
    GetDataset["TrainUtils.get_dataset(<br/>ds_class, ds_kwargs, ds_weights, ...)"]
    
    subgraph CreateDatasets["Dataset Creation"]
        Loop["For each dataset in config.train.data:"]
        CreateSeqDS["Create SequenceDataset(hdf5_path, ...)"]
        Append["Append to ds_list"]
    end
    
    CheckMulti{"len(ds_list) > 1?"}
    SingleDS["Return ds_list[0]"]
    CreateMeta["Create MetaDataset(<br/>datasets=ds_list,<br/>ds_weights=ds_weights)"]
    
    Train --> LoadData
    LoadData --> Factory
    Factory --> GetDataset
    GetDataset --> Loop
    Loop --> CreateSeqDS
    CreateSeqDS --> Append
    Append -->|More datasets| Loop
    Append -->|Done| CheckMulti
    CheckMulti -->|No| SingleDS
    CheckMulti -->|Yes| CreateMeta
```

**Sources:** [robomimic/utils/train_utils.py:94-207](), [robomimic/utils/train_utils.py:210-260]()

### DataLoader Creation in Training Loop

The training script creates PyTorch DataLoaders with optional custom samplers:

```mermaid
flowchart LR
    Trainset["trainset (SequenceDataset<br/>or MetaDataset)"]
    GetSampler["trainset.get_dataset_sampler()"]
    CheckSampler{"sampler is None?"}
    
    CreateLoader["DataLoader(<br/>dataset=trainset,<br/>sampler=sampler or None,<br/>batch_size=config.train.batch_size,<br/>shuffle=(sampler is None),<br/>num_workers=config.train.num_data_workers,<br/>drop_last=True)"]
    
    Trainset --> GetSampler
    GetSampler --> CheckSampler
    CheckSampler -->|Custom sampler| CreateLoader
    CheckSampler -->|No sampler| CreateLoader
```

Key configuration parameters:
- `num_workers`: Number of parallel data loading processes (default: 0)
- `batch_size`: Sequences per batch
- `shuffle`: Random shuffling if no custom sampler is used
- `drop_last`: Drop incomplete final batch to ensure consistent batch size

**Sources:** [robomimic/scripts/train.py:156-199]()

### Training Loop Data Flow

The complete data flow from HDF5 to model during training:

```mermaid
flowchart TB
    HDF5["HDF5 Dataset Files"]
    SeqDS["SequenceDataset instances<br/>with caching"]
    MetaDS["MetaDataset<br/>(if multi-dataset)"]
    Sampler["CustomWeightedRandomSampler<br/>(if using weights)"]
    DataLoader["PyTorch DataLoader<br/>(multi-process workers)"]
    
    subgraph TrainingLoop["Training Loop (run_epoch)"]
        Iterate["Iterate batches:<br/>for batch in data_loader"]
        ProcessBatch["model.process_batch_for_training(batch)"]
        Postprocess["model.postprocess_batch_for_training(<br/>batch, obs_normalization_stats)"]
        Train["model.train_on_batch(batch, epoch)"]
    end
    
    HDF5 --> SeqDS
    SeqDS --> MetaDS
    MetaDS --> Sampler
    Sampler --> DataLoader
    SeqDS --> DataLoader
    DataLoader --> Iterate
    Iterate --> ProcessBatch
    ProcessBatch --> Postprocess
    Postprocess --> Train
    Train -->|Next batch| Iterate
```

**Sources:** [robomimic/utils/train_utils.py:637-721](), [robomimic/scripts/train.py:176-199]()

### Observation and Action Normalization in Training

Normalization statistics computed during dataset initialization are used throughout training:

```mermaid
flowchart TB
    Init["Dataset Initialization"]
    ComputeObs["trainset.get_obs_normalization_stats()"]
    ComputeAction["trainset.get_action_normalization_stats()"]
    
    subgraph InDataset["In SequenceDataset.__getitem__"]
        NormAction["Normalize actions using<br/>action_normalization_stats"]
    end
    
    subgraph InTraining["In Training Loop"]
        PostProcess["model.postprocess_batch_for_training(<br/>obs_normalization_stats)"]
        NormObs["Normalize observations<br/>in observation networks"]
    end
    
    subgraph InRollout["In Policy Rollout"]
        WrapPolicy["RolloutPolicy wraps model<br/>with normalization stats"]
        ApplyNorm["Apply obs normalization before forward<br/>Apply inverse action normalization after forward"]
    end
    
    Init --> ComputeObs
    Init --> ComputeAction
    ComputeAction --> NormAction
    ComputeObs --> PostProcess
    PostProcess --> NormObs
    ComputeObs --> WrapPolicy
    ComputeAction --> WrapPolicy
    WrapPolicy --> ApplyNorm
```

The normalization statistics are also saved with model checkpoints and used during inference to ensure consistent preprocessing.

**Sources:** [robomimic/scripts/train.py:168-174](), [robomimic/scripts/train.py:367-372](), [robomimic/utils/train_utils.py:588-634](), [robomimic/utils/train_utils.py:689-691]()

## Configuration and Usage

### Configuration Parameters

The dataset configuration is specified in `config.train`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `config.train.data` | (required) | List of dataset configs: `[{"path": "...", "weight": 1.0, ...}]` |
| `config.train.action_keys` | (required) | List of action keys to load |
| `config.train.action_config` | (required) | Dict specifying normalization per action key |
| `config.train.dataset_keys` | `["actions", "rewards", "dones"]` | Additional keys to load |
| `config.train.frame_stack` | `1` | Number of frames to stack |
| `config.train.seq_length` | `1` | Sequence length |
| `config.train.pad_frame_stack` | `True` | Pad at demo start |
| `config.train.pad_seq_length` | `True` | Pad at demo end |
| `config.train.goal_mode` | `None` | Goal conditioning mode |
| `config.train.hdf5_cache_mode` | `"low_dim"` | Caching strategy |
| `config.train.hdf5_normalize_obs` | `False` | Enable obs normalization |
| `config.train.hdf5_filter_key` | `None` | Filter for train split |
| `config.train.hdf5_validation_filter_key` | `None` | Filter for validation split |
| `config.train.batch_size` | `100` | Batch size |
| `config.train.num_data_workers` | `0` | DataLoader worker processes |

**Sources:** [robomimic/utils/train_utils.py:141-205]()

### Multi-Dataset Training Example

Configuration for training on multiple datasets with different weights:

```json
{
  "train": {
    "data": [
      {
        "path": "~/datasets/lift_ph.hdf5",
        "weight": 1.0,
        "filter_key": "train",
        "lang": "pick up the cube"
      },
      {
        "path": "~/datasets/lift_mh.hdf5", 
        "weight": 2.0,
        "filter_key": "train",
        "lang": "grasp and lift"
      }
    ],
    "normalize_weights_by_ds_size": true
  }
}
```

This creates a `MetaDataset` that:
1. Loads both datasets with their respective language embeddings
2. Samples from the MH dataset twice as often (weight=2.0)
3. Normalizes weights by dataset size to balance per-sequence sampling probability
4. Uses the same train filter for both datasets

**Sources:** [robomimic/utils/train_utils.py:163-205]()

### Memory Optimization Recommendations

For large-scale training, consider these caching strategies:

| Dataset Type | Recommended Mode | Reasoning |
|--------------|-----------------|-----------|
| Small (< 1GB) | `"all"` | Fastest, entire dataset fits in RAM |
| Medium with images (1-10GB) | `"low_dim"` | Balances speed and memory - proprioception cached, images on disk |
| Large (> 10GB) | `None` or `"low_dim"` | Avoid OOM, use SSD for faster file I/O |
| Multi-dataset training | `"low_dim"` | Cache mode `"all"` incompatible with shared action normalization |

The `num_data_workers` parameter enables parallel data loading but increases memory usage (each worker loads its own copy of cached data).

**Sources:** [robomimic/utils/dataset.py:75-79](), [robomimic/utils/dataset.py:734-736]()

---

# Page: Dataset Tools

# Dataset Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/scripts/conversion/convert_robosuite.py](robomimic/scripts/conversion/convert_robosuite.py)
- [robomimic/scripts/dataset_states_to_obs.py](robomimic/scripts/dataset_states_to_obs.py)
- [robomimic/scripts/extract_action_dict.py](robomimic/scripts/extract_action_dict.py)
- [robomimic/scripts/filter_dataset_size.py](robomimic/scripts/filter_dataset_size.py)
- [robomimic/scripts/playback_dataset.py](robomimic/scripts/playback_dataset.py)

</details>



## Purpose and Scope

This document covers the command-line utilities and scripts for manipulating, converting, and visualizing robomimic HDF5 datasets. These tools enable dataset preprocessing, format conversion, and quality inspection workflows.

For information about the HDF5 dataset structure itself, see [Dataset Structure](#3.2). For information about loading datasets during training with `SequenceDataset` and `MetaDataset`, see [SequenceDataset and Loading](#3.3). For information about downloading pre-collected datasets, see [Dataset Sources and Registry](#3.1).

## Overview

The dataset tools provided by robomimic fall into several categories:

1. **Visualization and Playback** - Inspect dataset trajectories through simulation replay or video rendering
2. **Observation Extraction** - Convert low-dimensional states to multi-modal observations (images, depth, proprioception)
3. **Dataset Conversion** - Convert externally-collected datasets to robomimic-compatible format
4. **Action Processing** - Extract and organize action data into structured dictionaries
5. **Dataset Filtering** - Create subsets of demonstrations for ablation studies

```mermaid
graph TB
    subgraph "Raw_Data"
        A1["External Datasets<br/>(robosuite demo.hdf5)"]
        A2["State-only Datasets<br/>(no observations)"]
    end
    
    subgraph "Dataset_Tools"
        B1["convert_robosuite.py<br/>Add metadata, splits,<br/>absolute actions"]
        B2["dataset_states_to_obs.py<br/>Extract obs from states"]
        B3["extract_action_dict.py<br/>Create action_dict groups"]
        B4["filter_dataset_size.py<br/>Create demo subsets"]
        B5["playback_dataset.py<br/>Visualize trajectories"]
    end
    
    subgraph "Processed_Datasets"
        C1["robomimic-compatible<br/>HDF5 with env_args"]
        C2["Multi-modal Observations<br/>(images, depth, etc)"]
        C3["Filter Keys<br/>(train, valid, N_demos)"]
    end
    
    A1 --> B1
    B1 --> C1
    
    A2 --> B2
    C1 --> B2
    B2 --> C2
    
    C1 --> B3
    C2 --> B3
    
    C1 --> B4
    C2 --> B4
    B4 --> C3
    
    C1 --> B5
    C2 --> B5
```

**Tool Workflow**: Datasets flow through conversion, observation extraction, and optional processing steps. The playback tool validates results at any stage.

Sources: [robomimic/scripts/playback_dataset.py:1-62](), [robomimic/scripts/dataset_states_to_obs.py:1-49](), [robomimic/scripts/conversion/convert_robosuite.py:1-28](), [robomimic/scripts/extract_action_dict.py:1-19](), [robomimic/scripts/filter_dataset_size.py:1-11]()

## Dataset Playback and Visualization

The `playback_dataset.py` script visualizes dataset trajectories through three modes:

1. **State Playback** - Load simulation states sequentially
2. **Action Playback** - Load initial state and play actions open-loop
3. **Observation Playback** - Render stored image/depth observations directly

### Script Location and Basic Usage

**Script**: [robomimic/scripts/playback_dataset.py]()

**Basic Command**:
```bash
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --render_image_names agentview \
    --video_path /tmp/playback.mp4
```

### Key Command-Line Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--dataset` | str | Path to HDF5 dataset |
| `--filter_key` | str | Use subset of trajectories (e.g., "train", "valid") |
| `--n` | int | Stop after N trajectories |
| `--use-obs` | flag | Visualize from stored observations instead of simulator |
| `--use-actions` | flag | Use open-loop action playback instead of loading states |
| `--render` | flag | On-screen rendering (mutually exclusive with video) |
| `--video_path` | str | Path to output video file |
| `--video_skip` | int | Render frames every N steps (default: 5) |
| `--render_image_names` | [str] | Camera names or image observations to render |
| `--render_depth_names` | [str] | Depth observations to render |
| `--first` | flag | Only render first frame of each episode |

Sources: [robomimic/scripts/playback_dataset.py:1-62](), [robomimic/scripts/playback_dataset.py:312-396]()

### Playback Modes

```mermaid
graph LR
    subgraph "Input_Dataset"
        A["HDF5 File<br/>states, actions, obs"]
    end
    
    subgraph "Playback_Modes"
        B1["State Playback<br/>playback_trajectory_with_env<br/>reset_to each state"]
        B2["Action Playback<br/>playback_trajectory_with_env<br/>step with actions"]
        B3["Observation Playback<br/>playback_trajectory_with_obs<br/>read stored images"]
    end
    
    subgraph "Output"
        C1["On-screen Rendering<br/>env.render mode=human"]
        C2["Video File<br/>imageio.get_writer"]
    end
    
    A --> B1
    A --> B2
    A --> B3
    
    B1 --> C1
    B1 --> C2
    B2 --> C1
    B2 --> C2
    B3 --> C2
```

**Mode Selection**: The script automatically chooses the appropriate playback mode based on command-line flags. Observation playback (`--use-obs`) is offline and only supports video output, while environment-based playback can render on-screen or to video.

Sources: [robomimic/scripts/playback_dataset.py:88-162](), [robomimic/scripts/playback_dataset.py:164-205]()

### Implementation: State and Action Playback

The `playback_trajectory_with_env` function handles both state and action playback modes:

**Location**: [robomimic/scripts/playback_dataset.py:88-162]()

**State Playback** (default):
- Loads each state sequentially using `env.reset_to({"states": states[i]})`
- Does not execute actions
- Guarantees exact state reproduction

**Action Playback** (`--use-actions`):
- Loads initial state with `env.reset_to(initial_state)`
- Steps environment with stored actions: `env.step(actions[i])`
- Checks for divergence between recorded and replayed states
- Prints warning if playback diverges: `"warning: playback diverged by {} at step {}"`

**Key Code Logic**:
```python
# Lines 134-144
for i in range(traj_len):
    if action_playback:
        env.step(actions[i])
        if i < traj_len - 1:
            state_playback = env.get_state()["states"]
            if not np.all(np.equal(states[i + 1], state_playback)):
                err = np.linalg.norm(states[i + 1] - state_playback)
                print("warning: playback diverged by {} at step {}".format(err, i))
    else:
        env.reset_to({"states": states[i]})
```

**Rendering Options**:
- On-screen: `env.render(mode="human", camera_name=camera_names[0])` [line 148]
- Video: `env.render(mode="rgb_array", height=512, width=512, camera_name=cam_name)` [line 155]

Sources: [robomimic/scripts/playback_dataset.py:88-162]()

### Implementation: Observation Playback

The `playback_trajectory_with_obs` function renders from stored observations:

**Location**: [robomimic/scripts/playback_dataset.py:164-205]()

**Features**:
- Reads image observations directly from HDF5: `traj_grp["obs/{}".format(k)][i]`
- Supports depth visualization with automatic normalization
- Concatenates multiple views horizontally
- Does not require environment instantiation

**Depth Processing**:
```python
# Lines 188-191
depth_min = {k: traj_grp["obs/{}".format(k)][:].min() for k in depth_names}
depth_max = {k: traj_grp["obs/{}".format(k)][:].max() for k in depth_names}
# Used in: depth_to_rgb(traj_grp["obs/{}".format(k)][i], depth_min=depth_min[k], depth_max=depth_max[k])
```

**Frame Concatenation** [lines 197-199]:
```python
im = [traj_grp["obs/{}".format(k)][i] for k in image_names]
depth = [depth_to_rgb(...) for k in depth_names] if depth_names is not None else []
frame = np.concatenate(im + depth, axis=1)
```

Sources: [robomimic/scripts/playback_dataset.py:164-205]()

### Camera Configuration

The script automatically selects default cameras based on environment type:

**Location**: [robomimic/scripts/playback_dataset.py:80-85]()

```python
DEFAULT_CAMERAS = {
    EnvType.ROBOSUITE_TYPE: ["agentview"],
    EnvType.IG_MOMART_TYPE: ["rgb"],
    EnvType.GYM_TYPE: ValueError("No camera names supported for gym type env!"),
}
```

If `--render_image_names` is not specified, the script reads environment metadata from the dataset and selects appropriate defaults [robomimic/scripts/playback_dataset.py:213-217]().

Sources: [robomimic/scripts/playback_dataset.py:80-85](), [robomimic/scripts/playback_dataset.py:213-217]()

### Example Usage Patterns

```bash
# Force states and render multiple cameras to video
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --render_image_names agentview robot0_eye_in_hand \
    --video_path /tmp/playback_dataset.mp4

# Action playback with divergence checking
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --use-actions --render_image_names agentview \
    --video_path /tmp/playback_dataset_with_actions.mp4

# Render from stored observations (useful for real-robot datasets)
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --use-obs --render_image_names agentview_image \
    --video_path /tmp/obs_trajectory.mp4

# Visualize depth alongside RGB
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --use-obs --render_image_names agentview_image \
    --render_depth_names agentview_depth \
    --video_path /tmp/obs_trajectory.mp4

# Visualize task initializations only
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --first --render_image_names agentview \
    --video_path /tmp/dataset_task_inits.mp4
```

Sources: [robomimic/scripts/playback_dataset.py:35-62]()

## Observation Extraction from States

The `dataset_states_to_obs.py` script extracts multi-modal observations (images, depth, proprioception) from low-dimensional simulation states. This is essential when you have a state-only dataset and need to train vision-based policies.

### Script Location and Purpose

**Script**: [robomimic/scripts/dataset_states_to_obs.py]()

**Purpose**: Convert datasets with only `states` and `actions` into datasets with full `obs` and `next_obs` dictionaries containing image observations, depth, and low-dimensional proprioceptive data.

### Key Command-Line Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--dataset` | str | Path to input HDF5 dataset (required) |
| `--output_name` | str | Name of output HDF5 (defaults to dataset name + suffix) |
| `--n` | int | Process only N trajectories (for debugging) |
| `--shaped` | flag | Use dense rewards instead of sparse |
| `--camera_names` | [str] | Camera names for image observations |
| `--camera_height` | int | Image height (default: 84) |
| `--camera_width` | int | Image width (default: 84) |
| `--depth` | flag | Extract depth observations for each camera |
| `--done_mode` | int | How to compute done signal (0, 1, or 2) |
| `--copy_rewards` | flag | Copy rewards from source instead of re-computing |
| `--copy_dones` | flag | Copy dones from source instead of re-computing |
| `--exclude-next-obs` | flag | Don't extract next_obs (saves space for pure IL) |
| `--compress` | flag | Use gzip compression for observations |

Sources: [robomimic/scripts/dataset_states_to_obs.py:1-49](), [robomimic/scripts/dataset_states_to_obs.py:356-456]()

### Extraction Pipeline

```mermaid
graph TB
    subgraph "Input_Dataset"
        A1["States<br/>Low-dim simulation state"]
        A2["Actions<br/>Recorded actions"]
        A3["Model Files<br/>Per-episode XML"]
    end
    
    subgraph "Extraction_Process"
        B1["Create Environment<br/>EnvUtils.create_env_for_data_processing"]
        B2["extract_trajectory<br/>Load states sequentially"]
        B3["Render Observations<br/>env.reset_to + get obs"]
        B4["Compute Rewards<br/>env.get_reward"]
        B5["Compute Dones<br/>env.is_success or trajectory end"]
        B6["get_camera_info<br/>intrinsics + extrinsics"]
    end
    
    subgraph "Output_Dataset"
        C1["obs/<br/>Images, depth, low-dim"]
        C2["next_obs/<br/>Next observations"]
        C3["rewards<br/>Task rewards"]
        C4["dones<br/>Done signals"]
        C5["camera_info<br/>K and R matrices"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B1
    
    B1 --> B2
    B2 --> B3
    B2 --> B4
    B2 --> B5
    B3 --> B6
    
    B3 --> C1
    B3 --> C2
    B4 --> C3
    B5 --> C4
    B6 --> C5
```

**Pipeline Overview**: The script creates an environment configured for observation rendering, then iterates through each trajectory, loading states and extracting observations, rewards, and done signals.

Sources: [robomimic/scripts/dataset_states_to_obs.py:64-167](), [robomimic/scripts/dataset_states_to_obs.py:220-354]()

### Trajectory Extraction Implementation

The core extraction logic is in `extract_trajectory`:

**Location**: [robomimic/scripts/dataset_states_to_obs.py:64-167]()

**Process**:
1. Load initial state: `obs = env.reset_to(initial_state)` [line 92]
2. For each timestep, reset to next state or step action [lines 119-127]
3. Collect observation after transition [lines 121-127]
4. Compute reward: `r = env.get_reward()` [line 132]
5. Compute done signal based on `done_mode` [lines 135-142]
6. Accumulate transition data [lines 144-151]
7. Convert to dict-of-arrays format using `TensorUtils.list_of_flat_dict_to_dict_of_list()` [lines 154-155]

**Done Mode Options**:
- **Mode 0**: Done = 1 when `env.is_success()["task"]` is True
- **Mode 1**: Done = 1 at end of trajectory only
- **Mode 2**: Both success and trajectory end

```python
# Lines 135-142
done = False
if (done_mode == 1) or (done_mode == 2):
    done = done or (t == traj_len)
if (done_mode == 0) or (done_mode == 2):
    done = done or env.is_success()["task"]
done = int(done)
```

Sources: [robomimic/scripts/dataset_states_to_obs.py:64-167]()

### Camera Intrinsics and Extrinsics

The `get_camera_info` function extracts camera calibration data for each specified camera:

**Location**: [robomimic/scripts/dataset_states_to_obs.py:170-217]()

**Extracted Data**:
- **Intrinsics (K)**: `env.get_camera_intrinsic_matrix()` - focal length, principal point [line 192]
- **Extrinsics (R)**: `env.get_camera_extrinsic_matrix()` - camera pose in world frame [line 193]

**Special Handling for Eye-in-Hand Cameras** [lines 194-212]:

For wrist-mounted cameras (e.g., `robot0_eye_in_hand`), extrinsics are computed relative to the robot's end-effector frame rather than world frame. This involves:
1. Getting EEF pose in world frame from `env.base_env.sim.data.site_xpos` and `site_xmat`
2. Computing inverse transformation `eef_pose_inv`
3. Transforming camera pose: `R = R.dot(eef_pose_inv)` to get T_E^C

The camera info is serialized as JSON and stored in the `camera_info` attribute for each episode [line 338]:
```python
ep_data_grp.attrs["camera_info"] = json.dumps(camera_info, indent=4)
```

Sources: [robomimic/scripts/dataset_states_to_obs.py:170-217]()

### Environment Creation

Environments are created with specific configurations for data processing:

**Location**: [robomimic/scripts/dataset_states_to_obs.py:224-233]()

**Function**: `EnvUtils.create_env_for_data_processing()`

**Configuration Parameters**:
- `env_meta`: Metadata extracted from source dataset
- `camera_names`: List of cameras to render
- `camera_height`, `camera_width`: Observation dimensions
- `reward_shaping`: Whether to use dense or sparse rewards
- `use_depth_obs`: Whether to render depth maps

The created environment is serialized and stored in the output dataset's `env_args` attribute [line 349]:
```python
data_grp.attrs["env_args"] = json.dumps(env.serialize(), indent=4)
```

Sources: [robomimic/scripts/dataset_states_to_obs.py:224-237]()

### Output Dataset Structure

The script writes the following to the output HDF5 file:

**Per-Episode Data** (under `data/{demo_X}/`):
- `obs/{key}`: Observations at each timestep (with optional gzip compression)
- `next_obs/{key}`: Next observations (excluded with `--exclude-next-obs`)
- `actions`: Action sequences (copied from input)
- `actions_abs`: Absolute actions if present (copied from input)
- `states`: Simulation states (copied from input)
- `rewards`: Reward sequence (computed or copied)
- `dones`: Done signal sequence (computed or copied)
- `action_dict/{key}`: Action dictionaries if present (copied from input)

**Per-Episode Attributes** [lines 330-338]:
- `model_file`: Robosuite model XML
- `ep_meta`: Episode metadata
- `num_samples`: Number of transitions
- `camera_info`: Camera calibration JSON

**Global Metadata** [lines 344-349]:
- `data.attrs["total"]`: Total number of samples
- `data.attrs["env_args"]`: Serialized environment configuration
- `mask/{filter_key}`: Filter keys copied from input [lines 343-345]

Sources: [robomimic/scripts/dataset_states_to_obs.py:301-350]()

### Example Usage Patterns

```bash
# Extract low-dimensional observations only
python dataset_states_to_obs.py --dataset /path/to/demo.hdf5 \
    --output_name low_dim.hdf5 --done_mode 2

# Extract 84x84 image observations
python dataset_states_to_obs.py --dataset /path/to/demo.hdf5 \
    --output_name image.hdf5 --done_mode 2 \
    --camera_names agentview robot0_eye_in_hand \
    --camera_height 84 --camera_width 84

# Extract image and depth observations
python dataset_states_to_obs.py --dataset /path/to/demo.hdf5 \
    --output_name depth.hdf5 --done_mode 2 \
    --camera_names agentview robot0_eye_in_hand \
    --camera_height 84 --camera_width 84 --depth

# Space-saving: compress and exclude next_obs
python dataset_states_to_obs.py --dataset /path/to/demo.hdf5 \
    --output_name image.hdf5 --done_mode 2 \
    --camera_names agentview robot0_eye_in_hand \
    --camera_height 84 --camera_width 84 \
    --compress --exclude-next-obs

# Use dense rewards and only mark trajectory ends
python dataset_states_to_obs.py --dataset /path/to/demo.hdf5 \
    --output_name image_dense_done_1.hdf5 --done_mode 1 --shaped \
    --camera_names agentview robot0_eye_in_hand \
    --camera_height 84 --camera_width 84
```

Sources: [robomimic/scripts/dataset_states_to_obs.py:27-48]()

## Dataset Conversion

The `convert_robosuite.py` script converts datasets collected with robosuite's data collection tools into robomimic-compatible format.

### Script Location and Purpose

**Script**: [robomimic/scripts/conversion/convert_robosuite.py]()

**Purpose**: Convert raw robosuite `demo.hdf5` files to robomimic format by:
1. Adding standardized environment metadata (`env_args`)
2. Creating train/validation splits
3. Optionally adding absolute actions
4. Extracting action dictionaries
5. Creating filter keys for different dataset sizes

### Conversion Pipeline

```mermaid
graph TB
    subgraph "Input"
        A["Raw robosuite demo.hdf5<br/>env, env_info, repository_version"]
    end
    
    subgraph "Conversion_Steps"
        B1["Store env_args<br/>Standardize metadata format"]
        B2["Add num_samples<br/>Per-episode and total"]
        B3["split_train_val_from_hdf5<br/>90-10 train/val split"]
        B4["add_absolute_actions_to_dataset<br/>Optional absolute actions"]
        B5["extract_action_dict<br/>Create action_dict groups"]
        B6["filter_dataset_size<br/>Create N-demo filters"]
    end
    
    subgraph "Output"
        C1["robomimic-compatible HDF5<br/>with env_args, splits,<br/>action dicts, filters"]
    end
    
    A --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6
    B6 --> C1
```

**Conversion Flow**: The script modifies the dataset in-place, sequentially adding required metadata and optional enhancements.

Sources: [robomimic/scripts/conversion/convert_robosuite.py:30-121]()

### Key Command-Line Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--dataset` | str | Path to input robosuite demo.hdf5 |
| `--filter_num_demos` | [int] | List of demo counts for filter keys |
| `--add_absolute_actions` | flag | Add absolute action trajectories |
| `--num_workers` | int | Workers for parallel absolute action processing (default: 10) |

Sources: [robomimic/scripts/conversion/convert_robosuite.py:30-54]()

### Environment Metadata Standardization

The script converts robosuite-specific metadata to robomimic's standardized format:

**Location**: [robomimic/scripts/conversion/convert_robosuite.py:56-77]()

**Input Format** (from robosuite):
- `data.attrs["env"]`: Environment name
- `data.attrs["env_info"]`: Environment kwargs as JSON
- `data.attrs["repository_version"]`: Robosuite version

**Output Format** (robomimic standard):
```python
# Lines 63-71
env_meta = dict(
    type=EB.EnvType.ROBOSUITE_TYPE,
    env_name=env_name,
    env_version=f["data"].attrs["repository_version"],
    env_kwargs=env_info,
)
if "env_args" in f["data"].attrs:
    del f["data"].attrs["env_args"]
f["data"].attrs["env_args"] = json.dumps(env_meta, indent=4)
```

This standardized `env_args` attribute allows `EnvUtils.create_env_from_metadata()` to reconstruct the environment during training and evaluation.

Sources: [robomimic/scripts/conversion/convert_robosuite.py:56-77]()

### Sample Count Metadata

The script adds sample count metadata at two levels:

**Location**: [robomimic/scripts/conversion/convert_robosuite.py:79-95]()

**Per-Episode** (`data/{demo_X}.attrs["num_samples"]`) [lines 86-89]:
- Number of transitions in each episode
- Computed from action array shape: `f["data/{}/actions".format(ep)].shape[0]`

**Global** (`data.attrs["total"]`) [lines 93-95]:
- Total number of transitions across all episodes
- Sum of all episode sample counts

This metadata is used by `SequenceDataset` to efficiently sample transitions without loading entire trajectories.

Sources: [robomimic/scripts/conversion/convert_robosuite.py:79-95]()

### Integration with Other Tools

The script orchestrates multiple dataset processing steps:

**1. Train/Validation Split** [line 100]:
```python
split_train_val_from_hdf5(hdf5_path=args.dataset, val_ratio=0.1)
```
Creates `mask/train` and `mask/valid` filter keys with 90-10 split.

**2. Absolute Actions** (optional) [lines 103-107]:
```python
if args.add_absolute_actions:
    add_absolute_actions_to_dataset(
        dataset=args.dataset,
        num_workers=args.num_workers,
    )
```
Adds `actions_abs` dataset with absolute action trajectories.

**3. Action Dictionaries** [lines 110-113]:
```python
extract_action_dict(
    dataset=args.dataset, 
    add_absolute_actions=args.add_absolute_actions
)
```
Creates structured action dictionaries with position, rotation, and gripper components.

**4. Demo Subset Filters** (optional) [lines 116-121]:
```python
if args.filter_num_demos is not None:
    for n in args.filter_num_demos:
        filter_dataset_size(args.dataset, num_demos=n)
```
Creates filter keys like `mask/50_demos`, `mask/100_demos`, etc.

Sources: [robomimic/scripts/conversion/convert_robosuite.py:99-121]()

### Example Usage

```bash
# Basic conversion with train/val split
python convert_robosuite.py --dataset /path/to/demo.hdf5

# Add absolute actions (useful for goal-conditioned learning)
python convert_robosuite.py --dataset /path/to/demo.hdf5 \
    --add_absolute_actions --num_workers 10

# Create filters for ablation studies
python convert_robosuite.py --dataset /path/to/demo.hdf5 \
    --filter_num_demos 50 100 200

# Full processing pipeline
python convert_robosuite.py --dataset /path/to/demo.hdf5 \
    --add_absolute_actions --num_workers 10 \
    --filter_num_demos 10 20 50 100 200
```

Sources: [robomimic/scripts/conversion/convert_robosuite.py:14-16]()

## Action Dictionary Extraction

The `extract_action_dict.py` script processes raw action arrays and extracts structured action dictionaries with separate components for position, rotation, and gripper control.

### Script Location and Purpose

**Script**: [robomimic/scripts/extract_action_dict.py]()

**Purpose**: Create `action_dict` groups within each demonstration that separate action components and provide multiple rotation representations. This enables training with heterogeneous action spaces (see [Action Configuration](#6.3)).

### Action Dictionary Structure

The script extracts the following action components from 7-dimensional actions `[pos_x, pos_y, pos_z, rot_x, rot_y, rot_z, gripper]`:

**For Relative Actions** (`actions`):
- `rel_pos`: Position delta (3D)
- `rel_rot_axis_angle`: Rotation as axis-angle (3D)
- `rel_rot_6d`: Rotation as 6D representation (6D)
- `gripper`: Gripper state (1D)
- `base_mode`: Mobile base mode if present (1D, only for 8-dim actions)

**For Absolute Actions** (`actions_abs`, if present):
- `abs_pos`: Absolute position (3D)
- `abs_rot_axis_angle`: Absolute rotation as axis-angle (3D)
- `abs_rot_6d`: Absolute rotation as 6D representation (6D)
- `gripper`: Shared gripper state (1D)
- `base_mode`: Mobile base mode if present (1D)

Sources: [robomimic/scripts/extract_action_dict.py:1-19]()

### Extraction Process

```mermaid
graph LR
    subgraph "Input_Actions"
        A1["actions<br/>[pos, rot, grip]<br/>shape: T x 7"]
        A2["actions_abs<br/>[pos, rot, grip]<br/>shape: T x 7<br/>optional"]
    end
    
    subgraph "Processing"
        B1["Split Components<br/>pos=[:,:3]<br/>rot=[:,3:6]<br/>grip=[:,6:7]"]
        B2["Convert Rotation<br/>axis_angle_to_rot_6d<br/>torch operation"]
    end
    
    subgraph "Output_action_dict"
        C1["rel_pos<br/>rel_rot_axis_angle<br/>rel_rot_6d<br/>gripper"]
        C2["abs_pos<br/>abs_rot_axis_angle<br/>abs_rot_6d<br/>gripper<br/>optional"]
    end
    
    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> C1
    B2 --> C2
```

**Process Flow**: Actions are split into components, rotations are converted to multiple representations, and results are stored in HDF5 groups.

Sources: [robomimic/scripts/extract_action_dict.py:20-76]()

### Implementation Details

**Main Function**: [robomimic/scripts/extract_action_dict.py:20-76]()

**Action Processing** [lines 48-56]:
```python
in_action = demo[str(input_action_key)][:]
in_pos = in_action[:,:3].astype(np.float32)
in_rot = in_action[:,3:6].astype(np.float32)
in_grip = in_action[:,6:7].astype(np.float32)

rot_6d = TorchUtils.axis_angle_to_rot_6d(
    axis_angle=torch.from_numpy(in_rot)
)
rot_6d = rot_6d.numpy().astype(np.float32)
```

**6D Rotation Representation**:

The script uses `TorchUtils.axis_angle_to_rot_6d()` to convert axis-angle rotations to 6D representation. The 6D representation is continuous and avoids discontinuities present in axis-angle or quaternion representations, making it more suitable for neural network training.

**Mobile Base Handling** [lines 66-67]:

For datasets with mobile manipulation (8-dim actions), the script extracts the base mode:
```python
if in_action.shape[1] == 8:
    this_action_dict["base_mode"] = in_action[:,7:8].astype(np.float32)
```

**HDF5 Storage** [lines 69-73]:

Action dictionaries are stored in `data/{demo_X}/action_dict/{key}` groups:
```python
action_dict_group = demo.require_group("action_dict")
for key, data in this_action_dict.items():
    if key in action_dict_group:
        del action_dict_group[key]
    action_dict_group.create_dataset(key, data=data)
```

Sources: [robomimic/scripts/extract_action_dict.py:20-76]()

### Integration with Training

The extracted action dictionaries are used during training when `config.train.action_keys` is specified. This allows:

1. **Heterogeneous Action Spaces**: Train with different action representations (e.g., 6D rotation instead of axis-angle)
2. **Action Component Masking**: Train with only position or only rotation
3. **Action Normalization**: Normalize different components separately

Example configuration:
```json
"train": {
    "action_keys": ["rel_pos", "rel_rot_6d", "gripper"]
}
```

See [Action Configuration](#6.3) for details on using action dictionaries during training.

Sources: [robomimic/scripts/extract_action_dict.py:1-19]()

### Example Usage

```bash
# Extract action dictionaries from dataset
python extract_action_dict.py --dataset /path/to/dataset.hdf5

# Note: This is typically called automatically by convert_robosuite.py
# but can be run standalone if needed
```

Sources: [robomimic/scripts/extract_action_dict.py:78-91]()

## Dataset Filtering and Subsetting

The `filter_dataset_size.py` script creates filtered subsets of demonstrations for ablation studies and data efficiency experiments.

### Script Location and Purpose

**Script**: [robomimic/scripts/filter_dataset_size.py]()

**Purpose**: Generate filter keys (stored in `mask/{filter_name}`) that select random subsets of N demonstrations from a dataset. This enables systematic studies of how model performance scales with dataset size.

### Key Command-Line Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--dataset` | str | Path to HDF5 dataset (required) |
| `--num_demos` | [int] | Number(s) of demos to include (can specify multiple) |
| `--input_filter_key` | str | Filter source demos from this key instead of all demos |
| `--output_filter_key` | str | Custom name for output filter key |

Sources: [robomimic/scripts/filter_dataset_size.py:49-77]()

### Filtering Process

```mermaid
graph TB
    subgraph "Input"
        A1["Full Dataset<br/>or filter key subset"]
        A2["Desired num_demos<br/>e.g., 10, 50, 100"]
    end
    
    subgraph "Sampling"
        B1["Get Demo List<br/>from data.keys or mask/filter_key"]
        B2["Random Selection<br/>np.random.shuffle + slice"]
        B3["create_hdf5_filter_key<br/>Write mask/{filter_name}"]
    end
    
    subgraph "Output_Filter_Key"
        C1["mask/N_demos<br/>or mask/input_N_demos<br/>or custom name"]
    end
    
    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
```

**Filtering Logic**: Random sampling with shuffled mask ensures unbiased subsets for ablation studies.

Sources: [robomimic/scripts/filter_dataset_size.py:15-47]()

### Implementation Details

**Main Function**: [robomimic/scripts/filter_dataset_size.py:15-47]()

**Demo Selection** [lines 17-23]:
```python
f = h5py.File(hdf5_path, "r")
if input_filter_key is not None:
    print("using filter key: {}".format(input_filter_key))
    demos = sorted([elem.decode("utf-8") for elem in np.array(f["mask/{}".format(input_filter_key)])])
else:
    demos = sorted(list(f["data"].keys()))
f.close()
```

**Random Sampling** [lines 26-32]:
```python
total_num_demos = len(demos)
mask = np.zeros(total_num_demos)
mask[:num_demos] = 1.
np.random.shuffle(mask)
mask = mask.astype(int)
subset_inds = mask.nonzero()[0]
subset_keys = [demos[i] for i in subset_inds]
```

The script uses a fixed random seed (`np.random.seed(0)` in main) to ensure reproducible subsets [line 80].

**Filter Key Naming** [lines 35-41]:
```python
if output_filter_key is not None:
    name = output_filter_key
else:
    name = "{}_demos".format(num_demos)

if input_filter_key is not None:
    name = "{}_{}".format(input_filter_key, name)
```

Sources: [robomimic/scripts/filter_dataset_size.py:15-47]()

### Filter Key Creation

The script uses `create_hdf5_filter_key()` from `robomimic.utils.file_utils`:

**Call Location**: [robomimic/scripts/filter_dataset_size.py:43]()

**Function**: Writes the demo keys to `mask/{key_name}` in the HDF5 file and returns trajectory lengths for statistics.

**Output Statistics** [lines 45-46]:
```python
print("Total number of subset samples: {}".format(np.sum(subset_lengths)))
print("Average number of subset samples {}".format(np.mean(subset_lengths)))
```

Sources: [robomimic/scripts/filter_dataset_size.py:43-46]()

### Example Usage Patterns

```bash
# Create 10-demo subset from full dataset
python filter_dataset_size.py --dataset /path/to/dataset.hdf5 \
    --num_demos 10

# Create multiple subsets in one run
python filter_dataset_size.py --dataset /path/to/dataset.hdf5 \
    --num_demos 10 50 100 200

# Filter from train set only
python filter_dataset_size.py --dataset /path/to/dataset.hdf5 \
    --input_filter_key train --num_demos 50

# Custom output name
python filter_dataset_size.py --dataset /path/to/dataset.hdf5 \
    --num_demos 20 --output_filter_key small_subset
```

**Resulting Filter Keys**:
- `mask/10_demos`
- `mask/50_demos`
- `mask/100_demos`
- `mask/200_demos`
- `mask/train_50_demos` (when using `--input_filter_key train`)
- `mask/small_subset` (custom name)

Sources: [robomimic/scripts/filter_dataset_size.py:49-88]()

### Usage in Training

Filter keys are specified in training configurations or command-line arguments:

**In Config JSON**:
```json
"train": {
    "data": [...],
    "hdf5_filter_key": "train_50_demos"
}
```

**Via Command Line**:
```bash
python train.py --config config.json --dataset /path/to/dataset.hdf5 \
    --filter_key train_50_demos
```

The `SequenceDataset` class reads the specified filter key to determine which demonstrations to load (see [SequenceDataset and Loading](#3.3)).

Sources: [robomimic/scripts/filter_dataset_size.py:1-11]()

## Tool Dependencies and Workflow

The dataset tools are designed to work together in a processing pipeline:

```mermaid
graph TB
    subgraph "Initial_Collection"
        A["Raw robosuite<br/>demo.hdf5"]
    end
    
    subgraph "Primary_Conversion"
        B1["convert_robosuite.py<br/>Standardize format"]
    end
    
    subgraph "Observation_Extraction"
        C1["dataset_states_to_obs.py<br/>Add visual observations"]
    end
    
    subgraph "Refinement_Optional"
        D1["extract_action_dict.py<br/>Update action dicts"]
        D2["filter_dataset_size.py<br/>Create ablation subsets"]
    end
    
    subgraph "Validation"
        E1["playback_dataset.py<br/>Visualize and verify"]
    end
    
    subgraph "Training"
        F1["SequenceDataset<br/>Load for training"]
    end
    
    A --> B1
    B1 --> C1
    C1 --> D1
    C1 --> D2
    
    B1 --> E1
    C1 --> E1
    D1 --> E1
    D2 --> E1
    
    C1 --> F1
    D1 --> F1
    D2 --> F1
```

**Typical Workflow**:

1. **Convert** raw robosuite dataset with `convert_robosuite.py`
   - Adds metadata, train/val split, absolute actions
   - Creates initial action dictionaries

2. **Extract observations** with `dataset_states_to_obs.py`
   - Generates image/depth observations from states
   - Required for vision-based policies
   - Preserves action dictionaries from step 1

3. **Verify** with `playback_dataset.py`
   - Check trajectories visually
   - Ensure observations are correct
   - Use `--use-obs` to verify stored observations

4. **Create subsets** with `filter_dataset_size.py` (optional)
   - For ablation studies
   - Test data efficiency
   - Create multiple filter keys in one run

5. **Train** using processed dataset
   - Specify filter keys in config
   - Load with `SequenceDataset`
   - Use action dictionaries if needed

Sources: [robomimic/scripts/conversion/convert_robosuite.py:1-28](), [robomimic/scripts/dataset_states_to_obs.py:1-49](), [robomimic/scripts/playback_dataset.py:1-62](), [robomimic/scripts/filter_dataset_size.py:1-11]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)

</details>



The Environments module provides standardized wrappers for simulation platforms, enabling consistent environment interaction for training and dataset creation. The primary implementation is `EnvRobosuite`, which wraps robosuite environments with support for multiple versions (v0.3, v1.2, v1.4, v1.5+).

For information about how environments are created from dataset metadata, see [Environment Creation and Metadata](#4.3).

## Environment Architecture Overview

The environment system uses an abstract base class `EnvBase` (from `robomimic.envs.env_base`) that defines the standard interface. Concrete implementations wrap specific simulators while preserving simulator-specific features.

**Environment Class Hierarchy**

```mermaid
graph TD
    EnvBase["EnvBase<br/>(robomimic.envs.env_base)"] --> EnvRobosuite["EnvRobosuite<br/>(env_robosuite.py:45)"]
    EnvBase --> EnvGibsonMOMART["EnvGibsonMOMART<br/>(env_ig_momart.py)<br/>DEPRECATED"]
    
    EnvRobosuite --> robosuite["robosuite.make()"]
    EnvGibsonMOMART --> igibson["iGibson"]
    
    EnvBase --> methods["Interface Methods"]
    methods --> step["step(action)"]
    methods --> reset["reset()"]
    methods --> reset_to["reset_to(state)"]
    methods --> get_observation["get_observation()"]
    methods --> get_state["get_state()"]
    methods --> is_success["is_success()"]
    methods --> render["render(mode)"]
    methods --> serialize["serialize()"]
```

Sources: [robomimic/envs/env_robosuite.py:45-568]()

## Environment Types

Environments are identified by an `EnvType` enumeration (from `robomimic.envs.env_base.EB`):

| Type | Constant | Implementation | Status |
|------|----------|----------------|--------|
| Robosuite | `EB.EnvType.ROBOSUITE_TYPE` | `EnvRobosuite` | Active |
| iGibson MOMART | `EB.EnvType.IG_MOMART_TYPE` | `EnvGibsonMOMART` | Deprecated |

The `type` property returns the environment type identifier, used for environment deserialization and factory methods.

Sources: [robomimic/envs/env_robosuite.py:428-433]()

## EnvRobosuite Implementation

### Initialization and Version Handling

`EnvRobosuite.__init__()` creates environments with version-specific handling:

```mermaid
graph TD
    init["__init__()<br/>(env_robosuite.py:47)"] --> version_check["Version Check<br/>self._is_v1<br/>(line 80)"]
    version_check --> v1_check{"robosuite v1.x?"}
    
    v1_check -->|Yes| v15_check{"v1.5+?"}
    v1_check -->|No| v03["v0.3 Config<br/>(lines 108-111)"]
    
    v15_check -->|Yes| v15_config["v1.5+ Config<br/>renderer='mujoco'<br/>(lines 95-96)"]
    v15_check -->|No| v12_config["v1.2-v1.4 Config"]
    
    v15_config --> make_env["robosuite.make()<br/>(line 116)"]
    v12_config --> make_env
    v03 --> make_env
    
    make_env --> obs_setup["Setup Observables<br/>modify_observable()<br/>(lines 120-124)"]
```

**Constructor Parameters** ([robomimic/envs/env_robosuite.py:47-76]()):

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_name` | str | Name of robosuite environment (e.g., "Lift", "Can") |
| `render` | bool | Enable on-screen rendering |
| `render_offscreen` | bool | Enable off-screen rendering (auto-enabled if `use_image_obs=True`) |
| `use_image_obs` | bool | Include RGB image observations in `step()` |
| `use_depth_obs` | bool | Include depth observations in `step()` |
| `lang` | str/None | Language description for environment (optional) |
| `**kwargs` | dict | Additional robosuite environment arguments |

The constructor performs version-specific configuration:
- **v1.5+**: Sets `renderer="mujoco"` for on-screen rendering ([line 96]())
- **v1.2-v1.4**: Uses EGL GPU device selection for offscreen rendering ([lines 100-106]())
- **v0.3**: Renames `camera_depths` to `camera_depth` ([lines 110-111]())

Sources: [robomimic/envs/env_robosuite.py:47-125]()

### Creating Environments for Data Processing

The `create_for_data_processing()` classmethod simplifies environment creation for dataset operations:

```python
env = EnvRobosuite.create_for_data_processing(
    env_name="Lift",
    camera_names=["agentview", "robot0_eye_in_hand"],
    camera_height=84,
    camera_width=84,
    reward_shaping=True,
    use_depth_obs=False,
)
```

This method ([robomimic/envs/env_robosuite.py:464-545]()):
1. Configures camera parameters based on robosuite version
2. Initializes `ObsUtils` with image/depth modality specifications
3. Returns a configured `EnvRobosuite` instance

Sources: [robomimic/envs/env_robosuite.py:464-545]()

## Core Environment Methods

### step() - Environment Step

**Method**: `step(action)` ([robomimic/envs/env_robosuite.py:126-142]())

Takes an action and advances the environment by one timestep.

```python
obs, reward, done, info = env.step(action)
```

**Returns**:
- `obs` (dict): Observation dictionary from `get_observation()`
- `reward` (float): Reward value from `env.env.reward()`
- `done` (bool): Always `False` for robosuite (fixed horizon rollouts)
- `info` (dict): Contains `"is_success"` from `is_success()` method

Sources: [robomimic/envs/env_robosuite.py:126-142]()

### reset() - Environment Reset

**Method**: `reset(unset_ep_meta=True)` ([robomimic/envs/env_robosuite.py:144-160]())

Resets environment to initial state.

```python
obs = env.reset()
```

**Parameters**:
- `unset_ep_meta` (bool): For v1.5+, whether to clear previously set episode metadata

For robosuite v1.5+, calls `env.unset_ep_meta()` if `unset_ep_meta=True` to reset any episode-specific metadata.

Sources: [robomimic/envs/env_robosuite.py:144-160]()

### reset_to() - State Restoration

**Method**: `reset_to(state)` ([robomimic/envs/env_robosuite.py:162-212]())

Resets environment to a specific saved state. Critical for dataset replay and deterministic evaluation.

```python
state = env.get_state()  # Save current state
# ... later ...
obs = env.reset_to(state)  # Restore exact state
```

**State Dictionary Keys**:
- `"model"` (str): MuJoCo XML model definition
- `"states"` (np.ndarray): Flattened simulator state
- `"ep_meta"` (str): JSON-encoded episode metadata (v1.5+ only)
- `"goal"` (dict): Goal specification (optional)

The method handles version-specific XML postprocessing:
- **v1.2-v1.3**: Uses `postprocess_model_xml()` ([line 192]())
- **v1.4+**: Uses `edit_model_xml()` ([line 195]())

Sources: [robomimic/envs/env_robosuite.py:162-212]()

### render() - Visualization

**Method**: `render(mode="human", height=None, width=None, camera_name=None)` ([robomimic/envs/env_robosuite.py:214-239]())

Renders environment visualization.

**Modes**:
- `"human"`: On-screen rendering via `env.render()`
- `"rgb_array"`: Off-screen rendering, returns `(height, width, 3)` RGB array

Images are flipped vertically (`::-1`) to correct MuJoCo's coordinate convention ([line 237]()).

Sources: [robomimic/envs/env_robosuite.py:214-239]()

### is_success() - Task Success Checking

**Method**: `is_success()` ([robomimic/envs/env_robosuite.py:401-411]())

Returns success status dictionary with at least a `"task"` key indicating overall success.

```python
success_dict = env.is_success()
# Returns: {"task": True/False, ...}
```

Sources: [robomimic/envs/env_robosuite.py:401-411]()

## Observation Processing

### get_observation() - Observation Dictionary Construction

**Method**: `get_observation(di=None)` ([robomimic/envs/env_robosuite.py:241-287]())

Constructs standardized observation dictionary from raw robosuite observations.

**Observation Processing Pipeline**:

```mermaid
graph LR
    raw["Raw robosuite obs<br/>env._get_observations()"] --> process["get_observation()"]
    
    process --> rgb_check{"RGB key in<br/>ObsUtils?"}
    process --> depth_check{"Depth key in<br/>ObsUtils?"}
    process --> robot_obs["Robot observations"]
    
    rgb_check -->|Yes| rgb_flip["Flip vertically<br/>di[k][::-1]<br/>(line 255)"]
    depth_check -->|Yes| depth_proc["Process depth<br/>(lines 256-263)"]
    
    depth_proc --> depth_flip["Flip vertically"]
    depth_proc --> add_channel["Add channel dim<br/>if needed"]
    depth_proc --> scale_depth["get_real_depth_map()<br/>(line 263)"]
    
    rgb_flip --> output["Observation dict"]
    scale_depth --> output
    robot_obs --> output
```

**Observation Types** ([robomimic/envs/env_robosuite.py:241-287]()):

| Category | Keys | Processing |
|----------|------|------------|
| RGB Images | `*_image` (e.g., `agentview_image`) | Vertical flip (line 255) |
| Depth Images | `*_depth` (e.g., `agentview_depth`) | Vertical flip + channel handling + depth scaling (lines 256-263) |
| Objects | `"object"` | From `di["object-state"]` (line 267) |
| Proprioception (v1.x) | Robot-specific (e.g., `robot0_joint_pos`) | Extracted per robot (lines 270-277) |
| Proprioception (v0.3) | `"proprio"`, `"eef_pos"`, `"eef_quat"`, `"gripper_qpos"` | Direct from robot state (lines 279-283) |
| Language | `LangUtils.LANG_EMB_OBS_KEY` | Language embedding (lines 285-286) |

Sources: [robomimic/envs/env_robosuite.py:241-287]()

### Depth Image Processing

**Method**: `get_real_depth_map(depth_map)` ([robomimic/envs/env_robosuite.py:289-300]())

Converts normalized MuJoCo depth values `[0, 1]` to real-world depth in meters using the formula:

```
real_depth = near / (1.0 - depth_map * (1.0 - near / far))
```

Where:
- `near = sim.model.vis.map.znear * extent`
- `far = sim.model.vis.map.zfar * extent`
- `extent = sim.model.stat.extent`

This is required because older robosuite versions return normalized depth values instead of real distances.

Sources: [robomimic/envs/env_robosuite.py:289-300]()

## Camera Utilities

`EnvRobosuite` provides camera intrinsic and extrinsic matrix computation for 3D vision tasks.

### Camera Intrinsic Matrix

**Method**: `get_camera_intrinsic_matrix(camera_name, camera_height, camera_width)` ([robomimic/envs/env_robosuite.py:302-316]())

Computes the 3×3 camera intrinsic matrix **K** using the pinhole camera model:

```
K = [[f,  0,  cx],
     [0,  f,  cy],
     [0,  0,  1 ]]
```

Where:
- `f = 0.5 * camera_height / tan(fovy * π / 360)` (focal length)
- `cx = camera_width / 2` (principal point x)
- `cy = camera_height / 2` (principal point y)
- `fovy` is extracted from `sim.model.cam_fovy[cam_id]`

Sources: [robomimic/envs/env_robosuite.py:302-316]()

### Camera Extrinsic Matrix

**Method**: `get_camera_extrinsic_matrix(camera_name)` ([robomimic/envs/env_robosuite.py:318-341]())

Returns 4×4 homogeneous transformation matrix representing camera pose in world frame.

Applies axis correction ([lines 337-340]()) to align with standard camera convention:
- x-axis: along camera view
- y-axis: perpendicular to view
- z-axis: along viewpoint direction

Sources: [robomimic/envs/env_robosuite.py:318-341]()

### Camera Transform Matrix

**Method**: `get_camera_transform_matrix(camera_name, camera_height, camera_width)` ([robomimic/envs/env_robosuite.py:343-361]())

Computes combined transformation matrix for projecting 3D world coordinates to 2D pixel coordinates:

```python
transform = K_4x4 @ pose_inv(extrinsic)
```

This transforms points from world frame → camera frame → image plane.

Sources: [robomimic/envs/env_robosuite.py:343-361]()

## Environment Serialization and Metadata

### serialize() - Environment Metadata

**Method**: `serialize()` ([robomimic/envs/env_robosuite.py:451-462]())

Returns environment metadata dictionary containing all information needed to reconstruct the environment:

```python
metadata = env.serialize()
# Returns:
# {
#     "env_name": "Lift",
#     "env_version": "1.5.0",
#     "type": EB.EnvType.ROBOSUITE_TYPE,
#     "env_kwargs": {...}  # All kwargs from __init__
# }
```

This metadata is stored in HDF5 datasets (see [Dataset Structure](#3.2)) and used to recreate environments during training/evaluation.

**Metadata Structure**:

| Field | Description | Source |
|-------|-------------|--------|
| `env_name` | Environment name (e.g., "Lift") | `self.name` property |
| `env_version` | Robosuite version string | `self.version` property |
| `type` | Environment type enum | `self.type` property |
| `env_kwargs` | Initialization kwargs | `self._init_kwargs` |

Sources: [robomimic/envs/env_robosuite.py:451-462]()

### Environment Properties

**Property**: `name` ([robomimic/envs/env_robosuite.py:420-425]()) - Returns environment name string

**Property**: `version` ([robomimic/envs/env_robosuite.py:444-449]()) - Returns robosuite version (e.g., "1.5.0")

**Property**: `type` ([robomimic/envs/env_robosuite.py:427-433]()) - Returns `EB.EnvType.ROBOSUITE_TYPE`

**Property**: `action_dimension` ([robomimic/envs/env_robosuite.py:413-418]()) - Returns action space dimension

**Property**: `is_v15_or_higher` ([robomimic/envs/env_robosuite.py:435-442]()) - Version check for v1.5+ features

Sources: [robomimic/envs/env_robosuite.py:413-462]()

## Common Use Cases

### Integration with Training

Environments are typically created at the beginning of a training run and used for both training and evaluation:

```python
# Create environment from configuration
env = EnvRobosuite(env_name="Lift", **config.environment)

# Use for algorithm training
for episode in range(num_episodes):
    obs = env.reset()
    done = False
    while not done:
        action = policy(obs)
        obs, reward, done, info = env.step(action)
        # Update policy...
```

### Dataset Creation

Environments are also used for creating and processing datasets:

```python
# Create environment for dataset processing
env = EnvRobosuite.create_for_data_processing(
    env_name="Lift",
    camera_names=["agentview"],
    camera_height=84,
    camera_width=84,
    reward_shaping=True
)

# Use for recording demonstrations or processing existing ones
# ...
```

Sources: [robomimic/envs/env_robosuite.py:454-536](), [robomimic/envs/env_ig_momart.py:331-372]()

## Available Environments

The following environments are available through the robomimic wrappers:

### Robosuite Environments

All robosuite environments (e.g., Lift, Can, Square, Transport, Tool Hang) are supported. Additional environments from extensions like MimicGen and RoboCasa are also supported when those packages are installed.

Sources: [robomimic/scripts/download_datasets.py:53](), [robomimic/envs/env_robosuite.py:12-26]()

### iGibson MOMART Environments

Currently, the `SemanticOrganizeAndFetch` environment from iGibson used in the MOMART paper is supported.

Sources: [robomimic/envs/env_ig_momart.py:24-26]()

---

# Page: Environment Interface

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)

</details>



This document describes the abstract `EnvBase` interface that provides a standardized API for interacting with different simulation environments in robomimic. All environment wrappers (such as `EnvRobosuite` and `EnvGibsonMOMART`) implement this interface to ensure consistent interaction patterns across different simulation platforms.

For details on the robosuite-specific implementation, see [Robosuite Environment](#4.2). For information on environment creation and metadata serialization, see [Environment Creation and Metadata](#4.3).

## Overview

The `EnvBase` class defines an abstract interface that all environment wrappers must implement. This abstraction layer enables robomimic to support multiple simulation backends while maintaining a uniform API for training, evaluation, and data collection.

```mermaid
graph TB
    EnvBase["EnvBase<br/>(Abstract Interface)"]
    EnvRobosuite["EnvRobosuite<br/>robosuite wrapper"]
    EnvGibson["EnvGibsonMOMART<br/>iGibson wrapper<br/>(DEPRECATED)"]
    
    TrainScript["train.py<br/>training orchestrator"]
    Rollout["rollout.py<br/>policy evaluation"]
    DataProcessing["dataset_states_to_obs.py<br/>observation extraction"]
    
    EnvBase --> EnvRobosuite
    EnvBase --> EnvGibson
    
    TrainScript --> EnvBase
    Rollout --> EnvBase
    DataProcessing --> EnvBase
    
    EnvRobosuite -.->|uses| Robosuite["robosuite simulator"]
    EnvGibson -.->|uses| iGibson["iGibson simulator"]
```

**Environment Type System**

Each environment implementation is identified by a unique type constant defined in `EnvType`:

| Environment Type | Value | Description |
|------------------|-------|-------------|
| `ROBOSUITE_TYPE` | Integer constant | robosuite simulation environments |
| `GYM_TYPE` | Integer constant | OpenAI Gym-compatible environments |
| `IG_MOMART_TYPE` | Integer constant | iGibson mobile manipulation (deprecated) |

Sources: [robomimic/envs/env_robosuite.py:45](), [robomimic/envs/env_robosuite.py:433]()

## Core API Methods

### Step Function

The `step` method advances the simulation by one timestep given an action.

```mermaid
graph LR
    Action["action<br/>(np.array)"]
    Step["env.step(action)"]
    Obs["observation<br/>(dict)"]
    Reward["reward<br/>(float)"]
    Done["done<br/>(bool)"]
    Info["info<br/>(dict)"]
    
    Action --> Step
    Step --> Obs
    Step --> Reward
    Step --> Done
    Step --> Info
```

**Method Signature:**
```python
def step(self, action: np.ndarray) -> Tuple[dict, float, bool, dict]:
    """
    Args:
        action: action to take in the environment
    
    Returns:
        observation: dictionary of observation modalities
        reward: scalar reward for this step
        done: whether episode has terminated
        info: auxiliary information (must include "is_success" key)
    """
```

**Implementation Requirements:**
- Must return observation as a dictionary with keys corresponding to registered observation modalities
- The `info` dictionary must contain an `"is_success"` key indicating task completion
- Should handle any action space transformations or clipping internally

Sources: [robomimic/envs/env_robosuite.py:126-142]()

### Reset Function

The `reset` method initializes or re-initializes the environment to a starting state.

```mermaid
graph LR
    Reset["env.reset()"]
    InitObs["initial observation<br/>(dict)"]
    
    Reset --> InitObs
    
    Optional["Optional:<br/>reset_to(state)"]
    State["state dict<br/>model xml, simulator state"]
    TargetObs["observation at state"]
    
    Optional --> State
    State --> TargetObs
```

**Method Signatures:**
```python
def reset(self) -> dict:
    """
    Returns:
        observation: initial observation dictionary
    """

def reset_to(self, state: dict) -> dict:
    """
    Reset to a specific simulator state.
    
    Args:
        state: dictionary containing:
            - states (np.ndarray): simulator state vector
            - model (str): environment model XML (optional)
            - ep_meta (str): episode metadata JSON (optional)
            - goal (dict): goal specification (optional)
    
    Returns:
        observation: observation dictionary after reset
    """
```

**Reset vs Reset-To:**
- `reset()`: Randomly samples a new initial state according to environment defaults
- `reset_to(state)`: Deterministically restores a specific simulator state, enabling:
  - Exact trajectory replay from datasets
  - Consistent evaluation across policy variations
  - State-based curriculum learning

Sources: [robomimic/envs/env_robosuite.py:144-212]()

### Rendering

The `render` method provides visualization of the current environment state.

```mermaid
graph TB
    Render["env.render(mode, height, width, camera_name)"]
    
    ModeHuman["mode='human'"]
    ModeRGB["mode='rgb_array'"]
    
    OnScreen["On-screen window<br/>interactive viewer"]
    OffScreen["RGB array<br/>(H, W, 3) uint8"]
    
    Render --> ModeHuman
    Render --> ModeRGB
    
    ModeHuman --> OnScreen
    ModeRGB --> OffScreen
```

**Method Signature:**
```python
def render(
    self, 
    mode: str = "human", 
    height: Optional[int] = None, 
    width: Optional[int] = None, 
    camera_name: Optional[str] = None
) -> Optional[np.ndarray]:
    """
    Args:
        mode: "human" for on-screen, "rgb_array" for off-screen
        height: pixel height for rgb_array mode
        width: pixel width for rgb_array mode
        camera_name: which camera to render from
    
    Returns:
        RGB array if mode="rgb_array", None if mode="human"
    """
```

**Rendering Modes:**
- **human**: Opens an on-screen window with interactive camera controls
- **rgb_array**: Returns a numpy array of RGB pixels (height × width × 3)
  - Used for creating rollout videos during training
  - Enables off-screen rendering without display server

Sources: [robomimic/envs/env_robosuite.py:214-239]()

### Observation Retrieval

The `get_observation` method returns the current observation dictionary.

```mermaid
graph TB
    GetObs["env.get_observation()"]
    
    ObsDict["Observation Dictionary"]
    
    RGB["RGB images<br/>agentview_image: (H,W,3)"]
    Depth["Depth images<br/>agentview_depth: (H,W,1)"]
    LowDim["Low-dimensional state<br/>robot_eef_pos: (3,)<br/>object: (N,)"]
    Lang["Language embeddings<br/>lang_emb: (D,)"]
    
    GetObs --> ObsDict
    ObsDict --> RGB
    ObsDict --> Depth
    ObsDict --> LowDim
    ObsDict --> Lang
```

**Method Signature:**
```python
def get_observation(self, di: Optional[dict] = None) -> dict:
    """
    Args:
        di: optional raw observation dict from simulator
            (if None, queries simulator directly)
    
    Returns:
        observation: standardized observation dictionary with keys:
            - <camera_name>_image: RGB images (H, W, 3) uint8
            - <camera_name>_depth: Depth images (H, W, 1) float32
            - robot proprioception: joint positions, velocities
            - object states: poses, velocities of objects
            - lang_emb: language instruction embedding (if provided)
    """
```

**Observation Processing:**
- Converts raw simulator observations to robomimic's standardized format
- Handles modality-specific transformations (e.g., flipping MuJoCo images)
- Adds auxiliary observations like language embeddings
- Ensures observation keys are registered with `ObsUtils` (see [Observation Modalities](#2.2))

Sources: [robomimic/envs/env_robosuite.py:241-287]()

## State Management

### State Serialization

The environment state can be serialized to a dictionary for exact replay.

```mermaid
graph LR
    GetState["env.get_state()"]
    StateDict["state dictionary"]
    
    Model["model: XML string<br/>MuJoCo scene description"]
    States["states: np.ndarray<br/>flattened simulator state"]
    EpMeta["ep_meta: JSON string<br/>episode metadata"]
    
    GetState --> StateDict
    StateDict --> Model
    StateDict --> States
    StateDict --> EpMeta
```

**Method Signature:**
```python
def get_state(self) -> dict:
    """
    Returns:
        state: dictionary containing:
            - model (str): XML representation of environment
            - states (np.ndarray): flattened simulator state
            - ep_meta (str): episode metadata (version-dependent)
    """
```

**State Components:**
- **model**: Complete MuJoCo XML scene description
  - Includes robot model, objects, scene layout
  - Enables exact environment reconstruction
- **states**: Simulator state vector
  - Joint positions, velocities
  - Object poses, velocities
  - Internal simulation variables
- **ep_meta**: Episode-specific metadata (robosuite v1.5+)
  - Object initialization parameters
  - Task-specific configurations

Sources: [robomimic/envs/env_robosuite.py:363-373]()

### State Restoration

The `reset_to` method reconstructs the simulator state from a saved state dictionary.

**Use Cases:**

| Use Case | Description |
|----------|-------------|
| Dataset replay | Exactly reproduce demonstrations during training |
| State-based curriculum | Train from specific challenging states |
| Evaluation consistency | Compare policies from identical initial conditions |
| Debugging | Investigate policy failures at specific states |

**Restoration Process:**
1. Load model XML if present (reconstructs scene)
2. Set episode metadata if present (initializes task parameters)
3. Restore simulator state vector (sets all physical quantities)
4. Set goal if present (configures task objectives)

Sources: [robomimic/envs/env_robosuite.py:162-212]()

## Task Information

### Success Checking

The `is_success` method determines whether task objectives are achieved.

```mermaid
graph TB
    IsSuccess["env.is_success()"]
    SuccessDict["success dictionary"]
    
    Task["task: bool<br/>overall task completion"]
    Sub1["grasp_object: bool<br/>subtask 1"]
    Sub2["place_object: bool<br/>subtask 2"]
    
    IsSuccess --> SuccessDict
    SuccessDict --> Task
    SuccessDict -.-> Sub1
    SuccessDict -.-> Sub2
```

**Method Signature:**
```python
def is_success(self) -> dict:
    """
    Returns:
        success: dictionary with at least:
            - "task" (bool): overall task success
            - optional subtask keys: additional success criteria
    """
```

**Success Dictionary:**
- Must contain a `"task"` key indicating overall success
- May contain additional keys for hierarchical task decomposition
- Used to compute success rates during evaluation rollouts
- Stored in rollout logs for analysis

Sources: [robomimic/envs/env_robosuite.py:401-411]()

### Episode Termination

The `is_done` method checks if the episode should terminate.

**Method Signature:**
```python
def is_done(self) -> bool:
    """
    Returns:
        done: whether episode is finished (not necessarily successful)
    """
```

**Done vs Success:**
- `is_done()`: Episode termination (timeout, failure, success)
- `is_success()`: Task objective achievement
- An episode can be done without success (e.g., timeout)
- Robosuite environments typically rollout to fixed horizons (always return `False`)

Sources: [robomimic/envs/env_robosuite.py:393-399]()

### Reward and Goal Handling

```mermaid
graph LR
    GetReward["env.get_reward()"]
    Reward["scalar reward"]
    
    GetGoal["env.get_goal()"]
    GoalObs["goal observation dict"]
    
    SetGoal["env.set_goal(**kwargs)"]
    
    GetReward --> Reward
    GetGoal --> GoalObs
```

**Method Signatures:**
```python
def get_reward(self) -> float:
    """Returns: current step reward"""

def get_goal(self) -> dict:
    """Returns: goal observation (not all envs support this)"""

def set_goal(self, **kwargs):
    """Set goal specification (not all envs support this)"""
```

**Goal-Conditioned Learning:**
- Goal observations represent desired end states
- Used in algorithms like HBC and IRIS (see [Hierarchical Algorithms](#5.3))
- Not all environments support explicit goal specification
- Goals can be spatial targets, object configurations, or learned embeddings

Sources: [robomimic/envs/env_robosuite.py:375-391]()

## Environment Properties

### Identifying Properties

```mermaid
graph TB
    Env["Environment Instance"]
    
    Name["name: str<br/>e.g., 'Lift'"]
    Type["type: int<br/>EnvType.ROBOSUITE_TYPE"]
    Version["version: str<br/>e.g., '1.5.0'"]
    ActionDim["action_dimension: int<br/>e.g., 7"]
    
    Env --> Name
    Env --> Type
    Env --> Version
    Env --> ActionDim
```

**Property Definitions:**

```python
@property
def name(self) -> str:
    """Environment name (e.g., 'Lift', 'NutAssemblySquare')"""

@property
def type(self) -> int:
    """Environment type constant from EnvType enum"""

@property
def version(self) -> str:
    """Simulator version string (e.g., '1.5.0' for robosuite)"""

@property
def action_dimension(self) -> int:
    """Dimensionality of action space"""
```

**Usage:**
- **name**: Identifies specific task (used in logging, checkpointing)
- **type**: Enables type-specific handling in factory methods
- **version**: Ensures simulator compatibility, handles API changes
- **action_dimension**: Validates policy output dimensions

Sources: [robomimic/envs/env_robosuite.py:413-449]()

## Serialization and Factory Methods

### Environment Metadata Serialization

The `serialize` method packages all information needed to reconstruct the environment.

```mermaid
graph TB
    Serialize["env.serialize()"]
    Metadata["environment metadata dict"]
    
    EnvName["env_name: str"]
    EnvVersion["env_version: str"]
    EnvType["type: int"]
    EnvKwargs["env_kwargs: dict<br/>initialization arguments"]
    
    Serialize --> Metadata
    Metadata --> EnvName
    Metadata --> EnvVersion
    Metadata --> EnvType
    Metadata --> EnvKwargs
```

**Method Signature:**
```python
def serialize(self) -> dict:
    """
    Returns:
        env_meta: dictionary containing:
            - env_name (str): environment name
            - env_version (str): simulator version
            - type (int): environment type constant
            - env_kwargs (dict): initialization arguments
    """
```

**Serialized Metadata Usage:**
- Stored in HDF5 datasets under `data/env_args` attribute (see [Dataset Structure](#3.2))
- Enables environment reconstruction during training without manual configuration
- Ensures consistency between data collection and policy training environments
- Used by `create_env_from_metadata` factory function (see [Environment Creation and Metadata](#4.3))

Sources: [robomimic/envs/env_robosuite.py:451-462]()

### Factory Method for Data Processing

The `create_for_data_processing` class method creates environments configured for dataset operations.

**Method Signature:**
```python
@classmethod
def create_for_data_processing(
    cls,
    env_name: str,
    camera_names: List[str],
    camera_height: int,
    camera_width: int,
    reward_shaping: bool,
    use_depth_obs: bool = False,
    **kwargs
) -> EnvBase:
    """
    Create environment for dataset processing tasks:
    - Extracting observations from states
    - Labeling dense/sparse rewards
    - Annotating episode terminations
    
    Args:
        env_name: environment to create
        camera_names: list of camera observation keys
        camera_height/width: image dimensions
        reward_shaping: use shaped vs sparse rewards
        use_depth_obs: whether to render depth
    
    Returns:
        Configured environment instance
    """
```

**Purpose:**
- Used by dataset processing scripts (e.g., `dataset_states_to_obs.py`)
- Automatically initializes `ObsUtils` with correct modality specifications
- Configures rendering for observation extraction from simulator states
- Ensures dataset observations match training configuration

Sources: [robomimic/envs/env_robosuite.py:464-545]()

## Utility Methods and Properties

### Exception Handling During Rollouts

```python
@property
def rollout_exceptions(self) -> Tuple[Type[Exception], ...]:
    """
    Returns: tuple of exception types to catch during rollouts
    
    Purpose: Prevent training crashes from unstable simulation states
    caused by poor policies during early training
    """
```

**Common Exceptions:**
- MuJoCo errors (contact constraint violations, divergent simulations)
- OpenGL errors (rendering failures)
- Environment-specific exceptions

Sources: [robomimic/envs/env_robosuite.py:547-554]()

### Base Environment Access

```python
@property
def base_env(self):
    """
    Returns: underlying simulation environment object
    
    Purpose: Access simulator-specific functionality not exposed
    by EnvBase interface (advanced use cases only)
    """
```

Sources: [robomimic/envs/env_robosuite.py:556-561]()

## Environment Lifecycle

The typical environment interaction pattern follows this sequence:

```mermaid
sequenceDiagram
    participant Script
    participant Env as EnvBase
    participant Sim as Simulator
    
    Script->>Env: __init__(env_name, **kwargs)
    Env->>Sim: create simulator
    
    Script->>Env: reset()
    Env->>Sim: initialize state
    Sim-->>Env: observations
    Env-->>Script: obs_dict
    
    loop Episode
        Script->>Env: step(action)
        Env->>Sim: apply action
        Sim->>Sim: physics step
        Sim-->>Env: obs, reward, info
        Env-->>Script: obs_dict, r, done, info
        
        alt Check Success
            Script->>Env: is_success()
            Env->>Sim: check task conditions
            Sim-->>Env: success state
            Env-->>Script: {"task": bool}
        end
    end
    
    Script->>Env: get_state()
    Env->>Sim: serialize state
    Sim-->>Env: state dict
    Env-->>Script: {"model": xml, "states": array}
```

**Lifecycle Stages:**

1. **Initialization**: Create environment with configuration parameters
2. **Reset**: Initialize or restore to specific state
3. **Interaction Loop**: Repeated `step()` calls with actions
4. **Monitoring**: Query success, reward, done status
5. **State Management**: Save/restore states for replay or curriculum
6. **Termination**: Clean up resources when done

Sources: [robomimic/envs/env_robosuite.py:47-567]()

## Integration with Training Pipeline

```mermaid
graph TB
    Dataset["HDF5 Dataset<br/>with env_args"]
    EnvMeta["Environment Metadata<br/>serialize()"]
    
    Factory["EnvUtils.create_env_from_metadata()"]
    EnvInstance["Environment Instance"]
    
    Training["Training Loop<br/>train.py"]
    Rollout["Policy Evaluation<br/>rollout.py"]
    
    Dataset --> EnvMeta
    EnvMeta --> Factory
    Factory --> EnvInstance
    
    EnvInstance --> Training
    EnvInstance --> Rollout
    
    Training -.->|validation| EnvInstance
    Rollout -.->|get_observation| EnvInstance
    Rollout -.->|step| EnvInstance
```

**Integration Points:**

| Component | Usage |
|-----------|-------|
| Dataset loading | Environment metadata deserialized from HDF5 |
| Training validation | Periodic rollouts during training |
| Policy evaluation | Success rate computation, video generation |
| Observation extraction | `create_for_data_processing()` for dataset tools |

Sources: [robomimic/envs/env_robosuite.py:451-462](), [robomimic/utils/test_utils.py:232-241]()

## Summary

The `EnvBase` abstract interface provides:

- **Standardized API**: Consistent methods across simulation backends
- **State Management**: Serialization and exact replay capabilities
- **Task Monitoring**: Success checking and reward computation
- **Observation Handling**: Multi-modal observation dictionaries
- **Rendering**: On-screen and off-screen visualization
- **Metadata**: Serialization for dataset storage and reconstruction

This abstraction enables robomimic to support multiple simulators while maintaining a single training codebase, and ensures that datasets can fully specify their associated environments for reproducible experiments.

Sources: [robomimic/envs/env_robosuite.py:1-568](), [robomimic/__init__.py:1-170]()

---

# Page: Robosuite Environment

# Robosuite Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)

</details>



## Purpose and Scope

This page documents the `EnvRobosuite` class, which provides a standardized wrapper around [robosuite](https://github.com/ARISE-Initiative/robosuite) simulation environments. The wrapper handles version compatibility across multiple robosuite releases (v0.3, v1.2, v1.4, v1.5+), processes observations into robomimic's format, manages simulator state, and provides camera utilities for visual observations.

For the abstract environment interface that `EnvRobosuite` implements, see [Environment Interface](#4.1). For environment creation from datasets and checkpoints, see [Environment Creation and Metadata](#4.3).

**Sources:** [robomimic/envs/env_robosuite.py:1-5]()

## Class Overview

The `EnvRobosuite` class wraps robosuite environments to provide a consistent interface regardless of robosuite version. It implements the `EnvBase` abstract interface and manages version-specific differences, observation processing, and additional utilities not present in the base robosuite API.

```mermaid
graph TB
    EnvBase["EnvBase<br/>(abstract interface)"]
    EnvRobosuite["EnvRobosuite<br/>robosuite wrapper"]
    RobosuiteEnv["robosuite.make()<br/>underlying environment"]
    
    EnvBase -->|"inherits"| EnvRobosuite
    EnvRobosuite -->|"self.env"| RobosuiteEnv
    
    EnvRobosuite -->|"version check"| VersionDetection["is_v15_or_higher<br/>_is_v1<br/>version properties"]
    EnvRobosuite -->|"processes"| ObsProcessing["get_observation()<br/>image flipping<br/>depth scaling"]
    EnvRobosuite -->|"manages"| StateManagement["get_state()<br/>reset_to()<br/>ep_meta"]
    EnvRobosuite -->|"provides"| CameraUtils["get_camera_intrinsic_matrix()<br/>get_camera_extrinsic_matrix()<br/>get_camera_transform_matrix()"]
```

**Diagram: EnvRobosuite Architecture**

The class maintains the underlying robosuite environment in `self.env` and provides version-aware wrappers around its functionality.

**Sources:** [robomimic/envs/env_robosuite.py:45-46](), [robomimic/envs/env_robosuite.py:79-82]()

## Version Handling

`EnvRobosuite` supports multiple robosuite versions with conditional logic to handle API differences. The version detection occurs during initialization and affects behavior throughout the class.

### Version Detection Properties

| Property | Purpose | Detection Logic |
|----------|---------|-----------------|
| `_is_v1` | Checks if robosuite v1.x | `robosuite.__version__.split(".")[0] == "1"` |
| `is_v15_or_higher` | Checks if v1.5+ | `(main_version > 1) or (main_version == 1 and sub_version >= 5)` |
| `version` | Returns full version string | `robosuite.__version__` |

```mermaid
graph LR
    Init["__init__()"]
    VersionCheck{"robosuite<br/>version?"}
    V03["v0.3 Path<br/>_is_v1=False"]
    V12["v1.2 Path<br/>_is_v1=True"]
    V14["v1.4 Path<br/>_is_v1=True"]
    V15["v1.5+ Path<br/>_is_v1=True<br/>is_v15_or_higher=True"]
    
    Init --> VersionCheck
    VersionCheck -->|"v0.3"| V03
    VersionCheck -->|"v1.2/v1.3"| V12
    VersionCheck -->|"v1.4"| V14
    VersionCheck -->|"v1.5+"| V15
    
    V03 --> KwargsV03["camera_depth kwarg<br/>gripper_visualization=False<br/>robot-state obs"]
    V12 --> KwargsV12["camera_depths kwarg<br/>camera_names list<br/>eef_vel observations"]
    V14 --> KwargsV14["edit_model_xml()<br/>method available"]
    V15 --> KwargsV15["set_ep_meta()<br/>unset_ep_meta()<br/>renderer='mujoco'"]
```

**Diagram: Version-Specific Initialization Flow**

**Sources:** [robomimic/envs/env_robosuite.py:79-82](), [robomimic/envs/env_robosuite.py:95-111](), [robomimic/envs/env_robosuite.py:436-449]()

### Version-Specific Differences

**v0.3 (Legacy):**
- Single camera support: `camera_name`, `camera_height`, `camera_width` kwargs
- Depth images via `camera_depth` kwarg (not `camera_depths`)
- Minimal proprioception: `robot-state`, `eef_pos`, `eef_quat`, `gripper_qpos`
- No episode metadata support

**v1.2/v1.3:**
- Multiple cameras: `camera_names` list, `camera_heights`, `camera_widths`
- Depth via `camera_depths=True`
- Enhanced observables: joint positions, end-effector velocities must be manually activated
- XML postprocessing via `postprocess_model_xml()` function

**v1.4:**
- Class-based XML editing: `env.edit_model_xml()` method replaces function

**v1.5+:**
- Episode metadata: `set_ep_meta()`, `unset_ep_meta()`, `get_ep_meta()` methods
- Explicit renderer selection: `renderer="mujoco"` kwarg for on-screen rendering
- Improved state management

**Sources:** [robomimic/envs/env_robosuite.py:95-111](), [robomimic/envs/env_robosuite.py:189-196](), [robomimic/envs/env_robosuite.py:269-283]()

## Initialization

The `__init__` method configures the environment with version-specific parameters and optional visual observation support.

### Constructor Signature

```python
def __init__(
    self, 
    env_name,           # str: robosuite environment name (e.g., "Lift")
    render=False,       # bool: enable on-screen rendering
    render_offscreen=False,  # bool: enable off-screen rendering
    use_image_obs=False,     # bool: render RGB observations
    use_depth_obs=False,     # bool: render depth observations
    lang=None,          # str: language description (optional)
    **kwargs,           # additional robosuite.make() kwargs
)
```

### Initialization Flow

```mermaid
graph TB
    Start["__init__() called"]
    VersionCheck["Version detection<br/>_is_v1, is_v15_or_higher"]
    KwargsUpdate["Update kwargs<br/>has_renderer<br/>has_offscreen_renderer<br/>use_camera_obs<br/>camera_depths"]
    
    GPUCheck{"v1.x and<br/>offscreen?"}
    EGLProbe["egl_probe.get_available_devices()<br/>set render_gpu_device_id"]
    
    V03Adjust{"v0.3?"}
    RenameKwargs["Rename camera_depths → camera_depth<br/>Remove gripper_visualization"]
    
    MakeEnv["robosuite.make(env_name, **kwargs)<br/>create self.env"]
    
    V1Check{"v1.x?"}
    ActivateObs["Activate joint_pos and<br/>eef_vel observables"]
    
    LangEmb["LangUtils.get_lang_emb(lang)<br/>store language embedding"]
    
    Start --> VersionCheck
    VersionCheck --> KwargsUpdate
    KwargsUpdate --> GPUCheck
    GPUCheck -->|"Yes"| EGLProbe
    GPUCheck -->|"No"| V03Adjust
    EGLProbe --> V03Adjust
    V03Adjust -->|"Yes"| RenameKwargs
    V03Adjust -->|"No"| MakeEnv
    RenameKwargs --> MakeEnv
    MakeEnv --> V1Check
    V1Check -->|"Yes"| ActivateObs
    V1Check -->|"No"| LangEmb
    ActivateObs --> LangEmb
```

**Diagram: EnvRobosuite Initialization Flow**

### GPU Device Selection (v1.x)

For off-screen rendering in v1.x, the wrapper uses `egl_probe` to detect available GPU devices and automatically selects one for rendering:

```python
import egl_probe
valid_gpu_devices = egl_probe.get_available_devices()
if len(valid_gpu_devices) > 0:
    kwargs["render_gpu_device_id"] = valid_gpu_devices[0]
```

**Sources:** [robomimic/envs/env_robosuite.py:47-118](), [robomimic/envs/env_robosuite.py:100-106]()

### Observable Activation (v1.x)

For v1.x environments, joint positions and end-effector velocity observations are explicitly activated after environment creation:

```python
for ob_name in self.env.observation_names:
    if ("joint_pos" in ob_name) or ("eef_vel" in ob_name):
        self.env.modify_observable(
            observable_name=ob_name, 
            attribute="active", 
            modifier=True
        )
```

**Sources:** [robomimic/envs/env_robosuite.py:120-124]()

## Core API Methods

### step()

Executes an action in the environment and returns processed observations.

```mermaid
graph LR
    Input["action: np.array"]
    RobosuiteStep["self.env.step(action)"]
    ProcessObs["self.get_observation(obs)"]
    AddSuccess["info['is_success'] = self.is_success()"]
    Output["obs_dict, reward, done, info"]
    
    Input --> RobosuiteStep
    RobosuiteStep --> ProcessObs
    ProcessObs --> AddSuccess
    AddSuccess --> Output
```

**Diagram: step() Method Flow**

The method wraps robosuite's `step()`, processes observations, and adds success information to the info dict.

**Sources:** [robomimic/envs/env_robosuite.py:126-142]()

### reset()

Resets the environment to initial conditions.

```python
def reset(self, unset_ep_meta=True):
    """
    Args:
        unset_ep_meta (bool): For v1.5+, whether to clear episode metadata
    
    Returns:
        observation (dict): Initial observation dictionary
    """
```

For v1.5+, `unset_ep_meta=True` calls `self.env.unset_ep_meta()` to clear any previously set episode metadata before resetting.

**Sources:** [robomimic/envs/env_robosuite.py:144-160]()

### reset_to()

Resets the environment to a specific simulator state. This is crucial for replaying demonstrations.

```mermaid
graph TB
    Input["state dict:<br/>- model (xml)<br/>- states (array)<br/>- ep_meta (json)<br/>- goal (dict)"]
    
    CheckModel{"'model' in state?"}
    ParseEpMeta["Parse ep_meta JSON"]
    SetEpMeta{"v1.5+?"}
    CallSetEpMeta["env.set_ep_meta(ep_meta)"]
    ResetEnv["reset(unset_ep_meta=False)"]
    
    VersionCheck{"robosuite<br/>version?"}
    V13["postprocess_model_xml(xml)"]
    V14Plus["env.edit_model_xml(xml)"]
    
    ResetXML["env.reset_from_xml_string(xml)"]
    SimReset["env.sim.reset()"]
    
    CheckStates{"'states' in state?"}
    SetState["env.sim.set_state_from_flattened(states)<br/>env.sim.forward()"]
    
    CheckGoal{"'goal' in state?"}
    SetGoal["self.set_goal(**goal)"]
    
    ReturnObs["return get_observation()"]
    
    Input --> CheckModel
    CheckModel -->|"Yes"| ParseEpMeta
    CheckModel -->|"No"| CheckStates
    
    ParseEpMeta --> SetEpMeta
    SetEpMeta -->|"Yes"| CallSetEpMeta
    SetEpMeta -->|"No"| ResetEnv
    CallSetEpMeta --> ResetEnv
    
    ResetEnv --> VersionCheck
    VersionCheck -->|"≤v1.3"| V13
    VersionCheck -->|"v1.4+"| V14Plus
    V13 --> ResetXML
    V14Plus --> ResetXML
    
    ResetXML --> SimReset
    SimReset --> CheckStates
    
    CheckStates -->|"Yes"| SetState
    CheckStates -->|"No"| CheckGoal
    SetState --> CheckGoal
    
    CheckGoal -->|"Yes"| SetGoal
    CheckGoal -->|"No"| ReturnObs
    SetGoal --> ReturnObs
```

**Diagram: reset_to() State Restoration Flow**

The `reset_to()` method handles three types of state components:

1. **Model XML**: Reloads the MuJoCo scene (version-specific XML processing)
2. **Simulator State**: Sets joint positions/velocities via `set_state_from_flattened()`
3. **Goal State**: Sets task-specific goal conditions (if supported)

**Sources:** [robomimic/envs/env_robosuite.py:162-212]()

### render()

Renders the environment either on-screen or to an RGB array.

```python
def render(self, mode="human", height=None, width=None, camera_name=None):
    """
    Args:
        mode (str): "human" for on-screen, "rgb_array" for off-screen
        height (int): Image height for "rgb_array" mode
        width (int): Image width for "rgb_array" mode
        camera_name (str): Camera to render from
    
    Returns:
        np.array: RGB image if mode="rgb_array", None if mode="human"
    """
```

The method:
- Infers camera name from `self._init_kwargs["camera_names"]` if not provided
- For "human" mode: sets viewer camera and calls `env.render()`
- For "rgb_array" mode: calls `env.sim.render()` and flips image vertically

**Sources:** [robomimic/envs/env_robosuite.py:214-239]()

## Observation Processing

The `get_observation()` method processes raw robosuite observations into robomimic's standardized format, handling image flipping, depth scaling, and modality organization.

### Observation Processing Pipeline

```mermaid
graph TB
    Input["Raw robosuite observations<br/>(di dict or None)"]
    
    CheckInput{"di is None?"}
    QueryObs["Query from robosuite:<br/>_get_observations() [v1]<br/>_get_observation() [v0.3]"]
    
    ProcessKeys["Iterate observation keys"]
    
    CheckRGB{"RGB modality?"}
    FlipRGB["Flip vertically: di[k][::-1]<br/>(MuJoCo convention)"]
    
    CheckDepth{"Depth modality?"}
    FlipDepth["Flip vertically: di[k][::-1]"]
    AddChannel{"shape == (H,W)?"}
    ExpandDims["Add channel: [..., None]<br/>→ (H, W, 1)"]
    ScaleDepth["get_real_depth_map()<br/>Convert normalized → real distance"]
    
    CheckObject{"'object-state'<br/>key?"}
    AddObject["ret['object'] = di['object-state']"]
    
    CheckVersion{"v1.x?"}
    AddRobotObs["Add robot-specific observations<br/>(joint_pos, eef_vel, etc.)"]
    AddMinimalProprio["Add minimal proprioception<br/>(robot-state, eef_pos, eef_quat, gripper_qpos)"]
    
    CheckLang{"Language embedding<br/>exists?"}
    AddLangEmb["ret[LANG_EMB_OBS_KEY] = _lang_emb"]
    
    Output["Processed observation dict"]
    
    Input --> CheckInput
    CheckInput -->|"Yes"| QueryObs
    CheckInput -->|"No"| ProcessKeys
    QueryObs --> ProcessKeys
    
    ProcessKeys --> CheckRGB
    CheckRGB -->|"Yes"| FlipRGB
    CheckRGB -->|"No"| CheckDepth
    FlipRGB --> CheckDepth
    
    CheckDepth -->|"Yes"| FlipDepth
    CheckDepth -->|"No"| CheckObject
    FlipDepth --> AddChannel
    AddChannel -->|"Yes"| ExpandDims
    AddChannel -->|"No"| ScaleDepth
    ExpandDims --> ScaleDepth
    ScaleDepth --> CheckObject
    
    CheckObject -->|"Yes"| AddObject
    CheckObject -->|"No"| CheckVersion
    AddObject --> CheckVersion
    
    CheckVersion -->|"Yes"| AddRobotObs
    CheckVersion -->|"No"| AddMinimalProprio
    AddRobotObs --> CheckLang
    AddMinimalProprio --> CheckLang
    
    CheckLang -->|"Yes"| AddLangEmb
    CheckLang -->|"No"| Output
    AddLangEmb --> Output
```

**Diagram: get_observation() Processing Pipeline**

### Image Processing

RGB and depth images from MuJoCo are vertically flipped (`::-1` indexing) because MuJoCo renders with the origin at the bottom-left, while most frameworks expect top-left:

```python
if ObsUtils.key_is_obs_modality(key=k, obs_modality="rgb"):
    ret[k] = di[k][::-1].copy()
```

**Sources:** [robomimic/envs/env_robosuite.py:253-255]()

### Depth Scaling

Depth images are converted from normalized values [0, 1] to real distances in meters using the camera's near and far planes:

```mermaid
graph LR
    NormalizedDepth["Normalized depth<br/>from MuJoCo [0, 1]"]
    GetParams["extent = sim.model.stat.extent<br/>far = sim.model.vis.map.zfar * extent<br/>near = sim.model.vis.map.znear * extent"]
    Scale["real_depth = near / (1 - depth * (1 - near/far))"]
    RealDepth["Real depth in meters"]
    
    NormalizedDepth --> GetParams
    GetParams --> Scale
    Scale --> RealDepth
```

**Diagram: Depth Scaling Formula**

**Sources:** [robomimic/envs/env_robosuite.py:256-263](), [robomimic/envs/env_robosuite.py:289-300]()

### Version-Specific Observation Keys

**v1.x observations:**
- Robot-specific keys prefixed with robot naming prefix (e.g., `robot0_joint_pos`)
- Excludes keys ending in `-proprio-state` (handled separately)
- Includes end-effector velocities if activated

**v0.3 observations:**
- `proprio`: Robot joint positions and velocities
- `eef_pos`: End-effector position (3D)
- `eef_quat`: End-effector orientation (quaternion)
- `gripper_qpos`: Gripper joint positions

**Sources:** [robomimic/envs/env_robosuite.py:269-283]()

## State Management

The wrapper provides methods to capture and restore complete simulator states, essential for data collection and replay.

### get_state()

Captures the current simulator state as a dictionary:

```python
def get_state(self):
    """
    Returns:
        dict with keys:
            - model (str): MuJoCo XML model
            - states (np.array): Flattened simulator state
            - ep_meta (str): JSON-encoded episode metadata [v1.5+ only]
    """
```

The returned state is compatible with `reset_to()` for exact state restoration.

**Sources:** [robomimic/envs/env_robosuite.py:363-373]()

### Episode Metadata (v1.5+)

Episode metadata stores task-specific information (object poses, goal configurations) that may vary between episodes:

```python
# Setting metadata before reset
self.env.set_ep_meta(ep_meta_dict)
self.env.reset()

# Retrieving current metadata
ep_meta = self.env.get_ep_meta()

# Clearing metadata
self.env.unset_ep_meta()
```

**Sources:** [robomimic/envs/env_robosuite.py:155-158](), [robomimic/envs/env_robosuite.py:177-184](), [robomimic/envs/env_robosuite.py:370-372]()

## Camera Utilities

The wrapper provides utilities for camera calibration and 3D projection, useful for visual servoing and spatial reasoning tasks.

### Camera Parameter Extraction

```mermaid
graph TB
    CameraName["camera_name (str)"]
    SimModel["self.env.sim.model"]
    SimData["self.env.sim.data"]
    
    Intrinsic["get_camera_intrinsic_matrix()<br/>(camera_name, height, width)"]
    Extrinsic["get_camera_extrinsic_matrix()<br/>(camera_name)"]
    Transform["get_camera_transform_matrix()<br/>(camera_name, height, width)"]
    
    FovY["Extract fovy from model"]
    FocalLength["f = 0.5 * height / tan(fovy * π / 360)"]
    KMatrix["K = [[f, 0, width/2],<br/>     [0, f, height/2],<br/>     [0, 0, 1]]"]
    
    CamPos["Extract cam_xpos from data"]
    CamRot["Extract cam_xmat from data"]
    PoseMatrix["R = make_pose(pos, rot)"]
    AxisCorrection["Apply camera axis correction<br/>[[1,0,0,0],<br/> [0,-1,0,0],<br/> [0,0,-1,0],<br/> [0,0,0,1]]"]
    
    CombineTransform["Transform = K @ inv(R)"]
    
    CameraName --> Intrinsic
    CameraName --> Extrinsic
    CameraName --> Transform
    
    Intrinsic --> FovY
    FovY --> FocalLength
    FocalLength --> KMatrix
    
    Extrinsic --> CamPos
    Extrinsic --> CamRot
    CamPos --> PoseMatrix
    CamRot --> PoseMatrix
    PoseMatrix --> AxisCorrection
    
    Transform --> KMatrix
    Transform --> AxisCorrection
    AxisCorrection --> CombineTransform
```

**Diagram: Camera Utility Methods**

### get_camera_intrinsic_matrix()

Computes the 3x3 camera intrinsic matrix K from camera parameters:

```python
def get_camera_intrinsic_matrix(self, camera_name, camera_height, camera_width):
    """
    Returns:
        K (np.array): 3x3 intrinsic matrix
            [[f,  0,  cx],
             [0,  f,  cy],
             [0,  0,  1 ]]
        where f is focal length, (cx, cy) is principal point
    """
```

The focal length is computed from field-of-view: `f = 0.5 * height / tan(fovy * π / 360)`

**Sources:** [robomimic/envs/env_robosuite.py:302-316]()

### get_camera_extrinsic_matrix()

Computes the 4x4 camera pose matrix in world frame:

```python
def get_camera_extrinsic_matrix(self, camera_name):
    """
    Returns:
        R (np.array): 4x4 extrinsic matrix (homogeneous transform)
            Includes correction for MuJoCo's camera coordinate convention
    """
```

The method applies a camera axis correction to align with standard computer vision conventions (x-right, y-down, z-forward):

```python
camera_axis_correction = np.array([
    [1.0,  0.0,  0.0, 0.0],
    [0.0, -1.0,  0.0, 0.0],
    [0.0,  0.0, -1.0, 0.0],
    [0.0,  0.0,  0.0, 1.0]
])
R = R @ camera_axis_correction
```

**Sources:** [robomimic/envs/env_robosuite.py:318-341]()

### get_camera_transform_matrix()

Combines intrinsic and extrinsic matrices to project world coordinates to pixel coordinates:

```python
def get_camera_transform_matrix(self, camera_name, camera_height, camera_width):
    """
    Returns:
        T (np.array): 4x4 projection matrix
            Projects world coordinates to pixel coordinates
            T = K @ inv(R)
    """
```

This is useful for computing pixel locations of 3D points in the scene.

**Sources:** [robomimic/envs/env_robosuite.py:343-361]()

## Additional Properties and Methods

### Environment Properties

| Property | Type | Description |
|----------|------|-------------|
| `action_dimension` | `int` | Action space dimensionality |
| `name` | `str` | Environment name (e.g., "Lift") |
| `type` | `int` | Environment type enum (`EnvType.ROBOSUITE_TYPE`) |
| `version` | `str` | Robosuite version string |
| `base_env` | `robosuite.Environment` | Underlying robosuite environment |
| `rollout_exceptions` | `tuple` | Exceptions to catch during rollouts |

**Sources:** [robomimic/envs/env_robosuite.py:413-462]()

### serialize()

Serializes environment configuration for storage in datasets:

```python
def serialize(self):
    """
    Returns:
        dict: Environment metadata with keys:
            - env_name (str): Environment name
            - env_version (str): Robosuite version
            - type (int): Environment type
            - env_kwargs (dict): Initialization kwargs
    """
```

This metadata is stored in HDF5 datasets and used to reconstruct environments during training. See [Environment Creation and Metadata](#4.3) for details on deserialization.

**Sources:** [robomimic/envs/env_robosuite.py:451-462]()

### create_for_data_processing()

Class method for creating environments specifically for dataset processing tasks (observation extraction, reward labeling):

```python
@classmethod
def create_for_data_processing(
    cls, 
    env_name, 
    camera_names,       # list: camera names for observations
    camera_height,      # int: image height
    camera_width,       # int: image width
    reward_shaping,     # bool: use shaped or sparse rewards
    render=None,
    render_offscreen=None,
    use_image_obs=None,
    use_depth_obs=None,
    **kwargs,
):
```

This method:
1. Configures camera parameters based on robosuite version
2. Initializes `ObsUtils` with appropriate modality specifications
3. Creates an `EnvRobosuite` instance with dataset processing settings

**Sources:** [robomimic/envs/env_robosuite.py:464-545]()

### is_success()

Checks task completion status:

```python
def is_success(self):
    """
    Returns:
        dict: Success criteria with at least:
            - "task" (bool): Overall task success
            - Additional task-specific keys (optional)
    """
```

**Sources:** [robomimic/envs/env_robosuite.py:401-411]()

### is_done()

For robosuite environments, this always returns `False` since robosuite environments rollout to a fixed horizon rather than terminating on task completion.

**Sources:** [robomimic/envs/env_robosuite.py:393-399]()

## Extension Points

### Language Embeddings

The constructor accepts an optional `lang` parameter for language-conditioned tasks:

```python
env = EnvRobosuite(
    env_name="Lift",
    lang="Pick up the cube and place it on the target"
)
```

The language description is converted to an embedding via `LangUtils.get_lang_emb()` and included in observations under the `LANG_EMB_OBS_KEY` key.

**Sources:** [robomimic/envs/env_robosuite.py:54](), [robomimic/envs/env_robosuite.py:117-118](), [robomimic/envs/env_robosuite.py:285-286]()

### External Environment Support

The wrapper attempts to import additional environment packages:

- **mimicgen**: MimicGen task variants ([mimicgen.github.io](https://mimicgen.github.io))
- **robocasa**: Kitchen manipulation tasks ([robocasa.ai](https://robocasa.ai))  
- **mimiclabs**: Internal task suite

These packages register additional environments with robosuite if available.

**Sources:** [robomimic/envs/env_robosuite.py:12-31]()

## Summary

The `EnvRobosuite` class provides a robust, version-aware wrapper around robosuite environments that:

- **Handles version compatibility** across robosuite v0.3, v1.2, v1.4, and v1.5+ with automatic detection and adaptation
- **Processes observations** into robomimic's format with proper image flipping, depth scaling, and modality organization
- **Manages simulator state** for exact state capture and restoration, critical for demonstration replay
- **Provides camera utilities** for intrinsic/extrinsic matrices and 3D-to-2D projection
- **Serializes metadata** for storage in datasets, enabling environment reconstruction
- **Supports extensions** including language embeddings and external environment packages

This wrapper is the primary interface between robomimic's training pipeline and robosuite simulation environments.

**Sources:** [robomimic/envs/env_robosuite.py:1-568]()

---

# Page: Environment Creation and Metadata

# Environment Creation and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/utils/file_utils.py](robomimic/utils/file_utils.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)

</details>



This document explains how environments are created from metadata stored in datasets and checkpoints, enabling reproducible training and evaluation without manual environment configuration. This system ensures that environments can be automatically reconstructed with the exact parameters used during data collection or training.

For details about the environment interface and API, see [Environment Interface](#4.1). For robosuite-specific implementation details, see [Robosuite Environment](#4.2).

## Purpose and Scope

Environment metadata serialization and factory methods enable:
- **Dataset-driven environment creation**: Automatically instantiate environments matching dataset collection parameters
- **Checkpoint-based deployment**: Restore environments from trained model checkpoints
- **Reproducible experiments**: Ensure consistent environment configurations across training and evaluation
- **Version compatibility**: Handle multiple robosuite versions and environment types

## Environment Metadata Structure

Environment metadata is stored as a dictionary containing all information needed to reconstruct an environment instance. The metadata follows a standardized structure across different environment types.

**Core Metadata Fields**

| Field | Type | Description |
|-------|------|-------------|
| `env_name` | `str` | Environment name (e.g., `"Lift"`, `"ToolHang"`) |
| `type` | `int` | Environment type identifier from `EnvType` enum |
| `env_version` | `str` | Version string (e.g., `"1.5.0"` for robosuite) |
| `env_kwargs` | `dict` | Dictionary of keyword arguments for environment constructor |

**Common `env_kwargs` Fields**

| Field | Type | Description |
|-------|------|-------------|
| `robots` | `str` or `list` | Robot model name(s) |
| `controller_configs` | `dict` | Controller configuration |
| `camera_names` | `list` | List of camera names for rendering |
| `camera_heights` | `int` | Image height in pixels |
| `camera_widths` | `int` | Image width in pixels |
| `reward_shaping` | `bool` | Whether to use dense reward shaping |
| `has_renderer` | `bool` | Enable on-screen rendering |
| `has_offscreen_renderer` | `bool` | Enable off-screen rendering |
| `use_camera_obs` | `bool` | Include camera observations |
| `camera_depths` | `bool` | Include depth observations |

Sources: [robomimic/envs/env_robosuite.py:451-462](), [robomimic/utils/file_utils.py:89-117]()

## Environment Serialization

The `EnvRobosuite` class provides a `serialize()` method that captures all information needed to recreate the environment. This method is called when creating datasets to ensure environment metadata is preserved.

```mermaid
graph TB
    EnvInstance["EnvRobosuite instance<br/>initialized with kwargs"]
    SerializeMethod["serialize() method<br/>[env_robosuite.py:451-462]"]
    MetadataDict["env_meta dict<br/>{env_name, type,<br/>env_version, env_kwargs}"]
    HDF5["HDF5 dataset<br/>data.attrs['env_args']"]
    Checkpoint["Model checkpoint<br/>ckpt_dict['env_metadata']"]
    
    EnvInstance --> SerializeMethod
    SerializeMethod --> MetadataDict
    MetadataDict --> HDF5
    MetadataDict --> Checkpoint
    
    InitKwargs["self._init_kwargs<br/>stored during __init__"]
    EnvInstance --> InitKwargs
    InitKwargs --> SerializeMethod
```

**Serialization Implementation**

The serialization process captures the initialization parameters stored during environment construction:

```
serialize() returns:
{
    "env_name": self.name,          # Environment name string
    "env_version": self.version,     # Robosuite version string
    "type": self.type,              # EnvType.ROBOSUITE_TYPE constant
    "env_kwargs": deepcopy(self._init_kwargs)  # Deep copy of init kwargs
}
```

The `_init_kwargs` dictionary is populated during `__init__` and contains all arguments needed to recreate the environment, including rendering settings, camera configurations, and controller parameters.

Sources: [robomimic/envs/env_robosuite.py:451-462](), [robomimic/envs/env_robosuite.py:115]()

## Metadata Storage in Datasets

Environment metadata is stored in HDF5 datasets as JSON-encoded strings in the dataset attributes, allowing it to be retrieved without loading demonstration data.

```mermaid
graph LR
    subgraph "HDF5 Dataset Structure"
        DataGroup["data/<br/>group"]
        DataAttrs["data.attrs<br/>['env_args']"]
        Demo0["demo_0/<br/>observations,<br/>actions, states"]
        Demo1["demo_1/<br/>..."]
        
        DataGroup --> DataAttrs
        DataGroup --> Demo0
        DataGroup --> Demo1
    end
    
    subgraph "Metadata Retrieval"
        GetMetadata["get_env_metadata_from_dataset()<br/>[file_utils.py:89-117]"]
        ParseJSON["json.loads()<br/>deserialize"]
        EnvMeta["env_meta dict"]
        SetObsProc["set_env_specific_obs_processing()<br/>configure ObsUtils"]
    end
    
    DataAttrs --> GetMetadata
    GetMetadata --> ParseJSON
    ParseJSON --> EnvMeta
    EnvMeta --> SetObsProc
```

**Metadata Retrieval Process**

The `get_env_metadata_from_dataset()` function reads environment metadata from an HDF5 file:

1. Opens HDF5 file at specified path
2. Reads `data.attrs["env_args"]` attribute containing JSON string
3. Parses JSON to reconstruct `env_meta` dictionary
4. Removes `env_lang` from `env_kwargs` if present (handled separately)
5. Optionally configures environment-specific observation processors

The function signature includes a flag to control observation processing configuration:
- `set_env_specific_obs_processors=True` (default): Configure `ObsUtils` with environment-specific rules
- This ensures proper observation modality handling before loading data or running models

Sources: [robomimic/utils/file_utils.py:89-117]()

## Environment Creation from Metadata

The `EnvUtils.create_env_from_metadata()` factory function instantiates environments from metadata dictionaries. This is the primary mechanism for creating environments during training and evaluation.

```mermaid
graph TB
    subgraph "Input Sources"
        Dataset["HDF5 Dataset<br/>env_meta from data.attrs"]
        Checkpoint["Model Checkpoint<br/>env_meta from ckpt_dict"]
    end
    
    subgraph "Factory Function"
        CreateEnv["EnvUtils.create_env_from_metadata()<br/>factory method"]
        EnvMeta["env_meta dict<br/>{env_name, type,<br/>env_version, env_kwargs}"]
        OverrideParams["override parameters:<br/>env_name, render,<br/>render_offscreen,<br/>use_image_obs, use_depth_obs"]
        TypeCheck["check env_meta['type']<br/>dispatch to correct wrapper"]
    end
    
    subgraph "Environment Types"
        EnvRobosuite["EnvRobosuite<br/>ROBOSUITE_TYPE"]
        EnvGibson["EnvGibsonMOMART<br/>IG_MOMART_TYPE (deprecated)"]
    end
    
    Dataset --> EnvMeta
    Checkpoint --> EnvMeta
    EnvMeta --> CreateEnv
    OverrideParams --> CreateEnv
    CreateEnv --> TypeCheck
    TypeCheck --> EnvRobosuite
    TypeCheck --> EnvGibson
```

**Creation Parameters**

The factory method accepts several parameters to override stored metadata:

| Parameter | Purpose |
|-----------|---------|
| `env_meta` | Base metadata dictionary from dataset/checkpoint |
| `env_name` | Override environment name if different from metadata |
| `render` | Override on-screen rendering setting |
| `render_offscreen` | Override off-screen rendering setting |
| `use_image_obs` | Force image observation rendering |
| `use_depth_obs` | Force depth observation rendering |

The factory method merges these overrides with the base `env_kwargs` from metadata, allowing flexible environment configuration while preserving core parameters.

Sources: [robomimic/utils/file_utils.py:476-483](), [robomimic/envs/env_robosuite.py:47-116]()

## Environment Creation from Checkpoints

Trained model checkpoints store both environment metadata and shape metadata, enabling complete restoration of training configurations. The `env_from_checkpoint()` function handles this process.

```mermaid
sequenceDiagram
    participant User
    participant FileUtils
    participant Checkpoint
    participant EnvUtils
    participant EnvWrapper
    participant Environment
    
    User->>FileUtils: env_from_checkpoint(ckpt_path)
    FileUtils->>Checkpoint: load_dict_from_checkpoint()
    Checkpoint-->>FileUtils: ckpt_dict
    FileUtils->>FileUtils: extract env_metadata
    FileUtils->>FileUtils: extract shape_metadata
    FileUtils->>EnvUtils: create_env_from_metadata()
    EnvUtils->>Environment: instantiate with env_kwargs
    Environment-->>EnvUtils: env instance
    EnvUtils-->>FileUtils: env instance
    FileUtils->>FileUtils: config_from_checkpoint()
    FileUtils->>EnvWrapper: wrap_env_from_config()
    EnvWrapper-->>FileUtils: wrapped env
    FileUtils-->>User: environment ready for rollout
```

**Checkpoint-Based Creation Process**

The `env_from_checkpoint()` function performs these steps:

1. **Load checkpoint dictionary**: Read model checkpoint file from disk
2. **Extract metadata**: Retrieve `env_metadata` and `shape_metadata` from checkpoint
3. **Determine rendering settings**: 
   - Enable `render_offscreen` if `shape_meta["use_images"]` is True
   - Enable `use_depth_obs` if `shape_meta["use_depths"]` is True
4. **Create base environment**: Call `EnvUtils.create_env_from_metadata()`
5. **Apply wrappers**: Load config from checkpoint and apply environment wrappers if configured

**Checkpoint Dictionary Structure**

Model checkpoints contain these relevant keys:

| Key | Content |
|-----|---------|
| `env_metadata` | Complete environment metadata dictionary |
| `shape_metadata` | Shape information including `use_images` and `use_depths` flags |
| `config` | JSON-serialized training configuration |
| `algo_name` | Algorithm name string |
| `model` | Serialized model weights |

Sources: [robomimic/utils/file_utils.py:447-489](), [robomimic/utils/file_utils.py:188-203]()

## Data Processing Environment Creation

The `EnvRobosuite.create_for_data_processing()` class method provides specialized environment creation for dataset processing tasks like extracting observations from states or computing rewards.

```mermaid
graph TB
    subgraph "Input Configuration"
        EnvName["env_name<br/>task name"]
        CameraParams["camera_names,<br/>camera_height,<br/>camera_width"]
        RewardShaping["reward_shaping<br/>dense vs sparse"]
        DepthObs["use_depth_obs<br/>bool"]
    end
    
    subgraph "Initialization Logic"
        CreateMethod["create_for_data_processing()<br/>[env_robosuite.py:464-545]"]
        BuildKwargs["construct env_kwargs<br/>based on robosuite version"]
        InitObsUtils["ObsUtils.initialize_obs_utils_with_obs_specs()<br/>register modalities"]
    end
    
    subgraph "Environment Construction"
        Constructor["EnvRobosuite.__init__()<br/>with computed kwargs"]
        EnvInstance["environment instance<br/>ready for dataset processing"]
    end
    
    EnvName --> CreateMethod
    CameraParams --> CreateMethod
    RewardShaping --> CreateMethod
    DepthObs --> CreateMethod
    
    CreateMethod --> BuildKwargs
    BuildKwargs --> InitObsUtils
    InitObsUtils --> Constructor
    Constructor --> EnvInstance
```

**Version-Specific Parameter Handling**

The class method handles differences between robosuite versions:

| Version | Camera Parameters | Depth Parameter |
|---------|------------------|-----------------|
| v0.3 | `camera_name`, `camera_height`, `camera_width` (single camera) | `camera_depth` |
| v1.x | `camera_names`, `camera_heights`, `camera_widths` (multiple cameras) | `camera_depths` |

**Observation Modality Registration**

The method automatically initializes `ObsUtils` with appropriate modality specifications:

- **Image modalities**: Registered as `rgb` modality with keys like `agentview_image`, `robot0_eye_in_hand_image`
- **Depth modalities**: Registered as `depth` modality with corresponding `_depth` suffix keys
- **Version handling**: v0.3 uses generic `"image"` and `"depth"` keys, while v1.x uses descriptive camera-based names

This ensures that subsequent observation processing correctly identifies and handles image/depth data.

Sources: [robomimic/envs/env_robosuite.py:464-545]()

## Version Compatibility

The metadata system handles multiple robosuite versions and ensures backward compatibility during environment reconstruction.

**Version Detection**

Environment instances detect robosuite version during initialization:

```
self._is_v1 = (robosuite.__version__.split(".")[0] == "1")
```

The `is_v15_or_higher` property provides fine-grained version checking:
```
main_version = int(robosuite.__version__.split(".")[0])
sub_version = int(robosuite.__version__.split(".")[1])
return (main_version > 1) or (main_version == 1 and sub_version >= 5)
```

**Version-Specific Features**

| Feature | v0.3 | v1.2-v1.4 | v1.5+ |
|---------|------|-----------|-------|
| Episode metadata | Not supported | Not supported | `set_ep_meta()`, `get_ep_meta()`, `unset_ep_meta()` |
| Model XML editing | `postprocess_model_xml()` | `postprocess_model_xml()` | `edit_model_xml()` (class method) |
| Camera observations | Single camera only | Multiple cameras | Multiple cameras |
| Observable configuration | Fixed | `modify_observable()` | `modify_observable()` |
| Default renderer | N/A | Backend-specific | `"mujoco"` renderer |

**Episode Metadata Handling**

For robosuite v1.5+, the `reset_to()` method handles episode-specific metadata:

1. Reads `ep_meta` from state dictionary (JSON string)
2. Calls `env.set_ep_meta()` before reset
3. Preserves episode metadata through `reset(unset_ep_meta=False)`
4. Serializes current episode metadata via `env.get_ep_meta()` in `get_state()`

This enables exact environment state reproduction including task-specific parameters.

Sources: [robomimic/envs/env_robosuite.py:79-82](), [robomimic/envs/env_robosuite.py:436-442](), [robomimic/envs/env_robosuite.py:162-212](), [robomimic/envs/env_robosuite.py:363-373]()

## Integration with Dataset Registry

The dataset registry in `robomimic/__init__.py` stores environment-related metadata alongside dataset URLs, particularly the evaluation rollout horizon.

**Registry Structure**

```
DATASET_REGISTRY = {
    "lift": {
        "ph": {
            "raw": {"url": "...", "horizon": 400},
            "low_dim": {"url": "...", "horizon": 400}
        }
    }
}
```

The `horizon` value indicates the appropriate rollout length for evaluation with that dataset, ensuring consistent evaluation across experiments.

**Registration Function**

The `register_dataset_link()` function accepts:
- `task`: Task name (e.g., `"lift"`, `"can"`)
- `dataset_type`: Dataset type (e.g., `"ph"`, `"mh"`, `"mg"`)
- `hdf5_type`: Observation type (e.g., `"raw"`, `"low_dim"`, `"image"`)
- `link`: Download URL or HuggingFace path
- `horizon`: Evaluation rollout horizon for this dataset

This horizon information is used during training configuration to set `config.experiment.rollout.horizon`.

Sources: [robomimic/__init__.py:35-53](), [robomimic/__init__.py:56-116]()

## Complete Environment Recreation Flow

This diagram illustrates the complete flow from dataset storage to environment instantiation during training or evaluation.

```mermaid
graph TB
    subgraph "Dataset Creation Time"
        CollectData["Data Collection<br/>environment instance<br/>during teleoperation"]
        Serialize["env.serialize()<br/>capture env_meta"]
        WriteHDF5["write to HDF5<br/>data.attrs['env_args']"]
        
        CollectData --> Serialize
        Serialize --> WriteHDF5
    end
    
    subgraph "Training Time"
        LoadDataset["load dataset<br/>for training"]
        GetMetadata["get_env_metadata_from_dataset()<br/>[file_utils.py:89-117]"]
        SetObsProc["set_env_specific_obs_processing()<br/>configure ObsUtils"]
        CreateForRollout["create_env_from_metadata()<br/>for rollout evaluation"]
        
        LoadDataset --> GetMetadata
        GetMetadata --> SetObsProc
        SetObsProc --> CreateForRollout
    end
    
    subgraph "Checkpoint Saving"
        SaveModel["save model checkpoint"]
        StoreMetadata["store env_metadata<br/>in ckpt_dict"]
        WriteCheckpoint["write checkpoint file"]
        
        SaveModel --> StoreMetadata
        StoreMetadata --> WriteCheckpoint
    end
    
    subgraph "Deployment Time"
        LoadCheckpoint["load checkpoint<br/>for evaluation"]
        EnvFromCheckpoint["env_from_checkpoint()<br/>[file_utils.py:447-489]"]
        ExtractEnvMeta["extract env_metadata<br/>from ckpt_dict"]
        CreateEnv["create_env_from_metadata()<br/>instantiate environment"]
        WrapEnv["wrap_env_from_config()<br/>apply wrappers"]
        ReadyForRollout["environment ready<br/>for policy rollout"]
        
        LoadCheckpoint --> EnvFromCheckpoint
        EnvFromCheckpoint --> ExtractEnvMeta
        ExtractEnvMeta --> CreateEnv
        CreateEnv --> WrapEnv
        WrapEnv --> ReadyForRollout
    end
    
    WriteHDF5 -.-> LoadDataset
    CreateForRollout --> SaveModel
    WriteCheckpoint -.-> LoadCheckpoint
```

**Key Guarantees**

The metadata system ensures:
1. **Exact reconstruction**: Environments created from metadata match original collection environments
2. **No manual configuration**: No need to manually specify environment parameters during training
3. **Checkpoint portability**: Trained models can be deployed on any machine with robosuite installed
4. **Version tracking**: Environment version information enables compatibility checks

Sources: [robomimic/envs/env_robosuite.py:451-462](), [robomimic/utils/file_utils.py:89-117](), [robomimic/utils/file_utils.py:447-489]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_bc_rnn.py](examples/train_bc_rnn.py)
- [robomimic/algo/algo.py](robomimic/algo/algo.py)
- [robomimic/algo/hbc.py](robomimic/algo/hbc.py)
- [robomimic/algo/iris.py](robomimic/algo/iris.py)
- [robomimic/models/obs_nets.py](robomimic/models/obs_nets.py)

</details>



This page provides a comprehensive overview of the learning algorithms implemented in the robomimic framework. These algorithms are designed for learning robot policies from demonstration data, with various approaches ranging from simple behavioral cloning to more complex hierarchical and offline reinforcement learning methods.

For information about observation processing used by these algorithms, see [Observation Processing](#2). For details about training configuration and hyperparameter tuning, see [Training](#6).

## Algorithm Overview

Robomimic implements several families of imitation learning and offline reinforcement learning algorithms:

1. **Behavior Cloning (BC)** - Supervised learning algorithms that directly mimic demonstration data
2. **Hierarchical Algorithms** - Two-level approaches with a high-level planner and low-level actor
3. **Offline RL** - Value-based methods that learn from fixed datasets without additional environment interaction

All algorithms in robomimic follow a standardized interface, making it easy to switch between approaches while keeping the training pipeline consistent.

```mermaid
classDiagram
    class "Algo" {
        +process_batch_for_training()
        +train_on_batch()
        +log_info()
        +get_action()
        +serialize()
        +deserialize()
        +set_train()
        +set_eval()
        +reset()
    }
    
    "Algo" <|-- "BC Algorithms"
    "Algo" <|-- "Hierarchical Algorithms"
    "Algo" <|-- "Offline RL Algorithms"
    
    "BC Algorithms" <|-- "BC"
    "BC Algorithms" <|-- "BC-RNN"
    
    "Hierarchical Algorithms" <|-- "HBC"
    "Hierarchical Algorithms" <|-- "IRIS"
    
    "Offline RL Algorithms" <|-- "BCQ"
    "Offline RL Algorithms" <|-- "CQL"
    "Offline RL Algorithms" <|-- "TD3-BC"
```

Sources: [examples/train_bc_rnn.py](), [robomimic/algo/hbc.py](), [robomimic/algo/iris.py]()

## Core Algorithm Interface

All algorithms in robomimic implement a common interface with these key methods:

| Method | Description |
|--------|-------------|
| `process_batch_for_training(batch)` | Processes input batch to prepare it for training |
| `train_on_batch(batch, epoch)` | Performs a training update on a batch of data |
| `log_info(info)` | Processes training info for logging |
| `get_action(obs_dict)` | Returns action for given observations (used during evaluation) |
| `serialize()` | Gets dictionary of current model parameters for saving |
| `deserialize(model_dict)` | Loads model from checkpoint |
| `set_train()` / `set_eval()` | Prepares networks for training or evaluation |
| `reset()` | Resets algorithm state for environment rollouts |

Sources: [examples/simple_train_loop.py:117-170](), [robomimic/algo/hbc.py:129-193]()

## Algorithm Training Flow

The training process follows a consistent pattern across all algorithms:

```mermaid
flowchart LR
    A["Dataset Batch"] --> B["process_batch_for_training"]
    B --> C["train_on_batch"]
    C --> D["Backpropagation"]
    D --> E["Model Update"]
    C --> F["log_info"]
    F --> G["Logged Metrics"]
```

Sources: [examples/simple_train_loop.py:117-170]()

## Behavior Cloning Algorithms

### BC (Behavior Cloning)

Basic supervised learning approach that directly learns a mapping from observations to actions by minimizing the error between predicted actions and demonstration actions.

### BC-RNN

Extension of BC that uses recurrent neural networks (LSTM/GRU) to capture temporal dependencies in the demonstration data. This allows the policy to maintain internal state and better handle partially observable environments.

#### BC-RNN Configuration Example

```
{
    "algo": {
        "optim_params": {
            "policy": {
                "learning_rate": {"initial": 1e-4, "decay_factor": 0.1, "epoch_schedule": []}
            }
        },
        "loss": {
            "l2_weight": 1.0,
            "l1_weight": 0.0,
            "cos_weight": 0.0
        },
        "actor_layer_dims": (),
        "rnn": {
            "enabled": true,
            "horizon": 10,
            "hidden_dim": 400,
            "rnn_type": "LSTM",
            "num_layers": 2
        },
        "gmm": {
            "enabled": true,
            "num_modes": 5,
            "min_std": 0.0001
        }
    }
}
```

Sources: [examples/train_bc_rnn.py:157-188]()

## Hierarchical Algorithms

Hierarchical algorithms decompose the policy into a high-level planner and a low-level actor.

```mermaid
flowchart TD
    subgraph "Hierarchical Policy"
        A["Observation"] --> B["Planner"]
        B --> C["Subgoal"]
        C --> D["Actor"]
        A --> D
        D --> E["Action"]
    end
```

### HBC (Hierarchical Behavior Cloning)

Hierarchical BC splits the policy into:
1. **Planner**: Generates subgoals (future observations) to reach
2. **Actor**: Conditioned on current observation and subgoal, produces actions to reach the subgoal

HBC operates in two modes:
- **Separate**: Planner and actor are trained independently using ground truth
- **Cascade**: Actor is trained using subgoals predicted by the planner

```mermaid
flowchart TB
    subgraph "HBC Architecture"
        obs["Observation"] --> planner["Planner Model"]
        planner --> subgoal["Subgoal (Future Observation)"]
        subgoal --> actor["Actor Model"]
        obs --> actor
        actor --> action["Action"]
    end
    
    subgraph "Planner Implementation"
        planner_in["Input"] --> encoder["VAE Encoder"]
        encoder --> latent["Latent Space"]
        latent --> decoder["Decoder"]
        decoder --> sg_out["Subgoal Output"]
    end
```

Sources: [robomimic/algo/hbc.py:38-169](), [robomimic/exps/templates/hbc.json:63-179]()

### IRIS (Implicit Reinforcement without Interaction at Scale)

IRIS enhances HBC by adding a value function to the planner component, allowing for improved subgoal selection:

1. **Value-Planner**: Combines a subgoal generator with a value function
   - Planner generates potential subgoals
   - Value function evaluates subgoals
2. **Actor**: Similar to HBC actor, takes current state and selected subgoal to produce actions

```mermaid
flowchart TD
    subgraph "IRIS Architecture"
        obs["Observation"] --> VP["Value Planner"]
        
        subgraph "Value Planner"
            P["Planner"] --> SG["Candidate Subgoals"]
            SG --> V["Value Function"]
            V --> Best["Best Subgoal Selection"]
        end
        
        VP --> subgoal["Selected Subgoal"]
        subgoal --> actor["Actor Model"]
        obs --> actor
        actor --> action["Action"]
    end
```

Sources: [robomimic/algo/iris.py:34-183](), [robomimic/exps/templates/iris.json:63-302]()

## Offline RL Algorithms

Offline RL algorithms learn from fixed datasets without additional environment interaction. These methods typically use value functions and action selection mechanisms.

### BCQ (Batch-Constrained Q-learning)

BCQ addresses the distributional shift problem in offline RL by constraining the policy to select actions close to the demonstration data.

### CQL (Conservative Q-Learning)

CQL learns conservative Q-functions by penalizing values of out-of-distribution state-action pairs.

### TD3-BC

Combines TD3 (Twin Delayed DDPG) with a BC regularization term to keep the policy close to the demonstration data.

#### TD3-BC Configuration Example

```
{
    "algo": {
        "alpha": 2.5,           // Weight for BC regularization
        "discount": 0.99,
        "target_tau": 0.005,    // Target network update rate
        "critic": {
            "ensemble": {
                "n": 2,         // Twin critics
                "weight": 1.0
            },
            "layer_dims": [256, 256]
        },
        "actor": {
            "update_freq": 2,   // Delayed policy updates
            "noise_std": 0.2,
            "noise_clip": 0.5,
            "layer_dims": [256, 256]
        }
    }
}
```

Sources: [robomimic/exps/templates/td3_bc.json:63-116]()

## Algorithm Selection Guide

Choosing the right algorithm depends on your task requirements:

| Algorithm | When to Use |
|-----------|-------------|
| BC        | Simple tasks with clear demonstrations |
| BC-RNN    | Tasks requiring memory or temporal reasoning |
| HBC       | Long-horizon tasks that benefit from planning |
| IRIS      | Complex tasks requiring both planning and value estimation |
| BCQ/CQL/TD3-BC | Tasks where demonstrations are suboptimal and policy improvement is needed |

## Algorithm Registration and Factory Pattern

Robomimic uses a factory pattern to instantiate algorithm objects. Algorithms register themselves in the framework using decorators.

```mermaid
flowchart LR
    config["Algorithm Config"] --> factory["algo_factory()"]
    factory --> BC["BC Algorithm"]
    factory --> HBC["HBC Algorithm"]
    factory --> IRIS["IRIS Algorithm"]
    factory --> TD3-BC["TD3-BC Algorithm"]
```

For example, HBC registers its factory function:

```python
@register_algo_factory_func("hbc")
def algo_config_to_class(algo_config):
    pol_cls, _ = algo_name_to_factory_func("bc")(algo_config.actor)
    plan_cls, _ = algo_name_to_factory_func("gl")(algo_config.planner)
    return HBC, dict(policy_algo_class=pol_cls, planner_algo_class=plan_cls)
```

Sources: [robomimic/algo/hbc.py:21-35](), [robomimic/algo/iris.py:16-31]()

## Hierarchical Algorithm Components

### Planner

The planner component in hierarchical algorithms generates subgoals (future observations) for the actor to reach.

#### GL (Goal Learning) Planner

Used in HBC, the GL planner can be either:
1. **AE-based**: Simple autoencoder that directly maps current observations to future observations
2. **VAE-based**: Variational autoencoder that introduces a stochastic latent space for modeling multiple possible futures

```
{
    "subgoal_horizon": 10,
    "ae": {
        "planner_layer_dims": [300, 400]
    },
    "vae": {
        "enabled": true,
        "latent_dim": 16,
        "kl_weight": 1.0,
        "encoder_layer_dims": [300, 400],
        "decoder_layer_dims": [300, 400]
    }
}
```

Sources: [robomimic/exps/templates/gl.json:76-117]()

### Actor

The actor component takes current observations and (in hierarchical algorithms) subgoals to produce actions.

In HBC/IRIS, the actor is typically a BC-RNN model that can track progress toward the provided subgoal.

### Value Function (IRIS)

In IRIS, the value function evaluates candidate subgoals and selects the most promising one based on expected return.

## Training and Evaluation

During training, algorithms process batches of demonstration data:

```python
# Process batch for training
input_batch = model.process_batch_for_training(batch)

# Forward and backward pass
info = model.train_on_batch(batch=input_batch, epoch=epoch, validate=False)

# Record loss information
step_log = model.log_info(info)
```

During evaluation/rollouts, algorithms use their `get_action` method to interact with environments:

```python
action = model.get_action(obs_dict=obs_dict, goal_dict=goal_dict)
```

In hierarchical algorithms like HBC and IRIS, the evaluation process involves:
1. Periodically generating new subgoals using the planner
2. Using the actor to produce actions conditioned on the current subgoal

Sources: [examples/simple_train_loop.py:156-165](), [robomimic/algo/hbc.py:302-318]()

---

# Page: Algorithm Framework

# Algorithm Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/algo/algo.py](robomimic/algo/algo.py)
- [robomimic/models/obs_nets.py](robomimic/models/obs_nets.py)

</details>



## Purpose and Scope

The Algorithm Framework defines the core abstraction layer for all learning algorithms in robomimic. It provides base classes that establish a common interface for training, evaluation, and deployment of policies, value functions, and hierarchical planners. This framework enables configuration-driven algorithm selection and ensures consistent integration with the training pipeline.

This page covers the base algorithm classes and their lifecycle. For specific algorithm implementations (BC, HBC, IRIS, etc.), see [Behavioral Cloning](#5.2) and [Hierarchical Algorithms](#5.3). For observation network architectures used by algorithms, see [Observation Networks](#2.4).

**Sources:** [robomimic/algo/algo.py:1-593]()

---

## Base Class Hierarchy

The algorithm framework defines a hierarchy of abstract base classes that algorithms inherit from based on their capabilities:

```mermaid
graph TB
    Algo["Algo<br/>(Base Class)"]
    PolicyAlgo["PolicyAlgo"]
    ValueAlgo["ValueAlgo"]
    PlannerAlgo["PlannerAlgo"]
    HierarchicalAlgo["HierarchicalAlgo"]
    
    Algo --> PolicyAlgo
    Algo --> ValueAlgo
    Algo --> PlannerAlgo
    Algo --> HierarchicalAlgo
    
    PolicyAlgo -.->|"get_action()"| ActionOutput["Action Tensors"]
    ValueAlgo -.->|"get_state_value()<br/>get_state_action_value()"| ValueOutput["Value Tensors"]
    PlannerAlgo -.->|"get_subgoal_predictions()<br/>sample_subgoals()"| SubgoalOutput["Subgoal Dicts"]
    HierarchicalAlgo -.->|"implements both<br/>policy + planning"| Combined["Actions + Subgoals"]
    
    Note1["Core Methods:<br/>_create_networks()<br/>_create_optimizers()<br/>train_on_batch()<br/>serialize()/deserialize()"]
    Note1 -.-> Algo
    
    style Algo fill:#f9f9f9
    style PolicyAlgo fill:#f9f9f9
    style ValueAlgo fill:#f9f9f9
    style PlannerAlgo fill:#f9f9f9
    style HierarchicalAlgo fill:#f9f9f9
```

### Algo Base Class

The `Algo` base class [robomimic/algo/algo.py:89-370]() defines the core interface that all algorithms must implement:

| Method | Purpose | Required Override |
|--------|---------|-------------------|
| `_create_networks()` | Instantiate neural networks and store in `self.nets` | Yes |
| `_create_optimizers()` | Create optimizers and LR schedulers for networks | No (default provided) |
| `train_on_batch()` | Perform training step on a batch of data | Yes |
| `process_batch_for_training()` | Filter and prepare batch before training | No |
| `postprocess_batch_for_training()` | Apply GPU-side preprocessing (normalization, etc.) | No |
| `serialize()` | Save model state to dictionary | No (default provided) |
| `deserialize()` | Load model state from dictionary | No (default provided) |
| `reset()` | Reset algorithm state for environment rollouts | No |

The base class handles common initialization tasks:
- Stores observation shapes in `self.obs_shapes`, `self.goal_shapes`, `self.subgoal_shapes` [robomimic/algo/algo.py:136-160]()
- Creates `self.nets` as a `nn.ModuleDict` to hold all networks [robomimic/algo/algo.py:130]()
- Automatically creates optimizers and learning rate schedulers [robomimic/algo/algo.py:169-196]()

**Sources:** [robomimic/algo/algo.py:89-370]()

### PolicyAlgo

`PolicyAlgo` [robomimic/algo/algo.py:372-388]() extends `Algo` for algorithms that produce actions. It requires implementing:

```python
def get_action(self, obs_dict, goal_dict=None):
    """
    Args:
        obs_dict (dict): current observation
        goal_dict (dict): optional goal
    Returns:
        action (torch.Tensor): action tensor
    """
```

This interface is used during environment rollouts and evaluation. Examples: BC, BCQ, TD3-BC.

**Sources:** [robomimic/algo/algo.py:372-388]()

### ValueAlgo

`ValueAlgo` [robomimic/algo/algo.py:390-419]() extends `Algo` for algorithms that learn value functions. It requires implementing:

```python
def get_state_value(self, obs_dict, goal_dict=None):
    """Returns state value V(s)"""

def get_state_action_value(self, obs_dict, actions, goal_dict=None):
    """Returns state-action value Q(s, a)"""
```

Algorithms can implement one or both methods depending on whether they learn V-functions, Q-functions, or both. Examples: CQL, IQL, BCQ.

**Sources:** [robomimic/algo/algo.py:390-419]()

### PlannerAlgo

`PlannerAlgo` [robomimic/algo/algo.py:422-451]() extends `Algo` for algorithms that predict subgoals for hierarchical planning:

```python
def get_subgoal_predictions(self, obs_dict, goal_dict=None):
    """Returns predicted subgoal as dict"""

def sample_subgoals(self, obs_dict, goal_dict, num_samples=1):
    """For sampling-based planners"""
```

Used by hierarchical algorithms to generate intermediate targets for low-level policies.

**Sources:** [robomimic/algo/algo.py:422-451]()

### HierarchicalAlgo

`HierarchicalAlgo` [robomimic/algo/algo.py:454-493]() combines planning and policy execution for two-level hierarchical learning. It requires implementing both `get_action()` and `get_subgoal_predictions()`, plus a `current_subgoal` property to access the active subgoal conditioning the low-level policy. Examples: HBC, IRIS.

**Sources:** [robomimic/algo/algo.py:454-493]()

---

## Algorithm Registration System

The framework uses a decorator-based registration system that allows algorithms to register themselves without modifying core training code:

```mermaid
graph LR
    subgraph "Algorithm Implementation"
        AlgoFile["algo/bc.py<br/>algo/hbc.py<br/>algo/cql.py<br/>etc."]
        FactoryFunc["algo_factory_func()"]
        Decorator["@register_algo_factory_func"]
    end
    
    subgraph "Global Registry"
        Registry["REGISTERED_ALGO_FACTORY_FUNCS<br/>OrderedDict"]
    end
    
    subgraph "Algorithm Instantiation"
        Factory["algo_factory()"]
        Config["config.algo_name"]
        Instance["Algo Instance"]
    end
    
    AlgoFile --> FactoryFunc
    FactoryFunc --> Decorator
    Decorator -->|"registers to"| Registry
    
    Config --> Factory
    Factory -->|"looks up in"| Registry
    Registry -->|"returns"| FactoryFunc
    FactoryFunc -->|"returns class + kwargs"| Factory
    Factory --> Instance
    
    style Registry fill:#f9f9f9
    style Factory fill:#f9f9f9
```

### Registration Mechanism

Each algorithm file implements a factory function decorated with `@register_algo_factory_func` [robomimic/algo/algo.py:31-41]():

```python
@register_algo_factory_func("bc")
def algo_config_to_class(algo_config):
    """Maps config to algorithm class and kwargs"""
    if algo_config.rnn.enabled:
        return BC_RNN, {}
    if algo_config.gmm.enabled:
        return BC_GMM, {}
    return BC, {}
```

The decorator adds the function to `REGISTERED_ALGO_FACTORY_FUNCS` [robomimic/algo/algo.py:28](), a global `OrderedDict` mapping algorithm names to their factory functions.

### Factory Function

The `algo_factory()` function [robomimic/algo/algo.py:54-86]() provides a unified interface for algorithm instantiation:

```python
algo_factory(algo_name, config, obs_key_shapes, ac_dim, device)
```

**Flow:**
1. Look up factory function from registry using `algo_name`
2. Call factory function with `config.algo` to get algorithm class and kwargs
3. Instantiate algorithm with standard parameters: `algo_config`, `obs_config`, `global_config`, `obs_key_shapes`, `ac_dim`, `device`
4. Return algorithm instance

This design allows new algorithms to be added by:
1. Subclassing appropriate base classes
2. Implementing a factory function
3. Decorating with `@register_algo_factory_func`

No modifications to `algo_factory()` or training scripts are needed.

**Sources:** [robomimic/algo/algo.py:28-86]()

---

## Algorithm Lifecycle

### Initialization Flow

```mermaid
graph TB
    Init["Algo.__init__()"]
    Shapes["_create_shapes()"]
    Networks["_create_networks()"]
    Optimizers["_create_optimizers()"]
    
    Init --> Shapes
    Shapes --> Networks
    Networks --> Optimizers
    
    Shapes -.->|"populates"| ObsShapes["self.obs_shapes<br/>self.goal_shapes<br/>self.subgoal_shapes"]
    Networks -.->|"populates"| Nets["self.nets<br/>(nn.ModuleDict)"]
    Optimizers -.->|"creates"| Opts["self.optimizers<br/>self.lr_schedulers"]
    
    style Init fill:#f9f9f9
    style Networks fill:#f9f9f9
```

**Initialization Steps** [robomimic/algo/algo.py:96-134]():

1. **Store configuration:** Algorithm config, observation config, global config
2. **Create shape dictionaries** [robomimic/algo/algo.py:136-160](): Parse observation modalities from config and store shapes for obs, goal, and subgoal groups
3. **Create networks** [robomimic/algo/algo.py:162-167](): Subclasses override `_create_networks()` to instantiate networks and place them in `self.nets` ModuleDict
4. **Create optimizers** [robomimic/algo/algo.py:169-196](): Automatically creates optimizers and LR schedulers for each network in `self.nets` based on `self.optim_params`

**Sources:** [robomimic/algo/algo.py:96-196]()

### Training Loop Integration

The algorithm lifecycle integrates with the training loop through several key methods:

```mermaid
sequenceDiagram
    participant TL as "Training Loop<br/>(train.py)"
    participant Algo as "Algo Instance"
    participant Batch as "Data Batch"
    
    TL->>Algo: process_batch_for_training(batch)
    Algo-->>TL: filtered_batch
    
    TL->>Algo: postprocess_batch_for_training(batch, stats)
    Note over Algo: Apply normalization,<br/>channel swaps (GPU)
    Algo-->>TL: processed_batch
    
    TL->>Algo: train_on_batch(batch, epoch)
    Note over Algo: Forward pass<br/>Compute loss<br/>Backward pass<br/>Update weights
    Algo-->>TL: info_dict
    
    TL->>Algo: on_gradient_step()
    Note over Algo: Step LR schedulers<br/>(if per-batch)
    
    TL->>Algo: on_epoch_end(epoch)
    Note over Algo: Step LR schedulers<br/>(if per-epoch)
```

#### Batch Processing Pipeline

**1. process_batch_for_training()** [robomimic/algo/algo.py:198-211]()
- Called on CPU after loading from DataLoader
- Filters batch to extract relevant keys for the algorithm
- Default implementation returns batch unchanged
- Subclasses override to select specific observation keys, action keys, etc.

**2. postprocess_batch_for_training()** [robomimic/algo/algo.py:213-256]()
- Called on GPU after batch is moved to device
- Applies observation processing via `ObsUtils.process_obs_dict()` [robomimic/algo/algo.py:248]()
  - Converts uint8 images to float [0,1]
  - Swaps channels from HWC to CHW format
  - Processes depth, scan, and other modalities
- Applies normalization statistics if provided [robomimic/algo/algo.py:250]()
- Recursively searches batch dictionary for obs keys: `"obs"`, `"next_obs"`, `"goal_obs"` [robomimic/algo/algo.py:238]()

**3. train_on_batch()** [robomimic/algo/algo.py:258-276]()
- Core training method - must be overridden by subclasses
- Receives processed batch and epoch number
- Performs forward pass, loss computation, backward pass, weight updates
- Returns `info` dict with losses and metrics for logging
- When `validate=True`, skips learning updates (for validation batches)

**Sources:** [robomimic/algo/algo.py:198-276]()

### Gradient Step and Epoch Callbacks

**on_gradient_step()** [robomimic/algo/algo.py:278-286]()
- Called after each gradient step
- Steps learning rate schedulers if `step_every_batch=True` in config
- Allows algorithms to perform per-step updates (e.g., target network updates)

**on_epoch_end()** [robomimic/algo/algo.py:308-315]()
- Called at the end of each epoch
- Steps learning rate schedulers if `step_every_batch=False` (default)
- Allows algorithms to perform epoch-level operations

**log_info()** [robomimic/algo/algo.py:288-306]()
- Processes info dict from `train_on_batch()` for logging
- Automatically logs current learning rates for all optimizers
- Subclasses can override to add algorithm-specific metrics

**Sources:** [robomimic/algo/algo.py:278-315]()

---

## Network and Optimizer Management

### Network Storage

All algorithm networks are stored in `self.nets`, a `nn.ModuleDict` [robomimic/algo/algo.py:130](). This provides:
- Automatic parameter registration for PyTorch optimizers
- Unified serialization/deserialization
- Easy train/eval mode switching via `set_train()` and `set_eval()` [robomimic/algo/algo.py:317-327]()

Example network structure:
```
self.nets = nn.ModuleDict({
    "policy": MIMO_MLP(...),           # Main policy network
    "encoder": ObservationEncoder(...), # Observation encoder
    "critic": MIMO_MLP(...),           # Critic network (if applicable)
})
```

**Sources:** [robomimic/algo/algo.py:130-135]()

### Automatic Optimizer Creation

The base class automatically creates optimizers and LR schedulers [robomimic/algo/algo.py:169-196]():

```mermaid
graph TB
    OptimParams["self.optim_params<br/>(from config.algo.optim_params)"]
    Networks["self.nets<br/>(nn.ModuleDict)"]
    
    OptimParams --> Loop["For each key in<br/>optim_params"]
    Networks --> Loop
    
    Loop --> Check{"key in<br/>self.nets?"}
    Check -->|"No"| Skip["Skip<br/>(unused config)"]
    Check -->|"Yes"| CreateOpt["Create optimizer<br/>from config"]
    
    CreateOpt --> CreateSched["Create LR scheduler<br/>from config"]
    CreateSched --> Store["Store in:<br/>self.optimizers[key]<br/>self.lr_schedulers[key]"]
    
    Store --> Schedulers["self.step_lr_schedulers_every_batch[key]"]
    
    style Loop fill:#f9f9f9
    style Store fill:#f9f9f9
```

**Configuration Structure:**
```python
config.algo.optim_params = {
    "policy": {
        "optimizer_type": "adam",
        "learning_rate": {
            "initial": 1e-4,
            "decay_factor": 0.1,
            "epoch_schedule": [50],
            "step_every_batch": False,  # Step per-epoch (default)
        },
    },
    "critic": {
        "learning_rate": {
            "step_every_batch": True,  # Step per-batch
        },
    },
}
```

**Optimizer Creation:**
- Uses `TorchUtils.optimizer_from_optim_params()` to instantiate optimizers
- Uses `TorchUtils.lr_scheduler_from_optim_params()` to create schedulers
- Supports ModuleLists: creates separate optimizer for each element [robomimic/algo/algo.py:183-191]()
- Only creates optimizers for networks that exist in `self.nets` [robomimic/algo/algo.py:181]()

**Sources:** [robomimic/algo/algo.py:169-196]()

### Serialization and Checkpointing

**serialize()** [robomimic/algo/algo.py:329-337]()
Returns a dictionary containing:
- `nets`: State dict of all networks
- `optimizers`: State dicts of all optimizers
- `lr_schedulers`: State dicts of all LR schedulers

**deserialize()** [robomimic/algo/algo.py:339-356]()
Loads model from checkpoint:
- Always loads network weights
- Optionally loads optimizer and scheduler state (when `load_optimizers=True`)
- Handles backward compatibility with old checkpoint formats [robomimic/algo/algo.py:348-352]()

**Sources:** [robomimic/algo/algo.py:329-356]()

---

## RolloutPolicy Wrapper

The `RolloutPolicy` class [robomimic/algo/algo.py:496-593]() wraps any algorithm for deployment in environment rollouts:

```mermaid
graph LR
    subgraph "Environment"
        RawObs["Raw Observation<br/>(np.array dict)"]
        Env["Environment<br/>step()"]
    end
    
    subgraph "RolloutPolicy"
        Prepare["_prepare_observation()"]
        Normalize["Apply obs normalization"]
        Process["Process visual obs<br/>(uint8→float, HWC→CHW)"]
        Policy["self.policy.get_action()"]
        Denormalize["Unnormalize actions"]
        Convert["Convert rotation formats"]
    end
    
    subgraph "Algorithm"
        GetAction["Algo.get_action()"]
    end
    
    RawObs --> Prepare
    Prepare --> Normalize
    Normalize --> Process
    Process --> Policy
    Policy --> GetAction
    GetAction --> Denormalize
    Denormalize --> Convert
    Convert --> Action["Action<br/>(np.array)"]
    Action --> Env
    
    style RolloutPolicy fill:#f9f9f9
    style Prepare fill:#f9f9f9
```

### Key Responsibilities

**Observation Preprocessing** [robomimic/algo/algo.py:521-550]():
1. Convert numpy arrays to torch tensors
2. Add batch dimension (if not already batched)
3. Move to appropriate device (CPU/GPU)
4. Convert to float dtype
5. Apply observation normalization statistics
6. Process visual observations (channel swap, type conversion)

**Action Postprocessing** [robomimic/algo/algo.py:556-592]():
1. Convert action tensor to numpy array
2. Unnormalize actions using stored statistics
3. Convert rotation representations (e.g., 6D rotation to axis-angle or Euler)
4. Handle heterogeneous action spaces via `action_config`

### Usage Pattern

```python
# Create rollout policy from trained algorithm
rollout_policy = RolloutPolicy(
    policy=trained_algo,
    obs_normalization_stats=obs_stats,
    action_normalization_stats=action_stats,
)

# Prepare for episode
rollout_policy.start_episode()

# Get actions during rollout
for step in range(max_steps):
    action = rollout_policy(observation, goal=goal_obs)
    next_obs, reward, done, info = env.step(action)
```

The wrapper ensures consistent preprocessing between training and deployment, handling:
- Normalization/unnormalization
- Device management
- Visual observation processing
- Rotation format conversions
- Batch dimension handling

**Sources:** [robomimic/algo/algo.py:496-593]()

---

## Summary

The Algorithm Framework provides a flexible, extensible foundation for implementing learning algorithms in robomimic:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Base Classes | Define abstract interfaces for policies, values, planners | [robomimic/algo/algo.py:89-493]() |
| Registration System | Enable configuration-driven algorithm selection | [robomimic/algo/algo.py:28-86]() |
| Lifecycle Methods | Integrate with training loop for batch processing | [robomimic/algo/algo.py:198-315]() |
| Network Management | Automatic optimizer/scheduler creation, serialization | [robomimic/algo/algo.py:130-196,329-356]() |
| RolloutPolicy | Wrap algorithms for deployment with preprocessing | [robomimic/algo/algo.py:496-593]() |

This design allows adding new algorithms by subclassing base classes and registering via decorator, without modifying core training infrastructure. The training pipeline interacts with all algorithms through a uniform interface defined by the base classes.

**Sources:** [robomimic/algo/algo.py:1-593]()

---

# Page: Behavioral Cloning

# Behavioral Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_bc_rnn.py](examples/train_bc_rnn.py)
- [robomimic/algo/algo.py](robomimic/algo/algo.py)
- [robomimic/algo/hbc.py](robomimic/algo/hbc.py)
- [robomimic/algo/iris.py](robomimic/algo/iris.py)
- [robomimic/models/obs_nets.py](robomimic/models/obs_nets.py)

</details>



Behavioral Cloning (BC) treats policy learning as supervised regression from observations to actions. This page documents the BC implementation in robomimic, focusing on standard BC and BC-RNN variants with GMM action distributions.

## Overview

BC minimizes the discrepancy between predicted actions and demonstration actions using supervised learning. The implementation in [robomimic/algo/bc.py]() provides the base `BC` class and specialized variants that extend it.

**BC Algorithm Class Hierarchy**

```mermaid
graph TB
    PolicyAlgo[PolicyAlgo] --> BC[BC]
    BC --> BC_Gaussian[BC_Gaussian]
    BC_Gaussian --> BC_GMM[BC_GMM]
    BC --> BC_RNN[BC_RNN]
    BC_RNN --> BC_RNN_GMM[BC_RNN_GMM]
    BC --> BC_VAE[BC_VAE]
    BC --> BC_Transformer[BC_Transformer]
    BC_Transformer --> BC_Transformer_GMM[BC_Transformer_GMM]
    
    style BC fill:#f9f9f9
    style BC_RNN fill:#f9f9f9
    style BC_GMM fill:#f9f9f9
    style BC_RNN_GMM fill:#f9f9f9
```

The `algo_config_to_class` factory function at [robomimic/algo/bc.py:23-75]() selects the appropriate BC subclass based on configuration settings (`algo.rnn.enabled`, `algo.gmm.enabled`, `algo.vae.enabled`, `algo.transformer.enabled`).

Sources: [robomimic/algo/bc.py:1-77](), [robomimic/algo/algo.py:372-388]()

## Base BC Algorithm

The `BC` class at [robomimic/algo/bc.py:78-250]() implements deterministic policy learning. Key methods:

**BC Network Architecture**

```mermaid
graph LR
    obs_dict["obs_dict"] --> ObservationEncoder[ObservationEncoder]
    ObservationEncoder --> features["features"]
    features --> MIMO_MLP[MIMO_MLP]
    MIMO_MLP --> actions["actions"]
    
    actions --> l2_loss["L2 loss"]
    actions --> l1_loss["L1 loss"]
    actions --> cos_loss["cosine loss"]
    demo_actions["demo actions"] --> l2_loss
    demo_actions --> l1_loss
    demo_actions --> cos_loss
    
    l2_loss --> weighted_sum["weighted sum"]
    l1_loss --> weighted_sum
    cos_loss --> weighted_sum
```

| Method | Purpose |
|--------|---------|
| `_create_networks()` | Creates `self.nets["policy"]` using `MIMO_MLP` or `RNN_MIMO_MLP` |
| `process_batch_for_training()` | Extracts `obs`, `actions` from batch |
| `_forward_training()` | Runs forward pass, returns predictions |
| `_compute_losses()` | Computes weighted combination of L2, L1, cosine losses |
| `train_on_batch()` | Orchestrates forward pass, loss computation, backward pass |
| `get_action()` | Inference method for rollouts |

The policy network is either `MIMO_MLP` (feed-forward) or `RNN_MIMO_MLP` (recurrent), both from [robomimic/models/obs_nets.py](). The network outputs deterministic actions that are compared against demonstration actions using loss functions weighted by `algo.loss.l2_weight`, `algo.loss.l1_weight`, and `algo.loss.cos_weight`.

Sources: [robomimic/algo/bc.py:78-250](), [robomimic/models/obs_nets.py:541-675]()

## GMM Policies

`BC_GMM` at [robomimic/algo/bc.py:346-370]() extends `BC_Gaussian` to output Gaussian Mixture Models, enabling multimodal action distributions.

**GMM Policy Architecture**

```mermaid
graph TB
    obs["observation"] --> encoder[ObservationEncoder]
    encoder --> mlp_out["MLP output"]
    
    mlp_out --> means_net["means network<br/>out: K * action_dim"]
    mlp_out --> scales_net["scales network<br/>out: K * action_dim"]
    mlp_out --> logits_net["logits network<br/>out: K modes"]
    
    means_net --> dist[GaussianMixture]
    scales_net --> dist
    logits_net --> dist
    
    dist --> sample["sampled action"]
    dist --> log_prob["log probability"]
```

The GMM network creates:
- **Mixture components**: `algo.gmm.num_modes` Gaussian distributions
- **Component parameters**: Each has mean and scale (std dev) for each action dimension
- **Mixture weights**: Logits converted to probabilities via softmax

At [robomimic/algo/bc.py:348-351](), `_create_networks()` instantiates:
```python
self.nets["policy"] = GaussianMixtureActorNetwork(...)
```

Training uses negative log-likelihood loss. At test time, `algo.gmm.low_noise_eval=True` samples from the mode with highest mixture weight to reduce stochasticity.

| Config Parameter | Type | Description |
|-----------------|------|-------------|
| `algo.gmm.enabled` | bool | Enable GMM policy |
| `algo.gmm.num_modes` | int | Number of mixture components (K) |
| `algo.gmm.min_std` | float | Minimum standard deviation (prevents collapse) |
| `algo.gmm.std_activation` | str | Activation for std output ("softplus", "exp") |
| `algo.gmm.low_noise_eval` | bool | Use deterministic mode selection at test time |

Sources: [robomimic/algo/bc.py:346-370](), [robomimic/algo/bc.py:253-343]()

## RNN Policies

`BC_RNN` at [robomimic/algo/bc.py:482-575]() processes observation sequences using recurrent networks (LSTM or GRU).

**BC_RNN Network Structure**

```mermaid
graph TB
    subgraph "Sequence Processing"
        obs_seq["obs sequence<br/>[B, T, ...]"] --> ObservationGroupEncoder[ObservationGroupEncoder]
        ObservationGroupEncoder --> encoded_seq["encoded features<br/>[B, T, D]"]
        encoded_seq --> RNN_Base[RNN_Base<br/>LSTM or GRU]
        RNN_Base --> rnn_out["RNN output<br/>[B, T, hidden_dim]"]
        rnn_out --> MLP[MLP layers]
        MLP --> action_seq["action predictions<br/>[B, T, action_dim]"]
    end
    
    subgraph "Hidden State Management"
        RNN_Base --> h_t["hidden state h_t"]
        h_t --> next_step["next timestep"]
        next_step --> RNN_Base
    end
```

Key components:
- **Encoder**: `ObservationGroupEncoder` processes each timestep's observations
- **RNN**: `RNN_Base` from [robomimic/models/base_nets.py]() maintains hidden state
- **Per-step output**: Actions predicted at each timestep (or only final timestep if `per_step=False`)

The network is `RNN_MIMO_MLP` from [robomimic/models/obs_nets.py:677-908](), which wraps:
```
[ObservationGroupEncoder → RNN_Base → MLP → action output]
```

| Config Parameter | Type | Description |
|-----------------|------|-------------|
| `algo.rnn.enabled` | bool | Enable RNN policy |
| `algo.rnn.horizon` | int | Unroll length (should match `train.seq_length`) |
| `algo.rnn.hidden_dim` | int | RNN hidden state dimension |
| `algo.rnn.rnn_type` | str | "LSTM" or "GRU" |
| `algo.rnn.num_layers` | int | Number of stacked RNN layers |
| `algo.rnn.open_loop` | bool | If True, use single observation + hidden state |
| `algo.rnn.kwargs.bidirectional` | bool | Bidirectional RNN (typically False for policies) |

### BC_RNN_GMM

`BC_RNN_GMM` at [robomimic/algo/bc.py:578-673]() combines RNN sequence processing with GMM action distributions. It extends `BC_RNN` and replaces the deterministic action head with a `GaussianMixtureActorNetwork`.

**Forward Pass Flow**:
```mermaid
sequenceDiagram
    participant Batch
    participant BC_RNN_GMM
    participant RNN_MIMO_MLP
    participant GaussianMixtureActorNetwork
    participant Loss
    
    Batch->>BC_RNN_GMM: obs sequence [B,T,...]
    BC_RNN_GMM->>RNN_MIMO_MLP: forward(obs, rnn_state)
    RNN_MIMO_MLP->>RNN_MIMO_MLP: encode obs
    RNN_MIMO_MLP->>RNN_MIMO_MLP: RNN processing
    RNN_MIMO_MLP->>GaussianMixtureActorNetwork: RNN features
    GaussianMixtureActorNetwork->>GaussianMixtureActorNetwork: compute means, scales, logits
    GaussianMixtureActorNetwork->>Loss: GMM distribution
    Batch->>Loss: demo actions
    Loss->>BC_RNN_GMM: NLL loss
```

At rollout time, `reset()` initializes the RNN hidden state, and `get_action()` maintains state across timesteps using `_forward_step_unroll()`.

Sources: [robomimic/algo/bc.py:482-673](), [robomimic/models/obs_nets.py:677-908]()

## Training Lifecycle

**Training Loop Integration**

```mermaid
graph TB
    subgraph "train.py orchestration"
        data_loader[DataLoader] --> batch["batch dict"]
        batch --> process[BC.process_batch_for_training]
        process --> to_device["TensorUtils.to_device"]
        to_device --> postprocess[BC.postprocess_batch_for_training]
        postprocess --> train_batch[BC.train_on_batch]
    end
    
    subgraph "BC.train_on_batch"
        train_batch --> forward[BC._forward_training]
        forward --> losses[BC._compute_losses]
        losses --> backward[BC._train_step]
        backward --> info["training info dict"]
    end
    
    subgraph "After Gradient Step"
        backward --> grad_step[BC.on_gradient_step]
        grad_step --> lr_sched["LR scheduler step<br/>if step_every_batch=True"]
    end
```

Methods called per training iteration:

1. **`process_batch_for_training(batch)`** [robomimic/algo/bc.py:118-146](): Extracts relevant keys
   - Returns `{"obs": obs_dict, "actions": action_tensor}`
   - For RNN: ensures sequence length matches config

2. **`postprocess_batch_for_training(batch, obs_normalization_stats)`** [robomimic/algo/algo.py:213-256](): On-device processing
   - Calls `ObsUtils.process_obs_dict()` for channel swaps, uint8→float conversion
   - Applies observation normalization if `train.hdf5_normalize_obs=True`

3. **`train_on_batch(batch, epoch, validate=False)`** [robomimic/algo/bc.py:148-212](): Main training logic
   - Calls `_forward_training()` for predictions
   - Calls `_compute_losses()` for loss computation
   - Calls `_train_step()` for backpropagation (if not validating)
   - Returns info dict with predictions, actions, losses

4. **`on_gradient_step()`** [robomimic/algo/algo.py:278-286](): Post-update hook
   - Steps LR scheduler if `optim_params.policy.learning_rate.step_every_batch=True`

Sources: [robomimic/algo/bc.py:118-212](), [robomimic/algo/algo.py:213-286]()

## Configuration

BC configuration is created via `config_factory(algo_name="bc")` from [robomimic/config/__init__.py](), which returns a `BCConfig` instance.

### Core Algorithm Config

| Parameter Path | Type | Default | Description |
|---------------|------|---------|-------------|
| `algo.actor_layer_dims` | tuple[int] | `(1024, 1024)` | MLP hidden layer sizes after encoder/RNN |
| `algo.loss.l2_weight` | float | `1.0` | L2 (MSE) loss weight |
| `algo.loss.l1_weight` | float | `0.0` | L1 (MAE) loss weight |
| `algo.loss.cos_weight` | float | `0.0` | Cosine directional loss weight |

### GMM Configuration

| Parameter Path | Type | Default | Description |
|---------------|------|---------|-------------|
| `algo.gmm.enabled` | bool | `False` | Use GMM action distribution |
| `algo.gmm.num_modes` | int | `5` | Number of mixture components |
| `algo.gmm.min_std` | float | `0.0001` | Minimum std dev (numerical stability) |
| `algo.gmm.std_activation` | str | `"softplus"` | Activation for std output |
| `algo.gmm.low_noise_eval` | bool | `True` | Use highest-weight mode at test time |

### RNN Configuration

| Parameter Path | Type | Default | Description |
|---------------|------|---------|-------------|
| `algo.rnn.enabled` | bool | `False` | Use RNN architecture |
| `algo.rnn.horizon` | int | `10` | Sequence unroll length (match `train.seq_length`) |
| `algo.rnn.hidden_dim` | int | `400` | RNN hidden state dimension |
| `algo.rnn.rnn_type` | str | `"LSTM"` | RNN cell type: "LSTM" or "GRU" |
| `algo.rnn.num_layers` | int | `2` | Number of stacked RNN layers |
| `algo.rnn.open_loop` | bool | `False` | Use single obs + hidden state (not full sequence) |
| `algo.rnn.kwargs.bidirectional` | bool | `False` | Bidirectional RNN (not typical for policies) |

### Optimization Configuration

| Parameter Path | Type | Default | Description |
|---------------|------|---------|-------------|
| `algo.optim_params.policy.learning_rate.initial` | float | `1e-4` | Initial learning rate |
| `algo.optim_params.policy.learning_rate.decay_factor` | float | `0.1` | Multiply LR by this on schedule |
| `algo.optim_params.policy.learning_rate.epoch_schedule` | list[int] | `[]` | Epochs to decay LR |
| `algo.optim_params.policy.learning_rate.step_every_batch` | bool | `False` | Step scheduler every batch vs every epoch |
| `algo.optim_params.policy.regularization.L2` | float | `0.0` | L2 weight regularization |

### Example: BC-RNN with GMM

Configuration from [examples/train_bc_rnn.py:157-188]():

```python
config.algo.actor_layer_dims = ()  # No MLP after RNN

# GMM policy
config.algo.gmm.enabled = True
config.algo.gmm.num_modes = 5
config.algo.gmm.min_std = 0.0001
config.algo.gmm.std_activation = "softplus"
config.algo.gmm.low_noise_eval = True

# RNN policy
config.algo.rnn.enabled = True
config.algo.rnn.horizon = 10        # Must match train.seq_length
config.algo.rnn.hidden_dim = 400
config.algo.rnn.rnn_type = "LSTM"
config.algo.rnn.num_layers = 2
config.algo.rnn.open_loop = False
config.algo.rnn.kwargs.bidirectional = False

# Loss weights
config.algo.loss.l2_weight = 1.0
config.algo.loss.l1_weight = 0.0
config.algo.loss.cos_weight = 0.0

# Optimization
config.algo.optim_params.policy.learning_rate.initial = 1e-4
config.algo.optim_params.policy.learning_rate.decay_factor = 0.1
config.algo.optim_params.policy.learning_rate.epoch_schedule = []
```

When both `algo.rnn.enabled=True` and `algo.gmm.enabled=True`, the factory function returns `BC_RNN_GMM`.

Sources: [examples/train_bc_rnn.py:157-188](), [robomimic/algo/bc.py:23-75]()

## Usage Example

Here's how to configure and train a BC-RNN model:

```mermaid
flowchart LR
    A["Create Config"] --> B["Initialize Observation Utils"]
    B --> C["Create Dataset"]
    C --> D["Initialize BC Model"]
    D --> E["Train Loop"]
    E --> F["Evaluate Policy"]
```

Example steps:
1. Create a BC configuration
2. Load demonstration data
3. Initialize BC model
4. Run training loop
5. Evaluate the trained policy

Sources: [examples/train_bc_rnn.py:342-462](), [examples/notebooks/run_policy.ipynb:85-88]()

## BC in the Robomimic Framework

BC serves as both a standalone algorithm and a component in hierarchical approaches like HBC and IRIS:

```mermaid
flowchart TD
    subgraph Algorithms["Robomimic Algorithms"]
        A["Behavioral Cloning (BC)"] --- A1["BC-RNN"]
        A --- A2["BC-GMM"]
        A --- A3["BC-VAE"]
        
        B["Hierarchical BC (HBC)"] --> B1["Planner"]
        B --> B2["Actor (BC)"]
        
        C["IRIS"] --> C1["Value Planner"]
        C --> C2["Actor (BC)"]
        
        D["Offline RL"] --- D1["BCQ"]
        D --- D2["CQL"]
        D --- D3["TD3-BC"]
    end
    
    subgraph System["Robomimic System"]
        E["Datasets"] --> E1["SequenceDataset"]
        F["Environments"] --> F1["EnvBase"]
        G["Models"] --> G1["Observation Encoder"]
        G --> G2["Policy Networks"]
    end
    
    A --> System
    B --> System
    C --> System
```

Sources: [robomimic/algo/hbc.py:1-345](), [robomimic/algo/iris.py:1-184]()

## BC Model Components

The BC model is composed of several key components:

### Observation Encoder
Processes different modalities (low-dimensional state, images, depth) and encodes them into feature vectors.

### Policy Network
Maps encoded observations to actions, either deterministically or as distributions.

### Training Components
Includes loss functions, optimizers, and backpropagation logic.

```mermaid
flowchart TB
    subgraph ObsProcessing["Observation Processing"]
        A1["Low-Dim Obs"] --> B1["MLP Encoder"]
        A2["RGB Images"] --> B2["CNN Encoder"]
        A3["Depth Maps"] --> B3["CNN Encoder"]
    end
    
    subgraph PolicyNetwork["Policy Network"]
        B1 --> C1["Feature Vector"]
        B2 --> C1
        B3 --> C1
        C1 --> D1["MLP/RNN Layers"]
        
        subgraph OutputHead["Output Head"]
            D1 --> E1["Deterministic Actions"]
            D1 --> E2["Gaussian Parameters"]
            D1 --> E3["GMM Parameters"]
            D1 --> E4["VAE Encoder/Decoder"]
        end
    end
    
    subgraph Loss["Loss Computation"]
        E1 --> F1["MSE Loss"]
        E1 --> F2["L1 Loss"]
        E1 --> F3["Cosine Loss"]
        E2 --> F4["Negative Log-Likelihood"]
        E3 --> F4
        E4 --> F5["Reconstruction Loss"]
        E4 --> F6["KL Divergence"]
    end
```

Sources: [robomimic/algo/bc.py:82-94](), [examples/train_bc_rnn.py:113-146]()

This implementation provides a flexible foundation for behavior cloning that can be adapted to various observation types, action distributions, and sequential modeling approaches.

---

# Page: Hierarchical Algorithms

# Hierarchical Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_bc_rnn.py](examples/train_bc_rnn.py)
- [robomimic/algo/hbc.py](robomimic/algo/hbc.py)
- [robomimic/algo/iris.py](robomimic/algo/iris.py)

</details>



## Purpose and Scope

This document describes the hierarchical algorithm implementations in robomimic, specifically **HBC (Hierarchical Behavioral Cloning)** and **IRIS**. These algorithms decompose the imitation learning problem into a two-level structure: a high-level planner that predicts subgoals (future observations), and a low-level actor policy that is conditioned on these subgoals to produce actions.

For information about the base algorithm framework and registration system, see [Algorithm Framework](#5.1). For simpler non-hierarchical behavioral cloning approaches, see [Behavioral Cloning](#5.2).

---

## Overview of Hierarchical Architecture

Hierarchical algorithms in robomimic follow a **planner-actor decomposition** where:

1. **Planner (High-Level)**: Predicts subgoals at a lower frequency, represented as future observations
2. **Actor (Low-Level)**: Goal-conditioned policy that outputs actions to reach the current subgoal

This decomposition is based on the Generalization Through Imitation (GTI) paper and aims to improve generalization by learning temporally abstract representations.

```mermaid
graph TB
    subgraph "HierarchicalAlgo Base Class"
        HA[HierarchicalAlgo]
        PA[PolicyAlgo]
        PLA[PlannerAlgo]
        PA -.->|inherits| HA
        PLA -.->|inherits| HA
    end
    
    subgraph "HBC Implementation"
        HBC[HBC Class]
        HBC_Planner["planner: GL_VAE<br/>(Goal Learning)"]
        HBC_Actor["actor: BC/BC_RNN<br/>(Goal-Conditioned)"]
        HBC --> HBC_Planner
        HBC --> HBC_Actor
    end
    
    subgraph "IRIS Implementation"
        IRIS[IRIS Class]
        IRIS_VP["planner: ValuePlanner"]
        IRIS_Actor["actor: BC/BC_RNN<br/>(Goal-Conditioned)"]
        VP_Plan["planner: GL_VAE"]
        VP_Value["value: BCQ<br/>(Q-function)"]
        IRIS --> IRIS_VP
        IRIS --> IRIS_Actor
        IRIS_VP --> VP_Plan
        IRIS_VP --> VP_Value
    end
    
    HA -.->|subclassed by| HBC
    HBC -.->|extended by| IRIS
    
    subgraph "Rollout Behavior"
        Obs["obs_dict"]
        Subgoal["current_subgoal<br/>(updated every<br/>subgoal_update_interval)"]
        Action["action"]
        Obs --> HBC_Planner
        HBC_Planner --> Subgoal
        Obs --> HBC_Actor
        Subgoal --> HBC_Actor
        HBC_Actor --> Action
    end
```

**Diagram: Hierarchical Algorithm Class Structure and Rollout Flow**

The diagram shows how `HBC` inherits from `HierarchicalAlgo` (which itself inherits from both `PolicyAlgo` and `PlannerAlgo`), and how `IRIS` extends `HBC` with a value function component.

**Sources:** [robomimic/algo/hbc.py:1-345](), [robomimic/algo/iris.py:1-184]()

---

## HBC (Hierarchical Behavioral Cloning)

### Core Architecture

The `HBC` class implements hierarchical behavioral cloning where a planner generates subgoals and an actor attempts to reach them. The implementation is in [robomimic/algo/hbc.py:38-345]().

| Component | Type | Purpose |
|-----------|------|---------|
| `planner` | GL or GL_VAE | Predicts future observations as subgoals |
| `actor` | BC or BC_RNN | Goal-conditioned policy that outputs actions |
| `_current_subgoal` | dict | Cached subgoal observation dictionary |
| `_subgoal_step_count` | int | Counter for subgoal update scheduling |
| `_subgoal_update_interval` | int | Timesteps between subgoal updates |

### Initialization

The HBC constructor [robomimic/algo/hbc.py:42-128]() performs several key setup steps:

1. **Planner Instantiation**: Creates a goal learning model (typically `GL_VAE`) that predicts subgoals
2. **Actor Goal Shape Computation**: Determines the goal observation shapes from planner's `subgoal_shapes`
3. **Latent Subgoal Support**: Optionally uses VAE latent space as subgoal representation
4. **Actor Configuration**: Modifies the actor's observation config to include goal observations matching the planner's output

```mermaid
graph LR
    subgraph "HBC Initialization Flow"
        Config["algo_config<br/>obs_config"]
        PlannerInit["planner = planner_algo_class()"]
        SubgoalShapes["actor_goal_shapes =<br/>planner.subgoal_shapes"]
        LatentCheck{"latent_subgoal<br/>.enabled?"}
        LatentShapes["actor_goal_shapes =<br/>latent_subgoal: (latent_dim,)"]
        ActorObsConfig["Modify actor obs_config<br/>to include goal modalities"]
        ActorInit["actor = policy_algo_class()"]
        
        Config --> PlannerInit
        PlannerInit --> SubgoalShapes
        SubgoalShapes --> LatentCheck
        LatentCheck -->|Yes| LatentShapes
        LatentCheck -->|No| ActorObsConfig
        LatentShapes --> ActorObsConfig
        ActorObsConfig --> ActorInit
    end
```

**Diagram: HBC Initialization Process**

**Sources:** [robomimic/algo/hbc.py:89-128]()

### Training Process

HBC supports two training modes configured via `algo_config.mode`:

#### Separate Mode

In **separate** mode [robomimic/algo/hbc.py:196-198](), the planner and actor are trained independently:
- **Planner**: Trained to predict future observations from the dataset
- **Actor**: Trained with ground-truth future observations from the dataset as goals

This mode allows both components to learn without depending on each other's predictions.

#### Cascade Mode

In **cascade** mode [robomimic/algo/hbc.py:200-207](), training proceeds sequentially:
- **Planner**: Trained on its prediction task
- **Actor**: Receives predicted subgoals from the planner (with gradients detached) and learns to reach them

This mode creates a more realistic training scenario where the actor must handle imperfect subgoal predictions.

```mermaid
graph TB
    subgraph "train_on_batch Flow"
        Batch["batch dict"]
        ProcessBatch["process_batch_for_training()"]
        PlannerBatch["batch['planner']"]
        ActorBatch["batch['actor']"]
        TrainPlanner["planner.train_on_batch()"]
        ModeCheck{"algo_mode"}
        SeparateMode["Use ground-truth<br/>subgoals from dataset"]
        CascadeMode["planner.get_subgoal_predictions()<br/>(no gradients)"]
        TrainActor["actor.train_on_batch()"]
        
        Batch --> ProcessBatch
        ProcessBatch --> PlannerBatch
        ProcessBatch --> ActorBatch
        PlannerBatch --> TrainPlanner
        TrainPlanner --> ModeCheck
        ModeCheck -->|separate| SeparateMode
        ModeCheck -->|cascade| CascadeMode
        SeparateMode --> TrainActor
        CascadeMode --> TrainActor
        ActorBatch --> TrainActor
    end
```

**Diagram: HBC Training Loop Decision Flow**

**Sources:** [robomimic/algo/hbc.py:174-212]()

### Batch Processing

The `process_batch_for_training` method [robomimic/algo/hbc.py:129-172]() prepares data for both planner and actor:

1. **Planner Batch**: Standard batch processing for goal learning
2. **Actor Batch**: Includes goal observations for goal-conditioned policy

**Key Feature - Random Subgoals**: If `algo_config.actor_use_random_subgoals` is enabled [robomimic/algo/hbc.py:147-159]():
- Instead of using the exact subgoal horizon, a random timestep between 1 and `seq_length` is sampled
- The actor learns to reach observations at varying temporal distances
- This can improve robustness and generalization

**Sources:** [robomimic/algo/hbc.py:129-172]()

### Rollout Behavior

During environment interaction [robomimic/algo/hbc.py:302-329](), HBC maintains:

- **Subgoal Update Schedule**: The planner is queried every `subgoal_update_interval` steps
- **Stateful Subgoal Caching**: The current subgoal is stored in `_current_subgoal` and reused between updates
- **Hierarchical Action Selection**: The actor receives both current observations and the cached subgoal

```python
# Simplified rollout logic from get_action()
if self._current_subgoal is None or self._subgoal_step_count % self._subgoal_update_interval == 0:
    self.current_subgoal = self.planner.get_subgoal_predictions(obs_dict=obs_dict, goal_dict=goal_dict)

action = self.actor.get_action(obs_dict=obs_dict, goal_dict=self.current_subgoal)
self._subgoal_step_count += 1
```

**Sources:** [robomimic/algo/hbc.py:302-319]()

### Latent Subgoals

HBC supports **latent subgoals** [robomimic/algo/hbc.py:100-103]() when using a VAE-based planner:

- Instead of predicting full observation dictionaries, the planner outputs latent vectors
- The actor is conditioned on these compact latent representations
- Configured via `algo_config.latent_subgoal.enabled`
- Requires the planner to be `GL_VAE` class

**Prior Correction**: When using latent subgoals, an optional prior correction mechanism [robomimic/algo/hbc.py:156-158]() can be enabled to sample multiple latent subgoals from the VAE prior and select the best one based on some criterion.

**Sources:** [robomimic/algo/hbc.py:100-103](), [robomimic/algo/hbc.py:156-168]()

---

## IRIS (Imitation with Reinforced Subgoal Selection)

### Overview

`IRIS` [robomimic/algo/iris.py:34-184]() extends HBC by incorporating a **value function** to guide subgoal selection. The key insight is that not all predicted subgoals are equally useful - the value function helps identify which subgoals lead to successful task completion.

### Architecture Differences from HBC

| Component | HBC | IRIS |
|-----------|-----|------|
| Base class | `HierarchicalAlgo` | `HBC`, `ValueAlgo` |
| Planner type | `GL_VAE` | `ValuePlanner` (GL_VAE + BCQ) |
| Value function | None | BCQ Q-function |
| Latent subgoals | Supported | Not supported |
| Training modes | separate, cascade | separate, cascade |

### ValuePlanner Component

IRIS uses a `ValuePlanner` [robomimic/algo/iris.py:86-95]() that combines:

1. **Goal Learning Planner**: Generates candidate subgoals (typically `GL_VAE`)
2. **Value Network**: BCQ-based Q-function that evaluates subgoals

The `ValuePlanner` uses the value function to rank and select the best subgoal among candidates during rollout.

```mermaid
graph TB
    subgraph "IRIS Class Structure"
        IRIS["IRIS<br/>(extends HBC + ValueAlgo)"]
        VP["planner: ValuePlanner"]
        Actor["actor: BC/BC_RNN"]
        
        IRIS --> VP
        IRIS --> Actor
    end
    
    subgraph "ValuePlanner Components"
        VP_GL["planner: GL_VAE"]
        VP_BCQ["value: BCQ"]
        VP --> VP_GL
        VP --> VP_BCQ
    end
    
    subgraph "Value Interface"
        GetStateValue["get_state_value(obs, goal)"]
        GetQValue["get_state_action_value(obs, actions, goal)"]
        IRIS -.->|delegates to| GetStateValue
        IRIS -.->|delegates to| GetQValue
        GetStateValue --> VP_BCQ
        GetQValue --> VP_BCQ
    end
```

**Diagram: IRIS Architecture with ValuePlanner**

**Sources:** [robomimic/algo/iris.py:34-124]()

### Value Function Integration

IRIS implements the `ValueAlgo` interface [robomimic/algo/iris.py:158-183](), providing:

- **`get_state_value(obs_dict, goal_dict)`**: Returns V(s,g) by delegating to the ValuePlanner
- **`get_state_action_value(obs_dict, actions, goal_dict)`**: Returns Q(s,a,g) for evaluating state-action pairs

These methods allow IRIS to be used in contexts requiring value estimates, such as model-based planning or value-guided exploration.

**Sources:** [robomimic/algo/iris.py:158-183]()

### Key Constraints

IRIS has specific limitations compared to HBC:

1. **No Latent Subgoal Support**: `assert not algo_config.latent_subgoal.enabled` [robomimic/algo/iris.py:98]()
   - The value function needs to operate on full observation space
   - Latent representations are not compatible with the current BCQ value implementation

2. **Requires BCQ Value Function**: The value component must implement the BCQ (Batch-Constrained Q-Learning) algorithm for computing state-action values in the offline setting

**Sources:** [robomimic/algo/iris.py:98]()

### Training Differences

The training loop for IRIS [robomimic/algo/iris.py:125-156]() is nearly identical to HBC, with the main difference being:

- The planner is a `ValuePlanner` that jointly trains both subgoal prediction and value estimation
- During cascade mode, the value-guided subgoal predictions are used to train the actor

**Sources:** [robomimic/algo/iris.py:125-156]()

---

## Configuration

### HBC Configuration Structure

The HBC algorithm config has the following key sections:

| Config Key | Type | Description |
|------------|------|-------------|
| `subgoal_update_interval` | int | Timesteps between planner queries |
| `mode` | str | "separate" or "cascade" training |
| `actor_use_random_subgoals` | bool | Use random temporal distances for actor goals |
| `latent_subgoal.enabled` | bool | Use VAE latent space as subgoals |
| `latent_subgoal.prior_correction.*` | - | Prior correction sampling parameters |
| `planner` | Config | Planner algorithm config (GL or GL_VAE) |
| `actor` | Config | Actor algorithm config (BC or BC_RNN) |

### IRIS Configuration Structure

IRIS extends the HBC config with:

| Config Key | Type | Description |
|------------|------|-------------|
| `value_planner` | Config | ValuePlanner config section |
| `value_planner.planner` | Config | GL_VAE config for subgoal prediction |
| `value_planner.value` | Config | BCQ config for value estimation |

### Factory Registration

Both algorithms register themselves using the factory pattern:

```python
# From hbc.py
@register_algo_factory_func("hbc")
def algo_config_to_class(algo_config):
    pol_cls, _ = algo_name_to_factory_func("bc")(algo_config.actor)
    plan_cls, _ = algo_name_to_factory_func("gl")(algo_config.planner)
    return HBC, dict(policy_algo_class=pol_cls, planner_algo_class=plan_cls)

# From iris.py
@register_algo_factory_func("iris")
def algo_config_to_class(algo_config):
    pol_cls, _ = algo_name_to_factory_func("bc")(algo_config.actor)
    plan_cls, _ = algo_name_to_factory_func("gl")(algo_config.value_planner.planner)
    value_cls, _ = algo_name_to_factory_func("bcq")(algo_config.value_planner.value)
    return IRIS, dict(policy_algo_class=pol_cls, planner_algo_class=plan_cls, value_algo_class=value_cls)
```

This allows instantiation via string names: `algo_factory("hbc", config)` or `algo_factory("iris", config)`.

**Sources:** [robomimic/algo/hbc.py:21-35](), [robomimic/algo/iris.py:16-31]()

---

## Key Implementation Details

### Subgoal Shape Handling

Both HBC and IRIS carefully manage observation shapes for the actor's goal inputs:

1. **Extract Planner Output Shapes**: `self.actor_goal_shapes = self.planner.subgoal_shapes` [robomimic/algo/hbc.py:99]()
2. **Override for Latent Subgoals**: If using latent representations, update to `latent_subgoal: (latent_dim,)` [robomimic/algo/hbc.py:102]()
3. **Extend Actor's Observation Space**: Merge goal shapes into `actor_obs_key_shapes` [robomimic/algo/hbc.py:105-110]()
4. **Configure Goal Modalities**: Create actor observation config with proper goal modality mappings [robomimic/algo/hbc.py:112-118]()

This ensures the actor network receives goal observations in the correct format and shape.

**Sources:** [robomimic/algo/hbc.py:99-119](), [robomimic/algo/iris.py:97-114]()

### Serialization and Model Checkpointing

Both algorithms implement serialization [robomimic/algo/hbc.py:262-280]():

```python
def serialize(self):
    return dict(
        planner=self.planner.serialize(),
        actor=self.actor.serialize(),
    )

def deserialize(self, model_dict):
    self.actor.deserialize(model_dict["actor"])
    self.planner.deserialize(model_dict["planner"])
```

This allows saving and loading trained hierarchical models, preserving both the planner and actor networks.

**Sources:** [robomimic/algo/hbc.py:262-280]()

### Reset Mechanism

The `reset()` method [robomimic/algo/hbc.py:321-328]() prepares the algorithm for environment rollouts:

```python
def reset(self):
    self._current_subgoal = None
    self._subgoal_step_count = 0
    self.planner.reset()
    self.actor.reset()
```

This clears cached subgoals and resets any stateful components (like RNN hidden states) in both the planner and actor.

**Sources:** [robomimic/algo/hbc.py:321-328]()

---

## Summary

Hierarchical algorithms in robomimic decompose imitation learning into:

1. **Planner**: High-level subgoal prediction (using goal learning models)
2. **Actor**: Low-level goal-conditioned policy

**HBC** provides the core hierarchical framework with flexible training modes and optional latent subgoal representations.

**IRIS** extends HBC with value functions to guide subgoal selection, using the `ValuePlanner` that combines goal prediction with BCQ-based Q-functions.

Both algorithms support RNN-based policies, multi-modal observations, and integrate seamlessly with robomimic's configuration system and training pipeline.

**Sources:** [robomimic/algo/hbc.py:1-345](), [robomimic/algo/iris.py:1-184]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/datasets/robomimic_v0.1.md](docs/datasets/robomimic_v0.1.md)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/hyperparam_scan.md](docs/tutorials/hyperparam_scan.md)
- [robomimic/scripts/train.py](robomimic/scripts/train.py)
- [robomimic/utils/dataset.py](robomimic/utils/dataset.py)
- [robomimic/utils/train_utils.py](robomimic/utils/train_utils.py)
- [setup.py](setup.py)

</details>



This page documents the training system in robomimic, which is responsible for training imitation learning and offline reinforcement learning algorithms on datasets of demonstrations. The training system handles data loading, model creation, training loops, evaluation, and model checkpointing.

For information about configuring specific algorithms, see [Algorithms](#5) and its subpages. For details about hyperparameter tuning, see [Hyperparameter Tuning](#6.2).

## Overview

The robomimic training system provides a standardized pipeline for training models on demonstration datasets. It handles:

- Loading and preprocessing datasets
- Creating models based on algorithm configurations
- Running training loops with batch sampling
- Evaluating models through environment rollouts
- Logging metrics and saving model checkpoints

```mermaid
flowchart TB
    subgraph "Training System"
        Config["Configuration"]
        Dataset["Dataset Loading"]
        Model["Model Creation"]
        Training["Training Loop"]
        Eval["Evaluation"]
        Logging["Logging and Checkpointing"]
    end

    Config --> Dataset
    Config --> Model
    Config --> Training
    Config --> Eval
    Config --> Logging
    Dataset --> Training
    Model --> Training
    Training --> Eval
    Eval --> Logging
    Training --> Logging
```

Sources: [robomimic/scripts/train.py:45-329](), [examples/train_bc_rnn.py:1-462]()

## Training Workflow

The standard workflow for training a model in robomimic consists of these steps:

1. Create a configuration (either programmatically or via JSON)
2. Load datasets and create dataloaders
3. Initialize the algorithm/model
4. Run the training loop, which includes:
   - Training on batches
   - Validating on the validation set
   - Evaluating in environments through rollouts
   - Saving checkpoints based on performance metrics

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Dataset as "Dataset"
    participant Algo as "Algorithm"
    participant Env as "Environment"
    participant Logger as "Logger"
    
    Config->>Dataset: Configure dataset parameters
    Config->>Algo: Create algorithm with config
    
    loop For each epoch
        Dataset->>Algo: Sample batches
        Algo->>Algo: process_batch_for_training()
        Algo->>Algo: train_on_batch()
        
        alt If validation is enabled
            Dataset->>Algo: Sample validation batches
            Algo->>Algo: Validate with batches
        end
        
        alt If rollout is enabled
            Algo->>Env: get_action()
            Env->>Algo: Return observation, reward, done
            Algo->>Logger: Log rollout metrics
        end
        
        alt If checkpoint conditions met
            Algo->>Logger: Save model checkpoint
        end
    end
```

Sources: [robomimic/scripts/train.py:195-326]()

## Running Training

Training can be launched using the `train.py` script or programmatically from Python. The preferred way is using the script with an external JSON configuration file:

```bash
# Using a JSON config file
python scripts/train.py --config /path/to/config.json

# Specifying dataset path
python scripts/train.py --config /path/to/config.json --dataset /path/to/dataset.hdf5

# Debug mode for quick testing
python scripts/train.py --config /path/to/config.json --debug
```

You can also create configurations programmatically and launch training, as shown in the example scripts.

Sources: [robomimic/scripts/train.py:332-427](), [examples/train_bc_rnn.py:342-462]()

## Training Configuration

The training configuration controls all aspects of the training process:

### Core Training Parameters

| Parameter | Description |
|-----------|-------------|
| `train.data` | Path to the dataset HDF5 file |
| `train.output_dir` | Directory for saving models and logs |
| `train.num_epochs` | Number of training epochs |
| `train.batch_size` | Batch size for training |
| `train.num_data_workers` | Number of data loading workers |
| `train.seed` | Random seed for reproducibility |

### Dataset Configuration

| Parameter | Description |
|-----------|-------------|
| `train.hdf5_cache_mode` | Caching mode for HDF5 dataset (`all`, `low_dim`, `None`) |
| `train.hdf5_use_swmr` | Whether to use SWMR (Single Writer Multiple Reader) mode |
| `train.hdf5_normalize_obs` | Whether to normalize observations |
| `train.hdf5_filter_key` | Filter key for selecting training data |
| `train.hdf5_validation_filter_key` | Filter key for selecting validation data |
| `train.seq_length` | Sequence length for RNN training |

### Checkpoint Configuration

| Parameter | Description |
|-----------|-------------|
| `experiment.save.enabled` | Whether to save model checkpoints |
| `experiment.save.every_n_seconds` | Save model every N seconds |
| `experiment.save.every_n_epochs` | Save model every N epochs |
| `experiment.save.on_best_validation` | Save models with best validation score |
| `experiment.save.on_best_rollout_return` | Save models with best rollout return |
| `experiment.save.on_best_rollout_success_rate` | Save models with best success rate |

### Rollout Configuration

| Parameter | Description |
|-----------|-------------|
| `experiment.rollout.enabled` | Whether to perform rollout evaluation |
| `experiment.rollout.n` | Number of rollouts per evaluation |
| `experiment.rollout.horizon` | Maximum horizon for rollouts |
| `experiment.rollout.rate` | Do rollouts every N epochs |
| `experiment.rollout.terminate_on_success` | End rollout early on success |

Sources: [examples/train_bc_rnn.py:29-187](), [robomimic/scripts/train.py:350-373]()

## The Training Loop

The core training loop iterates through epochs and processes batches of data:

```mermaid
flowchart TD
    Start["Start Training"] --> LoadData["Load Dataset"]
    LoadData --> CreateModel["Create Algorithm Model"]
    CreateModel --> A["For each epoch"]
    
    subgraph "Training Epoch"
        A --> SampleBatch["Sample Training Batch"]
        SampleBatch --> B["Process Batch"]
        B --> C["Train on Batch"]
        C --> D["Log Metrics"]
        D --> OnEpochEnd["On Epoch End"]
    end
    
    subgraph "Validation"
        OnEpochEnd --> E{"Validation Enabled?"}
        E -->|Yes| F["Sample Validation Batch"]
        F --> G["Validate on Batch"]
        G --> H["Log Validation Metrics"]
        E -->|No| I["Skip Validation"]
        H --> I
    end
    
    subgraph "Rollout Evaluation"
        I --> J{"Rollout Enabled?"}
        J -->|Yes| K["Create RolloutPolicy"]
        K --> L["Run Rollouts in Environment"]
        L --> M["Log Rollout Metrics"]
        J -->|No| N["Skip Rollouts"]
        M --> N
    end
    
    subgraph "Checkpoint Saving"
        N --> O{"Should Save Checkpoint?"}
        O -->|Yes| P["Save Model Checkpoint"]
        O -->|No| Q["Skip Saving"]
        P --> Q
    end
    
    Q --> R{"More Epochs?"}
    R -->|Yes| A
    R -->|No| End["End Training"]
```

Sources: [robomimic/scripts/train.py:195-326](), [examples/simple_train_loop.py:117-171]()

## Training Process Details

### 1. Dataset Loading

The training system uses the `SequenceDataset` class to load data from HDF5 files. It supports:

- Loading specific observation keys
- Frame stacking
- Sequence sampling for RNN training
- Filtering demonstrations
- Caching data in memory for speed

Data is then batched using PyTorch's `DataLoader` for efficient processing.

### 2. Batch Processing

Each algorithm implements a `process_batch_for_training` method that prepares the input batch for training by:

- Filtering relevant keys
- Converting to proper data types
- Moving data to the appropriate device
- Reshaping for algorithm-specific needs

### 3. Model Training

The core training happens in the algorithm's `train_on_batch` method, which:

- Performs forward passes through the model
- Calculates losses
- Updates model weights via backpropagation

For hierarchical algorithms like HBC and IRIS, this may involve training multiple components (e.g., a planner model and an actor model).

```mermaid
flowchart LR
    Batch["Batch Data"] --> ProcessBatch["process_batch_for_training()"]
    ProcessBatch --> TrainBatch["train_on_batch()"]
    TrainBatch --> LogInfo["log_info()"]
    
    subgraph "Algorithm-specific Training"
        TrainBatch --> ForwardPass["Model Forward Pass"]
        ForwardPass --> ComputeLoss["Compute Loss"]
        ComputeLoss --> Backprop["Backpropagation"]
        Backprop --> UpdateWeights["Update Weights"]
    end
```

Sources: [robomimic/algo/hbc.py:129-212](), [robomimic/algo/iris.py:125-183](), [examples/simple_train_loop.py:117-171]()

### 4. Evaluation

Models are evaluated in two ways:

1. **Validation**: Running forward passes on a held-out validation set without weight updates
2. **Rollouts**: Deploying the model in the environment to see how it performs on the actual task

Rollout evaluation is particularly important as it measures the model's ability to generalize to the real environment and complete tasks successfully.

### 5. Checkpoint Saving

The system saves model checkpoints based on configurable criteria:

- Regularly at fixed intervals (by epoch or time)
- When achieving best validation loss
- When achieving best rollout performance (return or success rate)

These checkpoints include the model parameters, observation normalization statistics, and metadata needed to deploy the model.

Sources: [robomimic/scripts/train.py:208-319]()

## Running Training on Different Datasets

robomimic supports training on various dataset types, including:

### robosuite Datasets

For robot manipulation tasks, robosuite datasets need to have observations extracted before training:

```bash
# Extract observations from states
python scripts/dataset_states_to_obs.py --dataset /path/to/demo.hdf5 --output_name low_dim.hdf5 --done_mode 2
```

Then train using the processed dataset:

```bash
python scripts/train.py --config /path/to/config.json --dataset /path/to/low_dim.hdf5
```

### MoMaRT Datasets

For mobile manipulation tasks, the configuration needs to be adapted for image observations:

```python
config.train.num_data_workers = 2  # More workers for image processing
config.train.hdf5_cache_mode = "low_dim"  # Cache only non-image data
config.train.batch_size = 4  # Smaller batch size for images
```

Sources: [examples/train_bc_rnn.py:192-326](), [docs/datasets/robosuite.md:49-92]()

## Training System Architecture

The training system interfaces with multiple components of the robomimic framework:

```mermaid
flowchart TB
    subgraph "Training System"
        direction TB
        Config["Configuration System"]
        TrainScript["train.py Script"]
        TrainLoop["Training Loop"]
        Evaluation["Evaluation System"]
        Checkpointing["Checkpoint System"]
    end
    
    subgraph "Data Management"
        direction TB
        HDF5["HDF5 Dataset"]
        SeqDataset["SequenceDataset"]
        DataLoader["PyTorch DataLoader"]
    end
    
    subgraph "Models"
        direction TB
        AlgoFactory["algo_factory()"]
        Algorithms["BC/BC-RNN/HBC/IRIS/BCQ/..."]
        ObsEncoder["Observation Encoders"]
        Networks["Policy/Value Networks"]
    end
    
    subgraph "Environment"
        direction TB
        EnvUtils["Environment Utilities"]
        EnvBase["EnvBase Interface"]
        EnvWrappers["Environment Wrappers"]
    end
    
    Config --> TrainScript
    TrainScript --> TrainLoop
    TrainLoop --> Evaluation
    TrainLoop --> Checkpointing
    
    HDF5 --> SeqDataset
    SeqDataset --> DataLoader
    DataLoader --> TrainLoop
    
    Config --> AlgoFactory
    AlgoFactory --> Algorithms
    Algorithms --> ObsEncoder
    Algorithms --> Networks
    Algorithms --> TrainLoop
    
    EnvUtils --> EnvBase
    EnvBase --> EnvWrappers
    EnvWrappers --> Evaluation
```

Sources: [robomimic/scripts/train.py:45-132](), [robomimic/envs/env_base.py:1-242]()

## Debugging and Troubleshooting

### Debug Mode

For quick testing of training setups, use the `--debug` flag:

```bash
python scripts/train.py --config /path/to/config.json --debug
```

This will:
- Reduce epochs to 2
- Limit gradient steps per epoch to 3
- Reduce rollout count and horizon
- Use a temporary output directory

### Common Issues

- **Out of Memory**: Reduce batch size or image resolution
- **Slow Training**: Check `hdf5_cache_mode` (set to `"all"` for speed if memory allows)
- **Poor Performance**: Check normalization settings and observation keys

Sources: [robomimic/scripts/train.py:352-373](), [examples/train_bc_rnn.py:390-402]()

## Conclusion

The robomimic training system provides a flexible framework for training imitation learning and offline reinforcement learning algorithms. By configuring the various components appropriately, you can train models on different datasets, algorithms, and environments.

For more advanced usage, explore:
- [Hyperparameter Tuning](#6.2) for sweeping configuration settings
- [Algorithms](#5) for algorithm-specific configurations

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/datasets/robomimic_v0.1.md](docs/datasets/robomimic_v0.1.md)
- [docs/tutorials/action_configs.md](docs/tutorials/action_configs.md)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/hyperparam_scan.md](docs/tutorials/hyperparam_scan.md)
- [robomimic/config/base_config.py](robomimic/config/base_config.py)
- [robomimic/config/gl_config.py](robomimic/config/gl_config.py)
- [setup.py](setup.py)

</details>



The Configuration System in robomimic provides a centralized way to manage and control training parameters and hyperparameters for all learning algorithms. This page explains the structure, components, and usage of the configuration system.

For information about hyperparameter tuning with the configuration system, see [Hyperparameter Tuning](#6.2).

## Overview

Robomimic uses a hierarchical configuration system based on Python objects that can be created programmatically or loaded from JSON files. The configuration system serves several key purposes:

- Provides a structured way to define all parameters for training runs
- Enables reproducibility by storing all settings in one place
- Supports hyperparameter scanning for optimization
- Allows algorithm-specific configuration through inheritance

```mermaid
flowchart TD
    A["User Interface"] --> |"1. Create/Modify"| B["Config Object"]
    B --> |"2. Pass to"| C["Training Script"]
    C --> |"3. Configure"| D["Algorithm"]
    D --> |"4. Configure"| E["Networks/Models"]
    F["JSON Config File"] --> |"Load"| B
    B --> |"Save"| F
    G["BaseConfig Factory"] --> |"Create"| B
```

Sources: [robomimic/config/base_config.py:23-32]()

## Configuration System Architecture

The configuration system is built around a hierarchy of Python classes that define the structure and default values for configurations.

```mermaid
classDiagram
    Config <|-- BaseConfig
    BaseConfig <|-- BCConfig
    BaseConfig <|-- BCQConfig
    BaseConfig <|-- CQLConfig
    BaseConfig <|-- GLConfig
    BaseConfig <|-- HBCConfig
    BaseConfig <|-- IRISConfig
    BaseConfig <|-- TD3BCConfig
    
    class Config {
        - locked_keys
        + update(dict)
        + lock_keys()
        + do_not_lock_keys()
    }
    
    class BaseConfig {
        + ALGO_NAME
        + experiment_config()
        + train_config()
        + algo_config()
        + observation_config()
        + meta_config()
    }
    
    class BCConfig {
        + ALGO_NAME = "bc"
        + algo_config()
    }
    
    class GLConfig {
        + ALGO_NAME = "gl"
        + algo_config()
        + observation_config()
    }
```

Sources: [robomimic/config/base_config.py:14-44](), [robomimic/config/base_config.py:47-68](), [robomimic/config/gl_config.py:9-13]()

The configuration system uses a registration pattern through a metaclass (`ConfigMeta`) that automatically registers subclasses of `BaseConfig` into a global dictionary. This allows for easily creating the appropriate configuration object based on the algorithm name.

### Key Components

1. **Config**: Base class that implements attribute-style access to nested dictionaries
2. **BaseConfig**: Abstract base class that defines common configuration structure for all algorithms
3. **Algorithm-specific configs**: Inherit from `BaseConfig` and define algorithm-specific parameters
4. **Config Factory**: Creates configuration objects by algorithm name

## Configuration Structure

Each configuration is organized into several main sections that control different aspects of the training process:

```mermaid
graph TD
    A["Config"] --> B["experiment"]
    A --> C["train"]
    A --> D["algo"]
    A --> E["observation"]
    A --> F["meta"]
    
    B --> B1["name"]
    B --> B2["validate"]
    B --> B3["logging"]
    B --> B4["save"]
    B --> B5["rollout"]
    
    C --> C1["data"]
    C --> C2["output_dir"]
    C --> C3["batch_size"]
    C --> C4["num_epochs"]
    C --> C5["seq_length"]
    
    D --> D1["algorithm-specific parameters"]
    
    E --> E1["modalities"]
    E --> E2["encoder"]
    
    F --> F1["hyperparameter sweep metadata"]
```

Sources: [robomimic/config/base_config.py:75-123](), [robomimic/config/base_config.py:125-196](), [robomimic/config/base_config.py:209-218](), [robomimic/config/base_config.py:275-286]()

### Configuration Sections

1. **experiment**: Controls experiment settings like experiment name, logging, model saving, and evaluation
   ```python
   self.experiment.name = "test"                   # name of experiment
   self.experiment.validate = False                # whether to do validation
   self.experiment.logging.log_tb = True           # enable tensorboard logging
   self.experiment.save.enabled = True             # whether to save models
   self.experiment.rollout.enabled = True          # enable evaluation rollouts
   ```

2. **train**: Settings related to training process, datasets, and optimization
   ```python
   self.train.data = None                          # path to hdf5 dataset
   self.train.output_dir = "../trained_models"     # output directory for logs and models
   self.train.batch_size = 100                     # batch size
   self.train.num_epochs = 2000                    # number of training epochs
   ```

3. **algo**: Algorithm-specific parameters defined by each algorithm's config
   ```python
   # Example from BC algorithm
   self.algo.actor_layer_dims = [1024, 1024]       # MLP hidden layer dimensions
   self.algo.gmm.enabled = False                   # whether to use Gaussian Mixture Model policy
   ```

4. **observation**: Configuration for observation modalities and encoders
   ```python
   self.observation.modalities.obs.low_dim = ["robot0_eef_pos", "object"]
   self.observation.modalities.obs.rgb = []
   self.observation.encoder.rgb.core_class = "VisualCore"
   ```

5. **meta**: Information for hyperparameter sweeps and logging
   ```python
   self.meta.hp_base_config_file = None            # base config file for hyperparam sweep
   self.meta.hp_keys = []                          # keys that were swept
   ```

Sources: [robomimic/config/base_config.py:75-286]()

## Creating and Using Configurations

There are two primary ways to create and use configurations:

### Method 1: Using JSON Config Files (Recommended)

The recommended approach is to define configurations in JSON files and pass them to the training script:

```bash
python train.py --config ../exps/templates/bc.json --dataset path/to/dataset.hdf5
```

JSON configuration files contain the same structure as the programmatic configs:

```json
{
    "algo_name": "bc",
    "experiment": {
        "name": "bc_example",
        "validate": true,
        "save": {
            "enabled": true,
            "every_n_epochs": 50
        }
    },
    "train": {
        "data": "/path/to/dataset.hdf5",
        "batch_size": 100
    },
    "algo": {
        "actor_layer_dims": [1024, 1024],
        "gmm": {
            "enabled": false
        }
    }
}
```

Sources: [docs/tutorials/configs.md:17-25]()

### Method 2: Constructing a Config Object in Code

Alternatively, you can create and modify configuration objects programmatically:

```python
from robomimic.config import config_factory
from robomimic.scripts.train import train

# Create default config for BC algorithm
config = config_factory(algo_name="bc")

# Modify config properties
config.experiment.name = "bc_custom"
config.train.data = "/path/to/dataset.hdf5"
config.train.batch_size = 256
config.algo.gmm.enabled = True

# Launch training
train(config)
```

Sources: [docs/tutorials/configs.md:27-52]()

## Hyperparameter Tuning

The configuration system includes tools for hyperparameter scanning through the `ConfigGenerator` class. This allows users to:

1. Create a base configuration file
2. Define hyperparameters to sweep
3. Generate multiple configuration files (one per unique combination)
4. Run all configurations with a generated shell script

```mermaid
graph TD
    A["Base Config JSON"] --> B["ConfigGenerator"]
    B --> C["Define Parameters to Sweep"]
    C --> D["Generate Configurations"]
    D --> E["Generated Config JSON Files"]
    D --> F["Generated Shell Script"]
    F --> G["Run Training Scripts"]
    E --> G
```

Sources: [docs/tutorials/hyperparam_scan.md:3-9](), [docs/tutorials/hyperparam_scan.md:11-30]()

### Example Hyperparameter Sweep

```python
generator = HyperparamUtils.ConfigGenerator(
    base_config_file="base.json", 
    script_file="run_experiments.sh"
)

# Set fixed parameters
generator.add_param(
    key="algo.rnn.enabled",
    name="", 
    group=0, 
    values=[True],
)

# Define parameters to sweep
generator.add_param(
    key="algo.optim_params.policy.learning_rate.initial", 
    name="plr", 
    group=1, 
    values=[1e-3, 1e-4], 
)

generator.add_param(
    key="algo.gmm.enabled", 
    name="gmm", 
    group=2, 
    values=[True, False], 
    value_names=["t", "f"],
)

# Generate configs
generator.generate()
```

This would generate configuration files for all combinations of the specified hyperparameters, with names like `bc_rnn_hyper_plr_0.001_gmm_t.json`.

Sources: [docs/tutorials/hyperparam_scan.md:116-154](), [docs/tutorials/hyperparam_scan.md:232-242]()

## Best Practices

### Do Not Modify Default Configs

A key best practice is to never directly modify the default configuration files like `robomimic/config/bc_config.py`. Instead:

- Create a JSON configuration file starting from a template
- Modify only the parameters you need to change
- Keep track of configuration files for reproducibility

Sources: [docs/tutorials/configs.md:6-12]()

### Configuration Workflow

1. **Start with a template**: Use one of the provided template configurations in `exps/templates/`
2. **Customize parameters**: Modify only what you need to change
3. **Save and share**: Save your configuration for reproducibility
4. **Use for training**: Pass the configuration to the training script

### Debugging Configurations

When configuration issues arise:
- Check that all required parameters are set
- Verify that parameter types match expectations (e.g., lists for layer dimensions)
- Ensure file paths are correct and accessible

## Conclusion

The configuration system in robomimic provides a flexible, structured way to manage all aspects of training runs. By using either JSON files or programmatic configuration, users can ensure reproducibility and easily experiment with different hyperparameters.

For more advanced usage, including hyperparameter scans, see [Hyperparameter Tuning](#6.2) which provides detailed information on running comprehensive hyperparameter sweeps.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/scripts/train.py](robomimic/scripts/train.py)
- [robomimic/utils/dataset.py](robomimic/utils/dataset.py)
- [robomimic/utils/train_utils.py](robomimic/utils/train_utils.py)

</details>



## Purpose and Scope

This document details the end-to-end training execution pipeline implemented in `train.py`. It covers the main training loop, initialization sequence, validation, rollout evaluation, and checkpointing strategies. For configuration of training parameters, see [Configuration System](#6.1). For action space configuration specifics, see [Action Configuration](#6.3).

The training pipeline orchestrates all major system components: datasets, environments, observation processing, algorithms, and evaluation. It is driven entirely by configuration and implements a standard supervised learning loop with periodic environment rollouts for policy evaluation.

Sources: [robomimic/scripts/train.py:1-568]()

---

## High-Level Training Workflow

The training pipeline follows a standard machine learning workflow with robomimic-specific extensions for robotics evaluation:

```mermaid
flowchart TB
    Start["train.py main()"]
    ParseConfig["Parse Configuration<br/>config_factory()"]
    InitObs["Initialize ObsUtils<br/>initialize_obs_utils_with_config()"]
    LoadMeta["Load Metadata<br/>from HDF5 datasets"]
    CreateEnv["Create Environments<br/>for rollout evaluation"]
    LoadData["Load Training Data<br/>SequenceDataset/MetaDataset"]
    CreateModel["Instantiate Model<br/>algo_factory()"]
    Resume["Resume from checkpoint?"]
    
    EpochLoop["Epoch Loop<br/>(1 to num_epochs)"]
    TrainEpoch["run_epoch()<br/>training mode"]
    ValidEpoch["run_epoch()<br/>validation mode"]
    Rollout["rollout_with_stats()<br/>environment evaluation"]
    CheckSave["Check save conditions<br/>time/validation/rollout"]
    SaveCkpt["save_model()<br/>checkpoint to disk"]
    SaveLatest["Save latest.pth<br/>for resume"]
    
    Start --> ParseConfig
    ParseConfig --> InitObs
    InitObs --> LoadMeta
    LoadMeta --> CreateEnv
    CreateEnv --> LoadData
    LoadData --> CreateModel
    CreateModel --> Resume
    Resume -->|yes| LoadCkpt["Load checkpoint weights<br/>and optimizer state"]
    Resume -->|no| EpochLoop
    LoadCkpt --> EpochLoop
    
    EpochLoop --> TrainEpoch
    TrainEpoch --> ValidEpoch
    ValidEpoch --> Rollout
    Rollout --> CheckSave
    CheckSave -->|should save| SaveCkpt
    CheckSave -->|always| SaveLatest
    SaveCkpt --> SaveLatest
    SaveLatest --> EpochLoop
    
    style InitObs fill:#f9f9f9
    style TrainEpoch fill:#f9f9f9
    style Rollout fill:#f9f9f9
```

**Diagram: Complete training pipeline flow from script entry to epoch loop**

The pipeline executes in distinct phases: (1) initialization of global state and components, (2) iterative training epochs with periodic validation and rollouts, (3) conditional checkpoint saving based on performance metrics.

Sources: [robomimic/scripts/train.py:45-463](), [robomimic/scripts/train.py:465-515]()

---

## Initialization Phase

### Configuration and Seeds

The training pipeline begins by loading configuration and setting random seeds for reproducibility:

```mermaid
graph TB
    subgraph "Configuration Loading"
        A1["main() argument parsing"]
        A2["config_factory(algo_name)"]
        A3["config.update(ext_cfg)"]
        A4["Override dataset/name<br/>from CLI args"]
    end
    
    subgraph "Seed Setting"
        B1["np.random.seed()"]
        B2["torch.manual_seed()"]
    end
    
    subgraph "Directory Setup"
        C1["get_exp_dir()"]
        C2["log_dir<br/>tensorboard logs"]
        C3["ckpt_dir<br/>model checkpoints"]
        C4["video_dir<br/>rollout videos"]
        C5["time_dir<br/>timestamped run"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    B1 --> B2
    B2 --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C1 --> C5
```

**Diagram: Configuration loading and initialization setup**

The configuration can be provided via JSON file (`--config`) or programmatically via algorithm name (`--algo`). CLI arguments can override specific config values like dataset path and experiment name.

Sources: [robomimic/scripts/train.py:465-515](), [robomimic/scripts/train.py:45-72](), [robomimic/utils/train_utils.py:31-91]()

### ObsUtils Global Registry Initialization

A critical early step is initializing the observation processing system's global registries:

```python
# robomimic/scripts/train.py:72
ObsUtils.initialize_obs_utils_with_config(config)
```

This function call:
- Populates `OBS_KEYS_TO_MODALITIES` mapping observation keys to modality types (rgb, depth, low_dim, etc.)
- Registers observation encoders based on `config.observation.encoder`
- Configures randomizers (data augmentation) based on `config.observation.encoder.*.randomizer`
- Sets up modality-specific processing pipelines

See [Global Registry System](#2.1) for details on the registry architecture.

Sources: [robomimic/scripts/train.py:72]()

### Metadata and Shape Extraction

The pipeline extracts metadata and shape information from datasets to configure environments and models:

```mermaid
flowchart LR
    subgraph "Per Dataset"
        D1["HDF5 dataset file"]
        D2["FileUtils.get_env_metadata_from_dataset()"]
        D3["env_meta<br/>env_name, env_kwargs, etc."]
        D4["FileUtils.get_shape_metadata_from_dataset()"]
        D5["shape_meta<br/>obs shapes, action dim"]
    end
    
    D1 --> D2
    D2 --> D3
    D1 --> D4
    D4 --> D5
    
    D3 --> E1["env_meta_list"]
    D5 --> E2["shape_meta_list"]
    
    E1 --> F1["Create Environments"]
    E2 --> F2["Instantiate Model"]
```

**Diagram: Metadata extraction from HDF5 datasets**

Key metadata components:

| Metadata Type | Content | Usage |
|--------------|---------|-------|
| `env_meta` | `env_name`, `env_version`, `env_kwargs`, `lang` | Environment creation, serialization |
| `shape_meta` | `all_obs_keys`, `all_shapes`, `ac_dim`, `use_images`, `use_depths` | Model architecture sizing, dataloader configuration |

Sources: [robomimic/scripts/train.py:74-104]()

### Environment Creation

If rollout evaluation is enabled (`config.experiment.rollout.enabled`), the pipeline creates environment instances:

```mermaid
graph TB
    subgraph "Environment Creation"
        A["config.experiment.rollout.enabled"]
        B["For each dataset env_meta"]
        C["Check dataset_cfg.eval flag"]
        D["EnvUtils.create_env_from_metadata()"]
        E["EnvUtils.wrap_env_from_config()"]
        F["envs OrderedDict"]
    end
    
    A -->|True| B
    B --> C
    C -->|eval=True| D
    D --> E
    E --> F
    
    subgraph "Additional Envs"
        G["config.experiment.additional_envs"]
        H["Create env for each name"]
        H --> F
    end
    
    G --> H
```

**Diagram: Environment instantiation logic**

Environments are created with:
- `env_meta`: extracted from dataset (contains env name, version, kwargs)
- `render_offscreen`: True if video recording enabled
- `use_image_obs`: True if visual observations required
- Environment wrappers applied via `wrap_env_from_config()` (e.g., frame stacking, goal conditioning)

The `envs` dictionary maps environment keys (dataset names or custom keys) to environment instances for rollout evaluation.

Sources: [robomimic/scripts/train.py:114-153]()

### Dataset Loading

The pipeline loads training and optionally validation datasets:

```mermaid
flowchart TB
    subgraph "Dataset Configuration"
        A1["config.train.data<br/>list of dataset configs"]
        A2["config.train.hdf5_filter_key"]
        A3["config.train.hdf5_validation_filter_key"]
    end
    
    subgraph "Dataset Creation"
        B1["TrainUtils.load_data_for_training()"]
        B2["dataset_factory()"]
        B3["SequenceDataset instances"]
        B4["MetaDataset<br/>if multiple datasets"]
    end
    
    subgraph "DataLoader Setup"
        C1["get_dataset_sampler()<br/>weighted sampling"]
        C2["PyTorch DataLoader"]
        C3["batch_size, num_workers"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    
    B4 --> C1
    C1 --> C2
    C3 --> C2
```

**Diagram: Dataset loading and DataLoader creation**

The `load_data_for_training()` function:
1. Creates `SequenceDataset` instances for each dataset in `config.train.data`
2. Wraps multiple datasets in `MetaDataset` for weighted sampling
3. Computes observation and action normalization statistics if configured
4. Returns `trainset` and optionally `validset`

Key dataset parameters:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `hdf5_path` | `config.train.data[i]["path"]` | Path to HDF5 file |
| `obs_keys` | `shape_meta["all_obs_keys"]` | Observations to load |
| `action_keys` | `config.train.action_keys` | Actions to load |
| `action_config` | `config.train.action_config` | Action normalization settings |
| `frame_stack` | `config.train.frame_stack` | Number of frames to stack |
| `seq_length` | `config.train.seq_length` | Sequence length for RNNs |
| `hdf5_cache_mode` | `config.train.hdf5_cache_mode` | "all", "low_dim", or None |

Sources: [robomimic/scripts/train.py:156-199](), [robomimic/utils/train_utils.py:94-208]()

### Normalization Statistics

If observation or action normalization is enabled, statistics are computed from the training set:

**Observation Normalization:**
- Triggered by `config.train.hdf5_normalize_obs = True`
- Computes mean and std for each observation key across all demos
- Stored in `obs_normalization_stats` dict mapping keys to `{"offset": mean, "scale": std}`
- Applied during batch processing via `normalize_dict()`

**Action Normalization:**
- Always computed based on `config.train.action_config[key]["normalization"]`
- Supports methods: `None`, `"min_max"`, `"gaussian"`
- For `min_max`: normalizes to approximately [-1, 1] range
- For `gaussian`: normalizes to zero mean, unit variance
- Stored in `action_normalization_stats` dict

Sources: [robomimic/scripts/train.py:168-174](), [robomimic/utils/dataset.py:335-408](), [robomimic/utils/dataset.py:838-916]()

### Model Instantiation

The algorithm model is instantiated using the factory pattern:

```python
# robomimic/scripts/train.py:233-239
model = algo_factory(
    algo_name=config.algo_name,
    config=config,
    obs_key_shapes=shape_meta_list[0]["all_shapes"],
    ac_dim=shape_meta_list[0]["ac_dim"],
    device=device
)
```

The `algo_factory()` function:
1. Looks up the registered factory function for `config.algo_name` (e.g., "bc", "hbc", "cql")
2. Calls the factory with config and shape parameters
3. Returns an `Algo` instance (subclass of `PolicyAlgo`, `ValueAlgo`, etc.)

The model contains:
- Observation networks (encoders, cores, backbones)
- Policy/value networks
- Optimizers for each network
- Algorithm-specific components (e.g., planner for HBC)

Sources: [robomimic/scripts/train.py:233-239]()

### Resume Functionality

If `--resume` flag is set, the pipeline loads the latest checkpoint to continue training:

```mermaid
flowchart LR
    A["--resume flag"]
    B["Load from latest_model_path<br/>last.pth"]
    C["Try backup if failed<br/>last_bak.pth"]
    D["FileUtils.load_dict_from_checkpoint()"]
    E["model.deserialize()<br/>load_optimizers=True"]
    F["Restore variable_state<br/>epoch, best_valid_loss, etc."]
    
    A --> B
    B -->|error| C
    B --> D
    C --> D
    D --> E
    E --> F
```

**Diagram: Resume training from checkpoint**

The checkpoint contains:
- `model`: serialized model weights and optimizer states
- `config`: training configuration
- `variable_state`: epoch number, best validation loss, best returns
- `env_metadata`: environment configuration
- `shape_metadata`: observation/action shapes
- `obs_normalization_stats`, `action_normalization_stats`: normalization parameters

Sources: [robomimic/scripts/train.py:241-253](), [robomimic/scripts/train.py:286-295]()

---

## Training Loop Structure

### Epoch Iteration

The main training loop iterates over epochs, executing training, validation, and rollout phases:

```mermaid
flowchart TB
    Start["start_epoch = 1<br/>or loaded from checkpoint"]
    Loop["for epoch in range(start_epoch, num_epochs+1)"]
    Train["run_epoch()<br/>model, train_loader<br/>validate=False"]
    OnEpochEnd["model.on_epoch_end()"]
    CheckValid["config.experiment.validate?"]
    Valid["run_epoch()<br/>model, valid_loader<br/>validate=True"]
    CheckRollout["Rollout conditions:<br/>epoch % rollout.rate == 0<br/>or should_save_ckpt"]
    Rollout["rollout_with_stats()"]
    CheckSave["Check save conditions"]
    SaveCkpt["save_model()<br/>to ckpt_dir"]
    SaveLatest["save_model()<br/>to last.pth"]
    SaveBackup["Copy last.pth<br/>to last_bak.pth"]
    
    Start --> Loop
    Loop --> Train
    Train --> OnEpochEnd
    OnEpochEnd --> CheckValid
    CheckValid -->|True| Valid
    CheckValid -->|False| CheckRollout
    Valid --> CheckRollout
    CheckRollout -->|True| Rollout
    CheckRollout -->|False| CheckSave
    Rollout --> CheckSave
    CheckSave -->|conditions met| SaveCkpt
    CheckSave --> SaveLatest
    SaveCkpt --> SaveLatest
    SaveLatest --> SaveBackup
    SaveBackup --> Loop
```

**Diagram: Main training loop epoch structure**

Each epoch consists of:
1. **Training phase**: `run_epoch()` with training data
2. **Validation phase**: (optional) `run_epoch()` with validation data  
3. **Rollout phase**: (periodic) environment evaluation with `rollout_with_stats()`
4. **Checkpointing**: conditional and latest model saving

Sources: [robomimic/scripts/train.py:297-463]()

### The run_epoch Function

The `run_epoch()` function is the core training logic that executes gradient steps or validation passes:

```mermaid
flowchart TB
    subgraph "Setup"
        A1["model.set_train()<br/>or model.set_eval()"]
        A2["num_steps = len(data_loader)<br/>or config override"]
        A3["data_loader_iter = iter(data_loader)"]
    end
    
    subgraph "Batch Loop"
        B1["Fetch next batch<br/>from data_loader_iter"]
        B2["model.process_batch_for_training()"]
        B3["model.postprocess_batch_for_training()<br/>apply obs normalization"]
        B4["model.train_on_batch()<br/>forward + backward"]
        B5["model.on_gradient_step()<br/>update schedulers"]
        B6["model.log_info()"]
    end
    
    subgraph "Timing"
        T1["Time: Data_Loading"]
        T2["Time: Process_Batch"]
        T3["Time: Train_Batch"]
        T4["Time: Log_Info"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6
    B6 --> B1
    
    B1 -.-> T1
    B2 -.-> T2
    B4 -.-> T3
    B6 -.-> T4
```

**Diagram: run_epoch batch processing loop**

**Batch Processing Steps:**

1. **Fetch Batch** (`next(data_loader_iter)`): Load batch from PyTorch DataLoader
   - If end of dataset, reset iterator and continue
   - Batch contains: `obs`, `next_obs`, `actions`, `goal_obs` (if goal-conditioned)

2. **Process Batch** (`model.process_batch_for_training()`):
   - Move tensors to device (CPU/GPU)
   - Process observations through `ObsUtils.process_obs_dict()` (e.g., uint8→float, channel swapping)
   - Handle goal observations if applicable

3. **Postprocess Batch** (`model.postprocess_batch_for_training()`):
   - Apply observation normalization if `obs_normalization_stats` provided
   - Uses `ObsUtils.normalize_dict()` to apply mean/std normalization

4. **Train on Batch** (`model.train_on_batch()`):
   - Forward pass through networks
   - Compute loss (algorithm-specific)
   - If `validate=False`: backward pass and optimizer step
   - If `validate=True`: no gradient computation
   - Returns `info` dict with loss values

5. **Gradient Step Callback** (`model.on_gradient_step()`):
   - Update learning rate schedulers
   - Increment global step counters
   - Algorithm-specific per-step logic

6. **Logging** (`model.log_info()`):
   - Process loss info into loggable format
   - Returns dict of scalar metrics

**Timing Statistics:**

The function tracks time spent in each phase and returns timing metrics:
- `Time_Data_Loading`: fetching batches from DataLoader
- `Time_Process_Batch`: observation processing and normalization
- `Time_Train_Batch`: forward/backward pass and optimization
- `Time_Log_Info`: logging overhead
- `Time_Epoch`: total epoch duration

Sources: [robomimic/utils/train_utils.py:637-721]()

### Batch Data Flow

Understanding the batch data structure is crucial:

```mermaid
graph LR
    subgraph "Raw Batch from DataLoader"
        A1["obs dict<br/>agentview_image: [B,T,C,H,W]<br/>robot0_eef_pos: [B,T,D]"]
        A2["next_obs dict"]
        A3["actions: [B,T,A]"]
        A4["goal_obs dict<br/>(if goal mode)"]
    end
    
    subgraph "After process_batch_for_training"
        B1["to device (GPU)"]
        B2["process_obs_dict()<br/>apply modality transforms"]
    end
    
    subgraph "After postprocess_batch_for_training"
        C1["normalize_dict()<br/>apply obs normalization"]
    end
    
    subgraph "Model Input"
        D1["Normalized tensors<br/>ready for network"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    B1 --> B2
    B2 --> C1
    C1 --> D1
```

**Diagram: Batch data transformations during training**

Key dimensions:
- `B`: batch size (e.g., 16)
- `T`: sequence length (1 for MLP, >1 for RNN/Transformer)
- `C,H,W`: channels, height, width for images
- `D`: dimension for low-dim observations
- `A`: action dimension

Sources: [robomimic/utils/train_utils.py:688-692]()

---

## Validation

### Validation Epoch Execution

If `config.experiment.validate = True`, a validation epoch runs after each training epoch:

```python
# robomimic/scripts/train.py:332-350
if config.experiment.validate:
    with torch.no_grad():
        step_log = TrainUtils.run_epoch(
            model=model,
            data_loader=valid_loader,
            epoch=epoch,
            validate=True,
            num_steps=valid_num_steps,
            obs_normalization_stats=obs_normalization_stats,
        )
```

Key differences from training epoch:
- `torch.no_grad()`: disable gradient computation for efficiency
- `validate=True`: passed to `train_on_batch()` to skip backward pass
- Uses `valid_loader` with validation dataset (separate demos)
- `valid_num_steps`: can be smaller than full validation set

Sources: [robomimic/scripts/train.py:332-350]()

### Best Validation Checkpointing

The pipeline tracks best validation loss and saves checkpoints on improvement:

```mermaid
flowchart LR
    A["Validation epoch completes"]
    B["Check 'Loss' in step_log"]
    C["step_log['Loss'] <= best_valid_loss?"]
    D["Update best_valid_loss"]
    E["config.experiment.save.on_best_validation?"]
    F["Mark should_save_ckpt = True"]
    G["Append '_best_validation_X' to ckpt name"]
    
    A --> B
    B -->|True| C
    C -->|True| D
    D --> E
    E -->|True| F
    F --> G
```

**Diagram: Best validation checkpoint logic**

This allows models to be saved at peak validation performance, useful for preventing overfitting.

Sources: [robomimic/scripts/train.py:352-359]()

---

## Rollout Evaluation

### Rollout Trigger Conditions

Environment rollouts are executed periodically based on configuration:

```python
# robomimic/scripts/train.py:365-366
rollout_check = (epoch % config.experiment.rollout.rate == 0) or \
                (should_save_ckpt and ckpt_reason == "time")
```

Rollouts occur when:
1. `epoch` is a multiple of `config.experiment.rollout.rate` (e.g., every 50 epochs)
2. A checkpoint is being saved due to time interval (ensures rollout metrics for all saved checkpoints)
3. `epoch > config.experiment.rollout.warmstart` (skip early training epochs)

Sources: [robomimic/scripts/train.py:365-366]()

### RolloutPolicy Wrapper

Before rollouts, the model is wrapped in a `RolloutPolicy` for inference:

```python
# robomimic/scripts/train.py:367-372
rollout_model = RolloutPolicy(
    model,
    obs_normalization_stats=obs_normalization_stats,
    action_normalization_stats=action_normalization_stats,
)
```

`RolloutPolicy` provides:
- **Stateful interface**: `start_episode()` initializes RNN hidden states
- **Normalization wrapper**: applies obs normalization, denormalizes actions
- **Action extraction**: handles GMM sampling vs deterministic output
- **Device management**: handles CPU/GPU tensor transfers

See [File Utilities and Checkpoints](#7.1) for more on `RolloutPolicy`.

Sources: [robomimic/scripts/train.py:367-372]()

### Rollout Execution

The `rollout_with_stats()` function executes rollouts across all environments:

```mermaid
flowchart TB
    subgraph "For Each Environment"
        A1["env from envs dict"]
        A2["For each episode<br/>(num_episodes)"]
        A3["run_rollout()"]
    end
    
    subgraph "run_rollout Steps"
        B1["policy.start_episode()"]
        B2["ob_dict = env.reset()"]
        B3["goal_dict = env.get_goal()<br/>(if use_goals)"]
        B4["For t in horizon"]
        B5["ac = policy(ob, goal)"]
        B6["ob_dict, r, done = env.step(ac)"]
        B7["Accumulate rewards"]
        B8["Check success<br/>env.is_success()"]
        B9["Render to video<br/>(if video_writer)"]
    end
    
    subgraph "Statistics"
        C1["Compute per-env stats<br/>Return, Success_Rate, Horizon"]
        C2["Average across episodes"]
        C3["Return all_rollout_logs dict"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6
    B6 --> B7
    B7 --> B8
    B8 --> B9
    B9 --> B4
    B4 --> C1
    C1 --> C2
    C2 --> C3
```

**Diagram: Rollout execution flow**

**Collected Metrics:**

| Metric | Description |
|--------|-------------|
| `Return` | Sum of rewards over episode |
| `Horizon` | Number of steps taken |
| `Success_Rate` | Binary success (0.0 or 1.0) |
| `X_Success_Rate` | Additional success metrics (e.g., grasp_success) |
| `Time_Episode` | Total time for all rollouts in minutes |

The `all_rollout_logs` dict maps environment keys to their averaged metrics.

Sources: [robomimic/utils/train_utils.py:390-515](), [robomimic/utils/train_utils.py:275-387]()

### Video Recording

If `config.experiment.render_video = True`, rollouts are recorded:

```python
# robomimic/scripts/train.py:382
video_dir=video_dir if config.experiment.render_video else None
```

Videos are saved to `video_dir` with naming:
- `{env_key}_epoch_{epoch}.mp4`
- One video per environment per rollout evaluation
- Frame rate: 20 FPS
- Skip frames based on `config.experiment.video_skip` (default 5)

Sources: [robomimic/scripts/train.py:374-386](), [robomimic/utils/train_utils.py:447-461]()

### Best Rollout Checkpointing

Similar to validation, checkpoints can be saved on best rollout performance:

```python
# robomimic/scripts/train.py:402-415
updated_stats = TrainUtils.should_save_from_rollout_logs(
    all_rollout_logs=all_rollout_logs,
    best_return=best_return,
    best_success_rate=best_success_rate,
    epoch_ckpt_name=epoch_ckpt_name,
    save_on_best_rollout_return=config.experiment.save.on_best_rollout_return,
    save_on_best_rollout_success_rate=config.experiment.save.on_best_rollout_success_rate,
)
```

This function:
1. Checks if any environment achieved new best return or success rate
2. Updates `best_return` and `best_success_rate` dictionaries
3. Modifies checkpoint name to include metric (e.g., `_Lift_success_0.95`)
4. Returns `should_save_ckpt = True` if configured to save on best metrics

Sources: [robomimic/scripts/train.py:402-415](), [robomimic/utils/train_utils.py:518-585]()

---

## Checkpointing Strategies

### Save Conditions

The pipeline supports multiple checkpoint saving conditions:

```mermaid
flowchart TB
    A["Check save conditions"]
    
    B1["Time-based<br/>every_n_seconds"]
    B2["Epoch-based<br/>every_n_epochs"]
    B3["Epoch list<br/>specific epochs"]
    B4["Best validation<br/>on_best_validation"]
    B5["Best return<br/>on_best_rollout_return"]
    B6["Best success<br/>on_best_rollout_success_rate"]
    
    C["Combine conditions<br/>should_save_ckpt = True"]
    
    D["save_model()<br/>to ckpt_dir/{name}.pth"]
    
    A --> B1
    A --> B2
    A --> B3
    A --> B4
    A --> B5
    A --> B6
    
    B1 -->|OR| C
    B2 -->|OR| C
    B3 -->|OR| C
    B4 -->|OR| C
    B5 -->|OR| C
    B6 -->|OR| C
    
    C --> D
```

**Diagram: Checkpoint save condition logic**

**Configuration Options:**

```python
config.experiment.save.enabled = True  # Master switch
config.experiment.save.every_n_seconds = 3600  # Save every hour
config.experiment.save.every_n_epochs = 50  # Save every 50 epochs
config.experiment.save.epochs = [1, 10, 100]  # Save at specific epochs
config.experiment.save.on_best_validation = True
config.experiment.save.on_best_rollout_return = True
config.experiment.save.on_best_rollout_success_rate = True
```

Sources: [robomimic/scripts/train.py:312-322]()

### Checkpoint Contents

The `save_model()` function creates a comprehensive checkpoint:

```python
# robomimic/utils/train_utils.py:616-633
params = dict(
    model=model.serialize(),
    config=config.dump(),
    algo_name=config.algo_name,
    env_metadata=env_meta,
    shape_metadata=shape_meta,
    variable_state=variable_state,
    obs_normalization_stats=obs_normalization_stats,  # if enabled
    action_normalization_stats=action_normalization_stats,
)
torch.save(params, ckpt_path)
```

**Checkpoint Components:**

| Component | Content | Purpose |
|-----------|---------|---------|
| `model` | `model.serialize()` | Network weights, optimizer states |
| `config` | `config.dump()` | Full training configuration |
| `algo_name` | String (e.g., "bc") | Algorithm identifier |
| `env_metadata` | Environment config | Reconstruct environment for evaluation |
| `shape_metadata` | Observation/action shapes | Validate data compatibility |
| `variable_state` | `epoch`, `best_valid_loss`, `best_return`, `best_success_rate` | Resume training state |
| `obs_normalization_stats` | Mean/std per obs key | Apply normalization at test time |
| `action_normalization_stats` | Scale/offset per action key | Denormalize actions at test time |

Sources: [robomimic/utils/train_utils.py:588-634]()

### Checkpoint Naming

Checkpoint filenames encode performance metrics:

```python
# Examples:
"model_epoch_50.pth"
"model_epoch_100_best_validation_0.023.pth"
"model_epoch_200_Lift_success_0.95.pth"
"model_epoch_200_Lift_return_42.3_Lift_success_0.95.pth"
```

The naming scheme:
1. Base: `model_epoch_{epoch}`
2. Best validation: append `_best_validation_{loss}`
3. Best rollout: append `_{env_name}_return_{value}` or `_{env_name}_success_{rate}`

This makes it easy to identify high-performing checkpoints in the `models/` directory.

Sources: [robomimic/scripts/train.py:308](), [robomimic/utils/train_utils.py:566-574]()

### Latest Checkpoint and Resume

The pipeline always saves the latest checkpoint to support resuming:

```python
# robomimic/scripts/train.py:439-453
latest_model_path = os.path.join(time_dir, "last.pth")
latest_model_backup_path = os.path.join(time_dir, "last_bak.pth")

# Save latest
TrainUtils.save_model(
    model=model,
    config=config,
    env_meta=env_meta_list[0],
    shape_meta=shape_meta_list[0],
    variable_state=variable_state,
    ckpt_path=latest_model_path,
    obs_normalization_stats=obs_normalization_stats,
    action_normalization_stats=action_normalization_stats,
)

# Keep backup in case job dies during save
shutil.copyfile(latest_model_path, latest_model_backup_path)
```

This ensures:
- Training can be resumed with `--resume` flag
- If job dies during `last.pth` write, `last_bak.pth` is still valid
- `variable_state` allows continuing from exact epoch with correct learning rates

Sources: [robomimic/scripts/train.py:438-453]()

---

## Logging and Monitoring

### TensorBoard and Weights & Biases

The pipeline uses `DataLogger` for experiment tracking:

```python
# robomimic/scripts/train.py:227-232
data_logger = DataLogger(
    log_dir,
    config,
    log_tb=config.experiment.logging.log_tb,
    log_wandb=config.experiment.logging.log_wandb,
)
```

**Logged Metrics:**

| Category | Examples | Frequency |
|----------|----------|-----------|
| Training | `Train/Loss`, `Train/Policy_Loss`, `Train/Action_Loss` | Every epoch |
| Validation | `Valid/Loss` | Every validation epoch |
| Rollout | `Rollout/Return/{env}`, `Rollout/Success_Rate/{env}` | Every rollout |
| Timing | `Timing_Stats/Train_Data_Loading`, `Timing_Stats/Rollout_{env}_Episode` | Every epoch |
| System | `System/RAM Usage (MB)` | Every epoch |

The logger supports both TensorBoard and Weights & Biases backends simultaneously.

Sources: [robomimic/scripts/train.py:227-232](), [robomimic/scripts/train.py:324-460]()

### Metric Logging Code Examples

Training metrics:
```python
# robomimic/scripts/train.py:326-330
for k, v in step_log.items():
    if k.startswith("Time_"):
        data_logger.record("Timing_Stats/Train_{}".format(k[5:]), v, epoch)
    else:
        data_logger.record("Train/{}".format(k), v, epoch)
```

Rollout metrics:
```python
# robomimic/scripts/train.py:391-395
for k, v in rollout_logs.items():
    if k.startswith("Time_"):
        data_logger.record("Timing_Stats/Rollout_{}_{}".format(env_name, k[5:]), v, epoch)
    else:
        data_logger.record("Rollout/{}/{}".format(k, env_name), v, epoch, log_stats=True)
```

The `log_stats=True` flag computes min/max/std in addition to mean for rollout metrics.

Sources: [robomimic/scripts/train.py:326-395]()

---

## Training Pipeline Configuration Table

Key configuration parameters that control the training pipeline:

| Parameter | Location | Default | Description |
|-----------|----------|---------|-------------|
| `train.seed` | `config.train` | 1 | Random seed for reproducibility |
| `train.num_epochs` | `config.train` | 2000 | Total number of training epochs |
| `train.batch_size` | `config.train` | 16 | Batch size for DataLoader |
| `train.num_data_workers` | `config.train` | 0 | Number of DataLoader workers |
| `epoch_every_n_steps` | `config.experiment` | None | Override epoch length (None = full dataset pass) |
| `validation_epoch_every_n_steps` | `config.experiment` | None | Override validation epoch length |
| `rollout.enabled` | `config.experiment.rollout` | True | Enable environment rollouts |
| `rollout.n` | `config.experiment.rollout` | 50 | Number of rollout episodes |
| `rollout.rate` | `config.experiment.rollout` | 50 | Rollout every N epochs |
| `rollout.warmstart` | `config.experiment.rollout` | 0 | Skip rollouts before this epoch |
| `rollout.horizon` | `config.experiment.rollout` | 400 | Maximum steps per rollout episode |
| `rollout.terminate_on_success` | `config.experiment.rollout` | True | Early termination on success |
| `validate` | `config.experiment` | False | Enable validation epochs |
| `render_video` | `config.experiment` | True | Record rollout videos |
| `video_skip` | `config.experiment` | 5 | Record every N frames |
| `save.enabled` | `config.experiment.save` | True | Enable checkpoint saving |
| `save.every_n_seconds` | `config.experiment.save` | None | Save every N seconds |
| `save.every_n_epochs` | `config.experiment.save` | 50 | Save every N epochs |
| `save.epochs` | `config.experiment.save` | [] | List of specific epochs to save |
| `save.on_best_validation` | `config.experiment.save` | False | Save on best validation loss |
| `save.on_best_rollout_return` | `config.experiment.save` | False | Save on best rollout return |
| `save.on_best_rollout_success_rate` | `config.experiment.save` | True | Save on best rollout success |
| `hdf5_cache_mode` | `config.train` | "low_dim" | Dataset caching: "all", "low_dim", None |
| `hdf5_normalize_obs` | `config.train` | False | Compute and apply observation normalization |

Sources: [robomimic/scripts/train.py:45-463]()

---

## Complete Training Pipeline Sequence

```mermaid
sequenceDiagram
    participant Main as train.py main()
    participant Train as train() function
    participant ObsUtils as ObsUtils
    participant FileUtils as FileUtils
    participant DataLoader as PyTorch DataLoader
    participant Model as Algo model
    participant Env as Environment
    
    Main->>Train: Call with config, device
    Train->>Train: Set random seeds
    Train->>ObsUtils: initialize_obs_utils_with_config()
    ObsUtils-->>Train: Global registries populated
    
    Train->>FileUtils: get_env_metadata_from_dataset()
    FileUtils-->>Train: env_meta, shape_meta
    
    Train->>Env: create_env_from_metadata()
    Env-->>Train: Environment instances
    
    Train->>DataLoader: load_data_for_training()
    DataLoader-->>Train: trainset, validset
    
    Train->>Model: algo_factory()
    Model-->>Train: Initialized model
    
    loop For each epoch
        Train->>Train: run_epoch(train_loader)
        Train->>Train: run_epoch(valid_loader) [if validate]
        
        alt Rollout conditions met
            Train->>Model: Wrap as RolloutPolicy
            Train->>Env: rollout_with_stats()
            Env-->>Train: Performance metrics
        end
        
        alt Save conditions met
            Train->>FileUtils: save_model()
            FileUtils-->>Train: Checkpoint saved
        end
        
        Train->>FileUtils: save_model(last.pth)
    end
    
    Train->>Main: Training complete
```

**Diagram: Complete training pipeline sequence**

Sources: [robomimic/scripts/train.py:45-463]()

---

## Summary

The training pipeline (`train.py`) orchestrates all components of the robomimic framework into a cohesive workflow:

1. **Initialization**: Sets up observation processing, loads datasets, creates environments, and instantiates models from configuration
2. **Training Loop**: Executes `run_epoch()` for gradient steps with automatic batch processing and normalization
3. **Validation**: Periodically evaluates on held-out data to track generalization
4. **Rollout Evaluation**: Runs policy in actual environments to measure task performance
5. **Checkpointing**: Saves models based on time, performance metrics, or specific epochs

The pipeline is fully configuration-driven, allowing experiments to be reproduced from JSON files without code changes. All major hyperparameters, save conditions, and evaluation settings are controllable through the config system.

Sources: [robomimic/scripts/train.py:1-568](), [robomimic/utils/train_utils.py:1-744]()

---

# Page: Action Configuration

# Action Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/action_configs.md](docs/tutorials/action_configs.md)
- [robomimic/config/base_config.py](robomimic/config/base_config.py)
- [robomimic/config/gl_config.py](robomimic/config/gl_config.py)

</details>



The action configuration system in robomimic provides fine-grained control over heterogeneous action spaces, enabling different action components to be normalized and processed independently. This is essential for robot manipulation tasks where actions may consist of multiple components with different physical meanings (e.g., end-effector position, rotation, gripper state) that require different normalization schemes or format conversions.

For information about the overall training configuration system, see [Configuration System](#6.1). For details on the training pipeline that uses these configurations, see [Training Pipeline](#6.2).

## Configuration Structure

The action configuration consists of two main components defined in the training configuration:

1. **`train.action_keys`**: An ordered list of action component keys that will be concatenated into a single action vector
2. **`train.action_config`**: A dictionary mapping each action key to its processing specifications

The basic structure in [robomimic/config/base_config.py:206-227]():

```python
# List of action keys in concatenation order
self.train.action_keys = ["actions"]

# Processing specifications for each action key
self.train.action_config = {
    "actions": {
        "normalization": None
    }
}
```

### Multi-Component Action Spaces

For tasks with structured action spaces, multiple action keys can be specified:

```python
# Example: End-effector control with position and rotation
config.train.action_keys = ["action/eef_pos", "action/eef_rot"]

config.train.action_config = {
    "action/eef_pos": {
        "normalization": "min_max"
    },
    "action/eef_rot": {
        "normalization": None,
        "format": "rot_6d",
        "convert_at_runtime": "rot_axis_angle"
    }
}
```

**Important**: The order in `action_keys` determines the concatenation order and must remain consistent across training and deployment.

**Sources**: [robomimic/config/base_config.py:206-227](), [docs/tutorials/action_configs.md:1-132]()

## Normalization Methods

The action configuration system supports three normalization methods for action components:

| Method | Description | Use Case | Configuration |
|--------|-------------|----------|---------------|
| `None` | No normalization (unit scale, zero offset) | Actions already in desired range | `"normalization": None` |
| `"min_max"` | Scales to range [-1, 1] | Bounded action components (positions) | `"normalization": "min_max"` |
| `"gaussian"` | Zero mean, unit variance | Unbounded components | `"normalization": "gaussian"` |

### Min-Max Normalization

Transforms actions to the range [-0.999999, 0.999999] for numerical stability:

```
scale = (input_max - input_min) / (output_max - output_min)
offset = input_min - scale * output_min
normalized_action = (action - offset) / scale
```

**Stability handling**: Ranges smaller than 1e-4 are not scaled to avoid division by near-zero values.

### Gaussian Normalization

Standardizes actions to zero mean and unit variance:

```
normalized_action = (action - mean) / (std + epsilon)
```

**Stability handling**: Distributions with standard deviation smaller than 1e-6 are not scaled.

**Sources**: [docs/tutorials/action_configs.md:45-73]()

## Rotation Format Conversion

The action configuration system supports runtime conversion of rotation representations, particularly for converting 6D rotation representations (as proposed in [Zhou et al., 2019](https://arxiv.org/abs/1812.07035)) to other formats.

### Supported Conversions

```mermaid
graph LR
    ROT6D["rot_6d<br/>(6 dimensions)"]
    AXIS["rot_axis_angle<br/>(3 dimensions)"]
    EULER["rot_euler<br/>(3 dimensions)"]
    
    ROT6D -->|"convert_at_runtime"| AXIS
    ROT6D -->|"convert_at_runtime"| EULER
    ROT6D -->|"default"| AXIS
```

**6D to Axis-Angle Conversion**:
```python
config.train.action_config = {
    "action/eef_rot": {
        "normalization": None,
        "format": "rot_6d",  # Format in dataset/predictions
        "convert_at_runtime": "rot_axis_angle"  # Runtime conversion
    }
}
```

**6D to Euler Conversion**:
```python
config.train.action_config = {
    "action/eef_rot": {
        "normalization": None,
        "format": "rot_6d",
        "convert_at_runtime": "rot_euler"
    }
}
```

**Default behavior**: If `convert_at_runtime` is not specified, 6D rotations are converted to axis-angle format by default.

**Sources**: [docs/tutorials/action_configs.md:68-95]()

## Data Flow and Processing Pipeline

The following diagram shows how action configurations flow through the system from configuration to normalized predictions:

### Action Processing Pipeline

```mermaid
graph TB
    Config["Config<br/>train.action_keys<br/>train.action_config"]
    Dataset["SequenceDataset<br/>HDF5 dataset loading"]
    Stats["Compute Statistics<br/>min, max, mean, std<br/>per action component"]
    
    subgraph "Training Time"
        RawActions["Raw Actions<br/>from dataset"]
        Normalize["Normalize Actions<br/>apply scale/offset<br/>per component"]
        Concat["Concatenate<br/>in action_keys order"]
        Model["Model Prediction<br/>(normalized space)"]
    end
    
    subgraph "Deployment Time"
        Policy["RolloutPolicy<br/>stores normalization stats"]
        Denorm["Denormalize Actions<br/>inverse transform"]
        Convert["Convert Rotation Format<br/>rot_6d -> axis_angle/euler"]
        Env["Environment<br/>execute actions"]
    end
    
    Config --> Dataset
    Dataset --> Stats
    Stats --> RawActions
    
    RawActions --> Normalize
    Normalize --> Concat
    Concat --> Model
    
    Model --> Policy
    Stats --> Policy
    Policy --> Denorm
    Denorm --> Convert
    Convert --> Env
    
    Config -.->|"defines processing"| Normalize
    Config -.->|"defines processing"| Convert
```

### Configuration to Code Entities

```mermaid
graph TB
    subgraph "Configuration Space"
        ActionKeys["train.action_keys<br/>List[str]"]
        ActionConfig["train.action_config<br/>Dict[str, Dict]"]
        NormMethod["normalization<br/>None | 'min_max' | 'gaussian'"]
        RotFormat["format<br/>'rot_6d'"]
        ConvertRT["convert_at_runtime<br/>'rot_axis_angle' | 'rot_euler'"]
    end
    
    subgraph "Dataset Processing"
        SeqDataset["SequenceDataset<br/>robomimic.utils.dataset"]
        ProcessBatch["process_batch_for_training<br/>robomimic.utils.train_utils"]
        NormStats["normalization statistics<br/>min, max, mean, std"]
    end
    
    subgraph "Model Interface"
        Algo["Algo base class<br/>robomimic.algo.algo"]
        ProcessActions["process_actions<br/>normalize + concatenate"]
        ModelOutput["action predictions<br/>(normalized)"]
    end
    
    subgraph "Deployment"
        RolloutPolicy["RolloutPolicy<br/>robomimic.utils.file_utils"]
        ActionConverter["TorchUtils.convert_action_format<br/>robomimic.utils.torch_utils"]
        EnvActions["environment actions<br/>(denormalized + converted)"]
    end
    
    ActionKeys --> ProcessBatch
    ActionConfig --> ProcessBatch
    NormMethod --> NormStats
    
    SeqDataset --> ProcessBatch
    ProcessBatch --> NormStats
    NormStats --> Algo
    
    Algo --> ProcessActions
    ProcessActions --> ModelOutput
    
    ModelOutput --> RolloutPolicy
    NormStats --> RolloutPolicy
    ConvertRT --> ActionConverter
    RolloutPolicy --> ActionConverter
    ActionConverter --> EnvActions
```

**Sources**: [robomimic/config/base_config.py:206-227](), [docs/tutorials/action_configs.md:155-173]()

## Configuration Examples

### Example 1: Simple Single-Component Actions

Default configuration for single action component without normalization:

```python
config.train.action_keys = ["actions"]
config.train.action_config = {
    "actions": {
        "normalization": None
    }
}
```

### Example 2: End-Effector Position and Rotation

Configuration for robot manipulation with separate position and rotation control:

```python
config.train.action_keys = ["action/eef_pos", "action/eef_rot"]
config.train.action_config = {
    "action/eef_pos": {
        "normalization": "min_max"  # Position bounded, use [-1, 1]
    },
    "action/eef_rot": {
        "normalization": "gaussian"  # Rotation unbounded, use z-score
    }
}
```

### Example 3: Multi-Component with Rotation Conversion

Configuration with position, rotation (6D to axis-angle), and gripper:

```python
config.train.action_keys = ["action/eef_pos", "action/eef_rot", "action/gripper"]
config.train.action_config = {
    "action/eef_pos": {
        "normalization": "min_max"
    },
    "action/eef_rot": {
        "normalization": None,
        "format": "rot_6d",
        "convert_at_runtime": "rot_axis_angle"
    },
    "action/gripper": {
        "normalization": None  # Already in [-1, 1]
    }
}
```

### Example 4: 6D Rotation to Euler

Alternative rotation format conversion:

```python
config.train.action_keys = ["action/eef_rot"]
config.train.action_config = {
    "action/eef_rot": {
        "normalization": None,
        "format": "rot_6d",
        "convert_at_runtime": "rot_euler"  # Convert to Euler angles
    }
}
```

**Sources**: [docs/tutorials/action_configs.md:95-132]()

## Implementation Details

### Normalization Statistics Computation

The system computes normalization statistics across the entire training dataset for each action component independently:

```mermaid
graph LR
    Dataset["Dataset<br/>all trajectories"]
    Split["Split by action_keys"]
    Compute["Compute per component:<br/>min, max, mean, std"]
    Store["Store in<br/>normalization_stats"]
    
    Dataset --> Split
    Split --> Compute
    Compute --> Store
```

### Action Processing Order

1. **Dataset Loading**: Raw actions loaded from HDF5 dataset
2. **Statistics Computation**: Min/max/mean/std computed per action component
3. **Training Normalization**: Actions normalized using computed statistics and specified method
4. **Concatenation**: Normalized components concatenated in `action_keys` order
5. **Model Training**: Model trained on normalized concatenated actions
6. **Deployment Denormalization**: Model predictions denormalized using inverse transform
7. **Format Conversion**: Rotation formats converted if `convert_at_runtime` specified
8. **Environment Execution**: Final actions executed in environment

### Numerical Stability Considerations

**Min-Max Normalization**:
- Ranges smaller than 1e-4 are not scaled (treated as constant)
- Output range is [-0.999999, 0.999999] to avoid boundary issues

**Gaussian Normalization**:
- Standard deviations smaller than 1e-6 are not scaled (treated as constant)
- Epsilon (typically 1e-8) added to denominator to prevent division by zero

### Configuration Compatibility

The action configuration system integrates with:
- **SequenceDataset**: Computes statistics during dataset initialization
- **Algo classes**: Process actions during training using normalization stats
- **RolloutPolicy**: Stores and applies denormalization during deployment
- **Diffusion Policy**: Requires actions normalized to [-1, 1] (use `min_max`)

**Sources**: [robomimic/config/base_config.py:206-227](), [docs/tutorials/action_configs.md:145-173]()

## Best Practices

### Action Component Ordering

- **Consistency**: Maintain the same order in `action_keys` across training and deployment
- **Documentation**: Document the expected order in configuration files
- **Concatenation**: Remember that components are concatenated in the specified order

### Normalization Selection Guidelines

| Action Type | Recommended Normalization | Rationale |
|-------------|--------------------------|-----------|
| Position (bounded) | `min_max` | Maps to [-1, 1] range, matches typical NN output |
| Rotation | `gaussian` or `None` | Depends on representation; 6D often doesn't need normalization |
| Gripper state | `None` | Often already in [-1, 1] for open/close |
| Velocity | `gaussian` | Unbounded, benefits from standardization |
| Force/torque | `gaussian` | Distribution-based normalization useful |

### Rotation Representation

- **6D Representation**: More stable for learning than quaternions or Euler angles
- **Conversion**: Convert to axis-angle or Euler only at deployment time if environment requires it
- **Default**: System defaults to axis-angle if `convert_at_runtime` not specified

### Debugging Tips

- **Check statistics**: Verify min/max/mean/std values make sense for your data
- **Action ranges**: Ensure denormalized actions fall within environment's expected ranges
- **Order consistency**: Verify `action_keys` order matches dataset structure
- **Format mismatches**: Ensure rotation format matches what environment expects

**Sources**: [docs/tutorials/action_configs.md:133-154]()

---

# Page: Hyperparameter Scanning

# Hyperparameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/datasets/robomimic_v0.1.md](docs/datasets/robomimic_v0.1.md)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/hyperparam_scan.md](docs/tutorials/hyperparam_scan.md)
- [setup.py](setup.py)

</details>



## Overview

Hyperparameter tuning is an essential process for optimizing model performance in robomimic. This document explains how to systematically explore hyperparameter spaces using robomimic's hyperparameter scanning utilities. These tools allow you to efficiently generate and manage multiple training configurations with different hyperparameter settings, making it easy to find optimal model parameters for your specific task.

For information about the broader configuration system, see [Configuration System](#6.1).

## Hyperparameter Tuning Architecture

Robomimic employs a configuration-based hyperparameter tuning system centered around the `ConfigGenerator` class. This system facilitates the generation of multiple configuration files from a base configuration, with each configuration representing a unique combination of hyperparameters.

```mermaid
flowchart TD
    A["Base Config JSON"] --> B["ConfigGenerator"]
    B --> |"generate()"| C["Generated Config Files"]
    B --> |"generate()"| D["Shell Script"]
    
    C --> |"json1"| E["Training Run 1"]
    C --> |"json2"| F["Training Run 2"]
    C --> |"json3"| G["Training Run 3"]
    
    D --> E
    D --> F
    D --> G
    
    H["meta section"] --> C
    
    I["hyperparameter values"] --> B
```

The hyperparameter tuning workflow involves four key steps:
1. Creating a base configuration JSON file
2. Initializing a ConfigGenerator with the base configuration
3. Specifying hyperparameters to tune using the `add_param` method
4. Generating configuration files and a shell script to launch training runs

Each generated configuration contains metadata about the hyperparameter scan in its `meta` section, which is used by logging systems (like wandb) to track experiments.

Sources: [robomimic/config/base_config.py:275-286](), [docs/tutorials/hyperparam_scan.md:1-294]()

## Hyperparameter Configuration Structure

The `meta` section in the `BaseConfig` class is specifically designed to store hyperparameter scan information:

```mermaid
classDiagram
    class BaseConfig {
        +experiment
        +train
        +algo
        +observation
        +meta
        +experiment_config()
        +train_config()
        +algo_config()
        +observation_config()
        +meta_config()
    }
    
    class Meta {
        +hp_base_config_file
        +hp_keys
        +hp_values
    }
    
    BaseConfig --> Meta : contains
    
    note for Meta "Stores hyperparameter\nscan information"
```

The `meta` section stores three key pieces of information:
- `hp_base_config_file`: Path to the original base configuration file
- `hp_keys`: List of configuration keys that were modified
- `hp_values`: List of values corresponding to the keys

This metadata is automatically populated by the hyperparameter config generator and is used by logging systems to set job tags and track experiment progress.

Sources: [robomimic/config/base_config.py:275-286]()

## Step-by-Step Guide to Hyperparameter Tuning

### Step 1: Create a Base Configuration JSON

Start by creating a base configuration file that will serve as the template for all generated configurations. This file should contain settings that are common across all variants.

```bash
# Example: Copy a template configuration
cp ../exps/templates/bc.json /path/to/base.json
```

The base configuration should contain core settings like algorithm name, dataset path, and output directory.

Sources: [docs/tutorials/hyperparam_scan.md:11-32]()

### Step 2: Create a Configuration Generator

Initialize a `ConfigGenerator` object with your base configuration:

```python
import robomimic.utils.hyperparam_utils as HyperparamUtils

generator = HyperparamUtils.ConfigGenerator(
    base_config_file="/path/to/base.json",
    script_file="/path/to/output_script.sh"
)
```

The `script_file` parameter specifies where the bash script for launching training runs will be saved.

Sources: [docs/tutorials/hyperparam_scan.md:115-154]()

### Step 3: Define Hyperparameters to Tune

Use the `add_param` method to specify which hyperparameters to tune and what values to explore:

```mermaid
flowchart TD
    A["generator.add_param()"] --> B{{"Parameters"}}
    
    B --> C["key: Full config parameter path"]
    B --> D["name: Short name for parameter"]
    B --> E["group: Group identifier"]
    B --> F["values: List of values to try"]
    B --> G["value_names: Optional short names"]
    
    H["Example: Learning Rate"] --> |"key='algo.optim_params.policy.learning_rate.initial'\nname='lr'\nvalues=[1e-3, 1e-4]"| A
    I["Example: Network Architecture"] --> |"key='algo.actor_layer_dims'\nname='net'\nvalues=[[1024, 1024], [512, 512]]"| A
```

The `group` parameter is particularly important:
- Hyperparameters with the same `group` value are swept together
- Hyperparameters with different `group` values are swept as a Cartesian product

For example:

```python
# Sweep learning rates
generator.add_param(
    key="algo.optim_params.policy.learning_rate.initial",
    name="lr",
    group=1,
    values=[1e-3, 1e-4]
)

# Sweep network architectures
generator.add_param(
    key="algo.actor_layer_dims",
    name="net",
    group=2,
    values=[[1024, 1024], [512, 512]],
    value_names=["2x1024", "2x512"]
)
```

This example will generate 4 configurations (2 learning rates × 2 network architectures).

Sources: [docs/tutorials/hyperparam_scan.md:154-269]()

### Step 4: Generate Configuration Files

Finally, generate the configuration files and launch script:

```python
generator.generate()
```

This creates:
1. Multiple configuration JSON files, one for each hyperparameter combination
2. A shell script containing commands to run training with each configuration

The generated configuration files will include metadata about the hyperparameter sweep in their `meta` section.

Sources: [docs/tutorials/hyperparam_scan.md:271-300]()

## Best Practices for Hyperparameter Tuning

### Common Hyperparameters to Tune

Depending on the algorithm, consider tuning these hyperparameters:

| Category | Hyperparameter | Config Key |
|----------|---------------|------------|
| Optimization | Learning rate | `algo.optim_params.*.learning_rate.initial` |
| Optimization | Batch size | `train.batch_size` |
| Network | Layer dimensions | `algo.actor_layer_dims` |
| Network | RNN settings | `algo.rnn.hidden_dim`, `algo.rnn.horizon` |
| Algorithm-specific | GMM components | `algo.gmm.num_modes` |
| Training | Sequence length | `train.seq_length` |

### Handling Fixed Parameters

For parameters that should be fixed (not swept), use an empty name string and a single value:

```python
# Set a fixed parameter
generator.add_param(
    key="algo.rnn.enabled",
    name="",
    group=0,
    values=[True]
)
```

The empty name ensures this parameter doesn't affect the experiment naming.

Sources: [docs/tutorials/hyperparam_scan.md:165-201]()

### Enabling Wandb Logging

To track hyperparameter experiments with wandb:

```python
generator.add_param(
    key="experiment.logging.log_wandb",
    name="",
    group=-1,
    values=[True]
)

generator.add_param(
    key="experiment.logging.wandb_proj_name",
    name="",
    group=-1,
    values=["your_project_name"]
)
```

This allows you to visualize and compare the performance of different hyperparameter configurations in the wandb interface.

Sources: [robomimic/config/base_config.py:86-89](), [docs/tutorials/hyperparam_scan.md:202-214]()

## Example of a Complete Hyperparameter Scan

Here's an example of a complete hyperparameter scan for a BC-RNN model:

```python
import robomimic.utils.hyperparam_utils as HyperparamUtils

def make_generator(config_file, script_file):
    generator = HyperparamUtils.ConfigGenerator(
        base_config_file=config_file,
        script_file=script_file
    )
    
    # Enable RNN
    generator.add_param(
        key="algo.rnn.enabled",
        name="",
        group=0,
        values=[True]
    )
    
    # Set sequence length
    generator.add_param(
        key="train.seq_length",
        name="",
        group=0,
        values=[10]
    )
    
    # Sweep learning rates
    generator.add_param(
        key="algo.optim_params.policy.learning_rate.initial",
        name="lr",
        group=1,
        values=[1e-3, 1e-4]
    )
    
    # Sweep GMM vs non-GMM
    generator.add_param(
        key="algo.gmm.enabled",
        name="gmm",
        group=2,
        values=[True, False],
        value_names=["t", "f"]
    )
    
    # Sweep RNN hidden dimension and MLP architecture together
    generator.add_param(
        key="algo.rnn.hidden_dim",
        name="rnnd",
        group=3,
        values=[400, 1000]
    )
    generator.add_param(
        key="algo.actor_layer_dims",
        name="mlp",
        group=3,
        values=[[1024, 1024], []],
        value_names=["1024", "0"]
    )
    
    return generator
```

This example will generate 8 configurations (2 learning rates × 2 GMM options × 2 RNN architectures).

Sources: [docs/tutorials/hyperparam_scan.md:115-269]()

## Conclusion

Robomimic's hyperparameter tuning system provides a flexible and efficient way to explore different hyperparameter configurations. By following the four-step process outlined in this guide, you can systematically search for optimal hyperparameters for your specific tasks and datasets.

The generated configurations are automatically named based on the hyperparameters being tuned, making it easy to identify and compare different configurations. The included metadata allows for seamless integration with logging systems like wandb for tracking experiment results.

Remember to start with broader parameter ranges and then narrow down to promising regions as you gain more insights from your experiments.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/utils/file_utils.py](robomimic/utils/file_utils.py)

</details>



The robomimic framework provides a collection of utility functions that facilitate various operations throughout the codebase. These utilities handle common tasks related to file operations, PyTorch functionality, and general Python programming, making the core algorithms more readable and maintainable. This document covers the key utility modules and their functions, explaining how they support the broader robomimic ecosystem.

## Overview of Utility Modules

The robomimic utilities are organized into three primary modules:

```mermaid
graph TD
    A["Utilities"] --> B["File Utilities"]
    A --> C["PyTorch Utilities"]
    A --> D["Python Utilities"]
    
    B --> B1["Dataset Operations"]
    B --> B2["Checkpoint Management"]
    B --> B3["Download Functions"]
    
    C --> C1["Network Updates"]
    C --> C2["Optimization"]
    C --> C3["Device Management"]
    
    D --> D1["Class Introspection"]
    D --> D2["Dictionary Operations"]
```

Sources: [robomimic/utils/file_utils.py:1-4](), [robomimic/utils/torch_utils.py:1-3](), [robomimic/utils/python_utils.py:1-3]()

## File Utilities

The `file_utils.py` module provides functions for working with files, particularly HDF5 dataset handling and model checkpoint operations.

### HDF5 Dataset Utilities

These functions help manipulate and extract information from the HDF5 datasets used throughout robomimic:

```mermaid
flowchart LR
    A["HDF5 File"] --> B["get_env_metadata_from_dataset()"]
    A --> C["get_shape_metadata_from_dataset()"]
    A --> D["create_hdf5_filter_key()"]
    A --> E["get_demos_for_filter_key()"]
    
    B --> F["Environment Metadata"]
    C --> G["Shape Metadata"]
    D --> H["Filter Keys in HDF5"]
    E --> I["Demo Keys"]
    
    subgraph "Metadata Extraction"
        F
        G
    end
    
    subgraph "Data Filtering"
        H
        I
    end
```

Sources: [robomimic/utils/file_utils.py:27-85](), [robomimic/utils/file_utils.py:88-172]()

Key functions include:

- `get_env_metadata_from_dataset`: Extracts environment metadata from an HDF5 dataset, including environment name, type, and configuration parameters.
- `get_shape_metadata_from_dataset`: Retrieves information about observation and action shapes from a dataset.
- `create_hdf5_filter_key`: Creates a named subset of demonstrations in an HDF5 file for training on specific subsets.
- `get_demos_for_filter_key`: Retrieves the demonstration keys associated with a particular filter key.

### Checkpoint Management

The checkpoint utilities provide functions to load, restore, and extract information from saved model checkpoints:

```mermaid
flowchart TD
    A["Checkpoint File"] --> B["load_dict_from_checkpoint()"]
    B --> C["maybe_dict_from_checkpoint()"]
    
    C --> D["algo_name_from_checkpoint()"]
    C --> E["config_from_checkpoint()"]
    C --> F["policy_from_checkpoint()"]
    C --> G["env_from_checkpoint()"]
    
    D --> H["Algorithm Name"]
    E --> I["Config Object"]
    F --> J["Policy Object"]
    G --> K["Environment Object"]
    
    subgraph "Restored Objects"
        H
        I
        J
        K
    end
```

Sources: [robomimic/utils/file_utils.py:175-465]()

Key functions include:

- `load_dict_from_checkpoint`: Loads a checkpoint dictionary from a file.
- `policy_from_checkpoint`: Restores a trained policy from a checkpoint.
- `env_from_checkpoint`: Creates an environment using metadata from a checkpoint.
- `config_from_checkpoint`: Restores configuration from a checkpoint.
- `algo_name_from_checkpoint`: Extracts the algorithm name from a checkpoint.

Example usage pattern:

```python
# Load a trained policy
model, _ = file_utils.policy_from_checkpoint(ckpt_path="path/to/model.pth")

# Create the corresponding environment
env, _ = file_utils.env_from_checkpoint(ckpt_path="path/to/model.pth")

# Use the model for inference
obs = env.reset()
action = model(obs)
```

### Download Utilities

The download utilities help retrieve datasets and models from remote sources:

- `download_url`: Downloads a file from a URL with a progress bar.
- `download_file_from_hf`: Downloads a file from a Hugging Face repository.

Sources: [robomimic/utils/file_utils.py:468-557]()

## PyTorch Utilities

The `torch_utils.py` module provides PyTorch-specific utilities for network operations, optimization, and device management.

### Network Update Utilities

```mermaid
flowchart LR
    A["Source Network"] --> B["soft_update()"]
    A --> C["hard_update()"]
    
    D["Target Network"] --> B
    D --> C
    
    B --> E["Target = (1-τ)·Target + τ·Source"]
    C --> F["Target = Source"]
```

Sources: [robomimic/utils/torch_utils.py:9-33]()

- `soft_update`: Performs a soft update between two networks using the formula `target = target * (1 - tau) + source * tau`.
- `hard_update`: Copies parameters from a source network to a target network.

These functions are particularly useful in reinforcement learning algorithms that maintain target networks, such as BCQ, CQL, and TD3-BC.

### Optimization Utilities

```mermaid
flowchart TD
    A["Config Parameters"] --> B["optimizer_from_optim_params()"]
    A --> C["lr_scheduler_from_optim_params()"]
    
    B --> D["torch.optim.Optimizer"]
    C --> E["torch.optim.lr_scheduler"]
    
    F["Network Loss"] --> G["backprop_for_loss()"]
    G --> H["Gradient Update"]
```

Sources: [robomimic/utils/torch_utils.py:89-204]()

- `optimizer_from_optim_params`: Creates a PyTorch optimizer from configuration parameters.
- `lr_scheduler_from_optim_params`: Creates a learning rate scheduler from configuration parameters.
- `backprop_for_loss`: Handles backpropagation including gradient clipping and norm computation.

### Device Management and Misc Utilities

- `get_torch_device`: Determines the appropriate device (CPU/GPU) for computation.
- `reparameterize`: Implements the reparameterization trick for variational autoencoders.
- `maybe_no_grad`: A conditional wrapper for `torch.no_grad()` context.

Sources: [robomimic/utils/torch_utils.py:36-52](), [robomimic/utils/torch_utils.py:55-86](), [robomimic/utils/torch_utils.py:207-224]()

## Python Utilities

The `python_utils.py` module provides general-purpose utilities for Python programming:

- `get_class_init_kwargs`: Retrieves the keyword arguments for a class's `__init__` method.
- `extract_subset_dict`: Extracts a subset of keys from a dictionary.
- `extract_class_init_kwargs_from_dict`: Filters a dictionary to only include valid initialization parameters for a class.

```mermaid
flowchart TD
    A["Python Class"] --> B["get_class_init_kwargs()"]
    B --> C["__init__ Parameters"]
    
    D["Dictionary"] --> E["extract_subset_dict()"]
    E --> F["Filtered Dictionary"]
    
    A --> G["extract_class_init_kwargs_from_dict()"]
    D --> G
    G --> H["Dictionary with Valid Class Parameters"]
```

Sources: [robomimic/utils/python_utils.py:9-72]()

These utilities are primarily used for processing configuration dictionaries and instantiating classes with the correct parameters.

## Integration with robomimic Components

The utility functions integrate with other components of the robomimic framework as shown below:

```mermaid
flowchart TB
    subgraph "Utilities"
        A["File Utilities"]
        B["PyTorch Utilities"]
        C["Python Utilities"]
    end
    
    subgraph "Core Components"
        D["Datasets"]
        E["Algorithms"]
        F["Environments"]
        G["Models"]
        H["Training Loop"]
    end
    
    A --> D
    A --> E
    A --> F
    
    B --> E
    B --> G
    B --> H
    
    C --> E
    C --> G
    C --> H
```

Sources: Based on mermaid diagrams provided in the input

### Key Use Cases

1. **Dataset Processing Pipeline**:
   - Extract environment metadata from datasets
   - Create filtered subsets of demonstrations
   - Load and process shape information for observation networks

2. **Model Checkpointing and Loading**:
   - Save and load model checkpoints
   - Restore trained policies for evaluation
   - Recreate environments matching saved models

3. **Training Optimization**:
   - Create optimizers and learning rate schedulers
   - Handle backpropagation and gradient updates
   - Manage network parameter updates (hard/soft)

4. **Configuration Management**:
   - Extract valid parameters for class initialization
   - Filter configuration dictionaries for specific components

## Summary

The utility modules in robomimic provide essential functionality that supports the core components of the framework. They handle common operations like file I/O, checkpoint management, network updates, and configuration processing, allowing the main algorithms to focus on their specific learning tasks.

For more information about how these utilities are used in specific components:
- See [Datasets](#3) for details on how dataset utilities are applied
- See [Training](#6) for information about the training pipeline that leverages these utilities
- See [Algorithms](#5) for algorithm implementations that use these utility functions

---

# Page: File Utilities and Checkpoints

# File Utilities and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/utils/file_utils.py](robomimic/utils/file_utils.py)

</details>



## Purpose and Scope

This document describes the file utilities system in robomimic, focusing on checkpoint management for loading trained models. The primary functionality includes loading trained policies from checkpoint files, restoring environment configurations, handling backward compatibility with older checkpoint formats, and extracting metadata from datasets. This system enables deployment of trained models and supports the evaluation pipeline.

For information about the training pipeline that creates these checkpoints, see [Training Pipeline](#6.2). For details about the `RolloutPolicy` wrapper used during deployment, see [Deployment & Evaluation](#7.1).

**Sources:** [robomimic/utils/file_utils.py:1-581]()

## Checkpoint Structure

Checkpoint files in robomimic are saved as PyTorch `.pth` files containing a dictionary with the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `model` | dict | Serialized model state including network weights and optimizer state |
| `config` | str | JSON-serialized configuration used during training |
| `algo_name` | str | Name of the algorithm (e.g., "bc", "hbc", "iris") |
| `shape_metadata` | dict | Shape information for observations and actions |
| `env_metadata` | dict | Environment configuration including `env_name`, `type`, and `env_kwargs` |
| `obs_normalization_stats` | dict (optional) | Mean/std statistics for normalizing observations |
| `action_normalization_stats` | dict (optional) | Mean/std statistics for normalizing actions |

The `shape_metadata` dictionary contains:
- `ac_dim`: Action space dimension
- `all_shapes`: Mapping from observation key to processed shape
- `all_obs_keys`: List of all observation modalities
- `use_images`: Boolean indicating presence of RGB observations
- `use_depths`: Boolean indicating presence of depth observations

**Sources:** [robomimic/utils/file_utils.py:188-445]()

### Checkpoint Loading Flow

```mermaid
flowchart TD
    CheckpointFile["Checkpoint File (.pth)"]
    LoadDict["load_dict_from_checkpoint()"]
    CheckpointDict["Checkpoint Dictionary"]
    
    ExtractAlgo["algo_name_from_checkpoint()"]
    ExtractConfig["config_from_checkpoint()"]
    ExtractShape["shape_metadata"]
    ExtractEnv["env_metadata"]
    ExtractNorm["*_normalization_stats"]
    
    UpdateConfig["update_config()"]
    ConfigFactory["config_factory()"]
    ObsUtilsInit["ObsUtils.initialize_obs_utils_with_config()"]
    AlgoFactory["algo_factory()"]
    Deserialize["model.deserialize()"]
    
    RolloutPolicy["RolloutPolicy wrapper"]
    DeployedPolicy["Deployed Policy<br/>with normalization"]
    
    CheckpointFile --> LoadDict
    LoadDict --> CheckpointDict
    
    CheckpointDict --> ExtractAlgo
    CheckpointDict --> ExtractConfig
    CheckpointDict --> ExtractShape
    CheckpointDict --> ExtractEnv
    CheckpointDict --> ExtractNorm
    
    ExtractConfig --> UpdateConfig
    UpdateConfig --> ConfigFactory
    ConfigFactory --> ObsUtilsInit
    
    ExtractAlgo --> AlgoFactory
    ExtractShape --> AlgoFactory
    ObsUtilsInit --> AlgoFactory
    
    AlgoFactory --> Deserialize
    CheckpointDict --> Deserialize
    
    Deserialize --> RolloutPolicy
    ExtractNorm --> RolloutPolicy
    RolloutPolicy --> DeployedPolicy
```

**Diagram: Policy Loading Workflow** - Shows the complete process of loading a trained policy from a checkpoint file, including configuration restoration, model instantiation, weight loading, and wrapping with normalization statistics.

**Sources:** [robomimic/utils/file_utils.py:373-444]()

## Loading Trained Policies

The primary entry point for loading a trained policy is `policy_from_checkpoint()`, which handles the complete restoration pipeline.

### Basic Usage

```python
from robomimic.utils.file_utils import policy_from_checkpoint

# Load policy from checkpoint
policy, ckpt_dict = policy_from_checkpoint(
    ckpt_path="/path/to/model.pth",
    device=torch.device("cuda:0"),
    verbose=True
)

# Use policy for inference
obs = env.reset()
action = policy(obs)
```

**Sources:** [robomimic/utils/file_utils.py:373-444]()

### Policy Loading Steps

The `policy_from_checkpoint()` function performs the following operations:

1. **Load Checkpoint Dictionary**: Uses `load_dict_from_checkpoint()` to read the `.pth` file, handling CPU/GPU device mapping automatically [robomimic/utils/file_utils.py:188-203]()

2. **Extract Algorithm and Config**: Retrieves the algorithm name and restores the configuration, applying backward compatibility updates [robomimic/utils/file_utils.py:226-244](), [robomimic/utils/file_utils.py:334-370]()

3. **Initialize Observation Utilities**: Calls `ObsUtils.initialize_obs_utils_with_config()` to populate global registries for modalities, encoders, and randomizers [robomimic/utils/file_utils.py:402]()

4. **Restore Normalization Statistics**: Extracts observation and action normalization statistics from the checkpoint, converting lists back to numpy arrays [robomimic/utils/file_utils.py:408-420]()

5. **Create Model Instance**: Uses `algo_factory()` to instantiate the algorithm class with the correct architecture [robomimic/utils/file_utils.py:427-433]()

6. **Deserialize Weights**: Loads the saved model weights using `model.deserialize()` [robomimic/utils/file_utils.py:434]()

7. **Wrap with RolloutPolicy**: Creates a `RolloutPolicy` wrapper that applies normalization during inference [robomimic/utils/file_utils.py:436-440]()

**Sources:** [robomimic/utils/file_utils.py:373-444]()

### RolloutPolicy Wrapper

The loaded policy is wrapped in a `RolloutPolicy` class that:
- Applies observation normalization using saved statistics before feeding to the model
- Applies inverse action normalization to convert model outputs to environment actions
- Maintains internal state for recurrent models
- Provides a simplified interface for environment interaction

This wrapper enables the model to work correctly during deployment even when observations and actions use different scales than during training.

**Sources:** [robomimic/utils/file_utils.py:436-440](), [robomimic/algo/__init__.py]()

## Environment Restoration

The `env_from_checkpoint()` function recreates the exact environment configuration used during training.

### Environment Metadata

Environment metadata stored in checkpoints includes:

```python
env_meta = {
    "env_name": "Lift",           # Environment name
    "type": 2,                     # EnvType enum value (e.g., ROBOSUITE_TYPE)
    "env_kwargs": {                # Environment constructor arguments
        "robots": "Panda",
        "controller_configs": {...},
        "has_renderer": False,
        # ... other env-specific kwargs
    }
}
```

**Sources:** [robomimic/utils/file_utils.py:447-489](), [robomimic/utils/file_utils.py:89-117]()

### Environment Creation Workflow

```mermaid
flowchart LR
    Checkpoint["Checkpoint File"]
    EnvMeta["env_metadata"]
    ShapeMeta["shape_metadata"]
    
    CreateEnv["EnvUtils.create_env_from_metadata()"]
    BaseEnv["Environment Instance<br/>(EnvRobosuite, etc.)"]
    
    Config["config_from_checkpoint()"]
    WrapEnv["EnvUtils.wrap_env_from_config()"]
    WrappedEnv["Wrapped Environment<br/>(with wrappers from config)"]
    
    Checkpoint --> EnvMeta
    Checkpoint --> ShapeMeta
    Checkpoint --> Config
    
    EnvMeta --> CreateEnv
    ShapeMeta --> CreateEnv
    CreateEnv --> BaseEnv
    
    BaseEnv --> WrapEnv
    Config --> WrapEnv
    WrapEnv --> WrappedEnv
```

**Diagram: Environment Restoration from Checkpoint** - Shows how environment metadata is extracted and used to recreate the exact environment configuration.

**Sources:** [robomimic/utils/file_utils.py:447-489]()

### Usage Example

```python
from robomimic.utils.file_utils import env_from_checkpoint, policy_from_checkpoint

# Restore environment from checkpoint
env, ckpt_dict = env_from_checkpoint(
    ckpt_path="/path/to/model.pth",
    render=True,                    # Enable on-screen rendering
    render_offscreen=False,
    verbose=True
)

# Load policy from same checkpoint (reuses ckpt_dict to avoid reloading)
policy, _ = policy_from_checkpoint(ckpt_dict=ckpt_dict)

# Run evaluation
obs = env.reset()
for step in range(500):
    action = policy(obs)
    obs, reward, done, info = env.step(action)
    if done:
        break
```

The function automatically:
- Forces `render_offscreen=True` if the model uses image observations
- Applies environment wrappers specified in the training configuration
- Handles environment-specific observation processing rules

**Sources:** [robomimic/utils/file_utils.py:447-489]()

## Configuration Backward Compatibility

The `update_config()` function ensures that checkpoints trained with older versions of robomimic can be loaded with newer versions.

### Legacy Configuration Migration

Prior to v0.2.0, robomimic used an `image` modality which was renamed to `rgb`. The update function automatically migrates old configurations:

```mermaid
flowchart TD
    OldConfig["Old Config<br/>modalities.obs.image"]
    FindObs["find_obs_dicts_recursively()"]
    
    CheckImage["Check for 'image' modality"]
    RenameRGB["Rename to 'rgb'"]
    
    OldEncoder["Old encoder config<br/>visual_feature_dimension<br/>visual_core<br/>spatial_softmax_kwargs"]
    
    NewEncoder["New encoder config<br/>core_class: VisualCore<br/>backbone_class<br/>pool_class<br/>obs_randomizer_class"]
    
    AddLowDim["Add default low_dim encoder"]
    UpdatedConfig["Updated Config<br/>backward compatible"]
    
    OldConfig --> FindObs
    FindObs --> CheckImage
    CheckImage -->|"found 'image'"| RenameRGB
    CheckImage --> OldEncoder
    
    OldEncoder --> NewEncoder
    NewEncoder --> AddLowDim
    RenameRGB --> AddLowDim
    AddLowDim --> UpdatedConfig
```

**Diagram: Configuration Backward Compatibility Migration** - Shows how old configuration formats are automatically updated when loading legacy checkpoints.

**Sources:** [robomimic/utils/file_utils.py:247-331]()

### Specific Migrations

The update function handles:

1. **Modality Renaming**: `image` → `rgb` [robomimic/utils/file_utils.py:276-279]()

2. **Encoder Structure Reorganization**:
   - `visual_feature_dimension` → `core_kwargs.feature_dimension`
   - `visual_core` → `core_kwargs.backbone_class`
   - `visual_core_kwargs` → `core_kwargs.backbone_kwargs`
   - `spatial_softmax_kwargs` → `core_kwargs.pool_kwargs`

3. **Default Additions**: Creates default `low_dim` encoder configuration [robomimic/utils/file_utils.py:323-331]()

The function recursively searches the configuration for observation dictionaries, handling nested structures like hierarchical algorithms (HBC, IRIS) that have separate planner and actor observation configurations.

**Sources:** [robomimic/utils/file_utils.py:247-331]()

## Dataset Metadata Utilities

File utilities include functions for extracting metadata from HDF5 datasets, which is essential for initializing training and creating environments.

### Environment Metadata Extraction

```python
from robomimic.utils.file_utils import get_env_metadata_from_dataset

env_meta = get_env_metadata_from_dataset(
    dataset_path="/path/to/dataset.hdf5",
    set_env_specific_obs_processors=True  # Configure ObsUtils for env-specific rules
)

# Returns:
# {
#     "env_name": "Lift",
#     "type": 2,
#     "env_kwargs": {...}
# }
```

This function reads the `env_args` attribute from the HDF5 file's root data group and optionally configures environment-specific observation processing rules.

**Sources:** [robomimic/utils/file_utils.py:89-117]()

### Shape Metadata Extraction

The `get_shape_metadata_from_dataset()` function extracts dimensional information about observations and actions:

```python
from robomimic.utils.file_utils import get_shape_metadata_from_dataset

shape_meta = get_shape_metadata_from_dataset(
    dataset_config=config.train.data[0],
    action_keys=["actions"],
    all_obs_keys=["robot0_eef_pos", "robot0_gripper_qpos", "agentview_image"],
    verbose=True
)

# Returns:
# {
#     "ac_dim": 7,
#     "all_shapes": {
#         "robot0_eef_pos": (3,),
#         "robot0_gripper_qpos": (2,),
#         "agentview_image": (3, 84, 84)  # processed shape after ObsUtils
#     },
#     "all_obs_keys": ["robot0_eef_pos", "robot0_gripper_qpos", "agentview_image"],
#     "use_images": True,
#     "use_depths": False
# }
```

The function:
- Sums dimensions across multiple action keys to compute `ac_dim`
- Uses `ObsUtils.get_processed_shape()` to determine shapes after modality-specific processing
- Detects presence of image and depth modalities using `ObsUtils.has_modality()`
- Handles language embeddings specially via `LangUtils.get_lang_emb_shape()`

**Sources:** [robomimic/utils/file_utils.py:120-185]()

### HDF5 Filter Keys

Filter keys enable creating named subsets of demonstrations within an HDF5 file. This is useful for train/validation splits or reporting statistics on specific trajectory subsets.

```python
from robomimic.utils.file_utils import create_hdf5_filter_key, get_demos_for_filter_key

# Create a filter key for training demos
ep_lengths = create_hdf5_filter_key(
    hdf5_path="/path/to/dataset.hdf5",
    demo_keys=["demo_0", "demo_1", "demo_2", "demo_5"],
    key_name="train"
)

# Later, retrieve demos for this filter
demo_keys = get_demos_for_filter_key(
    hdf5_path="/path/to/dataset.hdf5",
    filter_key="train"
)
# Returns: ["demo_0", "demo_1", "demo_2", "demo_5"]
```

Filter keys are stored under the `mask/` group in the HDF5 file as arrays of demonstration names.

**Sources:** [robomimic/utils/file_utils.py:28-86]()

## Utility Functions Reference

### Checkpoint Loading Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `load_dict_from_checkpoint(ckpt_path)` | Load raw checkpoint dictionary | `ckpt_dict` |
| `maybe_dict_from_checkpoint(ckpt_path, ckpt_dict)` | Helper that loads if dict not provided | `ckpt_dict` |
| `algo_name_from_checkpoint(ckpt_path, ckpt_dict)` | Extract algorithm name | `algo_name`, `ckpt_dict` |
| `config_from_checkpoint(algo_name, ckpt_path, ckpt_dict)` | Restore configuration object | `config`, `ckpt_dict` |
| `policy_from_checkpoint(device, ckpt_path, ckpt_dict)` | Restore trained policy | `RolloutPolicy`, `ckpt_dict` |
| `env_from_checkpoint(ckpt_path, ckpt_dict, env_name, render)` | Restore environment | `env`, `ckpt_dict` |

All functions accept either `ckpt_path` or `ckpt_dict` to avoid redundant disk reads when loading multiple components from the same checkpoint.

**Sources:** [robomimic/utils/file_utils.py:188-489]()

### Download Utilities

The file utilities also include functions for downloading datasets:

```python
from robomimic.utils.file_utils import download_url, download_file_from_hf

# Download from direct URL
download_url(
    url="https://example.com/dataset.hdf5",
    download_dir="/path/to/downloads",
    check_overwrite=True
)

# Download from Hugging Face
download_file_from_hf(
    repo_id="amandlek/mimicgen_datasets",
    filename="core/coffee_d0.hdf5",
    download_dir="/path/to/downloads",
    check_overwrite=True
)
```

Both functions:
- Display progress bars using `tqdm`
- Check for existing files and prompt for overwrite confirmation
- Handle errors gracefully

The `download_url()` function first verifies URL reachability using `url_is_alive()` before attempting download.

**Sources:** [robomimic/utils/file_utils.py:492-581]()

## Integration with Training Pipeline

The checkpoint system integrates tightly with the training pipeline:

```mermaid
flowchart LR
    Training["train.py"]
    SaveModel["save_model()"]
    
    Model["Trained Model"]
    Config["Training Config"]
    EnvMeta["Environment Metadata"]
    ShapeMeta["Shape Metadata"]
    NormStats["Normalization Stats"]
    
    Checkpoint["Checkpoint File<br/>model.pth"]
    
    LoadPolicy["policy_from_checkpoint()"]
    LoadEnv["env_from_checkpoint()"]
    
    DeployedSystem["Deployed Policy + Env"]
    Evaluation["Evaluation/Deployment"]
    
    Training --> SaveModel
    
    Model --> SaveModel
    Config --> SaveModel
    EnvMeta --> SaveModel
    ShapeMeta --> SaveModel
    NormStats --> SaveModel
    
    SaveModel --> Checkpoint
    
    Checkpoint --> LoadPolicy
    Checkpoint --> LoadEnv
    
    LoadPolicy --> DeployedSystem
    LoadEnv --> DeployedSystem
    DeployedSystem --> Evaluation
```

**Diagram: Checkpoint System Integration** - Shows how checkpoints bridge training and deployment phases by serializing all necessary components.

During training:
- The training script collects metadata from datasets and environments
- Observation and action normalization statistics are computed
- The `save_model()` function packages everything into a checkpoint

During deployment:
- File utilities restore the exact training configuration
- Normalization statistics ensure consistent preprocessing
- Environment metadata recreates the evaluation environment

**Sources:** [robomimic/utils/file_utils.py:1-581]()

## Common Patterns

### Loading and Evaluating a Policy

```python
from robomimic.utils.file_utils import policy_from_checkpoint, env_from_checkpoint
import numpy as np

# Load checkpoint components
policy, ckpt_dict = policy_from_checkpoint(
    ckpt_path="models/best_model.pth",
    verbose=True
)

# Reuse checkpoint dict to create environment
env, _ = env_from_checkpoint(
    ckpt_dict=ckpt_dict,
    render=True
)

# Run episodes
num_episodes = 10
success_count = 0

for ep in range(num_episodes):
    obs = env.reset()
    done = False
    
    while not done:
        # Policy handles normalization internally
        action = policy(obs)
        obs, reward, done, info = env.step(action)
    
    if info.get("success", False):
        success_count += 1

print(f"Success rate: {success_count / num_episodes * 100:.1f}%")
```

### Batch Processing Multiple Checkpoints

```python
import glob
from robomimic.utils.file_utils import policy_from_checkpoint

checkpoint_dir = "trained_models/"
checkpoint_paths = glob.glob(f"{checkpoint_dir}/*.pth")

for ckpt_path in checkpoint_paths:
    # Extract algorithm name without loading full checkpoint
    algo_name, ckpt_dict = algo_name_from_checkpoint(ckpt_path=ckpt_path)
    print(f"Checkpoint {ckpt_path} uses algorithm: {algo_name}")
    
    # Later, load policy using cached dict
    policy, _ = policy_from_checkpoint(ckpt_dict=ckpt_dict)
    # ... evaluate policy ...
```

**Sources:** [robomimic/utils/file_utils.py:188-489]()

---

# Page: Dataset Utilities

# Dataset Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/scripts/conversion/convert_robosuite.py](robomimic/scripts/conversion/convert_robosuite.py)
- [robomimic/scripts/dataset_states_to_obs.py](robomimic/scripts/dataset_states_to_obs.py)
- [robomimic/scripts/extract_action_dict.py](robomimic/scripts/extract_action_dict.py)
- [robomimic/scripts/filter_dataset_size.py](robomimic/scripts/filter_dataset_size.py)
- [robomimic/scripts/playback_dataset.py](robomimic/scripts/playback_dataset.py)

</details>



## Purpose and Scope

This page documents command-line utility scripts for dataset processing and manipulation in robomimic. These scripts provide standalone tools for visualizing, transforming, and preparing HDF5 datasets for training. For information about the HDF5 dataset structure itself, see [Dataset Structure](#3.2). For data loading during training, see [SequenceDataset and Loading](#3.3).

The utilities covered here include:
- **Playback and Visualization**: Replay demonstration trajectories and render videos
- **Observation Extraction**: Convert simulation states to observation modalities (images, depth, etc.)
- **Dataset Conversion**: Transform robosuite datasets to robomimic format
- **Filtering**: Create demonstration subsets by size
- **Action Dictionary Extraction**: Process actions into structured dictionaries with multiple rotation formats

## System Overview

The following diagram shows how dataset utilities fit into the data preparation pipeline:

```mermaid
graph TB
    subgraph "Raw Data Sources"
        RawRobosuite["Raw Robosuite Dataset<br/>demo.hdf5"]
        External["External Datasets<br/>(HuggingFace, Stanford)"]
    end
    
    subgraph "Dataset Utilities (scripts/)"
        ConvertScript["convert_robosuite.py<br/>- Add env metadata<br/>- Create train/val split<br/>- Add absolute actions"]
        StatesScript["dataset_states_to_obs.py<br/>- Extract observations<br/>- Render images/depth<br/>- Compute rewards/dones"]
        FilterScript["filter_dataset_size.py<br/>- Create demo subsets<br/>- Generate filter keys"]
        ActionScript["extract_action_dict.py<br/>- Extract pos/rot/gripper<br/>- Multiple rotation formats"]
        PlaybackScript["playback_dataset.py<br/>- Visualize trajectories<br/>- Generate videos<br/>- Validate datasets"]
    end
    
    subgraph "Processed Datasets"
        ProcessedHDF5["Processed HDF5<br/>- Standardized format<br/>- Train/val splits<br/>- Filter keys<br/>- Rich observations"]
    end
    
    subgraph "Training Pipeline"
        SequenceDataset["SequenceDataset<br/>PyTorch data loading"]
        Training["Training Loop<br/>train.py"]
    end
    
    RawRobosuite --> ConvertScript
    External --> FilterScript
    
    ConvertScript --> StatesScript
    StatesScript --> ProcessedHDF5
    ConvertScript --> ActionScript
    ActionScript --> ProcessedHDF5
    FilterScript --> ProcessedHDF5
    
    ProcessedHDF5 --> PlaybackScript
    PlaybackScript -.->|validation| ProcessedHDF5
    
    ProcessedHDF5 --> SequenceDataset
    SequenceDataset --> Training
```

Sources: [robomimic/scripts/playback_dataset.py:1-398](), [robomimic/scripts/dataset_states_to_obs.py:1-459](), [robomimic/scripts/conversion/convert_robosuite.py:1-121](), [robomimic/scripts/filter_dataset_size.py:1-88](), [robomimic/scripts/extract_action_dict.py:1-92]()

## Playback and Visualization

The `playback_dataset.py` script provides visualization and validation capabilities for HDF5 datasets. It can replay trajectories using the simulation environment or display stored observations directly.

### Core Functions

```mermaid
graph TB
    MainFunc["playback_dataset(args)<br/>[playback_dataset.py:207-310]"]
    
    EnvPlayback["playback_trajectory_with_env()<br/>[playback_dataset.py:88-162]<br/>- Load simulation states<br/>- Play actions open-loop<br/>- Render to video"]
    
    ObsPlayback["playback_trajectory_with_obs()<br/>[playback_dataset.py:164-205]<br/>- Read image observations<br/>- Read depth observations<br/>- Concatenate and write video"]
    
    CreateEnv["EnvUtils.create_env_from_metadata()<br/>Deserialize environment"]
    
    VideoWriter["imageio.get_writer()<br/>fps=20"]
    
    MainFunc --> CreateEnv
    MainFunc --> EnvPlayback
    MainFunc --> ObsPlayback
    
    EnvPlayback --> VideoWriter
    ObsPlayback --> VideoWriter
    
    CreateEnv --> EnvPlayback
```

Sources: [robomimic/scripts/playback_dataset.py:88-310]()

### Playback Modes

| Mode | Flag | Description | Use Case |
|------|------|-------------|----------|
| **Simulation State** | Default | Loads each state sequentially via `env.reset_to()` | Verify state consistency, render from environment |
| **Action Replay** | `--use-actions` | Plays actions open-loop from initial state | Test action reproducibility, detect divergence |
| **Observation Replay** | `--use-obs` | Reads stored image/depth observations | Visualize real-robot data, no environment needed |
| **First Frame Only** | `--first` | Shows only initial state of episodes | Visualize task initializations |

Sources: [robomimic/scripts/playback_dataset.py:17-61]()

### Command-Line Interface

**Basic usage with simulation rendering:**
```bash
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --render_image_names agentview robot0_eye_in_hand \
    --video_path /tmp/playback.mp4
```

**Action replay to test reproducibility:**
```bash
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --use-actions --render_image_names agentview \
    --video_path /tmp/action_playback.mp4
```

**Visualize stored observations (for real-robot data):**
```bash
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --use-obs --render_image_names agentview_image \
    --render_depth_names agentview_depth \
    --video_path /tmp/obs_trajectory.mp4
```

**Visualize task initializations:**
```bash
python playback_dataset.py --dataset /path/to/dataset.hdf5 \
    --first --render_image_names agentview \
    --video_path /tmp/task_inits.mp4
```

Sources: [robomimic/scripts/playback_dataset.py:35-61]()

### Implementation Details

The script implements two playback functions:

**`playback_trajectory_with_env()`** [robomimic/scripts/playback_dataset.py:88-162]():
- Loads initial state using `env.reset_to(initial_state)`
- For action replay: Calls `env.step(actions[i])` and checks for divergence by comparing resulting state with recorded state
- For state replay: Calls `env.reset_to({"states": states[i]})` for each timestep
- Renders using `env.render(mode="rgb_array", height=512, width=512, camera_name=cam_name)`
- Concatenates multiple camera views horizontally

**`playback_trajectory_with_obs()`** [robomimic/scripts/playback_dataset.py:164-205]():
- Reads observations directly from HDF5: `traj_grp["obs/{}".format(k)][i]`
- For depth observations: Normalizes using trajectory min/max values via `depth_to_rgb()`
- Concatenates image and depth observations horizontally
- Does not require environment instantiation

Sources: [robomimic/scripts/playback_dataset.py:88-205]()

## Observation Extraction

The `dataset_states_to_obs.py` script extracts observations from low-dimensional simulation states. This is essential for converting state-based robosuite datasets to observation-based datasets suitable for vision-based learning.

### Extraction Workflow

```mermaid
graph TB
    InputDataset["Input HDF5<br/>- Raw states<br/>- Actions<br/>- Model XML"]
    
    CreateEnv["create_env_for_data_processing()<br/>[env_utils.py]<br/>- Configure cameras<br/>- Set reward shaping<br/>- Enable depth"]
    
    ExtractTraj["extract_trajectory()<br/>[dataset_states_to_obs.py:64-168]<br/>For each state:<br/>1. env.reset_to(state)<br/>2. Get observations<br/>3. Compute reward<br/>4. Compute done signal"]
    
    GetCamera["get_camera_info()<br/>[dataset_states_to_obs.py:170-217]<br/>- Intrinsics (K matrix)<br/>- Extrinsics (R matrix)<br/>- Handle eye-in-hand"]
    
    WriteOutput["Output HDF5<br/>- obs (images, low-dim)<br/>- next_obs<br/>- rewards<br/>- dones<br/>- camera_info"]
    
    InputDataset --> CreateEnv
    CreateEnv --> ExtractTraj
    ExtractTraj --> GetCamera
    GetCamera --> WriteOutput
```

Sources: [robomimic/scripts/dataset_states_to_obs.py:64-354]()

### Observation Types

The script can extract multiple observation modalities:

| Modality | Configuration | Output |
|----------|--------------|--------|
| **Low-dimensional** | No camera names | Robot proprioception, object states |
| **RGB Images** | `--camera_names agentview` | `obs/agentview_image` (H, W, 3) uint8 |
| **Depth Images** | `--camera_names agentview --depth` | `obs/agentview_depth` (H, W, 1) float32 |
| **Multiple Cameras** | `--camera_names cam1 cam2` | Multiple image observations |

Sources: [robomimic/scripts/dataset_states_to_obs.py:13-18](), [robomimic/scripts/dataset_states_to_obs.py:226-233]()

### Done Signal Modes

The `--done_mode` parameter controls how the done signal is written:

| Mode | Behavior | Use Case |
|------|----------|----------|
| **0** | `done=1` when `s'` is success state | Sparse reward, episode-based RL |
| **1** | `done=1` at trajectory end | Dense reward, policy learning |
| **2** | Both: success state AND trajectory end | Hybrid approaches |

Implementation in [robomimic/scripts/dataset_states_to_obs.py:136-142]():
```python
done = False
if (done_mode == 1) or (done_mode == 2):
    done = done or (t == traj_len)  # End of trajectory
if (done_mode == 0) or (done_mode == 2):
    done = done or env.is_success()["task"]  # Success state
```

Sources: [robomimic/scripts/dataset_states_to_obs.py:20-22](), [robomimic/scripts/dataset_states_to_obs.py:136-142]()

### Camera Information Extraction

For robosuite environments, the script extracts camera calibration information:

**Intrinsics (K matrix)**: [robomimic/scripts/dataset_states_to_obs.py:192]()
```python
K = env.get_camera_intrinsic_matrix(
    camera_name=cam_name, 
    camera_height=camera_height, 
    camera_width=camera_width
)
```

**Extrinsics (R matrix)**: [robomimic/scripts/dataset_states_to_obs.py:193]()
- Camera pose in world frame
- For eye-in-hand cameras: Converts to robot EEF frame [robomimic/scripts/dataset_states_to_obs.py:194-212]()

This information is stored as JSON in episode attributes: `ep_data_grp.attrs["camera_info"]`

Sources: [robomimic/scripts/dataset_states_to_obs.py:170-217](), [robomimic/scripts/dataset_states_to_obs.py:336-338]()

### Usage Examples

**Extract low-dimensional observations:**
```bash
python dataset_states_to_obs.py \
    --dataset /path/to/demo.hdf5 \
    --output_name low_dim.hdf5 \
    --done_mode 2
```

**Extract 84x84 RGB images:**
```bash
python dataset_states_to_obs.py \
    --dataset /path/to/demo.hdf5 \
    --output_name image.hdf5 \
    --camera_names agentview robot0_eye_in_hand \
    --camera_height 84 --camera_width 84 \
    --done_mode 2
```

**Extract images with depth:**
```bash
python dataset_states_to_obs.py \
    --dataset /path/to/demo.hdf5 \
    --output_name depth.hdf5 \
    --camera_names agentview robot0_eye_in_hand \
    --camera_height 84 --camera_width 84 \
    --depth --done_mode 2
```

**Space-saving options (no next_obs, with compression):**
```bash
python dataset_states_to_obs.py \
    --dataset /path/to/demo.hdf5 \
    --output_name image.hdf5 \
    --camera_names agentview robot0_eye_in_hand \
    --camera_height 84 --camera_width 84 \
    --compress --exclude-next-obs
```

Sources: [robomimic/scripts/dataset_states_to_obs.py:27-48]()

## Dataset Conversion

The `convert_robosuite.py` script converts raw robosuite demonstration files into robomimic-compatible format. It orchestrates multiple conversion steps in a single command.

### Conversion Pipeline

```mermaid
graph LR
    RawDemo["Raw demo.hdf5<br/>from robosuite"]
    
    AddEnvMeta["Add env_args metadata<br/>[convert_robosuite.py:58-77]<br/>- env_name<br/>- env_version<br/>- env_kwargs"]
    
    AddNumSamples["Add sample counts<br/>[convert_robosuite.py:79-95]<br/>- per-episode num_samples<br/>- total samples"]
    
    SplitTrainVal["split_train_val_from_hdf5()<br/>[split_train_val.py]<br/>90-10 split"]
    
    AddAbsActions["add_absolute_actions_to_dataset()<br/>[robosuite_add_absolute_actions.py]<br/>Parallel processing"]
    
    ExtractActions["extract_action_dict()<br/>[extract_action_dict.py]<br/>Action dictionary"]
    
    FilterSize["filter_dataset_size()<br/>[filter_dataset_size.py]<br/>Create subsets"]
    
    FinalDataset["Converted HDF5<br/>- env metadata<br/>- train/val splits<br/>- absolute actions<br/>- action dicts<br/>- filter keys"]
    
    RawDemo --> AddEnvMeta
    AddEnvMeta --> AddNumSamples
    AddNumSamples --> SplitTrainVal
    SplitTrainVal --> AddAbsActions
    AddAbsActions --> ExtractActions
    ExtractActions --> FilterSize
    FilterSize --> FinalDataset
```

Sources: [robomimic/scripts/conversion/convert_robosuite.py:1-121]()

### Conversion Steps

**1. Environment Metadata** [robomimic/scripts/conversion/convert_robosuite.py:58-77]():
- Reads environment name from `f["data"].attrs["env"]`
- Reads environment info from `f["data"].attrs["env_info"]`
- Creates standardized `env_args` with type, name, version, and kwargs
- Stores as JSON in `f["data"].attrs["env_args"]`

**2. Sample Counting** [robomimic/scripts/conversion/convert_robosuite.py:79-95]():
- Adds `num_samples` attribute to each episode
- Computes and stores total sample count in `f["data"].attrs["total"]`

**3. Train-Validation Split** [robomimic/scripts/conversion/convert_robosuite.py:100]():
- Creates 90-10 split using `split_train_val_from_hdf5()`
- Generates `mask/train` and `mask/valid` filter keys

**4. Absolute Actions** (optional) [robomimic/scripts/conversion/convert_robosuite.py:103-107]():
- Adds `actions_abs` dataset alongside `actions`
- Uses parallel processing with configurable workers

**5. Action Dictionary Extraction** [robomimic/scripts/conversion/convert_robosuite.py:110-113]():
- Extracts structured action components (see next section)

**6. Size-Based Filtering** (optional) [robomimic/scripts/conversion/convert_robosuite.py:116-121]():
- Creates filter keys for specific demo counts (e.g., `20_demos`, `50_demos`)

Sources: [robomimic/scripts/conversion/convert_robosuite.py:30-121]()

### Usage

**Basic conversion with train/val split:**
```bash
python convert_robosuite.py --dataset /path/to/demo.hdf5
```

**With absolute actions and parallel processing:**
```bash
python convert_robosuite.py \
    --dataset /path/to/demo.hdf5 \
    --add_absolute_actions \
    --num_workers 10
```

**With demo filtering:**
```bash
python convert_robosuite.py \
    --dataset /path/to/demo.hdf5 \
    --add_absolute_actions \
    --filter_num_demos 20 50 100
```

Sources: [robomimic/scripts/conversion/convert_robosuite.py:14-16]()

## Action Dictionary Extraction

The `extract_action_dict.py` script processes raw action arrays into structured dictionaries with multiple rotation representations. This enables flexible action space configuration during training (see [Action Configuration](#6.3)).

### Action Processing

```mermaid
graph TB
    InputActions["Input Actions<br/>- actions: (T, 7) or (T, 8)<br/>- actions_abs: (T, 7) or (T, 8)"]
    
    SplitComponents["Split Components<br/>[extract_action_dict.py:48-51]<br/>- pos: [:, :3]<br/>- rot: [:, 3:6]<br/>- gripper: [:, 6:7]<br/>- base_mode: [:, 7:8] (if present)"]
    
    ConvertRotation["Convert Rotation<br/>[extract_action_dict.py:53-56]<br/>axis_angle_to_rot_6d()"]
    
    CreateDict["Create Action Dict<br/>[extract_action_dict.py:58-68]<br/>For relative and absolute:<br/>- {prefix}_pos<br/>- {prefix}_rot_axis_angle<br/>- {prefix}_rot_6d<br/>- gripper<br/>- base_mode (if 8D)"]
    
    WriteHDF5["Write to HDF5<br/>[extract_action_dict.py:69-73]<br/>demo['action_dict']/key"]
    
    InputActions --> SplitComponents
    SplitComponents --> ConvertRotation
    ConvertRotation --> CreateDict
    CreateDict --> WriteHDF5
```

Sources: [robomimic/scripts/extract_action_dict.py:20-75]()

### Output Structure

For each demonstration, the script creates an `action_dict` group with the following datasets:

| Key | Shape | Description |
|-----|-------|-------------|
| `rel_pos` | (T, 3) | Relative position delta |
| `rel_rot_axis_angle` | (T, 3) | Relative rotation as axis-angle |
| `rel_rot_6d` | (T, 6) | Relative rotation as 6D representation |
| `abs_pos` | (T, 3) | Absolute position (if present) |
| `abs_rot_axis_angle` | (T, 3) | Absolute rotation as axis-angle (if present) |
| `abs_rot_6d` | (T, 6) | Absolute rotation as 6D representation (if present) |
| `gripper` | (T, 1) | Gripper state (-1 or 1) |
| `base_mode` | (T, 1) | Mobile base mode (if 8D actions) |

Sources: [robomimic/scripts/extract_action_dict.py:58-68]()

### Rotation Representations

The script converts axis-angle rotations to 6D rotation representations using [robomimic/scripts/extract_action_dict.py:53-56]():

```python
rot_6d = TorchUtils.axis_angle_to_rot_6d(
    axis_angle=torch.from_numpy(in_rot)
)
```

The 6D representation is more stable for neural network training as it avoids discontinuities present in axis-angle or quaternion representations.

Sources: [robomimic/scripts/extract_action_dict.py:53-56]()

### Mobile Base Support

For environments with mobile bases, actions have 8 dimensions instead of 7 [robomimic/scripts/extract_action_dict.py:66-67]():
- The 8th dimension represents the base mode
- Stored as `base_mode` in the action dictionary

Sources: [robomimic/scripts/extract_action_dict.py:66-67]()

### Usage

The script is typically called automatically by `convert_robosuite.py`, but can be used standalone:

```bash
python extract_action_dict.py --dataset /path/to/dataset.hdf5
```

Sources: [robomimic/scripts/extract_action_dict.py:78-91]()

## Dataset Filtering

The `filter_dataset_size.py` script creates subsets of demonstrations by randomly selecting a specified number of demos and generating filter keys.

### Filtering Workflow

```mermaid
graph TB
    InputDataset["Input HDF5<br/>All demonstrations"]
    
    ReadDemos["Read Demos<br/>[filter_dataset_size.py:17-23]<br/>- From input_filter_key<br/>- Or all demos"]
    
    RandomSelection["Random Selection<br/>[filter_dataset_size.py:26-32]<br/>- Create mask<br/>- Shuffle<br/>- Select num_demos"]
    
    CreateFilterKey["create_hdf5_filter_key()<br/>[file_utils.py]<br/>- Write mask/key_name<br/>- Store demo list"]
    
    OutputDataset["Output HDF5<br/>New filter key<br/>mask/{key_name}"]
    
    InputDataset --> ReadDemos
    ReadDemos --> RandomSelection
    RandomSelection --> CreateFilterKey
    CreateFilterKey --> OutputDataset
```

Sources: [robomimic/scripts/filter_dataset_size.py:15-47]()

### Filter Key Naming

Filter keys are named based on the parameters [robomimic/scripts/filter_dataset_size.py:36-41]():
- Default: `{num_demos}_demos` (e.g., `20_demos`)
- With input filter: `{input_filter_key}_{num_demos}_demos` (e.g., `train_20_demos`)
- With custom output: Uses provided `output_filter_key`

Sources: [robomimic/scripts/filter_dataset_size.py:35-41]()

### Usage Examples

**Create 20-demo subset:**
```bash
python filter_dataset_size.py \
    --dataset /path/to/dataset.hdf5 \
    --num_demos 20
```

**Multiple subsets:**
```bash
python filter_dataset_size.py \
    --dataset /path/to/dataset.hdf5 \
    --num_demos 20 50 100 200
```

**Filter from existing subset:**
```bash
python filter_dataset_size.py \
    --dataset /path/to/dataset.hdf5 \
    --input_filter_key train \
    --num_demos 20
# Creates filter key: train_20_demos
```

**Custom output key name:**
```bash
python filter_dataset_size.py \
    --dataset /path/to/dataset.hdf5 \
    --input_filter_key train \
    --num_demos 20 \
    --output_filter_key my_custom_subset
```

Sources: [robomimic/scripts/filter_dataset_size.py:49-88]()

### Reproducibility

The script uses a fixed random seed for reproducibility [robomimic/scripts/filter_dataset_size.py:80]():
```python
np.random.seed(0)
```

This ensures that running the script multiple times produces the same subsets.

Sources: [robomimic/scripts/filter_dataset_size.py:80]()

## Utility Integration

The following table summarizes when to use each utility in a typical workflow:

| Stage | Utility | Purpose |
|-------|---------|---------|
| **Initial Conversion** | `convert_robosuite.py` | Convert raw robosuite datasets to robomimic format |
| **Add Observations** | `dataset_states_to_obs.py` | Extract image/depth observations from states |
| **Create Subsets** | `filter_dataset_size.py` | Generate filter keys for different dataset sizes |
| **Validation** | `playback_dataset.py` | Verify dataset quality and visualize demonstrations |
| **Action Processing** | `extract_action_dict.py` | Usually called automatically by conversion scripts |

### Common Workflow

```mermaid
graph LR
    Raw["Raw Dataset<br/>demo.hdf5"]
    
    Convert["1. Convert<br/>convert_robosuite.py"]
    
    Extract["2. Extract Obs<br/>dataset_states_to_obs.py"]
    
    Filter["3. Filter<br/>filter_dataset_size.py"]
    
    Validate["4. Validate<br/>playback_dataset.py"]
    
    Train["5. Training<br/>train.py"]
    
    Raw --> Convert
    Convert --> Extract
    Extract --> Filter
    Filter --> Validate
    Validate -.->|if valid| Train
    Validate -.->|if issues| Raw
```

Sources: [robomimic/scripts/conversion/convert_robosuite.py:1-121](), [robomimic/scripts/dataset_states_to_obs.py:1-459](), [robomimic/scripts/filter_dataset_size.py:1-88](), [robomimic/scripts/playback_dataset.py:1-398]()