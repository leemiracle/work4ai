<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/warp-drive · page 7 Example Environments · fetched 2026-11-13 -->

# Example Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/tag_continuous/tag_continuous.py](example_envs/tag_continuous/tag_continuous.py)
- [example_envs/tag_gridworld/tag_gridworld.py](example_envs/tag_gridworld/tag_gridworld.py)
- [warp_drive/cuda_includes/Makefile](warp_drive/cuda_includes/Makefile)
- [warp_drive/utils/common.py](warp_drive/utils/common.py)
- [warp_drive/utils/env_registrar.py](warp_drive/utils/env_registrar.py)
- [warp_drive/utils/gpu_environment_context.py](warp_drive/utils/gpu_environment_context.py)

</details>



## Purpose and Scope

This page provides documentation on the example environments included with WarpDrive, which demonstrate how to build single and multi-agent reinforcement learning environments that can be accelerated on GPUs. These examples serve as templates for creating your own custom environments compatible with the WarpDrive framework.

For information about the core architecture of WarpDrive, see [System Architecture](#2). For details on training systems, see [Training System](#5).

## Environment Overview

WarpDrive includes two main example environments, both implementing variants of a tag game:

1. **TagContinuous**: A physics-based tag game in a continuous 2D space with multiple taggers and runners
2. **TagGridWorld**: A simplified, grid-based tag game with multiple taggers and a single runner

Both environments are implemented to run on either CPU or GPU, demonstrating the flexibility of the WarpDrive framework.

```mermaid
classDiagram
    class CUDAEnvironmentContext {
        +initialize_step_function_context()
        +get_data_dictionary()
        +get_tensor_dictionary()
        +get_reset_pool_dictionary()
    }
    
    class TagContinuous {
        +episode_length
        +grid_length
        +num_taggers
        +num_runners
        +reset()
        +step()
        +update_state()
        +compute_reward()
    }
    
    class TagGridWorld {
        +episode_length
        +grid_length
        +num_taggers
        +reset()
        +step()
        +update_state()
    }
    
    class CUDATagGridWorld {
        +get_data_dictionary()
        +step()
    }
    
    class CUDATagGridWorldWithResetPool {
        +get_data_dictionary()
        +get_reset_pool_dictionary()
        +step()
    }
    
    CUDAEnvironmentContext <|-- TagContinuous
    
    TagGridWorld <|-- CUDATagGridWorld
    CUDAEnvironmentContext <|-- CUDATagGridWorld
    
    TagGridWorld <|-- CUDATagGridWorldWithResetPool
    CUDAEnvironmentContext <|-- CUDATagGridWorldWithResetPool
```

Sources:
- [example_envs/tag_continuous/tag_continuous.py:28-307]()
- [example_envs/tag_gridworld/tag_gridworld.py:22-130]()
- [example_envs/tag_gridworld/tag_gridworld.py:320-475]()
- [warp_drive/utils/gpu_environment_context.py:5-45]()

## Environment Integration Architecture

The example environments demonstrate how to integrate with the WarpDrive framework through a consistent architecture. Both CPU and GPU execution paths are supported through the same environment interface.

```mermaid
flowchart TD
    subgraph "WarpDrive Framework"
        ER["EnvironmentRegistrar"]
        EW["EnvWrapper"]
        CUDA["CUDA Managers"]
    end
    
    subgraph "Example Environments"
        TC["TagContinuous"]
        TG["TagGridWorld"]
        CTG["CUDATagGridWorld"]
        CTGR["CUDATagGridWorldWithResetPool"]
    end
    
    subgraph "Environment Context"
        CCTX["CUDAEnvironmentContext"]
    end
    
    ER -->|"registers"| TC
    ER -->|"registers"| TG
    ER -->|"registers"| CTG
    ER -->|"registers"| CTGR
    
    EW -->|"wraps"| TC
    EW -->|"wraps"| TG
    EW -->|"wraps"| CTG
    EW -->|"wraps"| CTGR
    
    CUDA -->|"interacts with"| CCTX
    
    CCTX -->|"inherited by"| TC
    CCTX -->|"inherited by"| CTG
    CCTX -->|"inherited by"| CTGR
    
    TC -->|"CPU/GPU"| EW
    TG -->|"CPU only"| EW
    CTG -->|"GPU only"| EW
    CTGR -->|"GPU with reset pool"| EW
```

Sources:
- [warp_drive/utils/env_registrar.py:4-132]()
- [warp_drive/utils/gpu_environment_context.py:5-45]()

## TagContinuous Environment

`TagContinuous` is a physics-based tag game in a continuous 2D space. It features multiple taggers trying to tag multiple runners.

### Environment Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_taggers` | int | Number of tagger agents |
| `num_runners` | int | Number of runner agents |
| `grid_length` | float | Size of the square grid |
| `episode_length` | int | Maximum steps per episode |
| `max_speed` | float | Maximum agent speed |
| `skill_level_runner` | float | Speed multiplier for runners |
| `skill_level_tagger` | float | Speed multiplier for taggers |
| `tagging_distance` | float | Minimum distance to consider a tag |
| `runner_exits_game_after_tagged` | bool | Whether tagged runners exit the game |
| `env_backend` | str | Execution backend ("cpu", "pycuda", or "numba") |

Sources:
- [example_envs/tag_continuous/tag_continuous.py:38-124]()

### Game Dynamics

In TagContinuous, agents move in a continuous 2D space with physics-based movement:
- Agents have position, direction, speed, and acceleration
- Actions control acceleration and direction changes
- Taggers try to get close to runners
- Runners try to avoid taggers
- Agents can't move beyond the grid boundaries

### State and Observations

```mermaid
flowchart LR
    subgraph "Agent State"
        LOC_X["loc_x (position X)"]
        LOC_Y["loc_y (position Y)"]
        SP["speed"]
        DIR["direction"]
        ACC["acceleration"]
        SIG["still_in_the_game"]
    end
    
    subgraph "Observations"
        OWN["Own State"]
        OTH["Other Agents' States"]
        TYPE["Agent Types (tagger/runner)"]
        TIME["Normalized Timestep"]
    end
    
    LOC_X --> OWN
    LOC_Y --> OWN
    SP --> OWN
    DIR --> OWN
    ACC --> OWN
    
    LOC_X --> OTH
    LOC_Y --> OTH
    SP --> OTH
    DIR --> OTH
    ACC --> OTH
    
    SIG --> OTH
    TYPE --> OTH
```

Sources:
- [example_envs/tag_continuous/tag_continuous.py:446-610]()

### Reward Structure

- Taggers:
  - Positive reward for tagging a runner
  - Optional step penalty for each step the game continues
  - Optional penalty for hitting edges
  
- Runners:
  - Negative reward for being tagged
  - Optional reward for each step not tagged
  - Optional reward for surviving until the end
  - Optional penalty for hitting edges

Sources:
- [example_envs/tag_continuous/tag_continuous.py:612-677]()

### GPU Acceleration

The environment's `step()` method can execute on either CPU or GPU:

```mermaid
flowchart TB
    START["step(actions)"]
    CHECK{"env_backend == 'cpu'?"}
    
    CPU["CPU Execution Path:
    - update_state()
    - generate_observation()
    - compute_reward()"]
    
    GPU["GPU Execution Path:
    - Prepare CUDA function arguments
    - Call cuda_step() kernel
    - Process takes place on GPU"]
    
    START --> CHECK
    CHECK -->|"Yes"| CPU
    CHECK -->|"No"| GPU
```

Sources:
- [example_envs/tag_continuous/tag_continuous.py:796-887]()

## TagGridWorld Environment

`TagGridWorld` is a simplified, grid-based version of the tag game. Unlike TagContinuous, it features multiple taggers trying to tag a single runner.

### Environment Variants

TagGridWorld comes in three implementations:
1. `TagGridWorld`: Base CPU implementation
2. `CUDATagGridWorld`: GPU-accelerated version
3. `CUDATagGridWorldWithResetPool`: GPU version with random starting position pool

### Environment Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_taggers` | int | Number of tagger agents |
| `grid_length` | int | Size of the square grid |
| `episode_length` | int | Maximum steps per episode |
| `wall_hit_penalty` | float | Penalty for hitting walls |
| `tag_reward_for_tagger` | float | Reward for taggers upon tagging |
| `tag_penalty_for_runner` | float | Penalty for runner upon being tagged |
| `step_cost_for_tagger` | float | Cost per step for taggers |
| `use_full_observation` | bool | Whether agents see all others or just nearest |
| `env_backend` | str | Execution backend ("cpu", "pycuda", or "numba") |

Sources:
- [example_envs/tag_gridworld/tag_gridworld.py:30-62]()

### Game Dynamics

In TagGridWorld, agents move on a discrete grid:
- Agents can move in 5 directions (up, down, left, right, or stay)
- Taggers start at the center
- Runner starts at the corner (0,0)
- Game ends when the runner is tagged or episode length is reached

### State and Observations

The state space includes:
- `loc_x`: X-position on grid
- `loc_y`: Y-position on grid

Observations can be either:
- Full observation: Information about all agents
- Partial observation: Information about self and most relevant other agent

Sources:
- [example_envs/tag_gridworld/tag_gridworld.py:194-275]()

### Reset Pool Mechanism

The `CUDATagGridWorldWithResetPool` variant demonstrates how to use a pool of starting positions that can be randomly selected when environments are reset. This is useful for increasing environment diversity during training.

```mermaid
flowchart LR
    subgraph "Reset Pool"
        RP["Random Position Generator"]
        XP["X Position Pool (N variants)"]
        YP["Y Position Pool (N variants)"]
    end
    
    subgraph "Environment Reset"
        RST["reset()"]
        RWP["reset_with_pool()"]
    end
    
    RP -->|"generates"| XP
    RP -->|"generates"| YP
    
    XP -->|"provides"| RWP
    YP -->|"provides"| RWP
    
    RST -->|"default"| ENV["Environment State"]
    RWP -->|"randomized"| ENV
```

Sources:
- [example_envs/tag_gridworld/tag_gridworld.py:383-445]()

## Environment Registration

The example environments can be registered with the WarpDrive framework using the `EnvironmentRegistrar`:

```mermaid
sequenceDiagram
    participant ER as EnvironmentRegistrar
    participant ENV as Environment Class
    participant FW as WarpDrive Framework
    
    ER->>ER: add(env_backend, cuda_env_src_path)
    ENV->>ER: Register with @env_registrar.add decorator
    ER->>ER: Store in _cpu_envs, _cuda_envs, or _numba_envs
    
    FW->>ER: get(name, env_backend)
    ER->>FW: Return appropriate environment class
```

Sources:
- [warp_drive/utils/env_registrar.py:4-132]()

## GPU Implementation Details

To implement an environment that can run on the GPU, environments must:

1. Inherit from `CUDAEnvironmentContext`
2. Implement `get_data_dictionary()` to define data that will be transferred to the GPU
3. Optionally implement `get_reset_pool_dictionary()` for environment resets with randomization

The GPU environment execution bypasses most of the Python code and runs directly on the GPU, providing significant speedups.

Sources:
- [warp_drive/utils/gpu_environment_context.py:5-45]()
- [example_envs/tag_continuous/tag_continuous.py:680-756]()
- [example_envs/tag_gridworld/tag_gridworld.py:327-349]()

## Data Flow Between CPU and GPU

```mermaid
flowchart TD
    subgraph "CPU Side"
        ENV["Environment Class"]
        DD["Data Dictionary"]
        RPD["Reset Pool Dictionary"]
    end
    
    subgraph "GPU Side"
        GS["CUDA Global State"]
        STEP["CUDA Step Function"]
        OBS["CUDA Generated Observations"]
        REW["CUDA Computed Rewards"]
    end
    
    ENV -->|"get_data_dictionary()"| DD
    ENV -->|"get_reset_pool_dictionary()"| RPD
    
    DD -->|"push_data_to_device()"| GS
    RPD -->|"push_data_to_device()"| GS
    
    ENV -->|"step()"| STEP
    STEP -->|"operates on"| GS
    GS -->|"produces"| OBS
    GS -->|"produces"| REW
    
    OBS -->|"pull_data_from_device()"| ENV
    REW -->|"pull_data_from_device()"| ENV
```

Sources:
- [example_envs/tag_continuous/tag_continuous.py:680-756]()
- [example_envs/tag_continuous/tag_continuous.py:796-852]()
- [example_envs/tag_gridworld/tag_gridworld.py:351-380]()

## Using the Example Environments

The example environments can be instantiated directly or through the environment registrar:

```python
# Direct instantiation
from example_envs.tag_continuous.tag_continuous import TagContinuous
env = TagContinuous(num_taggers=5, num_runners=10, env_backend="cpu")

# Using environment registrar
from warp_drive.utils.env_registrar import env_registrar
Env = env_registrar.get("tagcontinuous", env_backend="pycuda")
env = Env(num_taggers=5, num_runners=10)
```

For GPU execution, the environment must be wrapped by a `EnvWrapper` that handles the GPU data transfer and function execution.

Sources:
- [warp_drive/utils/env_registrar.py:68-86]()

---

