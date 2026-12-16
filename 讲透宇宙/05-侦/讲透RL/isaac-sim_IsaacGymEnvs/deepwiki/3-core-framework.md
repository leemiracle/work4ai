<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacGymEnvs · page 3 Core Framework · fetched 2026-11-13 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



The Core Framework of IsaacGymEnvs provides the foundation for creating, managing, and training reinforcement learning agents in physics-based environments. This document outlines the architecture and key components that enable high-performance, GPU-accelerated simulation of robotics environments across multiple parallel instances.

For information about creating custom tasks, see [Extending the Framework](#7).

## Environment Architecture

The Core Framework is built around a hierarchical class structure that provides standardized interfaces for reinforcement learning algorithms to interact with physics simulations.

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +allocate_buffers()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +observation_space
        +action_space
        +num_envs
    }
    
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +step(actions)
        +reset()
        +reset_idx(env_ids)
        +apply_randomizations(dr_params)
        +render()
    }
    
    class TaskImplementations {
        +Ant
        +Humanoid
        +ShadowHand
        +FrankaCabinet
        +etc...
    }
    
    Env <|-- VecTask
    VecTask <|-- TaskImplementations
```

**Diagram: Class Hierarchy in the Core Framework**

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:67-207](isaacgymenvs/tasks/base/vec_task.py:67-207)
- [docs/framework.md:36-63](docs/framework.md:36-63)

### Base Classes

The framework consists of two main base classes:

1. **Env**: An abstract base class that defines the interface for all environments, including methods for stepping through simulations, resetting environments, and accessing observation and action spaces.

2. **VecTask**: The primary class that extends `Env` and implements common functionality for vectorized environments. This class handles:
   - Creation and management of the simulation
   - Observation and reward buffers
   - Physics stepping
   - Rendering
   - Domain randomization

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:67-206](isaacgymenvs/tasks/base/vec_task.py:67-206)
- [isaacgymenvs/tasks/base/vec_task.py:207-1196](isaacgymenvs/tasks/base/vec_task.py:207-1196)

## Environment Creation

The framework provides a streamlined approach to creating vectorized environments through the `isaacgymenvs.make()` function.

```mermaid
sequenceDiagram
    participant User
    participant make as "isaacgymenvs.make()"
    participant TaskMap as "isaacgym_task_map"
    participant TaskClass as "Task Class"
    participant VecTask as "VecTask"
    participant IsaacGym as "Isaac Gym API"
    
    User->>make: make(seed, task_name, num_envs, ...)
    make->>TaskMap: Look up task by name
    TaskMap->>make: Return task class
    make->>TaskClass: Create task instance
    TaskClass->>VecTask: Initialize base class
    VecTask->>IsaacGym: create_sim()
    IsaacGym-->>VecTask: Return simulation handle
    VecTask->>VecTask: allocate_buffers()
    VecTask->>VecTask: set_viewer()
    VecTask-->>TaskClass: Base initialization complete
    TaskClass-->>make: Return initialized task
    make-->>User: Return environment
```

**Diagram: Environment Creation Flow**

Sources:
- [train.py:123-145](train.py:123-145)
- [isaacgymenvs/utils/rlgames_utils.py:53-127](isaacgymenvs/utils/rlgames_utils.py:53-127)

### Environment Creation Parameters

When creating environments, several key parameters can be configured:

| Parameter | Description |
|-----------|-------------|
| `seed` | Random seed for reproducibility |
| `task_name` | Name of the task to create (e.g., "Ant", "Humanoid") |
| `num_envs` | Number of parallel environments to simulate |
| `sim_device` | Device for physics simulation (e.g., "cuda:0" or "cpu") |
| `rl_device` | Device for RL algorithms (e.g., "cuda:0") |
| `graphics_device_id` | Graphics device ID for rendering |
| `headless` | Whether to run without visualization |
| `force_render` | Whether to always render in each step |
| `virtual_screen_capture` | Enable screen capture for RGB array rendering |

Sources:
- [train.py:123-145](train.py:123-145)
- [README.md:38-52](README.md:38-52)

## Simulation Step Cycle

The core of the framework is the simulation step cycle, which defines how actions are applied, physics is simulated, and observations are collected.

```mermaid
flowchart TD
    A["step(actions)"] --> B["pre_physics_step(actions)"]
    B --> C["simulate physics for control_freq_inv steps"]
    C --> D["post_physics_step()"]
    D --> E["compute rewards"]
    E --> F["check for environment resets"]
    F --> G["return observations, rewards, resets, info"]
    
    subgraph "Task-specific implementation"
        B
        D
        E
    end
    
    subgraph "VecTask implementation"
        A
        C
        F
        G
    end
