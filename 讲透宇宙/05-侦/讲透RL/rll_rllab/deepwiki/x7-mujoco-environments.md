<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page MuJoCo Environments · fetched 2026-11-13 -->

# MuJoCo Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/envs/base.py](rllab/envs/base.py)
- [rllab/envs/mujoco/mujoco_env.py](rllab/envs/mujoco/mujoco_env.py)
- [sandbox/rocky/tf/samplers/batch_sampler.py](sandbox/rocky/tf/samplers/batch_sampler.py)

</details>



## Purpose and Overview

This page documents the MuJoCo environment system in rllab, which provides physics-based simulation environments using the MuJoCo physics engine. These environments allow for training and testing reinforcement learning agents on a variety of robotic control tasks. For information about Gym integration, see [Gym Integration](#3.1.1).

Sources: [rllab/envs/mujoco/mujoco_env.py:36-245]()

## Architecture

MuJoCo environments in rllab are implemented through the `MujocoEnv` class, which inherits from the base `Env` class. The `MujocoEnv` class serves as a foundation for specific MuJoCo-based environments and handles the core interaction with the MuJoCo physics engine.

### Class Hierarchy

```mermaid
graph TD
    Env["Env (Base Class)"]
    MujocoEnv["MujocoEnv"]
    SpecificEnvs["Specific Environment Implementations<br>(HalfCheetah, Hopper, etc.)"]
    
    Env --> MujocoEnv
    MujocoEnv --> SpecificEnvs
```

Sources: [rllab/envs/base.py:6-101](), [rllab/envs/mujoco/mujoco_env.py:36-245]()

### Core Components

The `MujocoEnv` class consists of several key components that handle different aspects of the environment simulation:

```mermaid
graph TD
    subgraph "MujocoEnv Core Components"
        Model["MjModel<br>(Physics Model)"]
        Data["Model.data<br>(Simulation State)"]
        Viewer["MjViewer<br>(Visualization)"]
        ActionSpace["action_space<br>(Box Space)"]
        ObservationSpace["observation_space<br>(Box Space)"]
    end
    
    MujocoEnv["MujocoEnv"] --- Model
    Model --- Data
    MujocoEnv --- Viewer
    MujocoEnv --- ActionSpace
    MujocoEnv --- ObservationSpace
```

Sources: [rllab/envs/mujoco/mujoco_env.py:36-88](), [rllab/envs/mujoco/mujoco_env.py:90-103]()

## Environment Setup and Initialization

### Model Loading

The `MujocoEnv` class loads MuJoCo models from XML files. It supports two methods of model specification:

1. **Direct loading**: Load a model directly from an XML file
2. **Template-based generation**: Generate a model from a Mako template with customizable parameters

```mermaid
graph LR
    subgraph "Model Loading Process"
        Start["Initialization"]
        CheckPath["Check file_path"]
        LoadDirect["Load model directly<br>MjModel(file_path)"]
        Template["Template file<br>(.mako extension)"]
        Render["Render template<br>with custom args"]
        TempFile["Write to<br>temporary file"]
        LoadTemplate["Load model from<br>temporary file"]
        InitState["Initialize state<br>variables"]
    end
    
    Start --> CheckPath
    CheckPath -->|"file_path provided"| CheckType
    CheckPath -->|"file_path not provided"| DefaultPath
    DefaultPath["Use self.__class__.FILE<br>in MODEL_DIR"] --> CheckType
    
    CheckType{"Is template?<br>(.mako)"}
    CheckType -->|"Yes"| Template
    CheckType -->|"No"| LoadDirect
    
    Template --> Render
    Render --> TempFile
    TempFile --> LoadTemplate
    
    LoadDirect --> InitState
    LoadTemplate --> InitState
```

Sources: [rllab/envs/mujoco/mujoco_env.py:42-88]()

### Initialization Parameters

The `MujocoEnv` initialization accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `action_noise` | float | Noise added to controls, proportional to action bounds |
| `file_path` | string | Path to the MuJoCo XML model file (optional) |
| `template_args` | dict | Arguments for template rendering (if using a template) |

Sources: [rllab/envs/mujoco/mujoco_env.py:39-42]()

## Environment Interface

### Action and Observation Spaces

MuJoCo environments define the action and observation spaces as follows:

- **Action Space**: A Box space with bounds determined by the model's actuator control ranges
- **Observation Space**: A Box space with large bounds containing all possible observations

```python
@cached_property
@overrides
def action_space(self):
    bounds = self.model.actuator_ctrlrange
    lb = bounds[:, 0]
    ub = bounds[:, 1]
    return spaces.Box(lb, ub)

@cached_property
@overrides
def observation_space(self):
    shp = self.get_current_obs().shape
    ub = BIG * np.ones(shp)
    return spaces.Box(ub * -1, ub)
```

Sources: [rllab/envs/mujoco/mujoco_env.py:90-103]()

### Observation Composition

The default observation in MuJoCo environments is a comprehensive state vector that includes:

- Joint positions (`qpos`)
- Joint velocities (`qvel`)
- Inertia data (`cinert`)
- Velocity data (`cvel`)
- Actuator forces (`qfrc_actuator`)
- External forces (`cfrc_ext`)
- Constraint forces (`qfrc_constraint`)
- Contact distances (`cdists`)
- Center of mass velocity (`dcom`)

Sources: [rllab/envs/mujoco/mujoco_env.py:134-157]()

### Core Methods

The `MujocoEnv` class implements several core methods that define the environment's behavior:

```mermaid
graph TD
    subgraph "MujocoEnv Core Methods"
        Reset["reset()"]
        ResetMujoco["reset_mujoco()"]
        GetCurrentObs["get_current_obs()"]
        ForwardDynamics["forward_dynamics(action)"]
        Step["step(action)<br>(implemented by subclasses)"]
        Render["render()"]
    end
    
    Reset --> ResetMujoco
    Reset --> GetCurrentObs
    Step -->|"usually calls"| ForwardDynamics
    Step -->|"returns"| GetCurrentObs
    ForwardDynamics -->|"updates"| ModelData["model.data"]
```

Sources: [rllab/envs/mujoco/mujoco_env.py:126-191](), [rllab/envs/base.py:7-31]()

#### Reset Method

The `reset` method reinitializes the environment to a starting state:

1. Calls `reset_mujoco` to reset the MuJoCo simulation state
2. Updates the center of mass and its derivative
3. Returns the current observation

Sources: [rllab/envs/mujoco/mujoco_env.py:126-132]()

#### Forward Dynamics

The `forward_dynamics` method applies an action and advances the simulation:

1. Sets the control inputs with optional noise
2. Steps the simulation forward by `frame_skip` steps
3. Updates the center of mass velocity

Sources: [rllab/envs/mujoco/mujoco_env.py:184-191]()

## Rendering and Visualization

The `MujocoEnv` class provides methods for rendering the environment state:

### Rendering Methods

```mermaid
graph TD
    subgraph "Rendering System"
        GetViewer["get_viewer()"]
        Render["render(mode='human'|'rgb_array')"]
        StartViewer["start_viewer()"]
        StopViewer["stop_viewer()"]
    end
    
    Render -->|"mode='human'"| GetViewer
    Render -->|"mode='rgb_array'"| GetViewer
    StartViewer --> GetViewer
    StopViewer -->|"if viewer exists"| Viewer["viewer.finish()"]
    GetViewer -->|"if viewer is None"| CreateViewer["Create MjViewer"]
```

Sources: [rllab/envs/mujoco/mujoco_env.py:193-220]()

### Rendering Modes

The `render` method supports two modes:

1. **'human'**: Renders to a window for human viewing
2. **'rgb_array'**: Returns an RGB array of the rendered scene

Sources: [rllab/envs/mujoco/mujoco_env.py:200-211]()

## Advanced Features

### Action Noise Injection

The `inject_action_noise` method adds Gaussian noise to actions:

```python
def inject_action_noise(self, action):
    # generate action noise
    noise = self.action_noise * \
            np.random.normal(size=action.shape)
    # rescale the noise to make it proportional to the action bounds
    lb, ub = self.action_bounds
    noise = 0.5 * (ub - lb) * noise
    return action + noise
```

Sources: [rllab/envs/mujoco/mujoco_env.py:175-182]()

### Helper Methods for Model Interaction

The `MujocoEnv` class provides several helper methods for accessing model data:

| Method | Description |
|--------|-------------|
| `get_body_xmat(body_name)` | Get the rotation matrix of a body |
| `get_body_com(body_name)` | Get the center of mass of a body |
| `get_body_comvel(body_name)` | Get the center of mass velocity of a body |

Sources: [rllab/envs/mujoco/mujoco_env.py:228-238]()

## Integration with rllab

MuJoCo environments are designed to work with the broader rllab framework, particularly with the sampling and algorithm systems:

```mermaid
graph TD
    subgraph "Integration with rllab"
        MujocoEnv["MujocoEnv"]
        Policy["rllab Policy"]
        Algorithm["RL Algorithm"]
        BatchSampler["BatchSampler"]
        
        EnvParams["env.get_param_values()"]
        PolicyParams["policy.get_param_values()"]
    end
    
    BatchSampler -->|"obtain_samples()"| SamplePaths["sample_paths()"]
    SamplePaths --> PolicyParams
    SamplePaths --> EnvParams
    
    MujocoEnv -->|"provides"| EnvParams
    Policy -->|"provides"| PolicyParams
    
    Algorithm -->|"uses"| MujocoEnv
    Algorithm -->|"uses"| Policy
    Algorithm -->|"uses"| BatchSampler
```

Sources: [rllab/envs/mujoco/mujoco_env.py:84-245](), [sandbox/rocky/tf/samplers/batch_sampler.py:16-41]()

## Resource Management

The `MujocoEnv` class includes methods for proper resource management:

- `release()`: Releases MuJoCo resources to prevent memory leaks
- `stop_viewer()`: Properly terminates the viewer

Sources: [rllab/envs/mujoco/mujoco_env.py:213-226]()

## Summary

The MuJoCo environment system in rllab provides a flexible foundation for creating physics-based reinforcement learning environments. By leveraging the MuJoCo physics engine, these environments enable realistic simulation of robot dynamics, making them valuable for developing and testing control policies. Specific environment implementations (like HalfCheetah, Hopper, etc.) inherit from the `MujocoEnv` class and define task-specific dynamics and reward functions.

Sources: [rllab/envs/mujoco/mujoco_env.py:36-245]()

---

