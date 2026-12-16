<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/D4RL · page 2 Core Architecture · fetched 2026-11-13 -->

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