```

**Diagram: Simulation Step Cycle**

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:360-408](isaacgymenvs/tasks/base/vec_task.py:360-408)

### Key Components of the Step Cycle

1. **Pre-Physics Step**:
   - Task-specific implementation that applies actions to the environment
   - Must be implemented by derived task classes
   
2. **Physics Simulation**:
   - Simulates the environment for a specified number of physics steps
   - Controlled by `control_freq_inv` parameter
   
3. **Post-Physics Step**:
   - Task-specific implementation that computes observations and rewards
   - Must be implemented by derived task classes
   
4. **Observation and Reward Processing**:
   - Updates observation and reward buffers
   - Handles domain randomization if enabled
   - Clips observations to specified ranges

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:348-358](isaacgymenvs/tasks/base/vec_task.py:348-358)
- [isaacgymenvs/tasks/base/vec_task.py:360-408](isaacgymenvs/tasks/base/vec_task.py:360-408)

## Buffer Management

The `VecTask` class manages several essential buffers for reinforcement learning:

| Buffer | Description | Shape |
|--------|-------------|-------|
| `obs_buf` | Observation buffer | (num_envs, num_observations) |
| `states_buf` | State buffer for asymmetric actor-critic | (num_envs, num_states) |
| `rew_buf` | Reward buffer | (num_envs) |
| `reset_buf` | Reset indicators | (num_envs) |
| `timeout_buf` | Timeout indicators | (num_envs) |
| `progress_buf` | Step counters | (num_envs) |
| `randomize_buf` | Domain randomization counters | (num_envs) |

These buffers are allocated on the appropriate device (CPU or GPU) and provide the interface between the physics simulation and the reinforcement learning algorithms.

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:301-325](isaacgymenvs/tasks/base/vec_task.py:301-325)

## Training Integration

The core framework integrates with RL Games for training through a well-defined interface.

```mermaid
sequenceDiagram
    participant train as "train.py"
    participant Hydra as "Hydra Config"
    participant RLGames as "RL Games"
    participant RLGPUEnv as "RLGPUEnv Wrapper"
    participant VecTask as "VecTask Environment"
    
    train->>Hydra: Load configuration
    Note over train,Hydra: Config includes task and training parameters
    
    train->>VecTask: Create environment via isaacgymenvs.make()
    
    train->>RLGPUEnv: Wrap environment for RL Games
    RLGPUEnv->>VecTask: Wrap environment interface
    
    train->>RLGames: Initialize algorithms with config
    
    loop Training Loop
        RLGames->>RLGPUEnv: Get observations
        RLGPUEnv->>VecTask: Call env.step() or env.reset()
        VecTask-->>RLGPUEnv: Return observations, rewards, dones, info
        RLGPUEnv-->>RLGames: Return processed observations
        
        RLGames->>RLGames: Compute actions using policy
        RLGames->>RLGPUEnv: Apply actions
        RLGPUEnv->>VecTask: Pass actions to env.step()
        
        RLGames->>RLGames: Update policy with collected experiences
    end
    
    train->>train: Save trained model
```

**Diagram: Training Integration**

Sources:
- [train.py:70-216](train.py:70-216)
- [isaacgymenvs/utils/rlgames_utils.py:242-296](isaacgymenvs/utils/rlgames_utils.py:242-296)

### RL Games Integration Components

1. **Environment Wrappers**:
   - `RLGPUEnv`: Standard wrapper for vectorized environments
   - `ComplexObsRLGPUEnv`: Wrapper for environments with complex observation spaces

2. **Observers**:
   - `RLGPUAlgoObserver`: Monitors training statistics and logs them
   - `MultiObserver`: Allows combining multiple observers

3. **Training Configuration**:
   - Managed through Hydra configuration system
   - Includes algorithm parameters, network architecture, and training hyperparameters

Sources:
- [isaacgymenvs/utils/rlgames_utils.py:130-423](isaacgymenvs/utils/rlgames_utils.py:130-423)
- [train.py:38-69](train.py:38-69)

## Configuration System

The framework uses Hydra for configuration management, allowing for flexible and modular configuration of tasks and training algorithms.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Hydra"]
    B --> C1["Base Config (config.yaml)"]
    C1 --> D["Merged Configuration"]
    
    B --> C2["Task Config (task/Ant.yaml)"]
    C2 --> D
    
    B --> C3["Training Config (train/AntPPO.yaml)"]
    C3 --> D
    
    D --> E["train.py"]
    E --> F["Environment Creation"]
    E --> G["Training Setup"]
```

