<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/D4RL · page 4 Tools and Utilities · fetched 2026-11-13 -->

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

