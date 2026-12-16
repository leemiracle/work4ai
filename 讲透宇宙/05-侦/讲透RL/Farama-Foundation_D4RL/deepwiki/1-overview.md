<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/D4RL · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the D4RL (Datasets for Deep Data-Driven Reinforcement Learning) benchmark system. D4RL is an open-source benchmark for offline reinforcement learning that provides standardized environments paired with fixed offline datasets for training and evaluating algorithms.

This overview covers the high-level architecture, core concepts, and system components of D4RL. For specific installation instructions, see [Installation and Setup](#1.1). For details about individual environment domains, see [Environment Domains](#3). For information about the dataset management implementation, see [Dataset Management System](#2.1).

## Migration and Maintenance Status

**Important**: D4RL is currently in maintenance mode with a planned migration to newer libraries. The online environments have been moved to [Gymnasium](https://github.com/Farama-Foundation/Gymnasium), [MiniGrid](https://github.com/Farama-Foundation/MiniGrid), and [Gymnasium-Robotics](https://github.com/Farama-Foundation/Gymnasium-Robotics). The offline datasets are being migrated to [Minari](https://github.com/Farama-Foundation/Minari).

The current maintenance plan includes:
- Extracting environments from D4RL and fixing long-standing bugs
- Moving environments to appropriate maintained libraries
- Recreating datasets for revised environment versions
- Hosting datasets in the Minari repository

Some environments will not be maintained going forward, notably PyBullet-based environments and Flow traffic environments.

**Sources**: [README.md:1-15]()

## Core Concepts

D4RL operates on three fundamental concepts:

### Offline Reinforcement Learning
D4RL provides fixed datasets collected from various policies, enabling algorithms to learn without online environment interaction. This addresses the sample efficiency and safety concerns of online RL in real-world applications.

### Environment-Dataset Pairing
Each environment in D4RL is associated with one or more offline datasets. Environments implement the standard OpenAI Gym interface but extend it with dataset access methods.

### Standardized Evaluation
D4RL provides reference scores and normalized evaluation metrics to enable consistent comparison of offline RL algorithms across different tasks and domains.

**Sources**: [README.md:9-10](), [README.md:41-49]()

## System Architecture

The following diagram illustrates the high-level architecture of D4RL's core systems:

### D4RL Core System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        gym_make["gym.make('env-id')"]
        get_dataset["env.get_dataset()"]
        qlearning_dataset["d4rl.qlearning_dataset()"]
    end
    
    subgraph "Registration System"
        env_registry["Environment Registry"]
        d4rl_init["d4rl.__init__"]
        domain_inits["Domain __init__ Modules"]
    end
    
    subgraph "Core Infrastructure"
        offline_env_base["OfflineEnv Base Class"]
        dataset_urls["DATASET_URLS"]
        ref_scores["REF_MIN_SCORE / REF_MAX_SCORE"]
        infos_py["d4rl/infos.py"]
    end
    
    subgraph "Domain Modules"
        locomotion["d4rl/locomotion"]
        manipulation["d4rl/hand_manipulation_suite"]
        kitchen["d4rl/kitchen"]
        carla["d4rl/carla"]
        flow["d4rl/flow"]
    end
    
    subgraph "Physics Engines"
        mujoco["MuJoCo"]
        pybullet["PyBullet"]
        carla_sim["CARLA Simulator"]
        sumo["SUMO"]
    end
    
    gym_make --> env_registry
    env_registry --> offline_env_base
    get_dataset --> offline_env_base
    qlearning_dataset --> offline_env_base
    
    d4rl_init --> domain_inits
    domain_inits --> env_registry
    
    offline_env_base --> infos_py
    infos_py --> dataset_urls
    infos_py --> ref_scores
    
    domain_inits --> locomotion
    domain_inits --> manipulation
    domain_inits --> kitchen
    domain_inits --> carla
    domain_inits --> flow
    
    locomotion --> mujoco
    manipulation --> mujoco
    kitchen --> mujoco
    carla --> carla_sim
    flow --> sumo
```

This architecture shows how user requests flow through the registration system to create environment instances backed by the `OfflineEnv` base class, which provides dataset access functionality.

**Sources**: [README.md:37-70]()

## Environment and Dataset Access Flow

The following diagram details how environments and datasets are accessed and managed:

### Environment-Dataset Access Pattern

```mermaid
graph TD
    subgraph "User Code"
        user_import["import d4rl"]
        user_make["gym.make('maze2d-umaze-v1')"]
        user_dataset["env.get_dataset()"]
    end
    
    subgraph "Registration Process"
        register_call["gym.envs.registration.register()"]
        entry_point["entry_point function"]
        env_instance["Environment Instance"]
    end
    
    subgraph "Dataset Resolution"
        offline_env["OfflineEnv.get_dataset()"]
        dataset_url_lookup["DATASET_URLS lookup"]
        download_cache["Download/Cache to ~/.d4rl/datasets"]
        hdf5_load["HDF5 file loading"]
    end
    
    subgraph "Data Processing"
        raw_dataset["Raw dataset dict"]
        qlearning_format["qlearning_dataset() processing"]
        normalized_scores["get_normalized_score()"]
    end
    
    subgraph "Storage"
        local_cache["~/.d4rl/datasets/"]
        remote_server["Berkeley RAIL server"]
        hdf5_files["HDF5 dataset files"]
    end
    
    user_import --> register_call
    user_make --> register_call
    register_call --> entry_point
    entry_point --> env_instance
    
    user_dataset --> offline_env
    offline_env --> dataset_url_lookup
    dataset_url_lookup --> download_cache
    download_cache --> local_cache
    download_cache --> remote_server
    remote_server --> hdf5_files
    
    hdf5_load --> raw_dataset
    raw_dataset --> qlearning_format
    raw_dataset --> normalized_scores
```

This diagram shows the complete flow from user API calls to actual dataset retrieval and processing.

**Sources**: [README.md:51-72](), [README.md:74-77]()

## Key Components

### OfflineEnv Base Class
The `OfflineEnv` class extends standard Gym environments with offline dataset functionality. It provides methods like `get_dataset()` and `get_normalized_score()` that are core to D4RL's offline RL capabilities.

### Dataset Registry
The `d4rl/infos.py` file serves as the central registry containing:
- `DATASET_URLS`: Mapping of environment IDs to dataset download URLs
- `REF_MIN_SCORE` and `REF_MAX_SCORE`: Reference scores for normalization

### Domain Organization
D4RL organizes environments into domain-specific modules:
- `d4rl/locomotion`: Navigation and locomotion tasks
- `d4rl/hand_manipulation_suite`: Dexterous manipulation tasks  
- `d4rl/kitchen`: Kitchen manipulation environments
- `d4rl/carla`: Autonomous driving tasks
- `d4rl/flow`: Traffic control simulations

### Physics Engine Support
D4RL supports multiple physics simulation backends:
- **MuJoCo**: Primary physics engine for most environments
- **PyBullet**: Alternative physics engine (deprecated)
- **CARLA**: Autonomous driving simulator
- **SUMO**: Traffic simulation engine

### Data Processing Utilities
D4RL provides utility functions for working with offline datasets:
- `d4rl.qlearning_dataset()`: Formats data for Q-learning algorithms by adding `next_observations`
- Score normalization functions for consistent evaluation across tasks

**Sources**: [README.md:41-49](), [README.md:74-77]()

## Environment Registration Pattern

D4RL uses a consistent pattern across all domains for registering environments with the Gym registry. Each domain module contains an `__init__.py` file that imports the domain-specific environments and registers them using `gym.envs.registration.register()`.

| Domain | Module Path | Physics Engine | Status |
|--------|-------------|----------------|---------|
| Locomotion | `d4rl/locomotion/__init__.py` | MuJoCo | Migrating to Gymnasium |
| Kitchen | `d4rl/kitchen/__init__.py` | MuJoCo | Migrating to Gymnasium-Robotics |
| Hand Manipulation | `d4rl/hand_manipulation_suite/__init__.py` | MuJoCo | Migrating to Gymnasium-Robotics |
| CARLA Driving | `d4rl/carla/__init__.py` | CARLA | Maintenance mode |
| Flow Traffic | `d4rl/flow/__init__.py` | SUMO | Deprecated |

This modular organization allows for easy extension and maintenance of different environment categories while providing a unified interface through the standard `gym.make()` API.

**Sources**: [README.md:11-15](), [README.md:39]()

---

