# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



This document covers the installation process for D4RL, including system requirements, dependencies, and package structure. It provides the necessary steps to get D4RL running on your system for offline reinforcement learning research.

For information about the overall D4RL architecture and how components interact after installation, see [Core Architecture](#2). For contributing to D4RL development, see [Contributing](#6.2).

## System Requirements

D4RL has specific Python version requirements and system-level dependencies that must be satisfied before installation.

### Python Version Support

D4RL requires Python versions between 3.7 and 3.10 (exclusive). This constraint is defined in [setup.py:48]() and reflects compatibility requirements with the underlying physics engines and dependency ecosystem.

| Python Version | Support Status |
|---------------|----------------|
| 3.6 and below | ❌ Not supported |
| 3.7 - 3.10 | ✅ Supported |
| 3.11 and above | ❌ Not supported |

### System Dependencies

Before installing D4RL, ensure your system has the necessary libraries for physics simulation:

**MuJoCo Dependencies:**
- MuJoCo physics engine (for locomotion and manipulation environments)
- OpenGL development libraries
- GLFW or similar windowing system

**Graphics and Rendering:**
- OpenGL 3.3 or higher
- Mesa libraries (Linux)
- Xvfb (for headless operation)

## Installation Methods

### Standard Installation

Install D4RL from PyPI using pip:

```bash
pip install d4rl
```

### Development Installation

For development or to access the latest features:

```bash
git clone https://github.com/Farama-Foundation/D4RL.git
cd D4RL
pip install -e .
```

## Dependency Architecture

The following diagram shows D4RL's core dependencies and their relationships:

**D4RL Dependency Graph**

```mermaid
graph TD
    D4RL["D4RL Package"]
    
    subgraph "Core Dependencies"
        gym["gym<0.24.0"]
        numpy["numpy"]
        h5py["h5py"]
    end
    
    subgraph "Physics Engines"
        mujoco_py["mujoco_py"]
        pybullet["pybullet"]
        dm_control["dm_control>=1.0.3"]
    end
    
    subgraph "Utility Libraries"
        termcolor["termcolor"]
        click["click"]
    end
    
    subgraph "External Repositories"
        mjrl["mjrl@git+github"]
    end
    
    D4RL --> gym
    D4RL --> numpy
    D4RL --> h5py
    D4RL --> mujoco_py
    D4RL --> pybullet
    D4RL --> dm_control
    D4RL --> termcolor
    D4RL --> click
    D4RL --> mjrl
    
    gym --> numpy
    mujoco_py --> numpy
    dm_control --> numpy
```

Sources: [setup.py:62-72]()

### Core Dependencies Explained

| Dependency | Purpose | Version Constraint |
|-----------|---------|-------------------|
| `gym` | Environment interface standard | `<0.24.0` |
| `numpy` | Numerical computing foundation | Latest |
| `mujoco_py` | MuJoCo physics engine Python bindings | Latest |
| `pybullet` | PyBullet physics engine | Latest |
| `h5py` | HDF5 dataset file handling | Latest |
| `dm_control` | DeepMind Control Suite integration | `>=1.0.3` |
| `mjrl` | Policy learning algorithms | Git repository |

The `gym<0.24.0` constraint is critical because D4RL was developed against the older Gym API before the major breaking changes introduced in Gym 0.24.0.

Sources: [setup.py:62-72]()

## Package Structure

After installation, D4RL organizes its components in a modular structure with domain-specific packages and shared assets.

**D4RL Package Organization**

```mermaid
graph TD
    d4rl_root["d4rl/"]
    
    subgraph "Core Modules"
        init["__init__.py"]
        infos["infos.py"]
        offline_env["offline_env.py"]
    end
    
    subgraph "Environment Domains"
        locomotion["locomotion/"]
        kitchen["kitchen/"]
        hand_manipulation["hand_manipulation_suite/"]
        gym_mujoco["gym_mujoco/"]
        carla_env["carla/"]
        flow_env["flow/"]
    end
    
    subgraph "Shared Assets"
        locomotion_assets["locomotion/assets/*"]
        hand_assets["hand_manipulation_suite/assets/*"]
        adroit_assets["hand_manipulation_suite/Adroit/*"]
        meshes["hand_manipulation_suite/Adroit/resources/meshes/*"]
        textures["hand_manipulation_suite/Adroit/resources/textures/*"]
    end
    
    d4rl_root --> init
    d4rl_root --> infos
    d4rl_root --> offline_env
    d4rl_root --> locomotion
    d4rl_root --> kitchen
    d4rl_root --> hand_manipulation
    d4rl_root --> gym_mujoco
    d4rl_root --> carla_env
    d4rl_root --> flow_env
    
    locomotion --> locomotion_assets
    hand_manipulation --> hand_assets
    hand_manipulation --> adroit_assets
    adroit_assets --> meshes
    adroit_assets --> textures
```

Sources: [setup.py:51-61](), [MANIFEST.in:1-3]()

### Asset Files

D4RL includes several types of asset files that are automatically installed with the package:

| Asset Type | Location | Purpose |
|-----------|----------|---------|
| XML files | `locomotion/assets/`, `hand_manipulation_suite/assets/` | MuJoCo environment definitions |
| STL files | Various asset directories | 3D mesh geometries |
| PNG files | `hand_manipulation_suite/Adroit/gallery/` | Textures and images |
| Mesh files | `hand_manipulation_suite/Adroit/resources/meshes/` | 3D object models |

These assets are included via the `package_data` specification in [setup.py:51-61]() and the `MANIFEST.in` file ensures they are distributed with the package.

Sources: [setup.py:51-61](), [MANIFEST.in:1-3]()

## Installation Verification

After installing D4RL, verify the installation by testing core functionality:

### Basic Import Test

```python
import d4rl
import gym

# Test environment creation
env = gym.make('maze2d-open-v0')
print(f"Environment created: {env}")

# Test dataset loading
dataset = env.get_dataset()
print(f"Dataset keys: {list(dataset.keys())}")
```

### Dependency Check

Verify that all physics engines are properly installed:

```python
# Test MuJoCo
import mujoco_py
print("MuJoCo: OK")

# Test PyBullet
import pybullet
print("PyBullet: OK")

# Test DeepMind Control
import dm_control
print("dm_control: OK")
```

## Common Installation Issues

### MuJoCo Installation Problems

**Issue**: `mujoco_py` fails to compile
**Solution**: Ensure MuJoCo binaries are properly installed and `LD_LIBRARY_PATH` (Linux) or `DYLD_LIBRARY_PATH` (macOS) includes MuJoCo library paths.

### Gym Version Conflicts

**Issue**: Import errors related to Gym API changes
**Solution**: Ensure Gym version is below 0.24.0 as specified in [setup.py:63]().

### Missing System Libraries

**Issue**: OpenGL or graphics-related errors
**Solution**: Install system graphics libraries and ensure proper GPU drivers are available.

### MJRL Installation Failures

**Issue**: The git-based `mjrl` dependency fails to install
**Solution**: Ensure git is available and you have network access to GitHub. The dependency is specified in [setup.py:71]().

Sources: [setup.py:62-72]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/__init__.py](d4rl/__init__.py)

</details>



This document explains the fundamental systems that power D4RL's offline reinforcement learning capabilities. It covers the base classes, module organization, dataset management infrastructure, and data transformation utilities that form the foundation of the D4RL framework.

