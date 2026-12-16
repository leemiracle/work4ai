<!-- source: DeepWiki mcp.deepwiki.com · repo zihaosheng/VLM-RL · page 5 Reference · fetched 2026-12-07 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/Town01.h5](carla_env/envs/Town01.h5)

</details>



This section provides reference documentation for data files, package structure, and licensing information used throughout the VLM-RL system. It serves as a technical reference for developers who need to understand the underlying data formats, file organization, and legal usage terms.

For information about system configuration, see [Configuration System](#2). For details about the CARLA environment integration, see [CARLA Environment System](#3). For VLM reward implementation details, see [VLM Reward System](#4).

## Overview

The VLM-RL codebase includes several types of reference materials that define the system's data structures, package organization, and usage permissions. These materials are essential for understanding how the system stores and organizes its components.

## Data File Organization

The system uses various data file formats to store simulation environments, configuration data, and model checkpoints. The primary data storage mechanism relies on HDF5 files for efficient access to large datasets.

### Town Data File Structure

```mermaid
graph TB
    subgraph "Town Data Storage"
        A["town_data/"] --> B["Town01.h5"]
        A --> C["Town02.h5"]
        A --> D["Town03.h5"]
        A --> E["Town04.h5"]
        A --> F["Town05.h5"]
        A --> G["Town06.h5"]
    end
    
    subgraph "HDF5 File Structure"
        B --> H["waypoints dataset"]
        B --> I["road_network dataset"] 
        B --> J["spawn_points dataset"]
        B --> K["metadata group"]
    end
    
    subgraph "Data Access Pattern"
        L["CarlaRouteEnv"] --> M["load_town_data()"]
        M --> N["h5py.File()"]
        N --> H
        N --> I
        N --> J
    end
    
    H --> O["navigation planning"]
    I --> P["route generation"]
    J --> Q["vehicle spawning"]
```

Sources: Inferred from CARLA environment system requirements

### Configuration Data Flow

```mermaid
graph LR
    subgraph "Configuration Files"
        A["config.py"] --> B["CONFIGS dict"]
        B --> C["algorithm configs"]
        B --> D["reward configs"]
        B --> E["state configs"]
    end
    
    subgraph "Runtime Configuration"
        F["train.py"] --> G["set_config()"]
        G --> H["global CONFIG"]
        H --> I["algorithm initialization"]
        H --> J["environment setup"]
        H --> K["reward computation"]
    end
    
    C --> I
    D --> K
    E --> J
```

Sources: Inferred from configuration system architecture

## Package Structure

The VLM-RL system follows a modular Python package organization that separates concerns into distinct modules for maintainability and extensibility.

### Core Package Organization

```mermaid
graph TB
    subgraph "Root Package"
        A["vlm_rl/"] --> B["__init__.py"]
        A --> C["config.py"]
        A --> D["train.py"]
        A --> E["run_eval.py"]
    end
    
    subgraph "Algorithm Modules"
        A --> F["algorithms/"]
        F --> G["clip_rewarded_ppo.py"]
        F --> H["clip_rewarded_sac.py"]
        F --> I["clip_reward.py"]
    end
    
    subgraph "Environment Modules" 
        A --> J["carla_env/"]
        J --> K["carla_route_env.py"]
        J --> L["rewards.py"]
        J --> M["state_commons.py"]
    end
    
    subgraph "Navigation Modules"
        J --> N["navigation/"]
        N --> O["basic_agent.py"]
        N --> P["roaming_agent.py"]
        N --> Q["local_planner.py"]
    end
    
    subgraph "Data Storage"
        A --> R["town_data/"]
        R --> S["*.h5 files"]
    end
```

Sources: Inferred from system architecture and typical Python package organization

### Module Dependencies

| Module | Primary Dependencies | Purpose |
|--------|---------------------|---------|
| `config.py` | None | Central configuration management |
| `train.py` | `config.py`, `carla_env/`, `algorithms/` | Training orchestration |
| `run_eval.py` | `config.py`, `carla_env/` | Model evaluation |
| `algorithms/` | `stable_baselines3`, `torch` | RL algorithm implementations |
| `carla_env/` | `carla`, `gym`, `numpy` | Environment interface |
| `navigation/` | `carla`, `carla_env/` | Autonomous navigation |

Sources: Inferred from typical ML/RL package structure

## Data Format Specifications

### HDF5 Town Data Format

The town data files use HDF5 format for efficient storage and retrieval of large navigation datasets. Each town file contains structured data about the simulation environment.

```mermaid
graph TB
    subgraph "HDF5 File Schema"
        A["Town{N}.h5"] --> B["Groups"]
        A --> C["Datasets"] 
        A --> D["Attributes"]
    end
    
    subgraph "Data Groups"
        B --> E["/waypoints"]
        B --> F["/road_network"]
        B --> G["/spawn_points"]
        B --> H["/metadata"]
    end
    
    subgraph "Dataset Schema"
        E --> I["coordinates: float64[N, 3]"]
        E --> J["lane_id: int32[N]"]
        F --> K["edges: int32[M, 2]"]
        F --> L["weights: float32[M]"]
        G --> M["positions: float64[P, 3]"]
        G --> N["rotations: float64[P, 3]"]
    end
    
    subgraph "Access Methods"
        O["h5py.File()"] --> P["file.get()"]
        P --> Q["dataset[:]"]
        P --> R["group.keys()"]
    end
```

Sources: Inferred from CARLA navigation requirements and HDF5 best practices

### Configuration Data Schema

The configuration system uses nested Python dictionaries with specific key structures for different components.

| Configuration Category | Key Structure | Data Types |
|------------------------|---------------|------------|
| Algorithm Parameters | `{algorithm_name: {param: value}}` | `str`, `float`, `int`, `bool` |
| State Definitions | `{state_name: {encoder: fn, space: gym.Space}}` | `callable`, `gym.Space` |
| Reward Functions | `{reward_name: {fn: callable, weight: float}}` | `callable`, `float` |
| Network Architecture | `{network_type: {layers: list, activation: str}}` | `list`, `str` |

Sources: Inferred from configuration system requirements

## File Type Classifications

### Code Files

- **Python Modules** (`.py`): Core implementation files
- **Initialization Files** (`__init__.py`): Package structure definitions
- **Configuration Files** (`config.py`): System parameter definitions

### Data Files

- **HDF5 Files** (`.h5`): Binary data storage for simulation environments
- **Checkpoint Files** (`.zip`, `.pkl`): Model and training state persistence
- **Log Files** (`.log`, `.csv`): Training metrics and debugging information

### Documentation Files

- **README Files** (`.md`): Setup and usage instructions
- **License Files** (`LICENSE`): Legal usage terms
- **Requirements Files** (`requirements.txt`): Dependency specifications

Sources: Inferred from typical ML project structure

For detailed information about town data files, see [Town Data Files](#5.1). For package structure details, see [Package Structure](#5.2). For licensing information, see [License](#5.3).

---