**Diagram: Configuration System**

Sources:
- [train.py:71-72](train.py:71-72)
- [isaacgymenvs/cfg/config.yaml:1-73](isaacgymenvs/cfg/config.yaml:1-73)
- [README.md:112-141](README.md:112-141)

### Key Configuration Categories

| Configuration | Purpose | Example File |
|---------------|---------|--------------|
| Base Config | Global settings | `config.yaml` |
| Task Config | Environment-specific settings | `task/Ant.yaml` |
| Training Config | Algorithm parameters | `train/AntPPO.yaml` |

The configuration system enables:
- Command-line overrides for experiments
- Structured organization of parameters
- Default values with environment-specific overrides
- Integration with training algorithms

Sources:
- [README.md:112-141](README.md:112-141)

## Domain Randomization Support

The Core Framework includes built-in support for domain randomization, which is crucial for sim-to-real transfer in robotics applications.

```mermaid
flowchart TD
    A["apply_randomizations()"] --> B["Determine Randomization Scope"]
    B --> C1["Non-environment Parameters"]
    B --> C2["Environment-specific Parameters"]
    
    C1 --> D1["Observations"]
    C1 --> D2["Actions"]
    C1 --> D3["Simulation Parameters"]
    
    C2 --> E1["Actor Properties"]
    E1 --> F1["DOF Properties"]
    E1 --> F2["Rigid Body Properties"]
    E1 --> F3["Rigid Shape Properties"]
    
    D1 --> G["Apply Distribution"]
    D2 --> G
    D3 --> G
    F1 --> G
    F2 --> G
    F3 --> G
    
    G --> H1["Uniform Distribution"]
    G --> H2["Gaussian Distribution"]
    G --> H3["LogUniform Distribution"]
    
    H1 --> I["Apply Operation"]
    H2 --> I
    H3 --> I
    
    I --> J1["Additive"]
    I --> J2["Scaling"]
```

**Diagram: Domain Randomization System**

Sources:
- [isaacgymenvs/tasks/base/vec_task.py:610-740](isaacgymenvs/tasks/base/vec_task.py:610-740)
- [isaacgymenvs/utils/dr_utils.py:35-228](isaacgymenvs/utils/dr_utils.py:35-228)

### Domain Randomization Components

1. **Randomization Types**:
   - Observations: Modify agent observations
   - Actions: Modify agent actions
   - Simulation Parameters: Modify physics simulation parameters
   - Actor Properties: Modify robot properties (stiffness, damping, etc.)

2. **Distribution Types**:
   - Uniform: Random values from a uniform distribution
   - Gaussian: Random values from a normal distribution
   - LogUniform: Random values from a log-uniform distribution

3. **Operations**:
   - Additive: Add random values to parameters
   - Scaling: Multiply parameters by random values

4. **Scheduling**:
   - Linear: Gradually increase randomization over time
   - Constant: Apply randomization after a specified number of steps

Sources:
- [isaacgymenvs/utils/dr_utils.py:71-132](isaacgymenvs/utils/dr_utils.py:71-132)
- [isaacgymenvs/tasks/base/vec_task.py:610-740](isaacgymenvs/tasks/base/vec_task.py:610-740)

## Summary

The Core Framework of IsaacGymEnvs provides a comprehensive foundation for reinforcement learning in physics-based environments. Key advantages include:

1. **Vectorized Execution**: Simulates hundreds or thousands of environments in parallel for efficient data collection
2. **GPU Acceleration**: Leverages GPU for physics simulation and RL computation
3. **Standardized Interface**: Provides a consistent API for different tasks and algorithms
4. **Domain Randomization**: Built-in support for sim-to-real transfer techniques
5. **Flexible Configuration**: Hydra-based configuration system for easy experiment management

Understanding the Core Framework is essential for both using the provided environments and extending the system with custom tasks and training algorithms.

Sources:
- [README.md:6-14](README.md:6-14)
- [docs/framework.md:1-45](docs/framework.md:1-45)

---