For detailed information about specific environment domains, see [Environment Domains](#3). For dataset-specific operations and the OfflineEnv class, see [Dataset Management System](#2.1). For environment registration patterns, see [Environment Registration](#2.2).

## Module Organization and Import System

D4RL uses a modular architecture where different environment domains are organized into separate packages. The main entry point handles optional dependency management and provides a unified interface.

```mermaid
graph TD
    A["d4rl/__init__.py"] --> B["Core Functions"]
    A --> C["Domain Imports"]
    A --> D["Error Handling"]
    
    B --> B1["qlearning_dataset()"]
    B --> B2["sequence_dataset()"]
    B --> B3["get_normalized_score()"]
    B --> B4["reverse_normalized_score()"]
    
    C --> C1["d4rl.locomotion"]
    C --> C2["d4rl.hand_manipulation_suite"]
    C --> C3["d4rl.pointmaze"]
    C --> C4["d4rl.gym_mujoco"]
    C --> C5["d4rl.kitchen"]
    C --> C6["d4rl.carla"]
    C --> C7["d4rl.flow"]
    C --> C8["d4rl.gym_bullet"]
    
    D --> D1["SUPPRESS_MESSAGES"]
    D --> D2["_ERROR_MESSAGE"]
    D --> D3["ImportError handling"]
```

The import system uses a graceful degradation strategy where missing dependencies don't break the entire package. Each domain module is imported within a try-except block, allowing D4RL to function even when some physics engines or simulators are unavailable.

**Sources:** [d4rl/__init__.py:19-57]()

## Data Transformation Architecture

D4RL provides two primary data transformation utilities that convert raw offline datasets into formats suitable for different types of reinforcement learning algorithms.

```mermaid
graph TB
    subgraph "Raw Dataset"
        A["HDF5 Dataset"]
        A --> A1["observations"]
        A --> A2["actions"] 
        A --> A3["rewards"]
        A --> A4["terminals"]
        A --> A5["timeouts"]
    end
    
    subgraph "Transformation Layer"
        B["qlearning_dataset()"]
        C["sequence_dataset()"]
    end
    
    subgraph "Output Formats"
        D["Q-Learning Format"]
        E["Sequential Format"]
    end
    
    subgraph "Q-Learning Fields"
        D --> D1["observations"]
        D --> D2["actions"]
        D --> D3["next_observations"]
        D --> D4["rewards"]
        D --> D5["terminals"]
    end
    
    subgraph "Sequential Fields"
        E --> E1["Episode Iterator"]
        E --> E2["Trajectory Dictionaries"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
```

### Q-Learning Dataset Transformation

The `qlearning_dataset()` function transforms episodic data into the standard format expected by temporal difference learning algorithms. It creates observation-action-next_observation-reward-terminal tuples while handling episode boundaries correctly.

**Key Features:**
- Handles timeout vs terminal distinction
- Optional terminal flag on episode end
- Automatic type conversion to `np.float32`
- Episode boundary management

**Sources:** [d4rl/__init__.py:69-140]()

### Sequential Dataset Transformation  

The `sequence_dataset()` function provides an iterator over complete episodes, useful for sequence modeling and trajectory-based algorithms.

**Key Features:**
- Yields complete episode dictionaries
- Preserves all original dataset fields
- Handles episode segmentation automatically
- Memory-efficient iterator pattern

**Sources:** [d4rl/__init__.py:143-192]()

## Score Normalization System

D4RL implements a standardized scoring system that normalizes environment returns to a 0-1 scale based on reference minimum and maximum scores.

```mermaid
graph LR
    subgraph "Reference Data"
        A["d4rl.infos.REF_MIN_SCORE"]
        B["d4rl.infos.REF_MAX_SCORE"]
    end
    
    subgraph "Normalization Functions"
        C["get_normalized_score()"]
        D["reverse_normalized_score()"]
    end
    
    subgraph "Score Types"
        E["Raw Environment Score"]
        F["Normalized Score [0,1]"]
    end
    
    A --> C
    B --> C
    A --> D
    B --> D
    
    E --> C
    C --> F
    F --> D
    D --> E
```

The normalization formula is:
- **Normalization:** `(score - ref_min) / (ref_max - ref_min)`
- **Denormalization:** `(normalized_score * (ref_max - ref_min)) + ref_min`

This system enables consistent evaluation across different environment types and scales.

**Sources:** [d4rl/__init__.py:59-67]()

## Dependency Management Strategy

D4RL handles optional dependencies through a controlled import system that prevents import failures from breaking the entire package.

| Component | Dependencies | Fallback Behavior |
|-----------|--------------|-------------------|
| MuJoCo Environments | `mujoco-py` | Prints warning, continues |
| Flow Environments | `flow`, `sumo` | Prints warning, continues |
| Kitchen Environments | `adept_envs` | Prints warning, continues |
| CARLA Environments | `carla` | Prints warning, continues |
| Bullet Environments | `pybullet` | Prints warning, continues |

The `D4RL_SUPPRESS_IMPORT_ERROR` environment variable can disable warning messages for cleaner output in production environments.

**Sources:** [d4rl/__init__.py:15-57]()

## Core Function Interface

The main D4RL module exposes a minimal but complete API for working with offline datasets:

```mermaid
graph TD
    subgraph "Public API"
        A["qlearning_dataset(env, dataset=None, terminate_on_end=False)"]
        B["sequence_dataset(env, dataset=None)"]
        C["get_normalized_score(env_name, score)"]
        D["reverse_normalized_score(env_name, score)"]
    end
    
    subgraph "Common Parameters"
        E["env: OfflineEnv instance"]
        F["dataset: Optional HDF5 data"]
        G["env_name: String identifier"]
        H["score: Numeric value"]
    end
    
    A --> E
    A --> F
    B --> E
    B --> F
    C --> G
    C --> H
    D --> G
    D --> H
```

These functions form the primary interface between D4RL and reinforcement learning algorithms, providing standardized data formats and evaluation metrics.

**Sources:** [d4rl/__init__.py:69-67]()

## Error Handling and Robustness

The architecture includes several robustness features:

- **Graceful Dependency Failures:** Missing optional dependencies don't prevent core functionality
- **Type Safety:** Automatic conversion to appropriate numpy dtypes
- **Episode Boundary Handling:** Proper management of episode transitions in sequential data
- **Backwards Compatibility:** Support for both old and new dataset formats with timeout fields

This design ensures D4RL can function in diverse deployment environments while maintaining data integrity and API consistency.

**Sources:** [d4rl/__init__.py:15-28](), [d4rl/__init__.py:104-119]()

---

# Page: Dataset Management System

# Dataset Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/hand_manipulation_suite/__init__.py](d4rl/hand_manipulation_suite/__init__.py)
- [d4rl/infos.py](d4rl/infos.py)
- [d4rl/offline_env.py](d4rl/offline_env.py)
- [scripts/ope_rollout.py](scripts/ope_rollout.py)

</details>



This document explains D4RL's dataset management system, which handles offline dataset storage, retrieval, caching, and score normalization for all D4RL environments. The system provides a unified interface for accessing pre-collected trajectory data that enables offline reinforcement learning research.

For information about how environments are registered and instantiated, see [Environment Registration](#2.2). For details about specific environment domains and their datasets, see [Environment Domains](#3).

## Core Architecture

The dataset management system is built around three key components: the `OfflineEnv` base class, centralized metadata storage, and automatic dataset downloading with local caching.

```mermaid
graph TB
    subgraph "Dataset Metadata Registry"
        infos["d4rl/infos.py"]
        urls["DATASET_URLS dict"]
        minscores["REF_MIN_SCORE dict"] 
        maxscores["REF_MAX_SCORE dict"]
    end
    
    subgraph "Core Dataset Management"
        offlineenv["OfflineEnv class"]
        download["download_dataset_from_url()"]
        getdataset["get_dataset()"]
        normalize["get_normalized_score()"]
    end
    
    subgraph "Local Storage"
        datasetpath["~/.d4rl/datasets/"]
        hdf5files["HDF5 Dataset Files"]
    end
    
    subgraph "Remote Storage"
        railserver["rail.eecs.berkeley.edu"]
    end
    
    infos --> urls
    infos --> minscores  
    infos --> maxscores
    
    urls --> offlineenv
    minscores --> offlineenv
    maxscores --> offlineenv
    
    offlineenv --> download
    offlineenv --> getdataset
    offlineenv --> normalize
    
    download --> datasetpath
    download --> railserver
    getdataset --> hdf5files
    
    railserver --> hdf5files
```

Sources: [d4rl/offline_env.py:1-155](), [d4rl/infos.py:1-312]()

## OfflineEnv Base Class

The `OfflineEnv` class serves as the foundation for all D4RL environments, providing dataset access and score normalization capabilities. All D4RL environments either inherit from this class or are wrapped with `OfflineEnvWrapper`.

```mermaid
graph TB
    subgraph "OfflineEnv Class Structure"
        init["__init__(dataset_url, ref_min_score, ref_max_score)"]
        getdataset_method["get_dataset()"]
        getnorm["get_normalized_score()"]
        getchunk["get_dataset_chunk()"]
        filepath_prop["dataset_filepath property"]
    end
    
    subgraph "Core Functionality"
        download_func["download_dataset_from_url()"]
        filepath_func["filepath_from_url()"]
        getkeys["get_keys()"]
        setpath["set_dataset_path()"]
    end
    
    subgraph "Data Validation"
        sanity["Sanity checks for obs/actions/rewards/terminals"]
        reshape["Array reshaping for rewards/terminals"]
    end
    
    init --> getdataset_method
    getdataset_method --> download_func
    download_func --> filepath_func
    getdataset_method --> getkeys
    getdataset_method --> sanity
    sanity --> reshape
    getnorm --> init
    getchunk --> download_func
    filepath_prop --> filepath_func
```

Sources: [d4rl/offline_env.py:47-155]()

### Dataset Loading Process

The `get_dataset()` method implements a robust dataset loading pipeline with automatic downloading, caching, and validation:

| Step | Function | Description |
|------|----------|-------------|
| 1 | `download_dataset_from_url()` | Downloads dataset if not cached locally |
| 2 | `filepath_from_url()` | Resolves dataset file path from URL |
| 3 | `get_keys()` | Extracts all keys from HDF5 file |
| 4 | HDF5 loading | Loads arrays/scalars with progress bar |
| 5 | Validation | Checks required keys and array shapes |
| 6 | Normalization | Reshapes rewards/terminals if needed |

Sources: [d4rl/offline_env.py:80-113]()

## Centralized Dataset Registry

The `d4rl/infos.py` file serves as the single source of truth for all dataset URLs and reference scores across D4RL environments. This centralized approach ensures consistency and maintainability.

```mermaid
graph LR
    subgraph "Dataset Registry Structure"
        dataset_urls["DATASET_URLS"]
        ref_min["REF_MIN_SCORE"] 
        ref_max["REF_MAX_SCORE"]
    end
    
    subgraph "Environment Categories"
        maze2d["maze2d environments"]
        mujoco["gym_mujoco environments"]
        hand["hand manipulation"]
        antmaze["antmaze environments"]
        kitchen["kitchen environments"]
        flow["flow environments"]
        carla["carla environments"]
        bullet["bullet environments"]
    end
    
    subgraph "Programmatic Generation"
        v1v2_loop["V1/V2 MuJoCo env loop"]
        adroit_loop["Adroit env loop"]
    end
    
    dataset_urls --> maze2d
    dataset_urls --> mujoco
    dataset_urls --> hand
    dataset_urls --> antmaze
    dataset_urls --> kitchen
    dataset_urls --> flow
    dataset_urls --> carla
    dataset_urls --> bullet
    
    ref_min --> maze2d
    ref_min --> mujoco
    ref_max --> maze2d  
    ref_max --> mujoco
    
    v1v2_loop --> dataset_urls
    v1v2_loop --> ref_min
    v1v2_loop --> ref_max
    adroit_loop --> dataset_urls
    adroit_loop --> ref_min
    adroit_loop --> ref_max
```

Sources: [d4rl/infos.py:7-312]()

### Programmatic Dataset Generation

The registry includes loops that automatically generate dataset entries for environment variants:

```mermaid
graph TB
    subgraph "MuJoCo Environment Loop"
        envs["['halfcheetah', 'hopper', 'walker2d', 'ant']"]
        datasets["['random', 'medium', 'expert', 'medium-replay', 'full-replay', 'medium-expert']"]
        versions["['-v1', '-v2']"]
    end
    
    subgraph "Adroit Environment Loop" 
        adroit_envs["['hammer', 'pen', 'relocate', 'door']"]
        adroit_datasets["['human', 'expert', 'cloned']"]
        adroit_version["'-v1'"]
    end
    
    subgraph "Generated Entries"
        url_pattern["http://rail.eecs.berkeley.edu/datasets/offline_rl/gym_mujoco_v{1,2}/{env}_{dataset}-v{1,2}.hdf5"]
        score_inheritance["Inherits scores from v0 environments"]
    end
    
    envs --> url_pattern
    datasets --> url_pattern
    versions --> url_pattern
    url_pattern --> score_inheritance
    
    adroit_envs --> url_pattern
    adroit_datasets --> url_pattern
    adroit_version --> url_pattern
```

Sources: [d4rl/infos.py:287-311]()

## Dataset Storage and Caching

D4RL implements a local caching system to avoid repeated downloads of large dataset files. The default storage location is `~/.d4rl/datasets/` but can be configured via environment variables.

```mermaid
graph TB
    subgraph "Storage Configuration"
        env_var["D4RL_DATASET_DIR environment variable"]
        default_path["~/.d4rl/datasets/"]
        set_dataset_path["set_dataset_path()"]
        global_var["DATASET_PATH global variable"]
    end
    
    subgraph "Download Process"
        check_exists["os.path.exists(dataset_filepath)"]
        urllib_retrieve["urllib.request.urlretrieve()"] 
        progress["Progress indication"]
        verify["Verify download success"]
    end
    
    subgraph "File Management"
        filepath_from_url_func["filepath_from_url()"]
        os_split["os.path.split(dataset_url)"]
        os_join["os.path.join(DATASET_PATH, dataset_name)"]
    end
    
    env_var --> set_dataset_path
    default_path --> set_dataset_path
    set_dataset_path --> global_var
    
    global_var --> filepath_from_url_func
    filepath_from_url_func --> os_split
    os_split --> os_join
    
    check_exists --> urllib_retrieve
    urllib_retrieve --> progress
    progress --> verify
```

Sources: [d4rl/offline_env.py:11-44]()

## Score Normalization System

D4RL provides a standardized score normalization system that converts raw environment rewards to a 0-1 scale based on reference minimum and maximum scores for each environment.

### Normalization Formula

The `get_normalized_score()` method implements the normalization:

```
normalized_score = (score - ref_min_score) / (ref_max_score - ref_min_score)
```

### Reference Score Management

| Environment Type | Min Score Source | Max Score Source |
|------------------|------------------|------------------|
| MuJoCo Locomotion | Random policy performance | Expert policy performance |
| Hand Manipulation | Random policy performance | Expert policy performance |
| AntMaze | 0.0 (failure) | 1.0 (success) |
| Kitchen | 0.0 (no tasks completed) | 4.0 (all tasks completed) |
| Flow Traffic | Environment-specific baselines | Environment-specific experts |

Sources: [d4rl/offline_env.py:71-74](), [d4rl/infos.py:106-284]()

## Dataset Format and Validation

All D4RL datasets follow a standardized HDF5 format with required keys and optional metadata. The system performs automatic validation during dataset loading.

```mermaid
graph TB
    subgraph "Required Dataset Keys"
        observations["observations array"]
        actions["actions array"] 
        rewards["rewards array"]
        terminals["terminals array"]
    end
    
    subgraph "Validation Checks"
        key_check["Assert required keys present"]
        obs_shape["observations.shape[1:] == env.observation_space.shape"]
        act_shape["actions.shape[1:] == env.action_space.shape"]
        reward_shape["rewards.shape == (N_samples,)"]
        term_shape["terminals.shape == (N_samples,)"]
    end
    
    subgraph "Data Processing"
        reward_reshape["Reshape (N,1) -> (N,) for rewards"]
        terminal_reshape["Reshape (N,1) -> (N,) for terminals"]
        tqdm_progress["Progress bar via tqdm"]
    end
    
    observations --> key_check
    actions --> key_check
    rewards --> key_check
    terminals --> key_check
    
    key_check --> obs_shape
    key_check --> act_shape
    key_check --> reward_shape
    key_check --> term_shape
    
    reward_shape --> reward_reshape
    term_shape --> terminal_reshape
    key_check --> tqdm_progress
```

Sources: [d4rl/offline_env.py:94-113]()

## Integration with Environment Registration

The dataset management system integrates seamlessly with D4RL's environment registration system. Environment registration modules import dataset metadata from `infos.py` and pass it to the `OfflineEnv` constructor.

```mermaid
graph LR
    subgraph "Registration Module"
        init_file["__init__.py"]
        import_infos["import d4rl.infos"]
        register_call["gym.envs.registration.register()"]
    end
    
    subgraph "Registration Parameters"
        env_name["environment name"]
        dataset_url_param["dataset_url=infos.DATASET_URLS[env_name]"]
        ref_min_param["ref_min_score=infos.REF_MIN_SCORE[env_name]"]
        ref_max_param["ref_max_score=infos.REF_MAX_SCORE[env_name]"]
    end
    
    subgraph "Environment Creation"
        gym_make["gym.make(env_name)"]
        offlineenv_init["OfflineEnv.__init__()"]
        dataset_ready["Dataset access ready"]
    end
    
    init_file --> import_infos
    import_infos --> register_call
    register_call --> dataset_url_param
    register_call --> ref_min_param
    register_call --> ref_max_param
    
    env_name --> gym_make
    gym_make --> offlineenv_init
    dataset_url_param --> offlineenv_init
    ref_min_param --> offlineenv_init
    ref_max_param --> offlineenv_init
    offlineenv_init --> dataset_ready
```

Sources: [d4rl/hand_manipulation_suite/__init__.py:17-26]()

## Chunked Dataset Support

For very large datasets, D4RL supports chunked dataset loading through the `get_dataset_chunk()` method, which allows loading specific portions of a dataset without loading the entire file into memory.

```mermaid
graph TB
    subgraph "Chunked Dataset Structure"
        hdf5_file["HDF5 File"]
        virtual_group["'virtual' group"]
        chunk_groups["Chunk groups: '0', '1', '2', ..."]
        chunk_data["observations, actions, rewards, terminals per chunk"]
    end
    
    subgraph "Chunk Loading Process"
        chunk_id_input["chunk_id parameter"]
        available_check["Check available chunks"]
        chunk_validation["Validate chunk_id exists"]
        load_chunk["Load chunk data"]
    end
    
    hdf5_file --> virtual_group
    virtual_group --> chunk_groups
    chunk_groups --> chunk_data
    
    chunk_id_input --> available_check
    available_check --> chunk_validation
    chunk_validation --> load_chunk
    load_chunk --> chunk_data
```

Sources: [d4rl/offline_env.py:115-141]()

---

# Page: Environment Registration

# Environment Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/__init__.py](d4rl/__init__.py)
- [d4rl/gym_mujoco/__init__.py](d4rl/gym_mujoco/__init__.py)

</details>



This document explains how D4RL registers environments with the Gym framework, enabling users to create environments via `gym.make()`. Environment registration is the process that makes D4RL environments discoverable and instantiable through the standard Gym interface.

For information about the underlying dataset management that environments use, see [Dataset Management System](#2.1). For details about specific environment domains, see [Environment Domains](#3).

## Registration Architecture

D4RL uses a modular registration system where each domain module registers its environments when imported. The registration process occurs automatically during package initialization through a series of domain-specific import statements.

```mermaid
graph TB
    A["d4rl.__init__.py"] --> B["Import Domain Modules"]
    B --> C["d4rl.locomotion"]
    B --> D["d4rl.gym_mujoco"]
    B --> E["d4rl.hand_manipulation_suite"]
    B --> F["d4rl.pointmaze"]
    B --> G["d4rl.kitchen"]
    B --> H["d4rl.carla"]
    B --> I["d4rl.flow"]
    B --> J["d4rl.gym_bullet"]
    
    C --> K["gym.envs.registration.register()"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Global Gym Registry"]
    L --> M["gym.make('env-id')"]
    M --> N["Environment Instance"]
```

**Registration Flow Diagram**

Sources: [d4rl/__init__.py:19-57]()

The registration system includes graceful error handling for optional dependencies. Each domain module import is wrapped in try-catch blocks, allowing D4RL to function even when certain physics engines or simulators are not installed.

## Registration Patterns

D4RL employs two main registration patterns: programmatic registration using loops and individual environment registration.

### Programmatic Registration

The most common pattern generates multiple environment variants systematically:

```mermaid
graph LR
    A["Agent Types"] --> D["Environment IDs"]
    B["Dataset Types"] --> D
    C["Versions"] --> D
    
    A1["hopper"] --> A
    A2["halfcheetah"] --> A
    A3["ant"] --> A
    A4["walker2d"] --> A
    
    B1["random"] --> B
    B2["medium"] --> B
    B3["expert"] --> B
    B4["medium-expert"] --> B
    B5["medium-replay"] --> B
    B6["full-replay"] --> B
    
    C1["v1"] --> C
    C2["v2"] --> C
    
    D --> E["hopper-medium-v2"]
    D --> F["ant-expert-v1"]
    D --> G["halfcheetah-random-v2"]
```

**Programmatic Registration Pattern**

Sources: [d4rl/gym_mujoco/__init__.py:6-20]()

### Individual Registration

Some environments require individual registration with specific parameters:

```mermaid
graph TB
    A["register()"] --> B["id: 'hopper-medium-v0'"]
    A --> C["entry_point: 'get_hopper_env'"]
    A --> D["max_episode_steps: 1000"]
    A --> E["kwargs"]
    
    E --> F["deprecated: True"]
    E --> G["ref_min_score: -20.272305"]
    E --> H["ref_max_score: 3234.3"]
    E --> I["dataset_url: 'http://...'"]
```

**Individual Registration Structure**

Sources: [d4rl/gym_mujoco/__init__.py:34-44]()

## Domain-Specific Registration

Each domain module handles registration differently based on its specific requirements:

| Domain | Module | Registration Method | Key Features |
|--------|--------|-------------------|--------------|
| MuJoCo Locomotion | `d4rl.gym_mujoco` | Programmatic loops + Individual | Version management, deprecated flags |
| Point Maze | `d4rl.pointmaze` | Individual registration | Maze layout configurations |
| Kitchen | `d4rl.kitchen` | Individual registration | Task-specific parameters |
| CARLA | `d4rl.carla` | Factory-based registration | Scenario configurations |
| Flow | `d4rl.flow` | Custom registration function | Traffic simulation parameters |

### Error Handling

The registration system implements robust error handling for missing dependencies:

```mermaid
graph TB
    A["try: import domain"] --> B["Success"]
    A --> C["ImportError"]
    
    B --> D["Register Environments"]
    C --> E["Check SUPPRESS_MESSAGES"]
    
    E --> F["Print Warning"]
    E --> G["Silent Failure"]
    
    F --> H["Continue Registration"]
    G --> H
```

**Registration Error Handling**

Sources: [d4rl/__init__.py:15-57]()

## Registration Parameters

D4RL environments use several key parameters during registration:

### Core Parameters

- **`id`**: Unique environment identifier following pattern `{agent}-{dataset}-{version}`
- **`entry_point`**: Factory function that creates the environment instance
- **`max_episode_steps`**: Maximum steps per episode (typically 1000)

### D4RL-Specific Parameters

All D4RL environments include these parameters in their `kwargs`:

- **`ref_min_score`**: Minimum reference score for normalization
- **`ref_max_score`**: Maximum reference score for normalization  
- **`dataset_url`**: URL location of the offline dataset
- **`deprecated`**: Boolean flag indicating legacy environments

### Parameter Sources

```mermaid
graph TB
    A["d4rl.infos"] --> B["REF_MIN_SCORE"]
    A --> C["REF_MAX_SCORE"]
    A --> D["DATASET_URLS"]
    
    B --> E["kwargs"]
    C --> E
    D --> E
    
    E --> F["register()"]
    
    G["Local Constants"] --> H["HOPPER_RANDOM_SCORE"]
    G --> I["HALFCHEETAH_EXPERT_SCORE"]
    
    H --> E
    I --> E
```

**Registration Parameter Sources**

Sources: [d4rl/gym_mujoco/__init__.py:3](), [d4rl/gym_mujoco/__init__.py:23-31]()

## Factory Functions

Environment registration uses factory functions as entry points that create and configure environment instances:

### Entry Point Pattern

The `entry_point` parameter specifies the factory function using module path notation:

```
entry_point='d4rl.gym_mujoco.gym_envs:get_hopper_env'
```

This pattern breaks down as:
- Module: `d4rl.gym_mujoco.gym_envs`
- Function: `get_hopper_env`

### Factory Function Responsibilities

Factory functions handle:
- Environment class instantiation
- OfflineEnv wrapper application
- Parameter configuration
- Dataset URL assignment
- Reference score setup

```mermaid
graph TB
    A["gym.make('hopper-medium-v2')"] --> B["Gym Registry Lookup"]
    B --> C["get_hopper_env()"]
    C --> D["Create Base Environment"]
    D --> E["Apply OfflineEnv Wrapper"]
    E --> F["Configure Parameters"]
    F --> G["Return Environment Instance"]
    
    H["kwargs"] --> C
    H --> I["ref_min_score"]
    H --> J["ref_max_score"]
    H --> K["dataset_url"]
    H --> L["deprecated"]
    
    I --> F
    J --> F
    K --> F
    L --> F
```

**Factory Function Flow**

Sources: [d4rl/gym_mujoco/__init__.py:10-20]()

## Version Management

D4RL implements a version management system for environments:

### Version Categories

- **v0**: Original legacy environments with hardcoded parameters
- **v1**: First standardized version with centralized configuration
- **v2**: Current recommended version with improved dataset handling

### Deprecation Handling

The registration system includes deprecation flags to guide users toward current versions:

| Version | Status | Deprecated Flag |
|---------|--------|----------------|
| v0 | Legacy | `True` |
| v1 | Legacy | `True` |
| v2 | Current | `False` |

Sources: [d4rl/gym_mujoco/__init__.py:15](), [d4rl/gym_mujoco/__init__.py:39]()

---

# Page: Environment Domains

# Environment Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/__init__.py](d4rl/__init__.py)

</details>



This document provides an overview of the different categories of environments available in D4RL, organized by domain and functionality. Each domain represents a distinct category of offline reinforcement learning tasks with associated datasets.

For detailed information about specific environment implementations, see [Locomotion Environments](#3.1), [Manipulation Environments](#3.2), and [Driving and Traffic Environments](#3.3). For physics engine specifics, see [Physics Engine Support](#3.4).

## Domain Architecture Overview

D4RL organizes environments into distinct domains based on task type and physics requirements. Each domain is implemented as a separate Python module with its own registration system and dependencies.

### D4RL Domain Structure

```mermaid
graph TD
    subgraph "MuJoCo-Based Domains"
        A["d4rl.locomotion"]
        B["d4rl.hand_manipulation_suite"]
        C["d4rl.pointmaze"]
        D["d4rl.gym_minigrid"]
        E["d4rl.gym_mujoco"]
        F["d4rl.kitchen"]
    end
    
    subgraph "Specialized Simulation Domains"
        G["d4rl.flow"]
        H["d4rl.carla"]
    end
    
    subgraph "PyBullet-Based Domains"
        I["d4rl.gym_bullet"]
        J["d4rl.pointmaze_bullet"]
    end
    
    subgraph "Core Infrastructure"
        K["d4rl.__init__"]
        L["OfflineEnv"]
        M["gym.register()"]
    end
    
    K --> A
    K --> B
    K --> C
    K --> D
    K --> E
    K --> F
    K --> G
    K --> H
    K --> I
    K --> J
    
    A --> L
    B --> L
    C --> L
    D --> L
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    
    L --> M
```

Sources: [d4rl/__init__.py:19-57]()

## Core Domain Categories

D4RL environments are organized into several primary domains, each targeting different aspects of offline reinforcement learning research:

| Domain | Module | Description | Physics Engine |
|--------|--------|-------------|----------------|
| **Locomotion** | `d4rl.locomotion` | Navigation and maze-solving tasks | MuJoCo |
| **Manipulation** | `d4rl.hand_manipulation_suite` | Robotic hand manipulation tasks | MuJoCo |
| **Kitchen Tasks** | `d4rl.kitchen` | Multi-task kitchen manipulation | MuJoCo |
| **Point Navigation** | `d4rl.pointmaze` | 2D navigation and pathfinding | MuJoCo |
| **Grid Worlds** | `d4rl.gym_minigrid` | Discrete grid-based environments | MuJoCo |
| **Classic Control** | `d4rl.gym_mujoco` | Standard MuJoCo locomotion tasks | MuJoCo |
| **Traffic Control** | `d4rl.flow` | Traffic simulation and control | SUMO |
| **Autonomous Driving** | `d4rl.carla` | Urban driving scenarios | CARLA |
| **Bullet Locomotion** | `d4rl.gym_bullet` | PyBullet-based locomotion | PyBullet |
| **Bullet Navigation** | `d4rl.pointmaze_bullet` | PyBullet point navigation | PyBullet |

### Import Structure and Dependencies

```mermaid
graph TD
    subgraph "Primary Import Groups"
        A["MuJoCo Environments"]
        B["Flow Environments"]
        C["Kitchen Environments"]
        D["CARLA Environments"]
        E["Bullet Environments"]
    end
    
    subgraph "MuJoCo Group Modules"
        A --> F["d4rl.locomotion"]
        A --> G["d4rl.hand_manipulation_suite"]
        A --> H["d4rl.pointmaze"]
        A --> I["d4rl.gym_minigrid"]
        A --> J["d4rl.gym_mujoco"]
    end
    
    subgraph "Specialized Modules"
        B --> K["d4rl.flow"]
        C --> L["d4rl.kitchen"]
        D --> M["d4rl.carla"]
    end
    
    subgraph "Bullet Group Modules"
        E --> N["d4rl.gym_bullet"]
        E --> O["d4rl.pointmaze_bullet"]
    end
    
    subgraph "Error Handling"
        P["SUPPRESS_MESSAGES"]
        Q["ImportError handling"]
    end
    
    F --> Q
    G --> Q
    H --> Q
    I --> Q
    J --> Q
    K --> Q
    L --> Q
    M --> Q
    N --> Q
    O --> Q
    
    P --> Q
```

Sources: [d4rl/__init__.py:15-57]()

## Domain Characteristics

### Task Complexity Distribution

Each domain addresses different aspects of offline RL challenges:

- **Locomotion Domains**: Focus on navigation, pathfinding, and motor control
- **Manipulation Domains**: Target dexterous control and multi-object interaction
- **Autonomous Systems**: Address real-world applications like driving and traffic control
- **Grid-Based Domains**: Provide discrete action spaces for algorithmic development

### Physics Engine Requirements

The domains are distributed across different physics engines based on their simulation needs:

```mermaid
graph LR
    subgraph "MuJoCo Physics"
        A["locomotion"]
        B["hand_manipulation_suite"]
        C["pointmaze"]
        D["gym_minigrid"]
        E["gym_mujoco"]
        F["kitchen"]
    end
    
    subgraph "PyBullet Physics"
        G["gym_bullet"]
        H["pointmaze_bullet"]
    end
    
    subgraph "Specialized Simulators"
        I["flow (SUMO)"]
        J["carla (CARLA)"]
    end
    
    subgraph "Registration System"
        K["gym.register()"]
        L["OfflineEnv wrapper"]
    end
    
    A --> L
    B --> L
    C --> L
    D --> L
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    
    L --> K
```

Sources: [d4rl/__init__.py:19-57]()

## Environment Registration Pattern

All domains follow a consistent registration pattern where each module registers its environments with the Gym registry during import. This enables access through the standard `gym.make()` interface while maintaining domain-specific implementations.

The registration process involves:
1. **Module Import**: Domain modules are imported in `d4rl.__init__.py`
2. **Automatic Registration**: Each module registers its environments during import
3. **Error Handling**: Import failures are caught and reported with domain-specific messages
4. **Environment Wrapping**: All environments are made available as `OfflineEnv` instances

This architecture allows D4RL to support diverse simulation backends while maintaining a unified interface for offline RL research.

Sources: [d4rl/__init__.py:1-57]()

---

# Page: Locomotion Environments

# Locomotion Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/locomotion/__init__.py](d4rl/locomotion/__init__.py)
- [d4rl/locomotion/ant.py](d4rl/locomotion/ant.py)
- [d4rl/pointmaze/__init__.py](d4rl/pointmaze/__init__.py)
- [d4rl/pointmaze/maze_model.py](d4rl/pointmaze/maze_model.py)
- [scripts/check_antmaze_datasets.py](scripts/check_antmaze_datasets.py)
- [scripts/reference_scores/maze2d_controller.py](scripts/reference_scores/maze2d_controller.py)

</details>



This document covers the locomotion-based environments in D4RL, which focus on navigation and movement tasks. These environments provide offline datasets for learning policies that can navigate through maze-like structures and perform locomotion tasks.

The locomotion domain includes two main categories: **AntMaze environments** where a quadruped ant agent navigates through mazes, and **Point Maze environments** where a point mass agent navigates through 2D mazes. For manipulation tasks involving robotic arms and hands, see [Manipulation Environments](#3.2). For vehicle control and traffic simulation, see [Driving and Traffic Environments](#3.3).

## Environment Architecture

The locomotion environments follow a hierarchical class structure that combines physics simulation with goal-reaching behavior and maze navigation:

**Locomotion Environment Class Hierarchy**
```mermaid
graph TD
    subgraph "Base Classes"
        A["mujoco_env.MujocoEnv"]
        B["goal_reaching_env.GoalReachingEnv"] 
        C["maze_env.MazeEnv"]
        D["offline_env.OfflineEnv"]
    end
    
    subgraph "Ant Environments"
        E["AntEnv"]
        F["GoalReachingAntEnv"]
        G["AntMazeEnv"]
    end
    
    subgraph "Point Environments"  
        H["MazeEnv"]
    end
    
    subgraph "Wrappers"
        I["NormalizedBoxEnv"]
    end
    
    A --> E
    E --> F
    B --> F
    F --> G
    C --> G
    D --> G
    D --> H
    A --> H
    G --> I
    H --> I
```

Sources: [d4rl/locomotion/ant.py:36-165](), [d4rl/pointmaze/maze_model.py:156]()

## AntMaze Environments

AntMaze environments feature a quadruped ant agent navigating through maze structures with sparse rewards. The ant must reach goal locations while avoiding walls and obstacles.

### Core Components

The AntMaze system consists of three main classes working together:

**AntMaze System Components**
```mermaid
graph TD
    subgraph "Environment Factory"
        A["make_ant_maze_env"]
    end
    
    subgraph "Core Classes"
        B["AntEnv"]
        C["GoalReachingAntEnv"] 
        D["AntMazeEnv"]
    end
    
    subgraph "Supporting Systems"
        E["maze_env.MazeEnv"]
        F["wrappers.NormalizedBoxEnv"]
        G["offline_env.OfflineEnv"]
    end
    
    subgraph "Maze Configurations"
        H["maze_env.U_MAZE_TEST"]
        I["maze_env.BIG_MAZE_TEST"] 
        J["maze_env.HARDEST_MAZE_TEST"]
    end
    
    A --> D
    A --> F
    B --> C
    C --> D
    E --> D
    G --> D
    H --> D
    I --> D
    J --> D
```

Sources: [d4rl/locomotion/ant.py:210-212](), [d4rl/locomotion/ant.py:165-180]()

### Environment Variants

AntMaze environments come in multiple configurations based on maze complexity and data collection strategy:

| Environment Pattern | Maze Type | Episode Steps | Dataset Characteristics |
|---------------------|-----------|---------------|------------------------|
| `antmaze-umaze-*` | U-shaped maze | 700 | Simple navigation task |
| `antmaze-medium-*` | Medium complexity | 1000 | Moderate navigation challenge |
| `antmaze-large-*` | Complex maze | 1000 | Advanced navigation task |

The data collection strategies include:
- **play**: Data from human-guided trajectories  
- **diverse**: Data with multiple start/goal combinations
- **eval**: Evaluation environments with different maze layouts

Sources: [d4rl/locomotion/__init__.py:23-425]()

### Key Features

The `AntMazeEnv` class implements several important features:

- **V2 Reset Behavior**: Version 2 environments randomize goals per episode rather than per seed to reduce evaluation variance [d4rl/locomotion/ant.py:187-202]()
- **Sparse Rewards**: Environments use sparse reward signals for goal reaching [d4rl/locomotion/__init__.py:30]()
- **Maze Size Scaling**: All environments use 4.0x scaling factor [d4rl/locomotion/__init__.py:34]()
- **Reference Scores**: Normalized between 0.0 and 1.0 for consistent evaluation [d4rl/locomotion/__init__.py:35-36]()

Sources: [d4rl/locomotion/ant.py:165-212](), [d4rl/locomotion/__init__.py:23-425]()

## Point Maze Environments

Point Maze environments feature a simple point mass agent navigating through 2D mazes. These environments provide a simpler locomotion task compared to AntMaze but with similar navigation challenges.

### Environment Structure

**Point Maze Environment System**
```mermaid
graph TD
    subgraph "Maze Specifications"
        A["OPEN"]
        B["U_MAZE"] 
        C["MEDIUM_MAZE"]
        D["LARGE_MAZE"]
        E["U_MAZE_EVAL"]
        F["MEDIUM_MAZE_EVAL"]
        G["LARGE_MAZE_EVAL"]
    end
    
    subgraph "Core Environment"
        H["MazeEnv"]
        I["point_maze()"]
        J["parse_maze()"]
    end
    
    subgraph "MuJoCo Model"
        K["MJCModel"]
        L["dynamic_mjc"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
    I --> K
    K --> L
```

Sources: [d4rl/pointmaze/maze_model.py:33-82](), [d4rl/pointmaze/maze_model.py:85-154]()

### Reward Types

Point maze environments support both sparse and dense reward formulations:

- **Sparse Rewards**: Binary reward (1.0) when within 0.5 units of target, 0.0 otherwise [d4rl/pointmaze/maze_model.py:197]()
- **Dense Rewards**: Exponentially decaying reward based on distance to target [d4rl/pointmaze/maze_model.py:199]()

### Environment Variants

Point maze environments are registered with the pattern `maze2d-{size}-{reward_type}-v{version}`:

| Size | Maze Pattern | Max Episodes | Complexity |
|------|-------------|--------------|------------|
| `open` | Open space | 150 | Minimal obstacles |
| `umaze` | U-shaped | 150-300 | Simple navigation |  
| `medium` | Moderate complexity | 250-600 | Medium navigation |
| `large` | Complex layout | 600-800 | Advanced navigation |

Sources: [d4rl/pointmaze/__init__.py:4-290]()

## Environment Registration

Both AntMaze and Point Maze environments follow D4RL's standard registration pattern using Gym's registration system:

**Registration Flow**
```mermaid
graph LR
    subgraph "Registration Modules"
        A["d4rl/locomotion/__init__.py"]
        B["d4rl/pointmaze/__init__.py"]
    end
    
    subgraph "Gym Registry"
        C["gym.envs.registration.register"]
    end
    
    subgraph "Entry Points"
        D["d4rl.locomotion.ant:make_ant_maze_env"]
        E["d4rl.pointmaze:MazeEnv"]
    end
    
    subgraph "User Access"
        F["gym.make('env-id')"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    F --> C
```

Sources: [d4rl/locomotion/__init__.py:1-2](), [d4rl/pointmaze/__init__.py:2]()

Each environment registration includes:
- **Entry Point**: Factory function or class to instantiate the environment
- **Episode Limits**: Maximum number of steps per episode
- **Dataset URL**: Location of the offline dataset
- **Reference Scores**: Minimum and maximum scores for normalization
- **Environment Configuration**: Maze layout, reward type, and other parameters

Sources: [d4rl/locomotion/__init__.py:23-38](), [d4rl/pointmaze/__init__.py:4-16]()

## Dataset Characteristics

Locomotion environments come with pre-collected offline datasets that vary in data quality and collection strategy.

### Data Collection Methods

- **Noisy Trajectories**: Datasets include exploration noise and suboptimal behavior
- **Multi-start**: Episodes begin from multiple starting locations
- **Multi-goal**: Episodes target different goal locations within the maze
- **Fixed vs. Diverse**: Some datasets use fixed start/goal pairs while others vary them

Sources: [d4rl/locomotion/__init__.py:48](), [d4rl/locomotion/__init__.py:82]()

### Dataset Validation

D4RL provides validation scripts to ensure dataset integrity:

The `check_antmaze_datasets.py` script performs several validation checks:
- **Sample Consistency**: Verifies all data arrays have matching lengths [scripts/check_antmaze_datasets.py:32-42]()
- **Non-identical Values**: Ensures trajectory data is not corrupted [scripts/check_antmaze_datasets.py:16-29]()
- **Reset Validation**: Checks that environment resets only occur at episode boundaries [scripts/check_antmaze_datasets.py:45-58]()
- **Return Statistics**: Computes average returns for manual verification [scripts/check_antmaze_datasets.py:60-77]()

Sources: [scripts/check_antmaze_datasets.py:79]()

## Reference Controllers

Point maze environments include reference controllers for computing baseline performance:

The `maze2d_controller.py` demonstrates how to use the waypoint controller:
- **Waypoint Navigation**: Uses `waypoint_controller.WaypointController` for optimal navigation [scripts/reference_scores/maze2d_controller.py:18]()
- **Action Generation**: Computes actions based on current position, velocity, and target [scripts/reference_scores/maze2d_controller.py:27]()
- **Performance Evaluation**: Collects episode returns for reference score computation [scripts/reference_scores/maze2d_controller.py:20-31]()

Sources: [scripts/reference_scores/maze2d_controller.py:9-35]()

---

# Page: Manipulation Environments

# Manipulation Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/hand_manipulation_suite/__init__.py](d4rl/hand_manipulation_suite/__init__.py)
- [d4rl/kitchen/__init__.py](d4rl/kitchen/__init__.py)
- [d4rl/kitchen/kitchen_envs.py](d4rl/kitchen/kitchen_envs.py)
- [d4rl/offline_env.py](d4rl/offline_env.py)

</details>



This document covers the manipulation environments in D4RL, which focus on robotic manipulation tasks requiring dexterous control. These environments are divided into two main categories: the Hand Manipulation Suite for complex dexterous manipulation using robotic hands, and Kitchen Environments for multi-task manipulation using a Franka robot arm.

For locomotion-based tasks, see [Locomotion Environments](#3.1). For physics engine implementation details, see [Physics Engine Support](#3.4).

## Hand Manipulation Suite

The Hand Manipulation Suite provides four dexterous manipulation tasks that require precise finger control and coordination. These environments are built on top of MuJoCo physics simulation and use the MJRL framework for environment implementation.

### Task Overview

The suite includes four core manipulation tasks:

| Task | Description | Max Episode Steps | Environment Class |
|------|-------------|-------------------|-------------------|
| **Door** | Swing a door open using a robotic hand | 200 | `DoorEnvV0` |
| **Hammer** | Hammer a nail into a board | 200 | `HammerEnvV0` |
| **Pen** | Reposition and reorient a pen in hand | 100 | `PenEnvV0` |
| **Relocate** | Move an object to a target location | 200 | `RelocateEnvV0` |

Each task tests different aspects of dexterous manipulation, from coordinated finger movement to object manipulation and tool use.

**Hand Manipulation Task Architecture**

```mermaid
graph TD
    subgraph "Hand Manipulation Suite"
        A[DoorEnvV0] --> E[MujocoEnv]
        B[HammerEnvV0] --> E
        C[PenEnvV0] --> E
        D[RelocateEnvV0] --> E
    end
    
    subgraph "Dataset Variants"
        F[human] --> G[OfflineEnv]
        H[expert] --> G
        I[cloned] --> G
        J[longhorizon] --> G
    end
    
    subgraph "Registration System"
        K[ENV_MAPPING] --> L[gym.register]
        M[MAX_STEPS] --> L
        N[LONG_HORIZONS] --> L
    end
    
    E --> G
    G --> L
    K --> A
    K --> B
    K --> C
    K --> D
    
    subgraph "Physics Backend"
        O[MuJoCo] --> E
        P[MJRL Framework] --> E
    end
```

Sources: [d4rl/hand_manipulation_suite/__init__.py:1-40](), [d4rl/hand_manipulation_suite/__init__.py:13-14]()

### Environment Registration Pattern

The hand manipulation environments use a systematic registration approach that creates multiple variants for each base task:

```mermaid
graph TD
    subgraph "Base Tasks"
        A[hammer] --> D[Registration Loop]
        B[pen] --> D
        C[relocate] --> D
        E[door] --> D
    end
    
    subgraph "Dataset Types"
        F[human] --> G[Environment Variants]
        H[expert] --> G
        I[cloned] --> G
    end
    
    subgraph "Special Variants"
        J[longhorizon] --> K[Extended Episodes]
        L[v0-deprecated] --> M[Legacy Support]
    end
    
    D --> G
    G --> N[gym.register]
    K --> N
    M --> N
    
    subgraph "Configuration"
        O[MAX_STEPS] --> N
        P[LONG_HORIZONS] --> N
        Q[ENV_MAPPING] --> N
    end
```

The registration system in [d4rl/hand_manipulation_suite/__init__.py:14-26]() creates environment IDs following the pattern `{task}-{dataset}-v1`, such as `hammer-human-v1` or `pen-expert-v1`.

Sources: [d4rl/hand_manipulation_suite/__init__.py:14-40](), [d4rl/hand_manipulation_suite/__init__.py:11-13]()

### Dataset Variants and Scoring

Each manipulation task provides multiple dataset variants with different characteristics:

- **Human**: Demonstrations collected from human operators
- **Expert**: High-quality demonstrations from trained policies  
- **Cloned**: Behavioral cloning datasets
- **Longhorizon**: Extended episode length variants (human demonstrations only)

The environments include reference scores for normalization:

```python
# Example reference scores from d4rl/hand_manipulation_suite/__init__.py
DOOR_RANDOM_SCORE = -56.512833
DOOR_EXPERT_SCORE = 2880.5693087298737

HAMMER_RANDOM_SCORE = -274.856578
HAMMER_EXPERT_SCORE = 12794.134825156867
```

Sources: [d4rl/hand_manipulation_suite/__init__.py:41-52](), [d4rl/hand_manipulation_suite/__init__.py:28-39]()

## Kitchen Environments

Kitchen environments simulate complex multi-task manipulation scenarios using a Franka robot arm in a kitchen setting. These environments require the robot to interact with multiple objects and appliances to complete composite tasks.

### Task Structure

The kitchen environments are built around the `KitchenBase` class, which extends both `KitchenTaskRelaxV1` and `OfflineEnv`. The base class provides a framework for multi-element task completion:

**Kitchen Environment Architecture**

```mermaid
graph TD
    subgraph "Kitchen Task Elements"
        A[microwave] --> B[TASK_ELEMENTS]
        C[kettle] --> B
        D[light switch] --> B
        E[slide cabinet] --> B
        F[hinge cabinet] --> B
        G[bottom burner] --> B
        H[top burner] --> B
    end
    
    subgraph "Environment Variants"
        I[KitchenMicrowaveKettleLightSliderV0] --> J[KitchenBase]
        K[KitchenMicrowaveKettleBottomBurnerLightV0] --> J
    end
    
    subgraph "Base Classes"
        J --> L[KitchenTaskRelaxV1]
        J --> M[OfflineEnv]
        L --> N[Franka Robot Control]
        M --> O[Dataset Management]
    end
    
    subgraph "Task Completion Logic"
        P[OBS_ELEMENT_INDICES] --> Q[Task Tracking]
        R[OBS_ELEMENT_GOALS] --> Q
        S[BONUS_THRESH] --> Q
        Q --> T[Reward Calculation]
    end
    
    B --> J
    N --> U[MuJoCo Physics]
```

Sources: [d4rl/kitchen/kitchen_envs.py:29-44](), [d4rl/kitchen/kitchen_envs.py:9-27]()

### Environment Variants

The kitchen suite provides three main environment variants, each with different task difficulty and dataset characteristics:

| Environment | Tasks | Dataset Characteristics |
|-------------|-------|-------------------------|
| **kitchen-complete-v0** | microwave, kettle, light switch, slide cabinet | Only positive demonstrations |
| **kitchen-partial-v0** | microwave, kettle, light switch, slide cabinet | Mixed quality, some solve full task |
| **kitchen-mixed-v0** | microwave, kettle, bottom burner, light switch | Partial solutions, no complete task demonstrations |

Each variant uses different task element combinations defined in the concrete environment classes:

```python
# From d4rl/kitchen/kitchen_envs.py
class KitchenMicrowaveKettleLightSliderV0(KitchenBase):
    TASK_ELEMENTS = ['microwave', 'kettle', 'light switch', 'slide cabinet']

class KitchenMicrowaveKettleBottomBurnerLightV0(KitchenBase):
    TASK_ELEMENTS = ['microwave', 'kettle', 'bottom burner', 'light switch']
```

Sources: [d4rl/kitchen/__init__.py:5-41](), [d4rl/kitchen/kitchen_envs.py:94-98]()

## Common Architecture Patterns

Both manipulation environment categories share common architectural patterns through their integration with the D4RL framework:

### OfflineEnv Integration

All manipulation environments inherit from or integrate with the `OfflineEnv` base class, providing standardized dataset management:

**Manipulation Environment Data Flow**

```mermaid
graph TD
    subgraph "Environment Creation"
        A[gym.make] --> B[Environment Registry]
        B --> C[Environment Class]
    end
    
    subgraph "Dataset Integration"
        C --> D[OfflineEnv]
        D --> E[get_dataset]
        E --> F[download_dataset_from_url]
        F --> G[HDF5 File Processing]
    end
    
    subgraph "Score Normalization"
        H[ref_min_score] --> I[get_normalized_score]
        J[ref_max_score] --> I
        D --> I
    end
    
    subgraph "Dataset Sources"
        K[DATASET_URLS] --> F
        L[Berkeley RAIL Server] --> F
        M[Local Cache] --> G
    end
    
    G --> N[data_dict]
    N --> O[observations]
    N --> P[actions]
    N --> Q[rewards]
    N --> R[terminals]
```

Sources: [d4rl/offline_env.py:47-75](), [d4rl/offline_env.py:80-113]()

### Registration and Configuration

The manipulation environments use centralized configuration through the `infos` module for v1 environments, while v0 environments use local constants:

```mermaid
graph TD
    subgraph "V1 Registration Pattern"
        A[infos.DATASET_URLS] --> B[Environment Registration]
        C[infos.REF_MIN_SCORE] --> B
        D[infos.REF_MAX_SCORE] --> B
        B --> E[gym.register]
    end
    
    subgraph "V0 Registration Pattern (Deprecated)"
        F[Local Constants] --> G[Direct Registration]
        H[Hardcoded URLs] --> G
        G --> I[Deprecated Flag]
    end
    
    subgraph "Environment Instantiation"
        E --> J[gym.make]
        J --> K[Environment Instance]
        K --> L[OfflineEnv Wrapper]
    end
```

The v1 pattern centralizes dataset URLs and reference scores, while v0 environments embed these values directly in the registration code and are marked as deprecated.

Sources: [d4rl/hand_manipulation_suite/__init__.py:17-26](), [d4rl/hand_manipulation_suite/__init__.py:62-106](), [d4rl/kitchen/__init__.py:5-14]()

---

# Page: Driving and Traffic Environments

# Driving and Traffic Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/carla/__init__.py](d4rl/carla/__init__.py)
- [d4rl/carla/carla_env.py](d4rl/carla/carla_env.py)
- [d4rl/carla/data_collection_agent_lane.py](d4rl/carla/data_collection_agent_lane.py)
- [d4rl/carla/data_collection_town.py](d4rl/carla/data_collection_town.py)
- [d4rl/carla/town_agent.py](d4rl/carla/town_agent.py)
- [d4rl/flow/__init__.py](d4rl/flow/__init__.py)
- [d4rl/flow/bottleneck.py](d4rl/flow/bottleneck.py)
- [d4rl/flow/merge.py](d4rl/flow/merge.py)
- [d4rl/flow/traffic_light_grid.py](d4rl/flow/traffic_light_grid.py)
- [d4rl/utils/dataset_utils.py](d4rl/utils/dataset_utils.py)

</details>



This document covers D4RL's autonomous driving and traffic control environments, which provide offline reinforcement learning benchmarks for vehicular scenarios. The driving environments utilize two distinct simulation platforms: CARLA for autonomous driving tasks and Flow/SUMO for traffic control optimization. For general environment architecture patterns, see [Core Architecture](#2). For physics engine details, see [Physics Engine Support](#3.4).

## Overview

D4RL provides driving and traffic environments through two separate simulation frameworks:

1. **CARLA Environments** - Autonomous driving scenarios using the CARLA simulator with vision-based observations
2. **Flow Environments** - Traffic control scenarios using SUMO through the Flow library for mixed autonomy traffic optimization

Both frameworks integrate with D4RL's offline environment architecture through the `OfflineEnv` wrapper system.

```mermaid
graph TD
    subgraph "D4RL Driving Environments"
        A["gym.make('carla-lane-v0')"]
        B["gym.make('flow-ring-v0')"]
    end
    
    subgraph "CARLA Framework"
        C["CarlaObsEnv"]
        D["CarlaEnv"]
        E["CARLA Simulator"]
        F["Vision + Sensor Data"]
    end
    
    subgraph "Flow Framework" 
        G["flow_register"]
        H["Flow Environment Classes"]
        I["SUMO Simulator"]
        J["Vehicle State Data"]
    end
    
    subgraph "Common Infrastructure"
        K["OfflineEnvWrapper"]
        L["Dataset Management"]
        M["HDF5 Datasets"]
    end
    
    A --> C
    B --> G
    C --> D
    D --> E
    E --> F
    G --> H
    H --> I
    I --> J
    
    C --> K
    G --> K
    K --> L
    L --> M
    
    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style E fill:#fff3e0
    style I fill:#fff3e0
```

Sources: [d4rl/carla/__init__.py:1-127](), [d4rl/flow/__init__.py:1-226]()

## CARLA Environments

CARLA environments simulate autonomous driving scenarios with vision-based observations and continuous control actions. The environments support both lane-following and goal-reaching tasks in urban settings.

### Environment Variants

| Environment ID | Task Type | Max Steps | Dataset Available |
|---------------|-----------|-----------|-------------------|
| `carla-lane-v0` | Lane Following | 250 | Yes |
| `carla-town-v0` | Goal Reaching | 1000 | Yes (subsampled) |
| `carla-town-full-v0` | Goal Reaching | 1000 | Yes (full) |
| `carla-*-render-v0` | Visualization | Various | Yes |

### Core Architecture

The CARLA integration consists of several key components:

```mermaid
graph TD
    subgraph "CARLA Environment Structure"
        A["CarlaObsEnv"]
        B["CarlaEnv"]
        C["CarlaSyncMode"]
        D["Weather"]
        E["CustomGlobalRoutePlanner"]
    end
    
    subgraph "CARLA Simulator Interface"
        F["carla.Client"]
        G["carla.World"]
        H["carla.Vehicle"]
        I["sensor.camera.rgb"]
    end
    
    subgraph "Reward Functions"
        J["lane_follow_reward"]
        K["goal_reaching_reward"]
        L["collision_detection"]
    end
    
    subgraph "Agent Controllers"
        M["RoamingAgent"]
        N["LocalPlannerModified"]
        O["DummyTownAgent"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    F --> G
    G --> H
    G --> I
    
    B --> J
    B --> K
    B --> L
    
    M --> N
    M --> B
    O --> B
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
```

Sources: [d4rl/carla/carla_env.py:263-1396](), [d4rl/carla/__init__.py:1-127]()

### CARLA Environment Configuration

CARLA environments are configured through the `carla_args` parameter in environment registration:

```python
# Example configuration from carla-lane-v0
carla_args = {
    'vision_size': 48,        # Camera resolution
    'vision_fov': 48,         # Field of view
    'weather': False,         # Dynamic weather
    'frame_skip': 1,          # Action repeat
    'steps': 250,             # Episode length
    'multiagent': True,       # Background traffic
    'lane': 0,                # Starting lane
    'lights': False,          # Traffic light compliance
    'record_dir': "None"      # Recording directory
}
```

The `CarlaEnv` class handles the core simulation loop, sensor management, and reward computation. Key methods include:

- `reset_vehicle()` - Spawns and positions the ego vehicle
- `reset_other_vehicles()` - Creates background traffic
- `step()` - Executes one simulation step with action processing
- `lane_follow_reward()` - Computes lane-following rewards
- `goal_reaching_reward()` - Computes goal-reaching rewards

Sources: [d4rl/carla/carla_env.py:267-289](), [d4rl/carla/__init__.py:10-26]()

### Reward Structure

CARLA environments implement two main reward functions:

1. **Lane Following** ([d4rl/carla/carla_env.py:718-800]()) - Rewards staying in lane and forward progress
2. **Goal Reaching** ([d4rl/carla/carla_env.py:683-716]()) - Rewards progress toward a target location

Both reward functions include collision penalties and traffic rule compliance bonuses.

## Flow Environments

Flow environments focus on traffic control optimization using mixed-autonomy scenarios where a small percentage of vehicles are controlled by RL agents to improve overall traffic flow.

### Environment Variants

| Environment ID | Scenario | Max Steps | Controllable Vehicles |
|---------------|----------|-----------|----------------------|
| `flow-ring-v0` | Ring Road | 500 | 1 RL + 21 Human |
| `flow-merge-v0` | Highway Merge | 750 | 5 RL + Human |

Each variant includes render versions (e.g., `flow-ring-render-v0`) and dataset versions with different policies (`random`, `controller`).

### Flow Architecture

```mermaid
graph TD
    subgraph "Flow Registration System"
        A["flow_register"]
        B["flow_params"]
        C["OfflineEnvWrapper"]
    end
    
    subgraph "Flow Components"
        D["Environment Class"]
        E["Network Class"] 
        F["VehicleParams"]
        G["SumoParams"]
        H["NetParams"]
    end
    
    subgraph "Scenario Modules"
        I["ring_env"]
        J["merge.gen_env"]
        K["traffic_light_grid.gen_env"]
        L["bottleneck.bottleneck"]
    end
    
    subgraph "SUMO Interface"
        M["TraCI"]
        N["SUMO Simulator"]
        O["Vehicle Controllers"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    
    I --> B
    J --> B
    K --> B
    L --> B
    
    D --> M
    M --> N
    N --> O
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style N fill:#fff3e0
```

Sources: [d4rl/flow/__init__.py:30-68](), [d4rl/flow/merge.py:14-119](), [d4rl/flow/traffic_light_grid.py:9-128]()

### Ring Road Scenario

The ring road environment implements the classic wave attenuation problem where RL vehicles smooth traffic flow:

Key parameters from [d4rl/flow/__init__.py:71-117]():
- **Network**: Ring topology with variable length (220-270m)
- **Vehicles**: 1 RL vehicle + 21 human-driven vehicles  
- **Objective**: Smooth traffic waves and improve flow efficiency
- **Controllers**: IDM for humans, RL for autonomous vehicle

### Merge Scenario  

The merge scenario simulates highway on-ramp merging with mixed autonomy:

Key parameters from [d4rl/flow/merge.py:14-119]():
- **Network**: Highway with single merge lane
- **Vehicles**: 10% RL penetration rate, 5 controllable RL vehicles
- **Inflow**: 2000 veh/hr on highway, 100 veh/hr on ramp
- **Objective**: Reduce congestion and improve merge efficiency

### Flow Environment Registration

Flow environments use a unified registration pattern through the `flow_register` function:

```python
def flow_register(flow_params, render=None, **kwargs):
    # Extract Flow configuration
    exp_tag = flow_params["exp_tag"] 
    env_class = flow_params['env_name']
    network_class = flow_params["network"]
    
    # Create Flow environment
    flow_env = env_class(
        env_params=flow_params['env'],
        sim_params=flow_params['sim'], 
        network=network,
        simulator=flow_params['simulator']
    )
    
    # Wrap with D4RL offline interface
    env = offline_env.OfflineEnvWrapper(flow_env, **kwargs)
    return env
```

This pattern allows each scenario module to define its own `flow_params` dictionary while maintaining consistent registration.

Sources: [d4rl/flow/__init__.py:30-68]()

### Dataset Characteristics

Both CARLA and Flow environments provide offline datasets with the following structure:

- **Observations**: Environment-specific (vision for CARLA, vehicle states for Flow)
- **Actions**: Continuous control (steering/throttle for CARLA, acceleration for Flow)  
- **Rewards**: Task-specific (lane-following, goal-reaching, traffic efficiency)
- **Terminals**: Episode boundaries based on collisions, timeouts, or task completion

Reference scores are defined for normalization:

| Environment | Random Score | Expert Score |
|-------------|--------------|--------------|
| flow-ring | -165.22 | 24.42 |
| flow-merge | 118.67 | 330.03 |
| carla-lane | -0.85 | 1023.58 |
| carla-town | -114.82 | 2440.18 |

Sources: [d4rl/flow/__init__.py:120-121](), [d4rl/flow/__init__.py:174-175](), [d4rl/carla/__init__.py:11-12](), [d4rl/carla/__init__.py:61-62]()

---

# Page: Physics Engine Support

# Physics Engine Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/gym_bullet/__init__.py](d4rl/gym_bullet/__init__.py)
- [d4rl/gym_bullet/gym_envs.py](d4rl/gym_bullet/gym_envs.py)
- [d4rl/gym_mujoco/__init__.py](d4rl/gym_mujoco/__init__.py)
- [d4rl/gym_mujoco/gym_envs.py](d4rl/gym_mujoco/gym_envs.py)
- [d4rl/pointmaze_bullet/bullet_robot.py](d4rl/pointmaze_bullet/bullet_robot.py)
- [d4rl/utils/wrappers.py](d4rl/utils/wrappers.py)

</details>



## Purpose and Scope

This document covers the physics engine backends that power D4RL environments, focusing on the implementation details of MuJoCo and PyBullet physics engines. It explains how different physics engines are integrated into the D4RL framework and how environments are implemented for each backend.

For information about specific environment domains, see [Locomotion Environments](#3.1), [Manipulation Environments](#3.2), and [Driving and Traffic Environments](#3.3).

## Supported Physics Engines

D4RL supports multiple physics engines to provide diverse simulation capabilities:

| Physics Engine | Primary Use Case | Environment Examples |
|---------------|------------------|---------------------|
| **MuJoCo** | Locomotion and manipulation | `hopper-medium-v2`, `kitchen-complete-v1` |
| **PyBullet** | Alternative locomotion implementation | `bullet-hopper-medium-v0` |
| **CARLA** | Autonomous driving simulation | `carla-lane-v0` |
| **SUMO/Flow** | Traffic flow simulation | `flow-ring-v0` |

## MuJoCo Implementation

MuJoCo serves as the primary physics engine for D4RL, powering most locomotion and manipulation environments. The implementation follows a consistent pattern of wrapping standard Gym MuJoCo environments with offline dataset capabilities.

### MuJoCo Environment Architecture

```mermaid
graph TD
    subgraph "MuJoCo Environment Stack"
        A[gym.envs.mujoco.HopperEnv]
        B[gym.envs.mujoco.HalfCheetahEnv] 
        C[gym.envs.mujoco.AntEnv]
        D[gym.envs.mujoco.Walker2dEnv]
    end
    
    subgraph "D4RL Offline Wrappers"
        E[OfflineHopperEnv]
        F[OfflineHalfCheetahEnv]
        G[OfflineAntEnv] 
        H[OfflineWalker2dEnv]
    end
    
    subgraph "Normalization Layer"
        I[NormalizedBoxEnv]
    end
    
    subgraph "Factory Functions"
        J[get_hopper_env]
        K[get_cheetah_env]
        L[get_ant_env]
        M[get_walker_env]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
    I --> L
    I --> M
```

**Sources:** [d4rl/gym_mujoco/gym_envs.py:1-41]()

The MuJoCo implementation uses multiple inheritance to combine the base Gym environment with D4RL's `OfflineEnv` capabilities:

```python
class OfflineHopperEnv(HopperEnv, offline_env.OfflineEnv):
    def __init__(self, **kwargs):
        HopperEnv.__init__(self,)
        offline_env.OfflineEnv.__init__(self, **kwargs)
```

### MuJoCo Registration Pattern

The registration system automatically creates environment variants for different agents and dataset types:

```mermaid
graph TD
    subgraph "Agent Types"
        A["hopper"]
        B["halfcheetah"] 
        C["ant"]
        D["walker2d"]
    end
    
    subgraph "Dataset Types"
        E["random"]
        F["medium"]
        G["expert"]
        H["medium-expert"]
        I["medium-replay"]
        J["full-replay"]
    end
    
    subgraph "Version Control"
        K["v1 (deprecated)"]
        L["v2 (current)"]
    end
    
    subgraph "Generated Environment IDs"
        M["hopper-medium-v2"]
        N["halfcheetah-expert-v2"]
        O["ant-medium-replay-v2"]
        P["walker2d-random-v2"]
    end
    
    A --> M
    B --> N
    C --> O
    D --> P
    
    F --> M
    G --> N
    I --> O
    E --> P
    
    L --> M
    L --> N
    L --> O
    L --> P
```

**Sources:** [d4rl/gym_mujoco/__init__.py:6-20]()

## PyBullet Implementation

PyBullet provides an alternative physics implementation for the same locomotion tasks, offering open-source simulation capabilities. The PyBullet environments maintain API compatibility with their MuJoCo counterparts.

### PyBullet Environment Architecture

```mermaid
graph TD
    subgraph "PyBullet Base Environments"
        A[pybullet_envs.HopperBulletEnv]
        B[pybullet_envs.HalfCheetahBulletEnv]
        C[pybullet_envs.AntBulletEnv]
        D[pybullet_envs.Walker2DBulletEnv]
    end
    
    subgraph "D4RL Offline Wrappers"
        E[OfflineHopperEnv]
        F[OfflineHalfCheetahEnv] 
        G[OfflineAntEnv]
        H[OfflineWalker2dEnv]
    end
    
    subgraph "Normalization"
        I[NormalizedBoxEnv]
    end
    
    subgraph "Factory Functions"
        J[get_hopper_env]
        K[get_halfcheetah_env]
        L[get_ant_env]
        M[get_walker2d_env]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
    I --> L
    I --> M
```

**Sources:** [d4rl/gym_bullet/gym_envs.py:1-38]()

### PyBullet vs MuJoCo Comparison

| Aspect | MuJoCo | PyBullet |
|--------|--------|----------|
| **License** | Commercial (free for research) | Open source |
| **Environment Prefix** | No prefix (e.g., `hopper-medium-v2`) | `bullet-` prefix (e.g., `bullet-hopper-medium-v0`) |
| **Base Classes** | `gym.envs.mujoco.*` | `pybullet_envs.gym_locomotion_envs.*` |
| **Registration Module** | [d4rl/gym_mujoco/__init__.py]() | [d4rl/gym_bullet/__init__.py]() |
| **Dataset Compatibility** | Full dataset support | Limited dataset variants |

## Environment Normalization System

Both physics engines use the `NormalizedBoxEnv` wrapper to standardize action spaces and optionally normalize observations:

```mermaid
graph TD
    subgraph "Normalization Pipeline"
        A[Raw Environment]
        B[NormalizedBoxEnv]
        C[Normalized Environment]
        D[User Interface]
    end
    
    subgraph "Action Space Transformation"
        E["Original Action Space<br/>Box(low, high)"]
        F["Normalized Action Space<br/>Box(-1, 1)"] 
    end
    
    subgraph "Optional Features"
        G[Observation Normalization]
        H[Reward Scaling]
    end
    
    A --> B
    B --> C
    C --> D
    
    E --> F
    B --> G
    B --> H
```

**Sources:** [d4rl/utils/wrappers.py:117-172]()

The `NormalizedBoxEnv` performs the following transformations:

- **Action Normalization**: Maps arbitrary action bounds to `[-1, 1]`
- **Optional Observation Normalization**: Standardizes observations using mean and standard deviation
- **Reward Scaling**: Applies optional reward scaling factor

## Specialized Physics Implementations

### Bullet Robot Base Classes

For more complex PyBullet implementations, D4RL includes specialized robot base classes:

```mermaid
graph TD
    subgraph "PyBullet Robot Hierarchy"
        A[robot_bases.XmlBasedRobot]
        B[MJCFBasedRobot]
        C[WalkerBase]
    end
    
    subgraph "Core Functionality"
        D[MJCF Loading]
        E[Self-Collision Detection]
        F[Joint Management]  
        G[State Calculation]
    end
    
    subgraph "Walker-Specific Features"
        H[Walk Target Tracking]
        I[Body Pose Estimation]
        J[Foot Contact Detection]
    end
    
    A --> B
    B --> C
    
    B --> D
    B --> E
    B --> F
    B --> G
    
    C --> H
    C --> I
    C --> J
```

**Sources:** [d4rl/pointmaze_bullet/bullet_robot.py:5-127]()

## Registration Architecture

The physics engine registration follows a consistent pattern across all backends:

```mermaid
graph TD
    subgraph "Registration Modules"
        A[d4rl.gym_mujoco.__init__]
        B[d4rl.gym_bullet.__init__]
        C[d4rl.carla.__init__]
        D[d4rl.flow.__init__]
    end
    
    subgraph "Central Registry"
        E[gym.envs.registration.register]
    end
    
    subgraph "Configuration Data"
        F[d4rl.infos.DATASET_URLS]
        G[d4rl.infos.REF_MIN_SCORE]
        H[d4rl.infos.REF_MAX_SCORE]
    end
    
    subgraph "Environment Factories"
        I[Entry Point Functions]
        J[Wrapper Application]
        K[Dataset Configuration]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    F --> K
    G --> K
    H --> K
    
    E --> I
    I --> J
    J --> K
```

**Sources:** [d4rl/gym_mujoco/__init__.py:10-20](), [d4rl/gym_bullet/__init__.py:15-24]()

Each physics engine follows this registration pattern:

1. **Environment ID Generation**: Combines agent name, dataset type, and version
2. **Entry Point Specification**: Points to factory function for environment creation
3. **Metadata Integration**: Links to dataset URLs and reference scores from `d4rl.infos`
4. **Wrapper Configuration**: Applies normalization and offline dataset capabilities

The registration system ensures consistent environment access across all physics engines through the standard `gym.make()` interface, while maintaining engine-specific optimizations and capabilities.

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check_mujoco_datasets.py](scripts/check_mujoco_datasets.py)
- [scripts/generation/mujoco/fix_qpos_qvel.py](scripts/generation/mujoco/fix_qpos_qvel.py)

</details>



This document covers the scripts and utilities provided by D4RL for dataset validation, generation, and quality assurance. These tools ensure data integrity across the diverse collection of offline datasets and provide mechanisms for fixing common issues that arise during dataset creation.

For information about core dataset management and access patterns, see [Dataset Management System](#2.1). For details on environment-specific dataset generation, see [Data Generation Scripts](#4.2).

## Dataset Validation Framework

D4RL provides a comprehensive validation framework for ensuring dataset quality and consistency. The primary validation tool is the `check_mujoco_datasets.py` script, which performs multiple sanity checks on MuJoCo-based datasets.

### Validation Workflow

```mermaid
graph TD
    A["check_mujoco_datasets.py"] --> B["print_avg_returns()"]
    A --> C["check_qpos_qvel()"]
    A --> D["check_reset_state()"]
    A --> E["check_identical_values()"]
    A --> F["check_num_samples()"]
    
    B --> G["Episode Statistics"]
    C --> H["State Consistency"]
    D --> I["Reset Validation"]
    E --> J["Data Variation"]
    F --> K["Schema Validation"]
    
    G --> L["Validation Report"]
    H --> L
    I --> L
    J --> L
    K --> L
    
    subgraph "Input Data"
        M["HDF5 Dataset Files"]
        N["DATASET_URLS mapping"]
        O["Environment Registry"]
    end
    
    M --> A
    N --> C
    O --> C
```

Sources: [scripts/check_mujoco_datasets.py:1-134]()

### Core Validation Functions

The validation framework implements five key validation functions defined in the `CHECK_FNS` list:

| Function | Purpose | Key Checks |
|----------|---------|------------|
| `print_avg_returns()` | Episode statistics | Average returns, timeout/terminal counts |
| `check_qpos_qvel()` | State consistency | qpos/qvel reproduce correct observations |
| `check_reset_state()` | Reset validation | Episode resets match initial state |
| `check_identical_values()` | Data variation | Values are not identical across time |
| `check_num_samples()` | Schema validation | All keys have matching sample counts |

### State Consistency Validation

The most critical validation is the `check_qpos_qvel()` function, which ensures that saved physics states can reproduce the recorded observations:

```mermaid
graph LR
    A["Dataset qpos/qvel"] --> B["env.set_state()"]
    B --> C["env._get_obs()"]
    C --> D["Compare with recorded obs"]
    D --> E["Assert error < 1e-8"]
    
    subgraph "Environment Lookup"
        F["DATASET_URLS mapping"]
        G["reverse_env_map"]
        H["gym.make(env_name)"]
    end
    
    F --> G
    G --> H
    H --> B
```

Sources: [scripts/check_mujoco_datasets.py:35-55]()

The validation process:
1. Maps dataset filename to environment name using `reverse_env_map` from `d4rl.infos.DATASET_URLS`
2. Creates environment instance via `gym.make()`
3. Sets physics state using `env.set_state(qpos[t], qvel[t])`
4. Compares generated observation with recorded observation
5. Asserts reconstruction error is below threshold (`1e-8`)

## Dataset Generation and Correction Tools

D4RL provides utilities for generating and correcting dataset issues, particularly around physics state synchronization.

### qpos/qvel Correction Workflow

```mermaid
graph TD
    A["fix_qpos_qvel.py"] --> B["Load Original Dataset"]
    B --> C["Initialize Environment"]
    C --> D["set_state_obs()"]
    D --> E["Simulation Loop"]
    
    E --> F["Step Environment"]
    F --> G["Record qpos/qvel"]
    G --> H["Handle Terminals"]
    H --> I["resync_state_obs()"]
    I --> E
    
    E --> J["Write Corrected Dataset"]
    
    subgraph "State Management"
        K["pad_obs()"]
        L["unwrap_env()"]
        M["set_state_qpos()"]
    end
    
    D --> K
    C --> L
    I --> M
    
    subgraph "Output"
        N["Corrected HDF5 File"]
        O["Updated qpos/qvel arrays"]
    end
    
    J --> N
    G --> O
```

Sources: [scripts/generation/mujoco/fix_qpos_qvel.py:1-125]()

### Environment-Specific State Handling

The correction script handles different MuJoCo environment types with specialized state management:

| Environment Type | State Dimensions | Special Handling |
|------------------|------------------|-----------------|
| Ant environments | qpos[15], qvel[14] | 2D position padding |
| Hopper/Walker | Variable qpos/qvel | 1D position with reduced scale |
| Generic MuJoCo | `qpos_dim` based | Standard padding |

The `pad_obs()` function creates valid initial states:
- **Ant**: Uses `init_qpos[0:2]` with 2D uniform noise
- **Hopper/Walker**: Uses `init_qpos[0:1]` with reduced scale (0.005)
- **Other**: Uses `init_qpos[0:1]` with standard scale (0.1)

Sources: [scripts/generation/mujoco/fix_qpos_qvel.py:15-23]()

### Drift Prevention Mechanism

The script implements drift prevention through `resync_state_obs()` to maintain observation consistency:

```mermaid
graph LR
    A["Current qpos/qvel"] --> B["Extract from observation"]
    B --> C["Environment-specific mapping"]
    C --> D["env.set_state()"]
    
    subgraph "Ant Environment"
        E["qpos[2:15] = obs[0:13]"]
        F["qvel = obs[13:27]"]
    end
    
    subgraph "Generic Environment"
        G["qpos[1:] = obs[0:qpos_dim-1]"]
        H["qvel = obs[qpos_dim-1:]"]
    end
    
    C --> E
    C --> G
    E --> D
    G --> D
```

Sources: [scripts/generation/mujoco/fix_qpos_qvel.py:37-50]()

## Common Utility Patterns

### Dataset File Processing

Both validation and correction tools follow common patterns for HDF5 dataset processing:

1. **File Discovery**: Iterate through directory for `.hdf5` files
2. **Dataset Loading**: Use `h5py.File()` for efficient access
3. **Key Iteration**: Process all dataset keys via `d4rl.offline_env.get_keys()`
4. **Compression**: Apply `compression='gzip'` for output files
5. **Type Conversion**: Convert to appropriate numpy dtypes (`float32`, `bool`)

### Environment Unwrapping

The `unwrap_env()` utility provides access to the underlying MuJoCo environment:

```mermaid
graph LR
    A["gym.make(env_name)"] --> B["OfflineEnv wrapper"]
    B --> C["env.env.wrapped_env"]
    C --> D["Base MuJoCo Environment"]
    
    E["unwrap_env()"] --> C
    F["dataset_url access"] --> C
    G["Physics state access"] --> C
```

Sources: [scripts/generation/mujoco/fix_qpos_qvel.py:9-11]()

### Error Handling and Validation

The tools implement robust error handling for dataset processing:

- **Assertion-based validation**: Clear failure messages for each check
- **Exception handling**: Graceful degradation for type conversion issues
- **Progress tracking**: `tqdm` integration for long-running operations
- **Verbose output**: Detailed logging for debugging dataset issues

Sources: [scripts/check_mujoco_datasets.py:128-133](), [scripts/generation/mujoco/fix_qpos_qvel.py:113-124]()

---

# Page: Dataset Validation

# Dataset Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check_envs.py](scripts/check_envs.py)
- [scripts/check_mujoco_datasets.py](scripts/check_mujoco_datasets.py)
- [scripts/generation/mujoco/fix_qpos_qvel.py](scripts/generation/mujoco/fix_qpos_qvel.py)

</details>



D4RL provides a comprehensive suite of tools for validating dataset integrity and consistency across its offline reinforcement learning environments. These validation utilities ensure that datasets maintain proper structure, state consistency, and episode boundaries required for reliable offline RL training.

For information about dataset generation and collection, see [Data Generation Scripts](#4.2). For evaluation metrics and scoring, see [Evaluation and Metrics](#4.3).

## Overview

The validation system consists of three main components: dataset integrity checking, environment validation, and dataset repair utilities. These tools work together to ensure that D4RL's offline datasets meet quality standards and maintain consistency with their corresponding simulation environments.

```mermaid
graph TD
    A["Dataset Files (.hdf5)"] --> B["check_mujoco_datasets.py"]
    A --> C["check_envs.py"]
    A --> D["fix_qpos_qvel.py"]
    
    B --> E["Integrity Checks"]
    B --> F["State Consistency Validation"]
    B --> G["Episode Structure Validation"]
    
    C --> H["Environment Creation Tests"]
    C --> I["Dataset Schema Validation"]
    C --> J["qlearning_dataset Transformation"]
    
    D --> K["State Repair"]
    D --> L["qpos/qvel Synchronization"]
    
    E --> M["Validation Report"]
    F --> M
    G --> M
    H --> M
    I --> M
    J --> M
```

**Validation Workflow Components**

Sources: [scripts/check_mujoco_datasets.py:1-134](), [scripts/check_envs.py:1-93](), [scripts/generation/mujoco/fix_qpos_qvel.py:1-125]()

## Dataset Integrity Validation

The primary validation tool is `check_mujoco_datasets.py`, which performs comprehensive integrity checks on MuJoCo-based datasets. This script validates dataset structure, state consistency, and episode boundaries.

### Core Validation Functions

The validation system implements five key checks through the `CHECK_FNS` list:

```mermaid
graph LR
    A["CHECK_FNS"] --> B["print_avg_returns"]
    A --> C["check_qpos_qvel"]
    A --> D["check_reset_state"]
    A --> E["check_identical_values"]
    A --> F["check_num_samples"]
    
    B --> G["Episode Return Analysis"]
    C --> H["State Consistency Verification"]
    D --> I["Reset State Validation"]
    E --> J["Data Diversity Checks"]
    F --> K["Schema Consistency"]
```

**Validation Function Pipeline**

#### Data Consistency Checks

The `check_identical_values()` function ensures dataset diversity by verifying that key data points are not identical across the dataset [scripts/check_mujoco_datasets.py:19-33](). It examines:

- `actions`: Action vectors at different time points
- `observations`: State observations
- `infos/qpos`: Joint positions
- `infos/qvel`: Joint velocities

The function uses scipy's `pdist` to calculate pairwise distances between samples from the beginning, middle, and end of the dataset.

#### Schema Validation

The `check_num_samples()` function validates that all required keys have consistent sample counts [scripts/check_mujoco_datasets.py:56-67]():

| Key | Purpose |
|-----|---------|
| `actions` | Agent actions |
| `observations` | Environment states |
| `rewards` | Reward signals |
| `timeouts` | Episode timeout flags |
| `terminals` | Episode termination flags |
| `infos/qpos` | Joint positions |
| `infos/qvel` | Joint velocities |

#### State Consistency Validation

The most critical validation is performed by `check_qpos_qvel()` [scripts/check_mujoco_datasets.py:35-55](), which ensures that stored joint positions and velocities produce the correct observations when set in the environment:

```mermaid
graph TD
    A["Dataset HDF5 File"] --> B["Extract qpos/qvel"]
    A --> C["Extract observations"]
    A --> D["Determine Environment"]
    
    D --> E["gym.make(env_name)"]
    B --> F["env.set_state(qpos, qvel)"]
    F --> G["env._get_obs()"]
    
    C --> H["Compare Observations"]
    G --> H
    H --> I["Assert Error < 1e-8"]
```

**State Consistency Validation Process**

The validation process uses the `reverse_env_map` to determine the environment name from the dataset filename, then systematically verifies that each stored state produces the expected observation.

Sources: [scripts/check_mujoco_datasets.py:19-67]()

## Environment Validation

The `check_envs.py` script performs environment-level validation, testing both environment creation and dataset accessibility across D4RL's environment suite.

### Environment Test Suite

The script validates a comprehensive list of environments organized by domain:

```mermaid
graph TD
    A["Environment Test Suite"] --> B["Locomotion Environments"]
    A --> C["Manipulation Environments"]
    A --> D["Navigation Environments"]
    A --> E["Kitchen Environments"]
    
    B --> F["halfcheetah-*-v1"]
    B --> G["hopper-*-v1"]
    B --> H["walker2d-*-v1"]
    B --> I["ant-*-v1"]
    
    C --> J["door-*-v1"]
    C --> K["pen-*-v1"]
    C --> L["relocate-*-v1"]
    C --> M["hammer-*-v1"]
    
    D --> N["maze2d-*-v0/v1"]
    D --> O["antmaze-*-v0"]
    D --> P["minigrid-*-v0"]
    
    E --> Q["kitchen-*-v0"]
    E --> R["mini-kitchen-*-v0"]
```

**Environment Validation Coverage**

### Validation Process

The environment validation follows a systematic process for each environment [scripts/check_envs.py:52-93]():

1. **Environment Creation**: Attempts to create the environment using `gym.make()`
2. **Dataset Access**: Calls `env.get_dataset()` to retrieve the offline dataset
3. **Schema Validation**: Verifies presence of required keys (`observations`, `actions`, `rewards`, `terminals`)
4. **Shape Consistency**: Ensures all arrays have matching sample counts
5. **Q-Learning Transformation**: Tests `d4rl.qlearning_dataset()` conversion
6. **Score Normalization**: Validates `env.get_normalized_score()` functionality

### Dataset Schema Requirements

The validation enforces a consistent schema across all datasets:

| Required Key | Type | Purpose |
|--------------|------|---------|
| `observations` | ndarray | Environment states |
| `actions` | ndarray | Agent actions |
| `rewards` | ndarray | Reward signals |
| `terminals` | ndarray | Episode termination flags |
| `next_observations` | ndarray | Next states (after q-learning transform) |

Sources: [scripts/check_envs.py:8-93]()

## Dataset Repair Utilities

The `fix_qpos_qvel.py` script provides dataset repair functionality, specifically addressing state consistency issues in MuJoCo datasets.

### State Synchronization Process

The repair tool implements a sophisticated state synchronization mechanism:

```mermaid
graph TD
    A["Original Dataset"] --> B["unwrap_env()"]
    B --> C["set_state_obs()"]
    C --> D["Trajectory Simulation"]
    
    D --> E["Action Execution"]
    E --> F["State Extraction"]
    F --> G["resync_state_obs()"]
    
    G --> H["Prevent Drift"]
    H --> I["Next Action"]
    I --> E
    
    F --> J["new_qpos[]"]
    F --> K["new_qvel[]"]
    
    J --> L["Updated Dataset"]
    K --> L
```

**State Repair Workflow**

### Environment-Specific Handling

The repair tool handles different MuJoCo environments with specialized logic [scripts/generation/mujoco/fix_qpos_qvel.py:25-50]():

- **Ant Environments**: Uses 2D position padding and specific state dimensions (15 qpos, 14 qvel)
- **Hopper/Walker Environments**: Applies reduced noise scale (0.005) for stability
- **General Environments**: Uses 1D position padding with configurable noise scale

### Drift Prevention

The `resync_state_obs()` function prevents state drift during trajectory reconstruction by periodically realigning the simulation state with the recorded observations [scripts/generation/mujoco/fix_qpos_qvel.py:37-50]().

Sources: [scripts/generation/mujoco/fix_qpos_qvel.py:9-125]()

## Validation Workflow

The complete validation workflow integrates all validation tools to ensure dataset quality:

```mermaid
graph TD
    A["New Dataset"] --> B["check_mujoco_datasets.py"]
    B --> C["Integrity Checks Pass?"]
    
    C -->|No| D["fix_qpos_qvel.py"]
    D --> E["Dataset Repair"]
    E --> B
    
    C -->|Yes| F["check_envs.py"]
    F --> G["Environment Tests Pass?"]
    
    G -->|No| H["Investigation Required"]
    G -->|Yes| I["Dataset Validated"]
    
    I --> J["Ready for Use"]
```

**Complete Validation Pipeline**

### Command Line Usage

The validation tools are designed for command-line operation:

```bash
# Validate all datasets in a directory
python scripts/check_mujoco_datasets.py /path/to/datasets/

# Validate all registered environments
python scripts/check_envs.py

# Repair qpos/qvel inconsistencies
python scripts/generation/mujoco/fix_qpos_qvel.py env-name-v1
```

The validation system ensures that D4RL datasets maintain high quality standards and remain consistent with their simulation environments, providing reliable data for offline reinforcement learning research.

Sources: [scripts/check_mujoco_datasets.py:118-134](), [scripts/check_envs.py:52-93](), [scripts/generation/mujoco/fix_qpos_qvel.py:52-125]()

---

# Page: Data Generation Scripts

# Data Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/locomotion/maze_env.py](d4rl/locomotion/maze_env.py)
- [scripts/generation/generate_ant_maze_datasets.py](scripts/generation/generate_ant_maze_datasets.py)
- [scripts/generation/mujoco/collect_data.py](scripts/generation/mujoco/collect_data.py)
- [scripts/generation/relabel_antmaze_rewards.py](scripts/generation/relabel_antmaze_rewards.py)

</details>



This document covers the data generation utilities in D4RL that are used to create offline datasets for reinforcement learning environments. These scripts handle trajectory collection, reward relabeling, and dataset formatting operations that produce the HDF5 files used by D4RL environments.

For information about dataset validation and integrity checking, see [Dataset Validation](#4.1). For details about evaluation metrics and reference score computation, see [Evaluation and Metrics](#4.3).

## Overview

D4RL's data generation system consists of specialized scripts that collect trajectories from trained policies and format them into standardized offline datasets. The generation process involves policy loading, environment interaction, data collection, and HDF5 serialization with compression.

```mermaid
graph TD
    subgraph "Policy Sources"
        A[PolicyFile] --> B["load_policy()"]
        C[RandomPolicy] --> D["env.action_space.sample()"]
    end
    
    subgraph "Data Collection"
        B --> E["rollout()"]
        D --> E
        E --> F["reset_data()"]
        F --> G["append_data()"]
        G --> H["npify()"]
    end
    
    subgraph "Environment Integration"
        I["MazeEnv"] --> J["create_navigation_policy()"]
        J --> K["_goal_reaching_policy_fn"]
        K --> L["data_collection_policy"]
    end
    
    subgraph "Output Processing"
        H --> M["h5py.File()"]
        N["relabel_rewards"] --> M
        M --> O["compressed_hdf5"]
    end
    
    L --> G
    E --> G
```

**Sources:** [scripts/generation/generate_ant_maze_datasets.py:1-174](), [scripts/generation/mujoco/collect_data.py:1-170](), [scripts/generation/relabel_antmaze_rewards.py:1-50]()

## Ant Maze Dataset Generation

The ant maze dataset generation system uses hierarchical navigation policies to collect diverse trajectories in maze environments. The script coordinates between high-level navigation and low-level control policies.

### Data Collection Pipeline

```mermaid
graph TD
    subgraph "Script_Parameters"
        A[args_parser] --> B["--maze"]
        A --> C["--num_samples"]
        A --> D["--policy_file"]
        A --> E["--noisy"]
    end
    
    subgraph "Environment_Setup"
        F["maze_env.U_MAZE"] --> G["AntMazeEnv"]
        H["maze_env.BIG_MAZE"] --> G
        I["maze_env.HARDEST_MAZE"] --> G
        G --> J["NormalizedBoxEnv"]
    end
    
    subgraph "Policy_Integration"
        K["load_policy()"] --> L["_goal_reaching_policy_fn"]
        J --> M["create_navigation_policy()"]
        L --> M
        M --> N["data_collection_policy"]
    end
    
    subgraph "Data_Collection_Loop"
        N --> O["policy_action"]
        O --> P["env.step()"]
        P --> Q["append_data()"]
        Q --> R["timeout_check"]
        R --> S["episode_reset"]
    end
    
    B --> F
    B --> H
    B --> I
    D --> K
```

**Sources:** [scripts/generation/generate_ant_maze_datasets.py:59-174](), [d4rl/locomotion/maze_env.py:342-377]()

### Data Structure Management

The ant maze generation uses a standardized data structure that captures both environment state and navigation metadata:

| Field | Type | Description |
|-------|------|-------------|
| `observations` | `np.float32` | Environment observations excluding goal information |
| `actions` | `np.float32` | Policy actions applied to environment |
| `rewards` | `np.float32` | Environment rewards |
| `terminals` | `np.bool_` | Episode termination flags |
| `timeouts` | `np.bool_` | Episode timeout flags |
| `infos/goal` | `np.float32` | Target goal coordinates |
| `infos/qpos` | `np.float32` | Joint positions from physics simulation |
| `infos/qvel` | `np.float32` | Joint velocities from physics simulation |

The data management functions handle trajectory collection and formatting:

- `reset_data()` [scripts/generation/generate_ant_maze_datasets.py:13-22]() initializes empty data containers
- `append_data()` [scripts/generation/generate_ant_maze_datasets.py:24-32]() adds transition data to containers  
- `npify()` [scripts/generation/generate_ant_maze_datasets.py:34-41]() converts data to numpy arrays with appropriate dtypes

**Sources:** [scripts/generation/generate_ant_maze_datasets.py:13-41]()

## MuJoCo Environment Data Collection

The MuJoCo data collection system provides a general framework for generating datasets from any MuJoCo-based D4RL environment using either trained policies or random actions.

### Rollout System Architecture

```mermaid
graph TD
    subgraph "Policy_Loading"
        A["torch.load()"] --> B["trainer/policy"]
        B --> C["policy.fcs"]
        B --> D["policy.last_fc"]
    end
    
    subgraph "Environment_Interface"
        E["gym.make()"] --> F["env"]
        F --> G["env.action_space"]
        F --> H["env.sim.data"]
    end
    
    subgraph "Rollout_Loop"
        I["rollout()"] --> J["policy.forward()"]
        J --> K["distr.sample()"]
        K --> L["env.step()"]
        L --> M["get_reset_data()"]
        M --> N["trajectory_accumulation"]
    end
    
    subgraph "Data_Processing"
        N --> O["np.array_conversion"]
        O --> P["dtype_casting"]
        P --> Q["data_truncation"]
    end
    
    C --> J
    D --> J
    G --> K
    H --> M
```

**Sources:** [scripts/generation/mujoco/collect_data.py:51-134]()

### Policy Weight Extraction

The system extracts policy weights for metadata storage using the `get_policy_wts()` function [scripts/generation/mujoco/collect_data.py:24-35](), which maps neural network layers to HDF5 metadata fields:

- `fc0/weight` and `fc0/bias` for first hidden layer
- `fc1/weight` and `fc1/bias` for second hidden layer  
- `last_fc/weight` and `last_fc/bias` for output layer
- `last_fc_log_std/weight` and `last_fc_log_std/bias` for policy standard deviation

**Sources:** [scripts/generation/mujoco/collect_data.py:24-35](), [scripts/generation/mujoco/collect_data.py:162-168]()

## Reward Relabeling System

The reward relabeling utility modifies existing datasets to change reward structures and terminal conditions, particularly for goal-conditioned tasks like ant maze navigation.

### Relabeling Operations

```mermaid
graph TD
    subgraph "Input_Processing"
        A["h5py.File(read)"] --> B["rdataset['observations']"]
        B --> C["target_goal_extraction"]
    end
    
    subgraph "Reward_Computation"
        D["--relabel_type"] --> E["sparse_rewards"]
        D --> F["dense_rewards"]
        C --> G["distance_calculation"]
        G --> E
        G --> F
    end
    
    subgraph "Terminal_Processing"
        G --> H["goal_threshold_check"]
        H --> I["terminal_flags"]
        I --> J["reward_concatenation"]
    end
    
    subgraph "Output_Generation"
        K["h5py.File(write)"] --> L["dataset_copying"]
        E --> L
        F --> L
        J --> L
    end
    
    E --> K
    F --> K
```

**Sources:** [scripts/generation/relabel_antmaze_rewards.py:10-49]()

The relabeling system supports two reward types:
- **Sparse**: Binary reward of 1.0 when within 0.5 units of goal, 0.0 otherwise
- **Dense**: Exponential reward based on negative distance to goal

Both reward types use the same terminal condition: episodes terminate when the agent reaches within 0.5 units of the target goal.

**Sources:** [scripts/generation/relabel_antmaze_rewards.py:27-37]()

## Integration with Maze Navigation

The data generation scripts integrate closely with the `MazeEnv` class to provide navigation capabilities through the `create_navigation_policy()` method.

### Navigation Policy Architecture

The navigation system creates a hierarchical policy that coordinates waypoint generation with low-level control:

```mermaid
graph TD
    subgraph "Navigation_Policy_Creation"
        A["create_navigation_policy()"] --> B["goal_reaching_policy_fn"]
        B --> C["obs_to_robot_fn"]
        B --> D["obs_to_target_fn"]
    end
    
    subgraph "Waypoint_Generation"
        E["_xy_to_rowcol()"] --> F["_get_best_next_rowcol()"]
        F --> G["BFS_pathfinding"]
        G --> H["_rowcol_to_xy()"]
    end
    
    subgraph "Policy_Execution"
        I["policy_fn()"] --> J["robot_position"]
        I --> K["target_position"]
        J --> E
        K --> E
        H --> L["waypoint_coordinates"]
        L --> M["relative_goal_computation"]
    end
    
    C --> J
    D --> K
    M --> B
```

**Sources:** [d4rl/locomotion/maze_env.py:342-377](), [d4rl/locomotion/maze_env.py:306-340]()

The navigation policy performs breadth-first search to find optimal paths through the maze structure and converts between coordinate systems using:
- `_xy_to_rowcol()` [d4rl/locomotion/maze_env.py:208-212]() for coordinate conversion
- `_get_best_next_rowcol()` [d4rl/locomotion/maze_env.py:306-340]() for pathfinding
- `_rowcol_to_xy()` [d4rl/locomotion/maze_env.py:227-234]() for waypoint generation

**Sources:** [d4rl/locomotion/maze_env.py:208-212](), [d4rl/locomotion/maze_env.py:227-234](), [d4rl/locomotion/maze_env.py:306-340]()

---

# Page: Evaluation and Metrics

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/ope.py](d4rl/ope.py)
- [scripts/reference_scores/generate_ref_min_score.py](scripts/reference_scores/generate_ref_min_score.py)
- [scripts/reference_scores/maze2d_bullet_controller.py](scripts/reference_scores/maze2d_bullet_controller.py)

</details>



This page documents D4RL's evaluation and metrics system, which provides tools for off-policy evaluation and reference score generation. The system enables researchers to assess policy performance using standardized metrics and compare results against reference baselines. For information about dataset management and score normalization infrastructure, see [Dataset Management System](#2.1).

## Overview

D4RL's evaluation system consists of two main components: off-policy evaluation metrics for comparing policies and scripts for generating reference scores that serve as performance baselines. The system is designed to provide standardized evaluation protocols for offline reinforcement learning research.

```mermaid
graph TB
    subgraph "Evaluation System Architecture"
        A["`d4rl.ope`"]
        B["`Reference Score Generation`"]
        C["`Policy Evaluation`"]
    end
    
    subgraph "Core Metrics Module"
        D["`UNDISCOUNTED_POLICY_RETURNS`"]
        E["`DISCOUNTED_POLICY_RETURNS`"]
        F["`get_returns()`"]
        G["`normalize()`"]
    end
    
    subgraph "Evaluation Metrics"
        H["`ranking_correlation_metric()`"]
        I["`precision_at_k_metric()`"]
        J["`recall_at_k_metric()`"]
        K["`value_error_metric()`"]
        L["`policy_regret_metric()`"]
    end
    
    subgraph "Score Generation Scripts"
        M["`generate_ref_min_score.py`"]
        N["`maze2d_bullet_controller.py`"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    
    B --> M
    B --> N
    
    C --> A
    C --> B
```

Sources: [d4rl/ope.py:1-133](), [scripts/reference_scores/generate_ref_min_score.py:1-39](), [scripts/reference_scores/maze2d_bullet_controller.py:1-50]()

## Off-Policy Evaluation Metrics

The `d4rl.ope` module provides a comprehensive set of metrics for evaluating off-policy learning algorithms. These metrics enable comparison of policy rankings, value estimation accuracy, and performance relative to expert policies.

### Predefined Policy Returns

The system maintains dictionaries of reference returns for standard locomotion policies:

| Return Type | Policy Coverage | Usage |
|-------------|----------------|-------|
| `UNDISCOUNTED_POLICY_RETURNS` | halfcheetah, hopper, walker2d | Undiscounted evaluation |
| `DISCOUNTED_POLICY_RETURNS` | halfcheetah, hopper, walker2d | Discounted evaluation |

```mermaid
graph LR
    subgraph "Policy Return Lookup"
        A["`get_returns(policy_id, discounted=False)`"]
        B["`UNDISCOUNTED_POLICY_RETURNS`"]
        C["`DISCOUNTED_POLICY_RETURNS`"]
    end
    
    A --> B
    A --> C
    
    B --> D["`halfcheetah-medium: 3985.82`"]
    B --> E["`hopper-expert: 3624.47`"]
    B --> F["`walker2d-random: 896.48`"]
    
    C --> G["`halfcheetah-medium: 324.84`"]
    C --> H["`hopper-expert: 271.69`"]
    C --> I["`walker2d-random: 78.46`"]
```

Sources: [d4rl/ope.py:8-37]()

### Core Evaluation Functions

#### Score Normalization

The `normalize()` function standardizes scores using reference minimum and maximum values:

```python
def normalize(policy_id, score):
    key = policy_id + '-v0'
    min_score = infos.REF_MIN_SCORE[key]
    max_score = infos.REF_MAX_SCORE[key]
    return (score - min_score) / (max_score - min_score)
```

#### Policy Ranking Metrics

**Ranking Correlation**: Computes Spearman's rank correlation coefficient to measure how well estimated policy rankings match true performance rankings.

**Precision@K**: Measures the fraction of top-k policies that are actually among the top-n relevant policies in the true ranking.

**Recall@K**: Measures the fraction of truly top-n policies that appear in the estimated top-k ranking.

```mermaid
graph TB
    subgraph "Ranking Evaluation Pipeline"
        A["`Policy List`"]
        B["`get_returns() for each policy`"]
        C["`Sort by estimated values`"]
        D["`Sort by true values`"]
    end
    
    subgraph "Ranking Metrics"
        E["`ranking_correlation_metric()`"]
        F["`precision_at_k_metric()`"]
        G["`recall_at_k_metric()`"]
    end
    
    A --> B
    B --> C
    B --> D
    
    C --> E
    D --> E
    
    C --> F
    D --> F
    
    C --> G
    D --> G
    
    E --> H["`Spearman correlation [-1, 1]`"]
    F --> I["`Precision score [0, 1]`"]
    G --> J["`Recall score [0, 1]`"]
```

Sources: [d4rl/ope.py:47-106]()

#### Value Estimation Metrics

**Value Error**: Measures absolute error between estimated and true normalized policy values.

**Policy Regret**: Computes regret relative to expert policies, defined as the difference between the best expert performance and the policy's performance.

Sources: [d4rl/ope.py:109-132]()

## Reference Score Generation

D4RL includes scripts to generate reference scores that serve as performance baselines for normalization and evaluation.

### Random Policy Baseline Generation

The `generate_ref_min_score.py` script generates minimum reference scores by evaluating random policies:

```mermaid
graph LR
    subgraph "Random Baseline Generation"
        A["`generate_ref_min_score.py`"]
        B["`gym.make(env_name)`"]
        C["`env.action_space.sample()`"]
        D["`Average returns over episodes`"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> E["`REF_MIN_SCORE baseline`"]
```

Key parameters:
- `--env_name`: Target environment
- `--num_episodes`: Number of evaluation episodes (default: 100)
- Uses seeded random action sampling for reproducibility

Sources: [scripts/reference_scores/generate_ref_min_score.py:11-38]()

### Expert Policy Evaluation

For maze environments, specialized controllers generate expert-level reference scores:

```mermaid
graph TB
    subgraph "Expert Score Generation"
        A["`maze2d_bullet_controller.py`"]
        B["`WaypointController`"]
        C["`Maze Navigation`"]
    end
    
    subgraph "Controller Configuration"
        D["`p_gain = 10.0`"]
        E["`d_gain = -2.0`"]
        F["`str_maze_spec`"]
    end
    
    A --> B
    B --> D
    B --> E
    B --> F
    
    B --> C
    C --> G["`Expert trajectory returns`"]
```

The waypoint controller uses proportional-derivative control for optimal maze navigation, generating high-performance reference trajectories.

Sources: [scripts/reference_scores/maze2d_bullet_controller.py:22-45]()

## Integration with Dataset System

The evaluation metrics integrate with D4RL's dataset management system through the `infos` module, which provides reference scores for normalization:

```mermaid
graph TB
    subgraph "Dataset Integration"
        A["`d4rl.infos`"]
        B["`REF_MIN_SCORE`"]
        C["`REF_MAX_SCORE`"]
    end
    
    subgraph "OPE Module Usage"
        D["`normalize() function`"]
        E["`value_error_metric()`"]
        F["`policy_regret_metric()`"]
    end
    
    A --> B
    A --> C
    
    B --> D
    C --> D
    
    D --> E
    D --> F
```

This integration ensures consistent score normalization across all evaluation metrics and enables fair comparison between different policies and algorithms.

Sources: [d4rl/ope.py:4](), [d4rl/ope.py:40-44]()

---

# Page: Specialized Environments

# Specialized Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/pointmaze_bullet/__init__.py](d4rl/pointmaze_bullet/__init__.py)
- [d4rl/pointmaze_bullet/bullet_maze.py](d4rl/pointmaze_bullet/bullet_maze.py)
- [scripts/check_bullet.py](scripts/check_bullet.py)

</details>



This document covers D4RL's specialized environment implementations that use alternative physics engines or provide unique functionality beyond the standard MuJoCo-based environments. The primary focus is on PyBullet-based environments, which serve as alternative implementations for locomotion and navigation tasks.

For standard locomotion environments using MuJoCo, see [Locomotion Environments](#3.1). For MuJoCo-based point maze environments, see [Locomotion Environments](#3.1).

## PyBullet Physics Engine Support

D4RL provides PyBullet-based implementations as alternatives to MuJoCo environments. PyBullet offers an open-source physics simulation that can run the same types of tasks as MuJoCo without licensing requirements.

### Supported Environment Categories

The PyBullet implementation covers two main categories:

| Category | Environment Pattern | Example IDs |
|----------|-------------------|-------------|
| Locomotion | `bullet-{robot}-{dataset}-v0` | `bullet-halfcheetah-medium-v0` |
| Navigation | `bullet-maze2d-{maze}-v0` | `bullet-maze2d-umaze-v0` |

**Bullet Locomotion Environments:**
- HalfCheetah, Walker2d, Hopper, Ant
- Dataset types: random, medium, expert, medium-replay, medium-expert

**Bullet Maze Environments:**
- Open, U-maze, Medium, Large maze configurations
- 2D point navigation tasks with sparse rewards

Sources: [scripts/check_bullet.py:8-33]()

## Bullet Maze Implementation

The bullet maze environments provide PyBullet-based 2D navigation tasks as alternatives to the MuJoCo point maze environments.

### Architecture Overview

```mermaid
graph TB
    subgraph "Bullet Maze System"
        A[MazeRobot] --> B["bullet_robot.MJCFBasedRobot"]
        C[Maze2DBulletEnv] --> D["env_bases.MJCFBaseBulletEnv"]
        C --> E["offline_env.OfflineEnv"]
        
        F["maze_model.point_maze()"] --> G["MJCF XML Generation"]
        G --> H["Temporary XML Storage"]
        H --> A
        
        I["maze_model.parse_maze()"] --> J["Maze Array Parsing"]
        J --> C
    end
    
    subgraph "Registration System"
        K["pointmaze_bullet/__init__.py"] --> L["gym.register()"]
        L --> M["bullet-maze2d-*-v0 IDs"]
    end
    
    C --> K
```

Sources: [d4rl/pointmaze_bullet/bullet_maze.py:11-29](), [d4rl/pointmaze_bullet/bullet_maze.py:74-82]()

### MazeRobot Class

The `MazeRobot` class extends `bullet_robot.MJCFBasedRobot` to provide a PyBullet-based point agent for maze navigation.

**Key Properties:**
- **Position Access**: `qpos` property returns 2D position from `particle.get_position()[0:2]`
- **Velocity Calculation**: `qvel` computed as finite difference `(qpos - last_qpos) / dt`
- **State Representation**: 4-dimensional state combining position and velocity
- **Action Application**: Torque control via `ball_x.set_motor_torque()` and `ball_y.set_motor_torque()`

**MJCF Generation Process:**
1. Generate MJCF model using `maze_model.point_maze(maze_spec)`
2. Create MD5 hash of maze specification for unique filename
3. Store temporary XML file in `~/.d4rl/datasets/tmp_bullet_xml/`
4. Load XML model into PyBullet robot

Sources: [d4rl/pointmaze_bullet/bullet_maze.py:11-29](), [d4rl/pointmaze_bullet/bullet_maze.py:30-72]()

### Maze2DBulletEnv Class

The main environment class inherits from both `env_bases.MJCFBaseBulletEnv` and `offline_env.OfflineEnv`, providing PyBullet physics simulation with offline dataset functionality.

```mermaid
graph LR
    subgraph "Environment Initialization"
        A["maze_spec"] --> B["MazeRobot Creation"]
        A --> C["maze_model.parse_maze()"]
        C --> D["Reset Locations"]
        C --> E["Goal Locations"]
        
        F["reward_type"] --> G["Sparse/Dense Reward"]
        H["reset_target"] --> I["Target Reset Policy"]
    end
    
    subgraph "Runtime Components"
        J["Step Loop"] --> K["Action Clipping"]
        K --> L["robot.apply_action()"]
        L --> M["scene.global_step()"]
        M --> N["Reward Calculation"]
        
        O["Reset Process"] --> P["reset_model()"]
        P --> Q["Random Location Selection"]
        Q --> R["robot.set_state()"]
    end
```

**Core Methods:**
- **step()**: Clips actions to [-1,1], applies physics simulation, calculates rewards
- **reset_model()**: Randomly selects reset location from valid maze positions
- **set_target()**: Updates goal location for reward calculation
- **reward calculation**: Supports both sparse (binary) and dense (exponential distance) rewards

Sources: [d4rl/pointmaze_bullet/bullet_maze.py:74-104](), [d4rl/pointmaze_bullet/bullet_maze.py:120-164]()

## Environment Registration

The bullet maze environments are registered using the standard Gym registration system with maze-specific configurations.

### Registration Pattern

```mermaid
graph TB
    subgraph "Registration Configuration"
        A["MAZE_SPECS"] --> B["OPEN, U_MAZE, MEDIUM_MAZE, LARGE_MAZE"]
        C["infos.REF_MIN_SCORE"] --> D["Reference Score Lookup"]
        E["infos.REF_MAX_SCORE"] --> F["Reference Score Lookup"]
        G["infos.DATASET_URLS"] --> H["Dataset URL Lookup"]
        
        I["gym.register()"] --> J["Environment ID"]
        I --> K["Entry Point"]
        I --> L["Max Episode Steps"]
        I --> M["Kwargs Dictionary"]
        
        B --> M
        D --> M
        F --> M
        H --> M
    end
```

**Registered Environments:**

| Environment ID | Maze Spec | Max Episodes | Entry Point |
|---------------|-----------|--------------|-------------|
| `bullet-maze2d-open-v0` | `OPEN` | 150 | `Maze2DBulletEnv` |
| `bullet-maze2d-umaze-v0` | `U_MAZE` | 300 | `Maze2DBulletEnv` |
| `bullet-maze2d-medium-v0` | `MEDIUM_MAZE` | 600 | `Maze2DBulletEnv` |
| `bullet-maze2d-large-v0` | `LARGE_MAZE` | 800 | `Maze2DBulletEnv` |

**Common Configuration:**
- **Reward Type**: `sparse` (binary success/failure)
- **Reset Target**: `False` (fixed goal locations)
- **Dataset Integration**: URLs and reference scores from `infos` module

Sources: [d4rl/pointmaze_bullet/__init__.py:5-59]()

## Validation and Testing

D4RL includes comprehensive testing infrastructure for bullet environments to ensure dataset integrity and environment functionality.

### Testing Script Architecture

The `check_bullet.py` script validates all bullet environments systematically:

```mermaid
graph TB
    subgraph "Bullet Environment Testing"
        A["ENVS List"] --> B["Locomotion Environments"]
        A --> C["Maze Environments"]
        
        B --> D["bullet-halfcheetah-*-v0"]
        B --> E["bullet-walker2d-*-v0"]
        B --> F["bullet-hopper-*-v0"]
        B --> G["bullet-ant-*-v0"]
        
        C --> H["bullet-maze2d-open-v0"]
        C --> I["bullet-maze2d-umaze-v0"]
        C --> J["bullet-maze2d-medium-v0"]
        C --> K["bullet-maze2d-large-v0"]
        
        L["Test Loop"] --> M["gym.make()"]
        M --> N["env.get_dataset()"]
        N --> O["Dataset Validation"]
        O --> P["Environment Step Test"]
    end
```

**Validation Checks:**
- **Dataset Structure**: Validates presence of `observations`, `actions`, `rewards`, `terminals`
- **Array Dimensions**: Ensures consistent shapes across dataset components
- **Environment Functionality**: Tests `reset()` and `step()` methods
- **Score Normalization**: Validates `get_normalized_score()` functionality

**Test Coverage**: 33 bullet environments total (29 locomotion + 4 maze)

Sources: [scripts/check_bullet.py:8-33](), [scripts/check_bullet.py:43-61]()

## Implementation Details

### Physics Engine Integration

The bullet environments integrate PyBullet through the `pybullet_envs` framework while maintaining compatibility with D4RL's offline dataset system.

**Key Integration Points:**
- **Scene Management**: Uses `scene_abstract.SingleRobotEmptyScene` with gravity and timestep configuration
- **State Persistence**: Implements PyBullet state saving/restoration for efficient resets
- **Robot Control**: Motor torque control through PyBullet joint interfaces
- **Observation Space**: Maintains consistent observation format with MuJoCo equivalents

### File System Management

Bullet maze environments use temporary XML file generation for MJCF models:

**Storage Location**: `~/.d4rl/datasets/tmp_bullet_xml/`
**Naming Convention**: MD5 hash of maze specification string
**File Management**: Automatic directory creation and XML persistence

Sources: [d4rl/pointmaze_bullet/bullet_maze.py:14-21](), [d4rl/pointmaze_bullet/bullet_maze.py:106-107]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/proposal.md](.github/ISSUE_TEMPLATE/proposal.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/stale.yml](.github/stale.yml)

</details>



This document provides essential information for developers and contributors working on the D4RL codebase. It covers the project's current maintenance status, contribution workflows, GitHub processes, and internal code organization patterns.

For detailed information about the internal package structure and base classes, see [Package Architecture](#6.1). For specific contribution guidelines and development workflows, see [Contributing](#6.2).

## Project Status and Development Philosophy

D4RL is currently in **maintenance mode** as part of a broader migration strategy within the Farama Foundation ecosystem. The project focuses on:

- **Stability over new features**: Priority on bug fixes and compatibility maintenance
- **Ecosystem migration**: Transitioning components to specialized libraries (Gymnasium, Minari, Gymnasium-Robotics)
- **Legacy support**: Maintaining existing functionality while discouraging new environment additions

```mermaid
graph TD
    subgraph "Current D4RL Status"
        A["D4RL Repository"] --> B["Maintenance Mode"]
        B --> C["Bug Fixes Only"]
        B --> D["Legacy Support"]
        B --> E["Migration Support"]
    end
    
    subgraph "Migration Target Libraries"
        F["Gymnasium"]
        G["Minari"]
        H["Gymnasium-Robotics"] 
        I["MiniGrid"]
    end
    
    E --> F
    E --> G
    E --> H
    E --> I
    
    subgraph "Development Focus"
        J["Stability"]
        K["Compatibility"]
        L["Documentation"]
    end
    
    C --> J
    D --> K
    D --> L
```

Sources: [.github/FUNDING.yml:1-2]()

## GitHub Issue and Pull Request Management

The project uses structured templates and automated workflows to manage contributions and issue tracking.

### Issue Management System

```mermaid
graph TB
    subgraph "Issue Types"
        A["bug.md"] --> A1["Bug Reports"]
        B["question.md"] --> B1["Questions"] 
        C["proposal.md"] --> C1["Feature Proposals"]
    end
    
    subgraph "Issue Processing"
        D["Issue Triage"]
        E["Stale Bot"]
        F["Label Management"]
    end
    
    subgraph "Issue Labels"
        G["more-information-needed"]
        H["stale"]
        I["pinned"]
        J["security"]
    end
    
    A1 --> D
    B1 --> D
    C1 --> D
    
    D --> F
    F --> G
    F --> H
    F --> I
    F --> J
    
    E --> H
```

**Issue Template Requirements:**

| Template | Required Fields | Validation |
|----------|----------------|------------|
| Bug Report | Description, Code example, System info | Checklist verification |
| Question | Advanced/nontrivial questions only | Beginner redirect |
| Proposal | Motivation, Pitch, Alternatives | Duplicate check required |

Sources: [.github/ISSUE_TEMPLATE/bug.md:1-26](), [.github/ISSUE_TEMPLATE/question.md:1-15](), [.github/ISSUE_TEMPLATE/proposal.md:1-32]()

### Pull Request Workflow

The PR process enforces code quality through mandatory checklists and automated validation.

```mermaid
graph TD
    subgraph "PR_Submission"
        A["PULL_REQUEST_TEMPLATE.md"] --> B["Description Required"]
        A --> C["Type Classification"]
        A --> D["Issue Linking"]
    end
    
    subgraph "Quality_Gates"
        E["pre-commit_checks"]
        F["Code_Comments"]
        G["Documentation_Updates"]
        H["Test_Coverage"]
        I["Warning_Free_Build"]
    end
    
    subgraph "PR_Types"
        J["Bug Fix"]
        K["New Feature"] 
        L["Breaking Change"]
        M["Documentation Update"]
    end
    
    C --> J
    C --> K
    C --> L
    C --> M
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
```

**PR Checklist Requirements:**
- Pre-commit hooks execution: `pre-commit run --all-files`
- Code documentation in complex areas
- Corresponding documentation updates
- Zero new warnings
- Test coverage for fixes/features
- All tests passing locally

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-49]()

## Automated Issue Management

The repository uses a stale bot configuration to manage inactive issues automatically.

### Stale Bot Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `daysUntilStale` | 60 days | Mark inactive issues as stale |
| `daysUntilClose` | 14 days | Close stale issues |
| `onlyLabels` | `more-information-needed` | Target specific issue types |
| `exemptLabels` | `pinned`, `security`, `[Status] Maybe Later` | Protect important issues |
| `limitPerRun` | 30 actions/hour | Rate limiting |

**Exemption Rules:**
- Issues in projects: `exemptProjects: true`
- Issues in milestones: `exemptMilestones: true` 
- Issues with assignees: `exemptAssignees: true`

Sources: [.github/stale.yml:1-62]()

## Development Environment Setup

### Prerequisites and Dependencies

D4RL requires careful environment setup due to its diverse physics engine dependencies:

**Core Requirements:**
- Python 3.7+
- MuJoCo (primary physics engine)
- OpenAI Gym compatibility
- HDF5 for dataset management

**Optional Dependencies:**
- PyBullet (for bullet-based environments)
- CARLA simulator (for autonomous driving)
- SUMO/Flow (for traffic simulation)

### Pre-commit Hook Setup

Quality assurance relies on pre-commit hooks for consistent code formatting and validation:

```bash
# Setup pre-commit hooks
pip install pre-commit
pre-commit install

# Run checks on all files
pre-commit run --all-files
```

## Code Organization Patterns

### Domain-Based Module Structure

The codebase follows a domain-driven architecture where each environment category maintains its own registration and implementation modules.

```mermaid
graph TB
    subgraph "Domain_Modules"
        A["d4rl/locomotion/__init__.py"] --> A1["AntMaze Registration"]
        B["d4rl/gym_mujoco/__init__.py"] --> B1["MuJoCo Env Registration"]
        C["d4rl/hand_manipulation_suite/__init__.py"] --> C1["Hand Task Registration"]
        D["d4rl/kitchen/__init__.py"] --> D1["Kitchen Task Registration"]
        E["d4rl/carla/__init__.py"] --> E1["CARLA Env Registration"]
        F["d4rl/flow/__init__.py"] --> F1["Flow Traffic Registration"]
    end
    
    subgraph "Central_Registry"
        G["gym.envs.registration.register"]
    end
    
    subgraph "Base_Classes"
        H["OfflineEnv"]
        I["MujocoEnv"] 
        J["CarlaEnv"]
    end
    
    A1 --> G
    B1 --> G
    C1 --> G
    D1 --> G
    E1 --> G
    F1 --> G
    
    G --> H
    H --> I
    H --> J
```

### Registration Pattern Implementation

Each domain module follows a consistent pattern for environment registration:

1. **Factory Functions**: Create configured environment instances
2. **Registration Calls**: Register with `gym.envs.registration.register`
3. **Metadata Binding**: Link to dataset URLs and reference scores
4. **Wrapper Application**: Apply `OfflineEnv` wrapper for dataset access

**Common Registration Parameters:**
- `id`: Environment identifier (e.g., `"antmaze-umaze-v0"`)
- `entry_point`: Factory function path
- `max_episode_steps`: Episode length limit
- `kwargs`: Environment-specific configuration

Sources: Based on domain module analysis from architecture diagrams

## Quality Assurance Framework

### Testing Strategy

The project emphasizes:
- **Integration Testing**: Environment instantiation and dataset loading
- **Regression Testing**: Ensuring existing functionality remains stable  
- **Compatibility Testing**: Cross-platform and dependency validation

### Code Review Process

**Review Criteria:**
- Adherence to existing patterns
- Impact on maintenance burden
- Compatibility with migration strategy
- Documentation completeness

### Maintenance Philosophy

Given the project's maintenance mode status:
- **Conservative Changes**: Prefer minimal, low-risk modifications
- **Backward Compatibility**: Maintain existing API stability
- **Clear Justification**: Document rationale for any changes
- **Migration Alignment**: Consider impact on ecosystem transition

This development guide reflects D4RL's current status as a stable, maintenance-mode project focused on reliability and ecosystem integration rather than active feature development.

---

# Page: Package Architecture

# Package Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [d4rl/kitchen/adept_envs/mujoco_env.py](d4rl/kitchen/adept_envs/mujoco_env.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of D4RL's internal package structure, base classes, and architectural patterns for developers contributing to the codebase. For information about using D4RL environments and datasets, see [Overview](#1). For contributing guidelines and development workflows, see [Contributing](#6.2).

## Package Structure Overview

D4RL follows a domain-based modular architecture where each environment category is organized into its own subpackage. The package structure is defined in the setuptools configuration and follows Python packaging standards.

```mermaid
graph TD
    subgraph "d4rl/"
        A["__init__.py"]
        B["infos.py"]
        C["offline_env.py"]
        
        subgraph "locomotion/"
            D1["__init__.py"]
            D2["ant_maze_v0.py"]
            D3["assets/"]
        end
        
        subgraph "hand_manipulation_suite/"
            E1["__init__.py"]
            E2["adroit_env.py"]
            E3["assets/"]
            E4["Adroit/"]
        end
        
        subgraph "kitchen/"
            F1["__init__.py"]
            F2["kitchen_envs.py"]
            F3["adept_envs/"]
        end
        
        subgraph "gym_mujoco/"
            G1["__init__.py"]
            G2["mujoco_env.py"]
        end
        
        subgraph "flow/"
            H1["__init__.py"]
            H2["flow_envs.py"]
        end
        
        subgraph "carla/"
            I1["__init__.py"]
            I2["carla_env.py"]
        end
    end
    
    A --> D1
    A --> E1
    A --> F1
    A --> G1
    A --> H1
    A --> I1
```

**Sources:** [setup.py:49-73]()

## Core Dependencies and Their Roles

The package architecture is built around several key external dependencies that provide different capabilities:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `gym` | `<0.24.0` | Environment interface and registration |
| `mujoco_py` | Latest | Primary physics simulation backend |
| `pybullet` | Latest | Alternative physics simulation backend |
| `h5py` | Latest | Dataset file format and I/O |
| `dm_control` | `>=1.0.3` | Alternative MuJoCo backend |
| `mjrl` | Git master | Reinforcement learning utilities |

```mermaid
graph TD
    subgraph "Physics Backends"
        A["mujoco_py"]
        B["pybullet"] 
        C["dm_control"]
    end
    
    subgraph "D4RL Core"
        D["OfflineEnv"]
        E["MujocoEnv"]
        F["Environment Registration"]
    end
    
    subgraph "Data Layer"
        G["h5py"]
        H["Dataset Management"]
    end
    
    subgraph "Interface Layer"
        I["gym.Env"]
        J["gym.make()"]
    end
    
    A --> E
    C --> E
    B --> D
    E --> D
    D --> I
    F --> J
    G --> H
    H --> D
    
    I --> J
```

**Sources:** [setup.py:62-72]()

## Base Class Hierarchy

D4RL implements a layered base class architecture that provides common functionality while allowing specialization for different physics backends and environment types.

### MujocoEnv Base Class

The `MujocoEnv` class serves as the foundation for all MuJoCo-based environments in D4RL:

```mermaid
graph TD
    A["gym.Env"]
    B["MujocoEnv"]
    C["OfflineEnv"]
    D["KitchenBase"]
    E["AdroitEnv"]
    F["AntMazeEnv"]
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    
    subgraph "Core Functionality"
        G["MujocoSimRobot"]
        H["Simulation Management"]
        I["Rendering System"]
        J["State Management"]
    end
    
    B --> G
    B --> H
    B --> I
    B --> J
```

The `MujocoEnv` class provides several key architectural features:

- **Dual Backend Support**: Can use either `mujoco_py` or `dm_control` backends through the `use_dm_backend` parameter [d4rl/kitchen/adept_envs/mujoco_env.py:44]()
- **Simulation Robot Abstraction**: Uses `MujocoSimRobot` to manage simulation state and rendering [d4rl/kitchen/adept_envs/mujoco_env.py:62-68]()
- **Gym Compatibility**: Handles both old and new gym API versions with fallback mechanisms [d4rl/kitchen/adept_envs/mujoco_env.py:86-104]()
- **Observation Space Management**: Supports both flat arrays and dictionary observations [d4rl/kitchen/adept_envs/mujoco_env.py:90-96]()

**Sources:** [d4rl/kitchen/adept_envs/mujoco_env.py:37-201]()

## Asset and Resource Management

D4RL includes substantial asset files that are packaged with the distribution to support various environment domains:

```mermaid
graph TD
    subgraph "Package Data Configuration"
        A["setup.py package_data"]
    end
    
    subgraph "Locomotion Assets"
        B["locomotion/assets/*"]
        B1["XML model files"]
        B2["Mesh files"]
        B3["Texture files"]
    end
    
    subgraph "Hand Manipulation Assets"
        C["hand_manipulation_suite/assets/*"]
        C1["Adroit/gallery/*"]
        C2["Adroit/resources/*"]
        C3["Adroit/resources/meshes/*"]
        C4["Adroit/resources/textures/*"]
    end
    
    A --> B
    A --> C
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C3 --> C2
    C4 --> C2
```

The asset management system ensures that:
- Model files are bundled with the package installation
- Assets are accessible to environments at runtime
- Different environment domains maintain separate asset namespaces
- Complex environments like Adroit have hierarchical asset organization

**Sources:** [setup.py:51-61]()

## Module Initialization Patterns

Each domain module follows a consistent initialization pattern that registers environments with the gym registry:

```mermaid
graph TD
    subgraph "Domain Module Pattern"
        A["domain/__init__.py"]
        B["Environment Registration"]
        C["Factory Functions"]
        D["gym.envs.registration.register()"]
    end
    
    subgraph "Registration Parameters"
        E["id: 'env-name-v0'"]
        F["entry_point: 'module:class'"]
        G["max_episode_steps"]
        H["kwargs"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    
    subgraph "Examples"
        I["locomotion/__init__.py"]
        J["kitchen/__init__.py"]
        K["hand_manipulation_suite/__init__.py"]
    end
    
    A --> I
    A --> J
    A --> K
```

This pattern ensures:
- Consistent environment naming conventions
- Automatic registration when modules are imported
- Centralized configuration of environment parameters
- Easy discovery of available environments

**Sources:** [setup.py:49]()

## Python Version Compatibility

D4RL maintains compatibility across a specific range of Python versions with careful consideration of dependency constraints:

| Component | Python Version Support | Rationale |
|-----------|----------------------|-----------|
| Core Package | `>=3.7, <3.11` | Balance of modern features and broad compatibility |
| Gym Interface | `<0.24.0` | API stability before major gym refactoring |
| MuJoCo Backend | `mujoco_py` | Legacy but stable MuJoCo bindings |

The version constraints are designed to provide a stable foundation while the broader RL ecosystem transitions to newer standards like Gymnasium and Minari.

**Sources:** [setup.py:48]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/proposal.md](.github/ISSUE_TEMPLATE/proposal.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/stale.yml](.github/stale.yml)

</details>



This document outlines the contribution guidelines, workflows, and processes for the D4RL project. It covers how to report bugs, propose features, submit pull requests, and understand the project's current maintenance status. For information about the overall package architecture and codebase structure, see [Package Architecture](#6.1).

## Project Status and Contribution Context

D4RL is currently in maintenance mode as part of the broader Farama Foundation ecosystem migration strategy. The project accepts bug fixes and critical improvements but is not actively developing new features, as many components are being migrated to specialized libraries like Gymnasium, Gymnasium-Robotics, and Minari.

### Migration Status Overview

```mermaid
graph TD
    subgraph "Contribution Types"
        A1["Bug Fixes"]
        A2["Critical Issues"]
        A3["Documentation Updates"]
        A4["Security Fixes"]
    end
    
    subgraph "D4RL Maintenance Mode"
        B1["Accepted Contributions"]
        B2["Limited New Features"]
        B3["Migration Support"]
    end
    
    subgraph "Migration Targets"
        C1["Gymnasium"]
        C2["Gymnasium-Robotics"]
        C3["Minari Dataset Repo"]
        C4["MiniGrid Library"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    
    B2 --> B3
    B3 --> C1
    B3 --> C2
    B3 --> C3
    B3 --> C4
```

Sources: [.github/ISSUE_TEMPLATE/bug.md](), [.github/ISSUE_TEMPLATE/proposal.md]()

## Issue Management System

The project uses GitHub Issues with structured templates to manage different types of contributions. The issue management system includes automated stale issue handling and specific templates for different contribution types.

### Issue Types and Templates

| Issue Type | Template File | Purpose | Required Information |
|------------|---------------|---------|---------------------|
| Bug Report | `.github/ISSUE_TEMPLATE/bug.md` | Report reproducible bugs | System info, code example, reproduction steps |
| Feature Proposal | `.github/ISSUE_TEMPLATE/proposal.md` | Propose new functionality | Motivation, pitch, alternatives |
| Question | `.github/ISSUE_TEMPLATE/question.md` | Ask technical questions | Advanced/non-trivial questions only |

### Bug Reporting Process

When reporting bugs, contributors must provide specific information as defined in [.github/ISSUE_TEMPLATE/bug.md:7-26]():

**Required Elements:**
- Clear bug description
- Minimal reproduction code example
- System information including:
  - D4RL installation method (pip, docker, source)
  - Operating system (Linux officially supported)
  - Python version
- Confirmation that similar issue doesn't exist

### Issue Lifecycle Management

```mermaid
graph TD
    subgraph "Issue Creation"
        A1["New Issue Created"]
        A2["Template Applied"]
        A3["Initial Triage"]
    end
    
    subgraph "Issue Processing"
        B1["more-information-needed"]
        B2["Active Discussion"]
        B3["Ready for Development"]
    end
    
    subgraph "Automated Management"
        C1["Stale Detection (60 days)"]
        C2["Auto-close (14 days)"]
        C3["Exempt Labels Applied"]
    end
    
    subgraph "Resolution"
        D1["Fixed via PR"]
        D2["Closed as Invalid"]
        D3["Closed as Stale"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> B1
    A3 --> B2
    A3 --> B3
    
    B1 --> C1
    B2 --> C1
    C1 --> C2
    C1 --> C3
    
    B3 --> D1
    A3 --> D2
    C2 --> D3
```

The automated stale issue management is configured in [.github/stale.yml:1-62]() with the following parameters:

- **Stale Threshold:** 60 days of inactivity
- **Auto-close:** 14 days after marked stale
- **Exempt Labels:** `pinned`, `security`, `"[Status] Maybe Later"`
- **Target:** Issues only (not pull requests)

Sources: [.github/ISSUE_TEMPLATE/bug.md](), [.github/ISSUE_TEMPLATE/question.md](), [.github/ISSUE_TEMPLATE/proposal.md](), [.github/stale.yml:4-8](), [.github/stale.yml:14-18]()

## Pull Request Workflow

The pull request process follows a structured template with specific requirements for code quality, testing, and documentation. All contributions must go through the standard GitHub pull request workflow with mandatory checks.

### Pull Request Requirements

As defined in [.github/PULL_REQUEST_TEMPLATE.md:33-41](), all pull requests must include:

**Pre-submission Checklist:**
- `pre-commit` checks executed with `pre-commit run --all-files`
- Code comments for complex areas
- Documentation updates for changes
- No new warnings generated
- Tests proving fix effectiveness or feature functionality
- All unit tests passing locally

### Pull Request Types

Contributors must identify their change type in [.github/PULL_REQUEST_TEMPLATE.md:9-16]():

- **Bug Fix:** Non-breaking change that fixes an issue
- **New Feature:** Non-breaking change that adds functionality  
- **Breaking Change:** Fix or feature causing existing functionality to break
- **Documentation Update:** Changes requiring documentation updates

### Code Quality and Review Process

```mermaid
graph TD
    subgraph "Pre-submission"
        A1["Developer Creates PR"]
        A2["Fill PR Template"]
        A3["Run pre-commit Checks"]
        A4["Execute Local Tests"]
    end
    
    subgraph "Automated Checks"
        B1["GitHub Actions CI"]
        B2["Code Style Validation"]
        B3["Test Suite Execution"]
        B4["Documentation Build"]
    end
    
    subgraph "Review Process"
        C1["Maintainer Review"]
        C2["Community Feedback"]
        C3["Changes Requested"]
        C4["Approval Granted"]
    end
    
    subgraph "Merge Process"
        D1["Final Checks Pass"]
        D2["Merge to Main"]
        D3["Release Integration"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> C1
    
    C1 --> C2
    C2 --> C3
    C3 --> A3
    C2 --> C4
    C4 --> D1
    
    D1 --> D2
    D2 --> D3
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:33-41](), [.github/PULL_REQUEST_TEMPLATE.md:9-16]()

## Development Setup and Guidelines

### Pre-commit Configuration

The project requires `pre-commit` hooks to be installed and executed before submitting pull requests. This ensures consistent code formatting and catches common issues early in the development process.

**Setup Process:**
1. Install pre-commit: `pip install pre-commit`
2. Install hooks: `pre-commit install`
3. Run on all files: `pre-commit run --all-files`

### Testing Requirements

All contributions must include appropriate tests and ensure existing tests continue to pass. The testing strategy focuses on:

- **Unit Tests:** Testing individual components and functions
- **Integration Tests:** Testing environment interactions and dataset loading
- **Regression Tests:** Ensuring bug fixes don't reintroduce issues

### Documentation Standards

Contributors must update documentation when making changes that affect:
- Public APIs and interfaces
- Environment registration and usage
- Dataset access patterns
- Installation or setup procedures

## Community Guidelines and Support Channels

### Question Handling Policy

The project maintains a clear policy for handling questions as outlined in [.github/ISSUE_TEMPLATE/question.md:9-14]():

**Beginner Questions:** Directed to external communities
- Reddit: `r/reinforcementlearning`
- Discord: RL Discord (beginners channel)

**Advanced Questions:** Welcome on GitHub Issues
- Areas with lacking documentation
- Non-trivial technical discussions
- Complex implementation questions

### Communication Expectations

Contributors should expect:
- **Response Time:** Variable based on maintenance mode status
- **Review Thoroughness:** High standards for code quality and compatibility
- **Migration Guidance:** Recommendations for using newer ecosystem libraries when appropriate

Sources: [.github/ISSUE_TEMPLATE/question.md:9-14]()

## Contribution Impact and Legacy

Given D4RL's maintenance mode status, contributors should understand the long-term impact of their contributions:

**High-Impact Contributions:**
- Bug fixes affecting dataset loading or environment functionality
- Security vulnerabilities and performance issues
- Documentation improvements for migration guidance

**Limited-Impact Contributions:**
- New environment implementations (better suited for Gymnasium)
- Major feature additions (likely to be declined)
- Extensive API changes (conflicts with stability goals)

This approach ensures D4RL remains stable and functional while the ecosystem transitions to the new distributed architecture under the Farama Foundation.

Sources: [.github/ISSUE_TEMPLATE/bug.md](), [.github/ISSUE_TEMPLATE/proposal.md](), [.github/PULL_REQUEST_TEMPLATE.md](), [.github/stale.yml]()